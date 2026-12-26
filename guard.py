# -*- coding: utf-8 -*-
"""The gate. Refuses to publish what this site has promised never to publish.

Everything in this repo is public twice over: on GitHub, and on the site itself,
which serves every file beside index.html. So the checks cover the page, its data
and the rest of the tracked files. build.py runs all of it on every build and
.githooks/pre-commit runs it on every commit.

    python guard.py             check the repo as it stands
    python guard.py --selftest  prove each rule still catches what it is for
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))

TOP = {"asOf", "curveLabel", "returns", "reports", "career", "positions", "constraints", "book",
       "pages", "curve", "record", "annual", "theses", "rulecost", "yieldctr"}
POSITION = {"t", "s", "w", "r"}
# Field names a broker pull carries and this site must not.
BROKER_KEYS = re.compile(r"^(account(_?id)?|acct|shares|share_?count|qty|quantity|size|position|price|avg_?(price|cost)|cost_?basis"
                         r"|market_?value|net_?liq\w*|nav|nlv|cash_?balance|balance|commission|(un)?realized_?pnl|trade_?id|order_?id|contract_?id)$", re.I)
TAG = re.compile(r"<[^>]*>")
OK_TAG = re.compile(r'^(</?b>|</a>|<a href="https://[^"\s<>]+" target="_blank" rel="noopener( noreferrer)?">)$')
SHARES = re.compile(r"(?<![\d.])\d[\d,]*[ -]shares?\b", re.I)
MONEY = re.compile(r"[$€£]\s?(\d[\d,]*(?:\.\d+)?)")
BALANCE = re.compile(r"\b(balance|net liquidation|net liq|buying power|account (?:value|size|equity))\b[^.;]{0,40}?\b\d{1,3}(?:,\d{3})+|\b\d{1,3}(?:,\d{3})+\.\d{2}\b", re.I)

SECRETS = [("IBKR account number", re.compile(r"\b(?:U|DU|F)\d{7,8}\b")),
           ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
           ("GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})")),
           ("API key", re.compile(r"\b(?:sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35}|xox[abprs]-[A-Za-z0-9-]{10,})")),
           ("credential", re.compile(r"(?i)\b(?:password|passwd|secret|api_?key|access_?token)\b[\"']?\s*[:=]\s*[\"'][^\"'\s]{8,}[\"']")),
           ("email address", re.compile(r"\b[\w.+-]+@[\w-]+\.(?:com|net|org|io|edu)\b"))]
PRIVATE_FILES = re.compile(r"(^|/)(trades_|nav_series|.*statement|.*\.env|.*\.(pem|key|pfx|p12|csv|xlsx?|pdf)$|id_rsa)", re.I)
TEXT = (".py", ".md", ".json", ".html", ".css", ".js", ".txt", ".yml", ".yaml", ".toml", "")


def _strings(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from _strings(v, "%s.%s" % (path, k))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from _strings(v, "%s[%d]" % (path, i))
    elif isinstance(o, str):
        yield path, o


def _keys(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield path, k
            yield from _keys(v, "%s.%s" % (path, k))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from _keys(v, "%s[%d]" % (path, i))


def check_data(data):
    bad = ["data.json has a top-level key the site does not know: %s" % k for k in sorted(set(data) - TOP)]
    for p in data.get("positions", []):
        if set(p) != POSITION:
            bad.append("position %s carries %s, expected only t, s, w, r" % (p.get("t"), sorted(set(p) ^ POSITION)))
    for path, k in _keys({k: v for k, v in data.items() if k != "curve"}):
        if BROKER_KEYS.match(k):
            bad.append("%s.%s is a broker field name" % (path, k))
    for path, s in _strings(data):
        for t in TAG.findall(s):
            if not OK_TAG.match(t):
                bad.append("%s has markup the page will not render: %s" % (path, t[:60]))
        if SHARES.search(s):
            bad.append("%s states a share count: %r" % (path, SHARES.search(s).group(0)))
        if BALANCE.search(s):
            bad.append("%s reads like a balance: %r" % (path, BALANCE.search(s).group(0)))
        for m in MONEY.finditer(s):
            near = s[max(0, m.start() - 60):m.end() + 40].lower()
            strike = re.search(r"strike|call|put", near) and float(m.group(1).replace(",", "")) < 1000
            if not strike:
                bad.append("%s has a dollar figure that is not a strike: %r" % (path, s[max(0, m.start() - 25):m.end() + 15]))
    return bad


def check_page(html):
    """The CSP forbids these. A page that needs them would break in the browser."""
    bad = []
    body = re.sub(r"<style>.*?</style>|<script\b.*?</script>", "", html, flags=re.S)
    if re.search(r"\sstyle\s*=", body):
        bad.append("a style attribute is in the markup")
    if re.search(r"<[^>]+\son\w+\s*=", body):
        bad.append("an inline event handler is in the markup")
    if re.search(r"<(?:script|link|img|iframe|object|embed|form|base)\b[^>]*\b(?:src|href|action|data)\s*=\s*(?![\"']?data:)", body + "".join(re.findall(r"<script[^>]*>", html)), re.I):
        bad.append("the page loads or submits to something outside itself")
    js = html[html.rindex("<script>"):]
    if re.search(r"\.(?:inner|outer)HTML\b|insertAdjacentHTML|document\.write|\beval\(|new Function", js):
        bad.append("the script builds HTML from a string")
    if "http-equiv=\"Content-Security-Policy\"" not in html or "__" in re.search(r'Policy" content="([^"]*)"', html).group(1):
        bad.append("the content security policy is missing")
    return bad


def check_repo():
    try:
        out = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=HERE, capture_output=True, text=True, timeout=20, check=True).stdout
    except (OSError, subprocess.SubprocessError):
        return []          # not a git checkout: the data and page checks still ran
    bad = []
    for f in out.splitlines():
        full = os.path.join(HERE, f)
        if PRIVATE_FILES.search(f):
            bad.append("%s should not be in a public repo" % f)
        if f == "guard.py" or os.path.splitext(f)[1] not in TEXT or not os.path.isfile(full):
            continue
        text = open(full, encoding="utf-8", errors="replace").read()
        for name, rx in SECRETS:
            m = rx.search(text)
            if m:
                bad.append("%s contains what looks like an %s (line %d)" % (f, name, text.count("\n", 0, m.start()) + 1))
        if f.endswith(".md"):
            for m in re.finditer(r"\$\d[\d,]*\.\d{2}\b", text):
                bad.append("%s states a dollar amount (line %d)" % (f, text.count("\n", 0, m.start()) + 1))
    return bad


def selftest():
    base = lambda **k: dict({"positions": []}, **k)
    P = {"t": "X", "s": "dir", "w": 1, "r": 1}
    cases = [("share count", check_data(base(book="200 shares were added"))), ("hyphen count", check_data(base(book="a 500-share lot"))),
             ("dollar P&L", check_data(base(book="made $403.92"))), ("balance", check_data(base(book="Cash balance ran to 29,114"))),
             ("cents figure", check_data(base(book="ended at 29,114.55"))), ("extra field", check_data({"positions": [dict(P, shares=10)]})),
             ("script tag", check_data(base(book="<script>x</script>"))), ("js link", check_data(base(book='<a href="javascript:x">y</a>'))),
             ("unknown key", check_data(base(nlv=1)))]
    for n, s in (("account", "U" + "1234567"), ("email", "a@" + "b.com"), ("token", "ghp_" + "a" * 36)):
        cases.append((n, [1 for _, rx in SECRETS if rx.search(s)]))
    clean = check_data({"positions": [P], "book": 'the $15 calls were assigned, <b>ok</b> 2,231 closes, no shares sold'})
    missed = [n for n, r in cases if not r]
    if missed or clean:
        sys.exit("guard selftest FAILED: missed %s, false alarms %s" % (missed, clean))
    print("guard selftest: %d of %d bad inputs caught, clean input passes" % (len(cases), len(cases)))


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    d = json.load(open(os.path.join(HERE, "data.json"), encoding="utf-8"))
    problems = check_data(d) + check_repo()
    page = os.path.join(HERE, "index.html")
    if os.path.exists(page):
        problems += check_page(open(page, encoding="utf-8").read())
    if problems:
        sys.exit("guard: refused\n  " + "\n  ".join(problems))
    print("guard: clean")
