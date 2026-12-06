# -*- coding: utf-8 -*-
"""Regenerates the two engine blocks on The Record: `rulecost` and `yieldctr`.

    python rule_cost.py --write ../data/trades_q4_2025.json ... ../data/trades_tail_YYYYMMDD.json

Pass the dumps **oldest pull first**, same rule as every other generator here -
alphabetical globbing lets a stale pull win the dedupe.

`rulecost` is the cost of one habit: calls sent as market orders into wide
spreads instead of limits at the midpoint. Every figure is dimensionless, so it
can sit on a dollar-free page - a share of tickets, a ratio of average fills,
and a share of premium written. The counterfactual is an estimate and the block
says so on the page: the limit sample is small and is not matched to the market
writes on name, strike or date, because a limit only gets placed when there is a
spread worth working. The direction is not in doubt; the size of it is.

`yieldctr` just totals the lifetime pair `career_stats.py` already computes, so
run this after that script, not before.

Event contracts are excluded throughout - they are bought, not written, and are
not the engine.
"""
import io, json, os, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data.json")
EVENT_EXCH = {"FORECASTX", "KALSHI"}


def load(paths):
    seen = {}
    for p in paths:
        with io.open(p, encoding="utf-8-sig") as f:
            for t in json.load(f)["trades"]:
                if "trade_id" in t:
                    seen[t["trade_id"]] = t
    return list(seen.values())


def writes_of(rows):
    """Equity-option sales that charged premium."""
    return [t for t in rows
            if t.get("sec_type") == "OPT"
            and t.get("side") == "SELL"
            and t.get("exchange") not in EVENT_EXCH
            and t.get("price", 0) > 0]


def premium(ts):
    """(gross premium, contracts) - price is per share, 100 to a contract."""
    return (sum(t["price"] * 100 * t.get("size", 1) for t in ts),
            sum(t.get("size", 1) for t in ts))


def rule_cost(rows):
    """Within-name comparison, deliberately.

    Pooling every limit fill against every market fill overstates the gap badly:
    the limit tickets cluster in ASTS and SRPT, whose contracts cost several
    times a SERV or a BBAI, so a pooled ratio measures which names got a limit
    rather than what the limit was worth. Comparing each name against itself
    removes that, and the names where both order types were actually used still
    cover most of the market contracts ever written.
    """
    w = writes_of(rows)
    if not w:
        return None
    kind = lambda t: (t.get("order_type") or "").upper()
    mkt = [t for t in w if kind(t) == "MARKET"]
    lim = [t for t in w if kind(t) in ("LIMIT", "LMT")]
    gross = premium(w)[0]
    if not (mkt and lim and gross):
        return None

    by = collections.defaultdict(lambda: {"m": [], "l": []})
    for t in w:
        k = kind(t)
        if k == "MARKET":
            by[t["symbol"]]["m"].append(t)
        elif k in ("LIMIT", "LMT"):
            by[t["symbol"]]["l"].append(t)

    paired, got, want, covered = [], 0.0, 0.0, 0
    for sym, v in sorted(by.items()):
        if not (v["m"] and v["l"]):
            continue
        gm, cm = premium(v["m"])
        gl, cl = premium(v["l"])
        paired.append(sym)
        got += gm
        want += cm * (gl / cl)       # same name's limit average
        covered += cm
    if not paired or not want:
        return None

    ratio = 100.0 * got / want
    foregone = 100.0 * (want - got) / gross
    mkt_ctr = premium(mkt)[1]
    penny = [t for t in w if t["price"] <= 0.02]
    penny_mkt = [t for t in penny if kind(t) == "MARKET"]
    return {
        "title": "What one habit has cost",
        "writes": len(w),            # kept numeric so a short dump set is catchable
        "lede": "The weekly cards have named the same execution fault on five "
                "separate weeks: calls sent as market orders into wide spreads "
                "instead of limits at the midpoint. This is what it adds up to.",
        "tiles": [
            {"k": "Writes sent at market", "v": "%.0f%%" % (100.0 * len(mkt) / len(w)),
             "m": "%d of %d option writes since inception" % (len(mkt), len(w))},
            {"k": "Market fill vs limit, same name", "v": "%.0f%%" % ratio,
             "m": "Premium per contract, each name measured against its own limit fills"},
            {"k": "Premium left on the table", "v": "−%.1f%%" % foregone,
             "m": "Of all premium written, had those names filled at their own limit average"},
            {"k": "Fills at two cents or less", "v": str(len(penny)),
             "m": "%d of them market orders" % len(penny_mkt)},
        ],
        "caveat": "Measured within each name rather than across the book: %s used "
                  "both order types, and those names cover %d of the %d contracts ever "
                  "written at market. Comparing pooled averages instead would put the "
                  "gap near twice this, but that figure mostly reflects which names "
                  "got a limit, not what the limit was worth. Strike, expiry and the "
                  "volatility of the day still differ inside each name, so this is a "
                  "well-founded estimate rather than a measurement."
                  % (", ".join(paired), covered, mkt_ctr),
    }


