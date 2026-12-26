# -*- coding: utf-8 -*-
"""Pareidolia book — static site generator.
Reads data.json and the parts in site/, writes index.html (served by GitHub Pages).
Weekly refresh = overwrite data.json with a fresh broker pull, then run this.
The page is one file with no outside requests; guard.py decides if it may ship."""
import base64, datetime, hashlib, json, os, re, sys

import guard, masthead

HERE = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(HERE, "data.json"), encoding="utf-8"))

# The career ledger ships with the weekly report card, so it must carry the same
# date as the rest of the page. Refusing to build is the whole point: it catches
# a refresh that updated the returns and the card but skipped the career step.
_career_as_of = data.get("career", {}).get("asOfLabel")
if _career_as_of != data.get("asOf"):
    sys.exit(
        "career ledger is out of step with the page: career.asOfLabel is %r but "
        "asOf is %r.\nRe-pull the trade dumps and run:\n"
        "    python career_stats.py --write ../data/trades_ytd_2026.json ../data/trades_q4_2025.json"
        % (_career_as_of, data.get("asOf")))

# The Dispatch is written by a model at the operator's prompt, not by the
# operator. It ships only with its disclosure, only with every article naming
# the records it draws on, and only dollar-free like the rest of the site.
_dpath = os.path.join(HERE, "dispatch.json")
dispatch = json.load(open(_dpath, encoding="utf-8")) if os.path.exists(_dpath) else None
if dispatch:
    _dbad = []
    _disc = dispatch.get("disclosure") or {}
    if not _disc.get("h") or not _disc.get("p"):
        _dbad.append("the disclosure is missing")
    for _a in dispatch.get("articles", []):
        if not _a.get("sources"):
            _dbad.append("%r names no sources" % _a.get("h"))
    if "$" in json.dumps(dispatch, ensure_ascii=False):
        _dbad.append("a dollar sign is in the text - the site is dollar-free")
    if _dbad:
        sys.exit("dispatch.json refused: " + "; ".join(_dbad))

# Until the book is a year old, trailing 12M and since-inception are the same
# number. From Oct 16, 2026 they part, and a refresh that carries the tile
# forward by habit would publish the wrong one. The curve is the referee: the
# tile must match it to a tenth of a point, and stop calling itself inception.
_cps, _dates = data["curve"]["cps"], data["curve"]["dates"]
_last = _dates[-1]
_year_back = str(int(_last[:4]) - 1) + _last[4:]
_t12 = [r for r in data["returns"] if "Trailing 12M" in r["k"]]
if _t12 and _dates[0] <= _year_back:
    _i = max(i for i, d in enumerate(_dates) if d <= _year_back)
    _want = round(((1 + _cps[-1]) / (1 + _cps[_i]) - 1) * 100, 2)
    _bad = []
    if abs(_t12[0]["v"] - _want) > 0.1:
        _bad.append("value is %.2f, the curve says %.2f (from %s)" % (_t12[0]["v"], _want, _dates[_i]))
    if "inception" in _t12[0]["m"].lower():
        _bad.append("subtitle %r - the book is over a year old" % _t12[0]["m"])
    if _bad:
        sys.exit("trailing-12M tile is stale: " + "; ".join(_bad) +
                 ".\nSet returns[%d] to v=%.2f, m=\"Time-weighted, net\"."
                 % (data["returns"].index(_t12[0]), _want))

def part(name):
    with open(os.path.join(HERE, "site", name), encoding="utf-8") as f:
        return f.read()


def embed(obj):
    """JSON that cannot close its own <script> block, whatever the text says."""
    s = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    for ch in "<>&\u2028\u2029":
        s = s.replace(ch, "\\u%04x" % ord(ch))
    return s


def sha(text):
    return "'sha256-" + base64.b64encode(hashlib.sha256(text.encode("utf-8")).digest()).decode() + "'"


def write(name, text):
    """Whole file or nothing: a crash mid-write must not leave half a page to push."""
    tmp = os.path.join(HERE, name + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, os.path.join(HERE, name))


# The benchmark is a map of dated closes kept alongside the curve. A refresh
# that extends the curve without adding that week's SPY close leaves the line
# stopping short of the page, which is easy to miss by eye - so say it here.
_curve = data.get("curve", {})
_bench = _curve.get("bench") or {}
if _bench:
    _missing = [d for d in _curve.get("dates", [])[-5:] if d > max(_bench)]
    if _missing:
        print("warning: benchmark stops at " + max(_bench) + " but the curve runs to "
              + _curve["dates"][-1] + " - add the week's SPY Friday close to curve.bench")

css, js = part("style.css"), part("app.js")
html = part("page.html")
for key, val in (("__ART__", masthead.draw(data["curve"])), ("__FACE__", masthead.symbol()), ("__CUTS__", masthead.cuts()), ("__LAB__", part("lab.html")), ("__CSS__", css),
                 ("__DATA_JSON__", embed(data)), ("__DISPATCH_JSON__", embed(dispatch))):
    assert html.count(key) == 1, key
    html = html.replace(key, val)

# Hash the finished page, so an unchanged rebuild keeps the same id and never
# triggers a pointless reload.
build_id = hashlib.sha1((html + js).encode("utf-8")).hexdigest()[:12]
js = js.replace("__BUILD_ID__", build_id)
html = html.replace("__JS__", js)

# Only this exact script and this exact stylesheet may run. Everything else is
# refused by the browser, including anything a bad string in the data tries.
html = html.replace("__CSP__", "; ".join([
    "default-src 'none'", "script-src " + sha(js), "style-src " + sha(css), "img-src data:",
    "connect-src 'self'", "base-uri 'none'", "form-action 'none'",
    "require-trusted-types-for 'script'", "trusted-types 'none'"]))

problems = guard.check_data(data) + guard.check_page(html) + guard.check_repo()
if problems:
    sys.exit("refused to build:\n  " + "\n  ".join(problems))

write("index.html", html)
write("version.json", json.dumps({"build": build_id, "builtAt": datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}))
print("built index.html (%d KB, %s) from data.json" % (len(html.encode("utf-8")) // 1024, build_id))