def yield_counter(d):
    hl = {s["k"]: s["v"] for s in d.get("career", {}).get("headline", [])}
    if "Written yield" not in hl or "Earned yield" not in hl:
        return None
    num = lambda v: float(v.replace("−", "-").replace("+", "").rstrip("%"))
    w = num(hl["Written yield"])
    e = num(hl["Earned yield"])      # goes negative if the legs lose more than they keep
    if not w:
        return None
    return {
        "title": "What the engine has charged, and what it kept",
        "written": w, "earned": e, "kept": round(100.0 * e / w, 1),
        "note": "Each contract measured against net asset value on the day it was "
                "sold, then summed — the only way to add a year of premium into one "
                "figure without printing a dollar. The gap between charged and kept "
                "is management: mostly rolls, since a call counts as newly written "
                "every time it is rewritten while only the net is ever earned. A name "
                "called away hands its option leg back at zero here and books the gain "
                "on the shares instead, which is the wheel working, not the engine failing.",
    }


def main():
    args = sys.argv[1:]
    write = "--write" in args
    paths = [a for a in args if not a.startswith("--")]
    if not paths:
        sys.exit("pass the trade dumps, oldest pull first")
    rows = load(paths)
    rc = rule_cost(rows)
    if rc is None:
        sys.exit("no option writes found in %d rows - wrong dumps?" % len(rows))
    d = json.load(io.open(DATA, encoding="utf-8"))

    # The write count only ever goes up. If it came back lower, the dump set on
    # the command line is short of the one that produced the figures already on
    # the page - and every number here would quietly shrink to match it.
    recorded = (d.get("rulecost") or {}).get("writes")
    if recorded and rc["writes"] < recorded and "--force" not in args:
        sys.exit("refusing to write: %d option writes found, but data.json already "
                 "records %d.\n  The dump set is short - pass every dump, oldest pull "
                 "first.\n  Use --force only if the history genuinely shrank."
                 % (rc["writes"], recorded))
    print("option writes: %d" % rc["writes"])
    yc = yield_counter(d)

    for key, new in (("rulecost", rc), ("yieldctr", yc)):
        if new is None:
            print("%-9s skipped (career yields missing)" % key)
            continue
        old = d.get(key)
        if old == new:
            print("%-9s unchanged" % key)
        else:
            for k in new:
                if not old or old.get(k) != new[k]:
                    o = (old or {}).get(k)
                    if isinstance(new[k], list):
                        vs = [t["v"].replace("−", "-") for t in new[k]]
                        print("%-9s %s -> %s" % (key, k, vs))
                    elif k != "note" and k != "caveat" and k != "lede":
                        print("%-9s %s: %r -> %r" % (key, k, o, new[k]))
            d[key] = new

    if write:
        io.open(DATA, "w", encoding="utf-8", newline="").write(
            json.dumps(d, ensure_ascii=False, indent=2) + "\n")
        print("wrote data.json")
    else:
        print("(dry run - pass --write to save)")


if __name__ == "__main__":
    main()
