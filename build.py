# -*- coding: utf-8 -*-
"""Pareidolia book — static site generator.
Reads data.json, writes index.html (served by GitHub Pages).
Weekly refresh = overwrite data.json with a fresh broker pull, then run this."""
import json, os, sys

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

TEMPLATE = r"""<!doctype html><html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>Pareidolia</title>
<meta property="og:title" content="Pareidolia">
<meta property="og:site_name" content="Pareidolia">
<meta property="og:type" content="website">
<meta property="og:url" content="https://pareidoliatrading.com/">
<meta property="og:description" content="A private book run under pattern recognition.">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="Pareidolia">
<meta name="twitter:description" content="A private book run under pattern recognition.">
<meta name="description" content="A private book run under pattern recognition.">
<style>
  /* =====================================================================
     PAREIDOLIA - the desk, restruck.

     The banker's colourway - brass on deep navy, green up, red down,
     steel blue for a comparison line - on the
     one-sheet architecture. The three references stay, translated into what
     a CRT can actually do:

     NAGEL        flat planes, one hot colour. The active tab, the grade and
                  the timeline pills are solid amber slabs with the ground
                  knocked out of them.
     FRAZETTA     one light source. Amber pools from the top-left and the
                  frame falls off into shadow at the edges - the vignette that
                  makes phosphor look like it sits behind glass.
     TARTAKOVSKY  the cut. Changing tab kills the picture to a phosphor line,
                  swaps the panel in the dark, and redraws it with a raster
                  bar. A hard shape, not a fade.

     One sheet. No colourway attribute, no override layers.
     ===================================================================== */

  :root{
    --bg:#0A101C; --panel:#101A2B; --panel-2:#16223A; --line:#26344F;
    --ink:#E8ECF3; --muted:#9AA7BC; --faint:#697690;
    --accent:#C9A227; --accent-soft:rgba(201,162,39,.14);
    --up:#3CC77E; --down:#E0484E; --warn:#C9A227; --compare:#5B9BD5;
    --slate:#7E8CA6; --grid:rgba(232,236,243,.09);
    --gold:#C9A227; --gold-lift:#E5C55A; --paper:#101A2B;
    --silver:#9AA7BC; --silver-lift:#C3CCDB;
    --engrave:#C9A227; --label:#C9A227;
    --plate:#0A101C; --plate-edge:#26344F; --plate-rule:#C9A227; --plate-ink:#9AA7BC;
    --pinstripe:rgba(232,236,243,.030); --pinstripe-gold:rgba(201,162,39,.06);
    --glow:4px 4px 0 var(--outline), 0 0 24px rgba(229,197,90,.30);
    --outline:#05080F; --oxblood:#7A2530; --bone:#F2EDE0;
    color-scheme:dark;
    --serif:"Iowan Old Style","Palatino Linotype",Palatino,Georgia,"Times New Roman",serif;
    --display:Impact,Haettenschweiler,"Franklin Gothic Demi Cond","Arial Narrow Bold","Arial Black",sans-serif;
    --sans:system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
    --mono:"SFMono-Regular","SF Mono",ui-monospace,"Cascadia Mono","Segoe UI Mono",Menlo,Consolas,monospace;
    --pagepad:clamp(10px,1.2vw,18px);
    --cut:cubic-bezier(.76,0,.24,1);
    --ease-out:cubic-bezier(.22,.61,.36,1);
  }

  *{box-sizing:border-box}
  html,body{margin:0; background:var(--bg)}
  ::selection{background:var(--accent); color:#0A101C}

  .wrap{background:var(--bg); color:var(--ink); font-family:var(--mono);
    min-height:100vh; padding:var(--pagepad) var(--pagepad) 70px;
    line-height:1.5; -webkit-font-smoothing:antialiased; position:relative; overflow:hidden}
  /* FRAZETTA. One warm light from the top-left, an oxblood rim answering from
     the bottom-right, and the edges falling into shadow. Under it, canvas. */
  .wrap::before{content:""; position:fixed; inset:0; z-index:0; pointer-events:none; opacity:.05;
    background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='180' height='180'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/%3E%3CfeColorMatrix values='0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 .55 0'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")}
  .wrap::after{content:""; position:fixed; inset:0; z-index:0; pointer-events:none;
    background:
      radial-gradient(70% 55% at 10% -6%, rgba(229,197,90,.30), rgba(201,120,40,.12) 42%, transparent 70%),
      radial-gradient(55% 45% at 102% 108%, rgba(122,37,48,.30), transparent 62%),
      radial-gradient(ellipse at 50% 45%, transparent 48%, rgba(0,0,0,.62) 100%)}
  .sheet{max-width:none; margin:0; position:relative; z-index:1}
  .stage{position:relative}

  .panel{display:none}
  .panel.active{display:block}

  /* ---------- NAGEL masthead: flat planes, one diagonal, a poster face ---------- */
  .plate{position:relative; display:flex; align-items:flex-end; justify-content:space-between;
    gap:16px 30px; flex-wrap:wrap; padding:26px 26px 22px; overflow:hidden;
    background:var(--panel); box-shadow:inset 0 0 0 2px var(--line)}
  .plate::before{content:""; position:absolute; top:0; bottom:0; left:56%; right:0; z-index:0;
    background:var(--accent); clip-path:polygon(22% 0,100% 0,100% 100%,0 100%)}
  .plate::after{content:""; position:absolute; top:0; bottom:0; left:56%; right:0; z-index:0;
    background:var(--outline); clip-path:polygon(16% 0,22% 0,0 100%,-6% 100%)}
  .masthead{display:block; padding:0; position:relative; z-index:1}
  .mark{font-family:var(--display); font-weight:400;
    font-size:clamp(44px,7.4vw,104px); line-height:.92; letter-spacing:.015em;
    text-transform:uppercase; color:var(--bone); text-shadow:var(--glow)}
  .mark .dot{color:var(--up)}
  .tag{font-family:var(--mono); font-size:11px; letter-spacing:.16em;
    text-transform:uppercase; color:var(--muted); max-width:52ch; line-height:1.7; margin:14px 0 0}
  .rosette,.om{display:none}
  .dateline{position:relative; z-index:1; display:flex; flex-direction:column; align-items:flex-end; gap:6px;
    font-family:var(--mono); font-size:10px; font-weight:600; letter-spacing:.2em; text-align:right;
    text-transform:uppercase; color:#0A101C; padding:0}
  .dateline b{color:var(--accent); background:#0A101C; padding:3px 8px; font-weight:600}

  /* ---------- tape ---------- */
  .tape{display:block; overflow:hidden; position:relative;
    border-bottom:1px solid var(--line); background:var(--bg)}
  .tapetrack{display:inline-flex; gap:34px; white-space:nowrap; padding:7px 16px;
    font-family:var(--mono); font-size:10.5px; letter-spacing:.07em; color:var(--faint)}
  .tapetrack b{color:var(--muted); font-weight:600}
  .tapetrack .u{color:var(--up)} .tapetrack .d{color:var(--down)}
  .tapetrack .sep{color:var(--faint); opacity:.5}
  @keyframes crawl{from{transform:translateX(0)}to{transform:translateX(-50%)}}
  .tapetrack{animation:crawl 64s linear infinite}
  @media (prefers-reduced-motion:reduce){ .tapetrack{animation:none} }

  /* ---------- tabs: the function rail, active one an amber slab ---------- */
  .tabs{display:flex; gap:0; position:sticky; top:0; z-index:7;
    background:var(--panel-2); border-bottom:3px solid var(--accent);
    overflow-x:auto; scrollbar-width:none; margin:0 0 14px}
  .tabs::-webkit-scrollbar{display:none}
  .tab{appearance:none; background:none; border:0; cursor:pointer; font:inherit;
    font-family:var(--mono); font-size:11px; font-weight:600; letter-spacing:.13em;
    text-transform:uppercase; color:var(--muted); padding:14px 20px 12px;
    white-space:nowrap; position:relative; transition:color .14s, background .14s}
  .tab{border-right:2px solid var(--line)}
  .tab .fk{color:var(--accent); margin-right:9px; opacity:1; font-weight:600; font-size:9px;
    border:1px solid var(--line); padding:1px 5px; background:var(--bg)}
  .tab.active .fk{background:#0A101C; color:var(--accent); border-color:#0A101C; opacity:1}
  .tab:hover{color:var(--ink); background:rgba(201,162,39,.06)}
  .tab.active{color:#0A101C; background:var(--accent)}
  .tabink{display:none}
  .tab:focus-visible,.tlv:focus-visible,.cbtn:focus-visible,
  .fs-sort:focus-visible,.gcard:focus-visible{outline:2px solid var(--accent); outline-offset:-3px}
  .scrollprog{position:fixed; top:0; left:0; height:2px; background:var(--accent);
    z-index:30; width:0; opacity:0; transition:opacity .2s}
  .scrollprog.scrolled{opacity:1}

  /* ---------- section heads ---------- */
  section,.concept{position:relative; margin-top:14px; border:2px solid var(--line);
    background:var(--panel); padding:36px 16px 16px}
  section::before,.concept::before{content:""; position:absolute; top:-2px; right:-2px; width:26px; height:26px;
    background:linear-gradient(to bottom left, var(--bg) 50%, var(--line) 50%, var(--line) calc(50% + 2.8px), transparent calc(50% + 2.8px))}
  .concept::before{display:none}
  section:not(:has(> .eyebrow)){padding-top:16px}
  .panel.active>section:first-child,.panel.active>div:first-child section:first-child{margin-top:0}
  .bookgrid>section{margin-top:0}
  .eyebrow{position:absolute; top:-2px; left:-2px; margin:0; display:inline-flex; align-items:center;
    padding:6px 22px 5px 12px; background:var(--accent); color:#0A101C;
    clip-path:polygon(0 0,100% 0,calc(100% - 11px) 100%,0 100%);
    font-family:var(--mono); font-size:9px; font-weight:600; letter-spacing:.24em; text-transform:uppercase;
    white-space:nowrap; max-width:calc(100% + 2px); overflow:hidden; text-overflow:ellipsis}
  .eyebrow b,.eyebrow span{color:inherit}
  h2{font-family:var(--display); font-weight:400; font-size:clamp(22px,2.1vw,30px); line-height:1;
    letter-spacing:.02em; text-transform:uppercase; margin:0 0 10px; color:var(--bone);
    text-shadow:3px 3px 0 var(--outline)}
  h3{font-family:var(--mono); font-size:12px; font-weight:600; letter-spacing:.12em;
    text-transform:uppercase; color:var(--muted); margin:0 0 8px}

  /* ---------- headline numbers: phosphor lit ---------- */
  .stats{display:grid; grid-template-columns:repeat(auto-fit,minmax(230px,1fr));
    gap:2px; background:var(--line); border:2px solid var(--line); margin-top:12px}
  .stat{background:var(--panel); padding:22px 22px 20px; border-top:3px solid var(--line)}
  .stat:first-child{border-top-color:var(--accent)}
  .stat .k{font-family:var(--mono); font-size:9.5px; letter-spacing:.2em;
    text-transform:uppercase; color:var(--muted)}
  .stat .v{font-family:var(--display); font-weight:400;
    font-size:clamp(46px,5.6vw,72px); letter-spacing:.01em;
    line-height:.95; margin:14px 0 0; color:var(--accent); text-shadow:3px 3px 0 var(--outline), 0 0 18px rgba(201,162,39,.22)}
  .stat .m{font-family:var(--serif); font-size:12.5px; color:var(--faint); margin-top:10px; line-height:1.5}
  .pos{color:var(--up)} .neg{color:var(--down)}
  .stat .v.pos{color:var(--up); text-shadow:3px 3px 0 var(--outline), 0 0 18px rgba(60,199,126,.28)}
  .stat .v.neg{color:var(--down); text-shadow:3px 3px 0 var(--outline), 0 0 18px rgba(224,72,78,.28)}
  .asofline{font-family:var(--mono); font-size:9.5px; letter-spacing:.18em;
    text-transform:uppercase; color:var(--faint); margin:12px 0 0}
  .asofline b{color:var(--muted); font-weight:600}

  /* ---------- chart ---------- */
  .chart-card{background:var(--panel); border:0;
    padding:0 0 4px; margin-top:6px; position:relative;
    --accent:var(--gold); --slate:var(--compare)}
  .chart-head{display:flex; justify-content:space-between; align-items:baseline; gap:14px; flex-wrap:wrap}
  .chart-head .sub{font-family:var(--mono); font-size:10px; letter-spacing:.13em;
    text-transform:uppercase; color:var(--faint)}
  canvas#curve,canvas#fscurve{display:block; width:100%; height:320px; margin-top:10px}
  canvas#fscurve{height:280px}
  .tlviews{display:flex; gap:0; flex-wrap:wrap; margin-top:14px; border:1px solid var(--line); width:fit-content}
  .tlv{appearance:none; background:none; border:0; border-right:1px solid var(--line);
    cursor:pointer; font-family:var(--mono); font-size:9.5px; letter-spacing:.14em;
    text-transform:uppercase; color:var(--faint); padding:7px 13px; transition:.14s}
  .tlv:last-child{border-right:0}
  .tlv:hover{color:var(--ink); background:var(--panel-2)}
  .tlv.active{background:var(--accent); color:#0A101C; font-weight:600}
  .marks{display:flex; gap:24px; flex-wrap:wrap; margin-top:12px; padding-top:12px;
    border-top:1px solid var(--line); font-family:var(--mono); font-size:10px;
    letter-spacing:.1em; text-transform:uppercase; color:var(--faint)}
  .marks span{display:inline-flex; gap:8px; align-items:center}
  .marks b{color:var(--ink); font-weight:600; font-variant-numeric:tabular-nums}
  .swatch,.sw{width:9px; height:9px; display:inline-block}
  .ctip{position:absolute; display:none; pointer-events:none; z-index:8;
    transform:translate(-50%,-100%); background:var(--bg); border:1px solid var(--accent);
    padding:5px 10px; font-family:var(--mono); font-size:10.5px; white-space:nowrap}
  .ctip .tdate{color:var(--muted); margin-right:10px}
  .ctip .tval{font-weight:600; color:var(--accent)}

  /* ---------- the annual card: the weekly card's clothes, once a year ---------- */
  #annualsec{border-bottom:2px solid var(--line); padding-bottom:26px; margin-bottom:28px}
  .anniv{display:inline-block; font-family:var(--mono); font-size:9.5px; letter-spacing:.2em;
    text-transform:uppercase; color:#0A101C; background:var(--up); padding:4px 9px; margin-left:10px}
  .anmethod{font-family:var(--mono); font-size:9.5px; line-height:1.75; letter-spacing:.06em;
    color:var(--faint); margin-top:12px; max-width:78ch}
  .anspread{display:flex; height:30px; margin-top:16px; border:1px solid var(--line)}
  .anspread i{display:flex; align-items:center; justify-content:center; font-family:var(--mono);
    font-size:10px; letter-spacing:.12em; color:#0A101C; font-weight:600; font-style:normal;
    border-right:1px solid var(--line); min-width:0; overflow:hidden; white-space:nowrap}
  .anspread i:last-child{border-right:0}
  .anspreadlab{font-family:var(--mono); font-size:9.5px; letter-spacing:.14em;
    text-transform:uppercase; color:var(--faint); margin-top:8px}

  /* ---------- after-action: the grade is an amber slab ---------- */
  .rc-head{display:flex; align-items:center; gap:20px; flex-wrap:wrap; margin:14px 0 16px}
  .grade{font-family:var(--display); font-weight:400; font-size:58px; line-height:.9;
    letter-spacing:0; padding:12px 22px 10px; background:var(--accent); color:#0A101C;
    clip-path:polygon(0 0,100% 0,100% calc(100% - 14px),calc(100% - 14px) 100%,0 100%)}
  .rc-head .wk{font-family:var(--mono); font-size:10.5px; letter-spacing:.14em;
    text-transform:uppercase; color:var(--muted); line-height:1.9}
  .rc-head .wkret{font-weight:600; font-variant-numeric:tabular-nums}
  .rbadge{display:inline-block; font-family:var(--mono); font-size:8.5px;
    letter-spacing:.18em; text-transform:uppercase; color:var(--faint);
    border:1px solid var(--line); padding:3px 8px; margin-top:7px}
  .dials{display:grid; grid-template-columns:repeat(auto-fit,minmax(215px,1fr));
    gap:1px; background:var(--line); border:1px solid var(--line)}
  .dial{background:var(--panel); padding:16px 17px 15px; border-top:4px solid var(--line)}
  .dial.pass{border-top-color:var(--up)}
  .dial.warn{border-top-color:var(--warn)}
  .dial.fail{border-top-color:var(--down)}
  .dial .dk{font-family:var(--mono); font-size:9px; letter-spacing:.19em;
    text-transform:uppercase; color:var(--muted)}
  .state{display:inline-block; font-family:var(--mono); font-size:8.5px; font-weight:600;
    letter-spacing:.18em; text-transform:uppercase; padding:3px 8px; margin-top:9px; color:#0A101C}
  .state.pass{background:var(--up)}
  .state.warn{background:var(--warn)}
  .state.fail{background:var(--down)}
  .dial .dv{font-family:var(--display); font-weight:400;
    font-size:32px; letter-spacing:.01em; line-height:1; margin:12px 0 6px; color:var(--bone); text-shadow:2px 2px 0 var(--outline)}
  .dial .rule{font-family:var(--serif); font-size:12.5px; color:var(--faint); line-height:1.55}
  .rc-note{margin-top:14px; font-family:var(--serif); font-size:15px; line-height:1.7;
    color:var(--muted)}
  .rc-note b{color:var(--accent); font-weight:600; font-family:var(--mono);
    font-size:10px; letter-spacing:.18em; text-transform:uppercase}
  /* ---------- the weighted score and its three lists ---------- */
  .rcscore{margin:0 0 14px}
  .scorehead{display:flex; align-items:baseline; gap:10px; margin-bottom:10px}
  .scorehead .sv{font-family:var(--display); font-size:34px; line-height:1; color:var(--bone); text-shadow:3px 3px 0 var(--outline)}
  .scorehead .sk,.scorehead .sm{font-family:var(--mono); font-size:9.5px; letter-spacing:.19em;
    text-transform:uppercase; color:var(--faint)}
  .comps{display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:7px 22px}
  .comp{display:grid; grid-template-columns:118px minmax(0,1fr) 62px; gap:10px; align-items:center}
  .comp .ck{font-family:var(--mono); font-size:9px; letter-spacing:.14em; text-transform:uppercase; color:var(--muted)}
  .comp .ctrack{position:relative; height:9px; background:var(--panel-2); overflow:hidden}
  .comp .ctrack i{position:absolute; top:0; bottom:0; left:0; background:var(--accent); display:block}
  .comp.lo .ctrack i{background:var(--down)}
  .comp.hi .ctrack i{background:var(--up)}
  .comp .cp{font-family:var(--mono); font-size:9.5px; color:var(--faint); text-align:right; font-variant-numeric:tabular-nums}
  .rclists{display:grid; grid-template-columns:repeat(auto-fit,minmax(240px,1fr)); gap:1px; background:var(--line);
    border:2px solid var(--line); margin:14px 0 0}
  .rclist{background:var(--panel); padding:14px 16px 13px}
  .rclist h4{font-family:var(--mono); font-size:9px; letter-spacing:.19em; text-transform:uppercase;
    margin:0 0 9px; color:var(--faint)}
  .rclist.good h4{color:var(--up)} .rclist.bad h4{color:var(--down)} .rclist.todo h4{color:var(--accent)}
  .rclist ul{margin:0; padding-left:16px}
  .rclist li{font-family:var(--serif); font-size:13px; line-height:1.55; color:var(--muted); margin:0 0 7px}
  .rclist li:last-child{margin-bottom:0}

  .rbasis{font-family:var(--serif); font-style:italic; font-size:13px; color:var(--faint);
    margin-top:12px; line-height:1.65; }
  .hlabel{font-family:var(--mono); font-size:9.5px; letter-spacing:.19em;
    text-transform:uppercase; color:var(--faint); margin:26px 0 4px}
  .hnote{font-family:var(--mono); font-size:9.5px; letter-spacing:.06em; color:var(--faint); margin:0 0 10px}
  .hist{display:flex; gap:1px; overflow-x:auto; background:var(--line);
    border:1px solid var(--line); scrollbar-width:thin}
  .hist::-webkit-scrollbar{height:6px}
  .hist::-webkit-scrollbar-thumb{background:var(--line)}
  .gcard{flex:0 0 auto; min-width:80px; background:var(--panel); border:0; cursor:pointer;
    font:inherit; color:inherit; padding:11px 12px 10px; text-align:center; transition:background .14s}
  .gcard:hover{background:var(--panel-2)}
  .gcard.active{background:var(--accent-soft); box-shadow:inset 0 -2px 0 0 var(--accent)}
  .gcard.recon{opacity:.62}
  .gcard.recon:hover,.gcard.recon.active{opacity:1}
  .gw{font-family:var(--mono); font-size:9px; letter-spacing:.11em; text-transform:uppercase; color:var(--faint)}
  .gg{font-family:var(--display); font-size:26px; font-weight:400; letter-spacing:.01em; line-height:1.1; margin:4px 0 2px; text-shadow:2px 2px 0 var(--outline)}
  .gr{font-family:var(--mono); font-size:10px; font-variant-numeric:tabular-nums}
  .gnow{font-family:var(--mono); font-size:7.5px; letter-spacing:.18em; text-transform:uppercase; color:var(--accent); margin-top:3px}
  .grecon{font-family:var(--mono); font-size:7.5px; letter-spacing:.14em; text-transform:uppercase; color:var(--faint); margin-top:3px}

  /* ---------- heatmap ---------- */
  .heat{display:grid; grid-template-columns:repeat(auto-fill,minmax(16px,1fr)); gap:2px; margin-top:12px}
  .heat i{display:block; aspect-ratio:1; background:var(--panel-2);
    border:1px solid transparent; cursor:pointer; transition:transform .1s}
  .heat i:hover{border-color:var(--ink); transform:scale(1.2); position:relative; z-index:2}
  .heat-scale{display:flex; align-items:center; gap:10px; margin-top:12px;
    font-family:var(--mono); font-size:9px; letter-spacing:.16em; text-transform:uppercase; color:var(--faint)}
  .heat-scale .ramp{display:flex; gap:2px}
  .heat-scale .ramp i{width:17px; height:9px; display:block}

  /* ---------- allocation ---------- */
  .bookgrid{display:grid; grid-template-columns:repeat(auto-fit,minmax(320px,1fr)); gap:14px; margin-top:14px}
  .bars{display:flex; flex-direction:column; gap:9px; margin-top:14px}
  .bar{display:grid; grid-template-columns:62px 1fr 58px; align-items:center; gap:13px}
  .bar .name{font-family:var(--mono); font-size:11px; font-weight:600; letter-spacing:.08em; color:var(--ink)}
  .bar .track{height:16px; background:var(--panel-2); border:1px solid var(--line); overflow:hidden; position:relative}
  .bar .fill{height:100%; transform-origin:left; transform:scaleX(0); transition:transform .85s var(--ease-out)}
  .bar .pct{font-family:var(--mono); font-variant-numeric:tabular-nums; font-size:11px; text-align:right; color:var(--muted)}
  .legend-strat{display:flex; gap:20px; flex-wrap:wrap; margin-top:16px;
    font-family:var(--mono); font-size:9.5px; letter-spacing:.13em; text-transform:uppercase; color:var(--faint)}
  .legend-strat span{display:inline-flex; gap:8px; align-items:center}

  /* ---------- tables ---------- */
  .tablewrap{overflow-x:auto; border:2px solid var(--line); margin-top:12px}
  table{width:100%; border-collapse:collapse; font-family:var(--mono); font-size:11px}
  thead th{background:var(--panel-2); color:var(--accent); font-weight:600;
    font-size:9px; letter-spacing:.17em; text-transform:uppercase; text-align:left;
    padding:7px 10px; border-bottom:1px solid var(--accent); white-space:nowrap}
  td{padding:6px 10px; border-bottom:1px solid var(--line); color:var(--muted); font-variant-numeric:tabular-nums}
  tbody tr:last-child td{border-bottom:0}
  tbody tr:hover td{background:rgba(201,162,39,.07); color:var(--ink)}
  th.r,td.r,.num.r{text-align:right}
  .tk{color:var(--ink); font-weight:600; letter-spacing:.06em}
  .chip{display:inline-block; font-family:var(--mono); font-size:8.5px;
    letter-spacing:.15em; text-transform:uppercase; padding:2px 7px; border:1px solid var(--line); color:var(--faint)}
  .chip.wheel{color:var(--accent); border-color:rgba(201,162,39,.45)}
  .chip.dir{color:var(--compare); border-color:rgba(91,155,213,.4)}

  /* ---------- strategy cards ---------- */
  .cards{display:grid; grid-template-columns:repeat(auto-fit,minmax(270px,1fr));
    gap:1px; background:var(--line); border:1px solid var(--line); margin-top:14px}
  .appr{background:var(--panel); padding:20px; display:flex; flex-direction:column; border-top:4px solid var(--accent)}
  .appr:nth-child(2){border-top-color:var(--warn)}
  .appr:nth-child(3){border-top-color:var(--compare)}
  .appr h3{font-family:var(--mono); font-size:12.5px; font-weight:600; letter-spacing:.1em;
    text-transform:uppercase; color:var(--ink); margin:0 0 11px; display:flex; align-items:baseline; gap:9px; flex-wrap:wrap}
  .appr .idx{color:var(--accent); font-size:10px; letter-spacing:.2em}
  .appr h3 .tag{font-family:var(--mono); font-size:8.5px; letter-spacing:.16em; color:var(--faint);
    border:1px solid var(--line); padding:2px 7px; text-transform:uppercase; margin:0}
  .appr p{margin:0; font-family:var(--serif); font-size:14px; line-height:1.65; color:var(--muted)}
  .appr p:not(.ctl){padding-bottom:14px}
  .appr .ctl{margin-top:auto; padding-top:11px; border-top:1px solid var(--line);
    font-family:var(--mono); font-size:9px; letter-spacing:.15em; text-transform:uppercase; color:var(--faint)}
  .appr .ctl b{color:var(--accent); font-weight:600}

  /* ---------- mandate ---------- */
  .con{display:grid; grid-template-columns:repeat(auto-fit,minmax(250px,1fr));
    gap:1px; background:var(--line); border:1px solid var(--line); margin-top:14px}
  .con .box{background:var(--panel); padding:17px 18px; border-top:4px solid var(--line)}
  .con .box.ok{border-top-color:var(--up)}
  .con .box.no{border-top-color:var(--down)}
  .con .box h4{font-family:var(--mono); font-size:9px; letter-spacing:.19em; text-transform:uppercase; color:var(--faint); margin:0 0 11px}
  .con ul{margin:0; padding-left:16px}
  .con li{font-family:var(--serif); font-size:14px; line-height:1.65; color:var(--muted); margin:6px 0}

  /* ---------- editorial prose ---------- */
  .prose{font-family:var(--serif); font-size:15px; line-height:1.7; color:var(--muted); margin:0 0 13px}
  .prose b,.prose strong{color:var(--ink); font-weight:600}
  .prose a{color:var(--accent); text-decoration:underline; text-underline-offset:3px}
  .proselist{margin:0 0 15px; padding-left:19px; }
  .proselist li{font-family:var(--serif); font-size:14px; line-height:1.65; color:var(--muted); margin:0 0 9px}
  .proselist li b{color:var(--ink); font-weight:600}

  /* ---------- the dispatch: machine-written, and it says so first ---------- */
  .disclose{border-color:var(--accent); background:linear-gradient(var(--accent-soft),var(--accent-soft)),var(--panel)}
  .disclose h2{color:var(--accent)}
  .disclose .prose{color:var(--ink)}
  .dx-index{margin:0; padding:0; list-style:none; display:grid; gap:2px; background:var(--line);
    grid-template-columns:repeat(auto-fit,minmax(240px,1fr)); border:2px solid var(--line)}
  .dx-index a{display:block; height:100%; padding:12px 14px; background:var(--panel-2); color:var(--bone);
    text-decoration:none; font-family:var(--display); font-size:19px; letter-spacing:.02em; text-transform:uppercase; line-height:1.05}
  .dx-index a span{display:block; margin-top:6px; font-family:var(--mono); font-size:9.5px; letter-spacing:.16em; color:var(--accent)}
  .dx-index a:hover,.dx-index a:focus-visible{background:var(--accent-soft)}
  .dx-dek{font-family:var(--serif); font-style:italic; font-size:17px; line-height:1.5; color:var(--ink); margin:0 0 10px; max-width:68ch}
  .dx-by{font-family:var(--mono); font-size:9.5px; letter-spacing:.16em; text-transform:uppercase; color:var(--accent);
    margin:0 0 16px; padding-bottom:10px; border-bottom:1px solid var(--line)}
  .dx-art .prose{font-size:16px; line-height:1.78; max-width:68ch}
  .dx-src{margin-top:16px; padding-top:10px; border-top:1px solid var(--line)}
  .dx-src h3{margin-bottom:8px}
  .dx-src .proselist li{font-size:13px}

  /* ---------- concepts ---------- */
  /* the switcher is a second tape: the keycaps crawl in a loop (doubled in JS so the
     -50% wrap is seamless), and stop dead under a pointer, a focus or a thumb */
  .cnav{position:relative; overflow:hidden; background:var(--line); border:1px solid var(--line); margin-bottom:14px;
    -webkit-mask-image:linear-gradient(90deg,transparent 0,#000 28px,#000 calc(100% - 28px),transparent 100%);
    mask-image:linear-gradient(90deg,transparent 0,#000 28px,#000 calc(100% - 28px),transparent 100%)}
  .ctrack{display:flex; width:max-content; animation:crawl 90s linear infinite}
  .cnav:hover .ctrack,.cnav:focus-within .ctrack,.cnav.hold .ctrack{animation-play-state:paused}
  .cbtn{appearance:none; background:var(--panel); border:0; margin-right:1px; cursor:pointer; font:inherit;
    font-family:var(--mono); font-size:9px; letter-spacing:.18em; text-transform:uppercase;
    color:var(--faint); padding:12px 18px; text-align:left; white-space:nowrap;
    display:flex; flex-direction:column; gap:5px; transition:.14s}
  @media (prefers-reduced-motion:reduce){
    .cnav{-webkit-mask-image:none; mask-image:none}
    .ctrack{animation:none; width:auto; flex-wrap:wrap; gap:1px}
    .cbtn{margin-right:0; flex:1 1 150px}
    .cbtn.dup{display:none}
  }
  .cbtn b{font-size:12px; letter-spacing:.05em; color:var(--muted); text-transform:none}
  .cbtn:hover{background:var(--panel-2)}
  .cbtn.on{background:rgba(201,162,39,.12)}
  .cbtn.on b{color:var(--accent)}
  .concept{display:none}
  .concept.active{display:block; animation:push .34s var(--ease-out) both}
  .fsview{display:none}
  .fsview.active{display:block}
  .fs-kicker{font-family:var(--serif); font-style:italic; font-size:16px; line-height:1.65; color:var(--ink); margin:0 0 18px}
  .fs-note{font-family:var(--serif); font-size:14px; line-height:1.65; color:var(--faint);
    border-left:2px solid var(--accent); padding-left:16px; margin:18px 0}
  .fs-cover{font-family:var(--mono); font-size:9.5px; letter-spacing:.13em; text-transform:uppercase; color:var(--faint); margin-top:10px}
  .fs-legend{display:flex; flex-wrap:wrap; gap:6px; margin:16px 0 6px}
  .fs-sw{display:inline-block; width:8px; height:8px; margin-right:6px; vertical-align:1px}
  .fs-fc{display:inline-flex; align-items:center; gap:7px; appearance:none; cursor:pointer;
    font-family:var(--mono); font-size:9px; letter-spacing:.14em; text-transform:uppercase;
    background:none; border:1px solid var(--line); color:var(--faint); padding:5px 9px; transition:.14s}
  .fs-fc .sw{width:9px; height:9px; flex:none}
  .fs-fc:hover{border-color:var(--accent); color:var(--ink)}
  .fs-fc.active{background:var(--accent-soft); border-color:var(--accent); color:var(--ink)}
  .fs-search,.fs-q{font-family:var(--mono); font-size:11px; background:var(--panel);
    border:1px solid var(--line); color:var(--ink); padding:8px 11px; width:100%; max-width:280px; margin:14px 0}
  .fs-search:focus,.fs-q:focus{outline:none; border-color:var(--accent)}
  .fs-sort{appearance:none; background:none; border:0; cursor:pointer; font:inherit; color:inherit; display:inline-flex; align-items:center; gap:5px}
  .fs-sort .ar{font-size:8px; opacity:0; transition:opacity .12s}
  .fs-sort.asc .ar,.fs-sort:hover .ar{opacity:.8}
  .fs-corrwrap{overflow-x:auto; margin-top:14px}
  table.fs-corr{border-collapse:collapse; font-family:var(--mono); font-size:10.5px; min-width:520px; width:auto}
  table.fs-corr td,table.fs-corr th{padding:0; text-align:center; border:1px solid var(--bg);
    font-variant-numeric:tabular-nums; width:52px; height:34px}
  table.fs-corr th{font-weight:600; color:var(--faint); font-size:9px; letter-spacing:.1em;
    text-transform:uppercase; background:var(--bg); border-color:var(--bg)}
  table.fs-corr th.rh{text-align:right; padding-right:10px; width:auto}
  .fs-ind{font-family:var(--mono); font-size:9.5px; color:var(--faint); letter-spacing:.05em}
  .fs-tier{display:inline-block; border:1px solid var(--line); padding:1px 6px;
    font-family:var(--mono); font-size:9px; letter-spacing:.13em; text-transform:uppercase; color:var(--faint)}
  .fs-untracked{font-family:var(--mono); font-size:9px; letter-spacing:.13em; text-transform:uppercase; color:var(--faint)}
  .vs-flag,.gs-flags span{display:inline-block; font-family:var(--mono); font-size:8px;
    letter-spacing:.11em; text-transform:uppercase; border:1px solid var(--line); color:var(--faint); padding:1px 5px; margin:1px 2px 1px 0}
  .vs-flag.warn{color:var(--down); border-color:rgba(224,72,78,.5)}
  .vs-flag.more{border-style:dashed; cursor:help}
  .gs-flags{display:inline-flex; gap:4px; align-items:center}
  .gs-flags .vs-flag{margin:0}
  .vs-score{font-family:var(--mono); font-weight:600; color:var(--accent)}
  .vs-sub{font-family:var(--mono); font-size:9px; color:var(--faint); letter-spacing:.06em}
  .vs-ins{display:inline-block; font-family:var(--mono); font-size:8.5px; letter-spacing:.1em; padding:1px 6px; border:1px solid var(--line); color:var(--faint)}
  .vs-ins.heavy{background:var(--accent); color:#0A101C; border-color:var(--accent); font-weight:600}
  .vs-ins.absent{opacity:.55}
  .dist{margin:20px 0 6px}
  .dist .dhead{display:flex; justify-content:space-between; align-items:baseline; gap:14px;
    font-family:var(--mono); font-size:9px; letter-spacing:.16em; text-transform:uppercase; color:var(--faint); margin-bottom:9px}
  .dist .bars{display:flex; align-items:flex-end; gap:2px; height:60px; flex-direction:row}
  .dist .bars i{flex:1 1 0; background:var(--accent); opacity:.28; min-height:1px}
  .dist .bars i.hot{opacity:1}
  .dist .axis{display:flex; justify-content:space-between; font-family:var(--mono); font-size:9px; color:var(--faint); margin-top:6px}
  .more{font-family:var(--mono); font-size:9.5px; letter-spacing:.12em; text-transform:uppercase; color:var(--faint); margin-top:10px}
  #fsNames td:nth-child(4),#fsMovers td:nth-child(3),#fsFactors td:nth-child(1),#fsIndustries td:nth-child(3){white-space:nowrap}
  #vsRows td:nth-child(1),#vsRows td:nth-child(10){white-space:nowrap}
  #gsHead th,#gsRows td:not(:last-child){white-space:nowrap}
  #gsRows td:nth-child(3){min-width:184px; white-space:normal}
  #gsRows td:last-child{white-space:nowrap; padding-right:12px}
  #gsPillars td:first-child{font-family:var(--serif); font-size:13px}

  /* ---------- concept memos (04-05) ---------- */
  .concept>h3{margin-top:22px}
  .fc-eq{font-family:var(--mono); font-size:13px; letter-spacing:.04em; color:var(--bone);
    background:var(--panel-2); border:2px solid var(--line); padding:10px 14px; margin:12px 0;
    overflow-x:auto; white-space:nowrap}
  .fc-won{color:var(--up); font-weight:600}

  /* ---------- lab archive: working papers, 2022-2023 ---------- */
  .lab-meta{display:flex; flex-wrap:wrap; gap:6px 14px; align-items:center; margin:0 0 14px;
    font-family:var(--mono); font-size:10px; letter-spacing:.14em; text-transform:uppercase; color:var(--faint)}
  .lab-meta b{color:var(--accent); font-weight:600}
  .lab-badge{display:inline-block; background:var(--accent); color:#0A101C; padding:3px 14px 2px 8px; font-weight:600;
    clip-path:polygon(0 0,100% 0,calc(100% - 7px) 100%,0 100%)}
  .lab-verbatim{font-family:var(--mono); font-size:9.5px; letter-spacing:.14em; text-transform:uppercase;
    color:var(--faint); margin:-4px 0 18px}
  .lab-body .prose:first-child::first-letter{float:left; font-family:var(--display); font-size:3.4em;
    line-height:.8; padding:.06em .08em 0 0; color:var(--accent)}
  .lab-cites{margin-top:18px; border-top:2px solid var(--line); padding-top:12px}
  .lab-cites summary{font-family:var(--mono); font-size:10px; letter-spacing:.16em; text-transform:uppercase;
    color:var(--muted); cursor:pointer}
  .lab-cites ol{margin:12px 0 0; padding-left:20px; font-family:var(--serif); font-size:13px; line-height:1.6; color:var(--faint)}
  .lab-cites li{margin-bottom:6px; overflow-wrap:anywhere}

  /* ---------- the lead grade: the differentiated thing, at the top ---------- */
  .leadplate{display:grid; grid-template-columns:auto minmax(0,1fr) auto; gap:22px;
    align-items:center; background:var(--panel); border:2px solid var(--line);
    border-left:5px solid var(--accent); padding:18px 22px; margin:0 0 6px}
  .leadplate .lg{font-family:var(--display); font-size:60px; line-height:.86;
    padding:10px 20px 8px; color:#0A101C;
    clip-path:polygon(0 0,100% 0,100% calc(100% - 13px),calc(100% - 13px) 100%,0 100%)}
  .leadplate .lk{font-family:var(--mono); font-size:9px; letter-spacing:.2em;
    text-transform:uppercase; color:var(--muted)}
  .leadplate .lh{font-family:var(--display); font-size:21px; line-height:1.15;
    color:var(--bone); text-shadow:2px 2px 0 var(--outline); margin:5px 0 7px}
  .leadplate .lr{font-family:var(--serif); font-size:13.5px; line-height:1.55; color:var(--faint)}
  .leadplate .lr b{font-family:var(--mono); font-size:10.5px; letter-spacing:.1em;
    font-variant-numeric:tabular-nums; color:var(--ink)}
  .leadplate .lgo{appearance:none; cursor:pointer; background:none; border:1px solid var(--line);
    font-family:var(--mono); font-size:9px; letter-spacing:.17em; text-transform:uppercase;
    color:var(--muted); padding:9px 13px; white-space:nowrap}
  .leadplate .lgo:hover{border-color:var(--accent); color:var(--ink)}

  /* ---------- one dial carries the gauge; the rest are facts ---------- */
  .dials.lead{grid-template-columns:minmax(0,1fr)}
  .dmini{display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:1px;
    background:var(--line); border:1px solid var(--line); border-top:0}
  .dmini > div{background:var(--panel); padding:11px 16px 12px}
  .dmini .mk{font-family:var(--mono); font-size:8.5px; letter-spacing:.18em;
    text-transform:uppercase; color:var(--muted)}
  .dmini .mv{font-family:var(--mono); font-size:13px; font-weight:600; letter-spacing:.04em;
    font-variant-numeric:tabular-nums; color:var(--ink); margin:4px 0 3px}
  .dmini .mv i{display:inline-block; width:7px; height:7px; margin-right:7px; vertical-align:1px}
  .dmini .mr{font-family:var(--serif); font-size:11.5px; line-height:1.5; color:var(--faint)}

  /* ---------- the case for each position ---------- */
  .theses{display:grid; grid-template-columns:repeat(auto-fit,minmax(300px,1fr));
    gap:1px; background:var(--line); border:2px solid var(--line); margin-top:14px}
  .th{background:var(--panel); padding:16px 18px 17px}
  .th .tht{display:flex; align-items:baseline; gap:10px; flex-wrap:wrap}
  .th .thk{font-family:var(--display); font-size:26px; line-height:1; color:var(--bone);
    text-shadow:2px 2px 0 var(--outline); letter-spacing:.02em}
  .th .thr{font-family:var(--mono); font-size:8.5px; letter-spacing:.15em;
    text-transform:uppercase; color:var(--accent)}
  .th .thc{font-family:var(--serif); font-size:13px; line-height:1.6; color:var(--muted); margin:11px 0 0}
  .th dl{display:grid; grid-template-columns:62px minmax(0,1fr); gap:5px 11px; margin:12px 0 0}
  .th dt{font-family:var(--mono); font-size:8.5px; letter-spacing:.16em;
    text-transform:uppercase; color:var(--faint); padding-top:2px}
  .th dd{margin:0; font-family:var(--serif); font-size:12.5px; line-height:1.5; color:var(--faint)}
  .th dd.carry{font-family:var(--mono); font-size:11px; color:var(--down); font-variant-numeric:tabular-nums}

  /* ---------- toggles above a folded table ---------- */
  .ttog{display:flex; gap:7px; flex-wrap:wrap; margin:12px 0 0}

  /* ---------- status line ---------- */
  .statusbar{display:flex; position:fixed; left:0; right:0; bottom:0; z-index:20;
    gap:24px; flex-wrap:wrap; justify-content:center; background:var(--panel);
    border-top:1px solid var(--line); padding:7px 14px; font-family:var(--mono);
    font-size:9px; letter-spacing:.16em; text-transform:uppercase; color:var(--faint)}
  .statusbar b{color:var(--accent); font-weight:600}
  .statusbar .live{color:var(--up)}
  .statusbar::after{content:"_"; color:var(--accent); font-weight:600}

  /* ---------- footer ---------- */
  footer{margin-top:56px; padding-top:20px; border-top:1px solid var(--line)}
  footer p{font-family:var(--mono); font-size:9.5px; letter-spacing:.1em; color:var(--faint); line-height:1.9; margin:0 0 8px}
  footer .meth{font-size:8.5px; letter-spacing:.16em; text-transform:uppercase; opacity:.75}

  /* ---------- stale bar ---------- */
  .stalebar{position:fixed; left:0; right:0; bottom:30px; z-index:40; background:var(--accent);
    color:#0A101C; font-family:var(--mono); font-size:10px; letter-spacing:.13em; text-transform:uppercase; padding:9px 14px; text-align:center}
  .stalebar button{font:inherit; margin-left:10px; background:none; cursor:pointer; border:1px solid rgba(10,16,28,.5); color:inherit; padding:3px 10px}

  /* =====================================================================
     MOTION. Three rules, from the three references.
     TARTAKOVSKY  nothing fades. Shapes are cut in with clip-path on
                  steps(), so everything moves on twos like a cel.
     NAGEL        the hot colour is a slab. It slides (the tab), stamps
                  (the grade), and snaps (the states) - never blends.
     FRAZETTA     one light. It breathes, and a
                  figure that has just landed flares before it settles.
     ===================================================================== */
  @keyframes cutIn{from{clip-path:inset(-60px 100% -60px -60px)}to{clip-path:inset(-60px)}}
  @keyframes snapOn{from{opacity:0}to{opacity:1}}
  @keyframes chOn{
    0%  {opacity:0; text-shadow:none; transform:translate(-6px,-6px)}
    40% {opacity:1; text-shadow:none; transform:translate(-6px,-6px)}
    100%{opacity:1; text-shadow:var(--glow); transform:none}}
  @keyframes stamp{
    0%  {transform:scale(1.7); opacity:0}
    35% {transform:scale(1.7); opacity:1}
    100%{transform:scale(1);   opacity:1}}
  @keyframes flare{
    0%  {text-shadow:3px 3px 0 var(--outline), 0 0 34px rgba(229,197,90,.95), 0 0 90px rgba(201,162,39,.55)}
    100%{text-shadow:3px 3px 0 var(--outline), 0 0 18px rgba(201,162,39,.22)}}
  @keyframes breathe{0%,100%{opacity:.82}50%{opacity:1}}
  @keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}

  /* the tab slab: one amber plane that slides between the keys */
  .tabs.hasink{position:sticky}
  .tabs.hasink .tab{position:relative; z-index:1}
  .tabs.hasink .tab.active{background:transparent; transition:color .1s steps(2) .28s}
  .tabs.hasink .tab.active .fk{transition:color .1s steps(2) .28s}
  .tabs.hasink .tabink{display:block; position:absolute; left:0; top:0; height:100%; width:0;
    background:var(--accent); z-index:0; pointer-events:none;
    clip-path:polygon(0 0,100% 0,calc(100% - 12px) 100%,0 100%);
    transition:left .44s var(--cut), width .44s var(--cut), top .44s var(--cut)}

  /* hovers snap on twos */
  .tab,.tlv,.cbtn,.fs-fc,.gcard,.fs-sort{transition-timing-function:steps(2)}
  tbody tr td{transition:background .12s steps(2), color .12s steps(2), box-shadow .12s steps(2)}
  tbody tr:hover td:first-child{box-shadow:inset 3px 0 0 0 var(--accent)}
  .heat i{transition:transform .08s steps(2)}

  @media (prefers-reduced-motion:no-preference){
    :root{--boot:.25s}
    .booted{--boot:0s}

    /* --- boot: the desk powers up, key by key --- */
    .mark .ch{display:inline-block; animation:chOn .3s steps(3) both;
      animation-delay:calc(.08s + var(--i,0)*.032s)}
    .statusbar::after{animation:blink 1.1s steps(1) infinite}
    .tag{animation:snapOn .01s steps(1) both .5s}
    .dateline span{animation:snapOn .01s steps(1) both}
  .dateline span:nth-child(1){animation-delay:0.560s}
  .dateline span:nth-child(2){animation-delay:0.640s}
  .dateline span:nth-child(3){animation-delay:0.720s}
    .tab{animation:snapOn .01s steps(1) both}
    .tabs.hasink .tabink{animation:snapOn .01s steps(1) both .66s}
  .tab:nth-child(1){animation-delay:0.660s}
  .tab:nth-child(2){animation-delay:0.720s}
  .tab:nth-child(3){animation-delay:0.780s}
  .tab:nth-child(4){animation-delay:0.840s}
  .tab:nth-child(5){animation-delay:0.900s}
    .statusbar span{animation:snapOn .01s steps(1) both}
  .statusbar span:nth-child(1){animation-delay:0.850s}
  .statusbar span:nth-child(2){animation-delay:0.900s}
  .statusbar span:nth-child(3){animation-delay:0.950s}
  .statusbar span:nth-child(4){animation-delay:1.000s}
  .statusbar span:nth-child(5){animation-delay:1.050s}
  .statusbar span:nth-child(6){animation-delay:1.100s}

    /* --- the light --- */
    .wrap::after{animation:breathe 7s ease-in-out infinite}

    /* --- headline figures: cut in, count, then flare and settle --- */
    .stat{animation:cutIn .34s steps(6) backwards}
    .stat:nth-child(1){animation-delay:calc(var(--boot) + 0.55s)}
    .stat:nth-child(2){animation-delay:calc(var(--boot) + 0.62s)}
    .stat:nth-child(3){animation-delay:calc(var(--boot) + 0.69s)}
    .stat:nth-child(4){animation-delay:calc(var(--boot) + 0.76s)}
    .stat:nth-child(5){animation-delay:calc(var(--boot) + 0.83s)}
    .stat:nth-child(6){animation-delay:calc(var(--boot) + 0.90s)}
    .stat:nth-child(7){animation-delay:calc(var(--boot) + 0.97s)}
    .stat:nth-child(8){animation-delay:calc(var(--boot) + 1.04s)}
    .stat .v.lit{animation:flare .55s steps(4) both}

    /* --- a tab change: one slanted wipe reveals the panel in place, with a
       smear on the way in. The slab on the rail moves on the same clock. --- */
    @keyframes slant{
      0%  {clip-path:polygon(0 0,0 0,-16% 100%,-16% 100%); transform:translateX(36px) scaleX(1.04)}
      100%{clip-path:polygon(0 0,116% 0,100% 100%,0 100%); transform:none}}
    .panel.active{animation:slant .44s var(--cut) backwards; transform-origin:100% 50%}

    /* --- sections below the fold: the rule draws, then the block is cut --- */
    .reveal{clip-path:inset(-60px 100% -60px -60px)}
    .reveal.seen{clip-path:inset(-60px); transition:clip-path .5s steps(12)}
    .reveal.seen.done{clip-path:none}
    .reveal .eyebrow{opacity:0}
    .reveal.seen .eyebrow{opacity:1; transition:opacity .01s steps(1) .38s}
    .reveal h2{clip-path:inset(0 100% 0 0)}
    .reveal.seen h2{clip-path:inset(0); transition:clip-path .3s steps(6) .5s}

    /* --- allocation bars fill on twos, one after another --- */
    .bar .fill{transition:transform .6s steps(9)}
      .bar:nth-child(1) .fill{transition-delay:0.100s}
      .bar:nth-child(2) .fill{transition-delay:0.150s}
      .bar:nth-child(3) .fill{transition-delay:0.200s}
      .bar:nth-child(4) .fill{transition-delay:0.250s}
      .bar:nth-child(5) .fill{transition-delay:0.300s}
      .bar:nth-child(6) .fill{transition-delay:0.350s}
      .bar:nth-child(7) .fill{transition-delay:0.400s}
      .bar:nth-child(8) .fill{transition-delay:0.450s}
      .bar:nth-child(9) .fill{transition-delay:0.500s}
      .bar:nth-child(10) .fill{transition-delay:0.550s}
      .bar:nth-child(11) .fill{transition-delay:0.600s}
      .bar:nth-child(12) .fill{transition-delay:0.650s}
      .bar:nth-child(13) .fill{transition-delay:0.700s}
      .bar:nth-child(14) .fill{transition-delay:0.750s}
      .bar:nth-child(15) .fill{transition-delay:0.800s}
      .bar:nth-child(16) .fill{transition-delay:0.850s}

    /* --- the heat rasters in --- */
    .reveal .heat i{opacity:0}
    .reveal.seen .heat i{animation:snapOn .01s steps(1) both}
      .reveal.seen .heat i:nth-child(1){animation-delay:0.250s}
      .reveal.seen .heat i:nth-child(2){animation-delay:0.264s}
      .reveal.seen .heat i:nth-child(3){animation-delay:0.278s}
      .reveal.seen .heat i:nth-child(4){animation-delay:0.292s}
      .reveal.seen .heat i:nth-child(5){animation-delay:0.306s}
      .reveal.seen .heat i:nth-child(6){animation-delay:0.320s}
      .reveal.seen .heat i:nth-child(7){animation-delay:0.334s}
      .reveal.seen .heat i:nth-child(8){animation-delay:0.348s}
      .reveal.seen .heat i:nth-child(9){animation-delay:0.362s}
      .reveal.seen .heat i:nth-child(10){animation-delay:0.376s}
      .reveal.seen .heat i:nth-child(11){animation-delay:0.390s}
      .reveal.seen .heat i:nth-child(12){animation-delay:0.404s}
      .reveal.seen .heat i:nth-child(13){animation-delay:0.418s}
      .reveal.seen .heat i:nth-child(14){animation-delay:0.432s}
      .reveal.seen .heat i:nth-child(15){animation-delay:0.446s}
      .reveal.seen .heat i:nth-child(16){animation-delay:0.460s}
      .reveal.seen .heat i:nth-child(17){animation-delay:0.474s}
      .reveal.seen .heat i:nth-child(18){animation-delay:0.488s}
      .reveal.seen .heat i:nth-child(19){animation-delay:0.502s}
      .reveal.seen .heat i:nth-child(20){animation-delay:0.516s}
      .reveal.seen .heat i:nth-child(21){animation-delay:0.530s}
      .reveal.seen .heat i:nth-child(22){animation-delay:0.544s}
      .reveal.seen .heat i:nth-child(23){animation-delay:0.558s}
      .reveal.seen .heat i:nth-child(24){animation-delay:0.572s}
      .reveal.seen .heat i:nth-child(25){animation-delay:0.586s}
      .reveal.seen .heat i:nth-child(26){animation-delay:0.600s}
      .reveal.seen .heat i:nth-child(27){animation-delay:0.614s}
      .reveal.seen .heat i:nth-child(28){animation-delay:0.628s}
      .reveal.seen .heat i:nth-child(29){animation-delay:0.642s}
      .reveal.seen .heat i:nth-child(30){animation-delay:0.656s}
      .reveal.seen .heat i:nth-child(31){animation-delay:0.670s}
      .reveal.seen .heat i:nth-child(32){animation-delay:0.684s}
      .reveal.seen .heat i:nth-child(33){animation-delay:0.698s}
      .reveal.seen .heat i:nth-child(34){animation-delay:0.712s}
      .reveal.seen .heat i:nth-child(35){animation-delay:0.726s}
      .reveal.seen .heat i:nth-child(36){animation-delay:0.740s}
      .reveal.seen .heat i:nth-child(37){animation-delay:0.754s}
      .reveal.seen .heat i:nth-child(38){animation-delay:0.768s}
      .reveal.seen .heat i:nth-child(39){animation-delay:0.782s}
      .reveal.seen .heat i:nth-child(40){animation-delay:0.796s}
      .reveal.seen .heat i:nth-child(41){animation-delay:0.810s}
      .reveal.seen .heat i:nth-child(42){animation-delay:0.824s}
      .reveal.seen .heat i:nth-child(43){animation-delay:0.838s}
      .reveal.seen .heat i:nth-child(44){animation-delay:0.852s}
      .reveal.seen .heat i:nth-child(45){animation-delay:0.866s}
      .reveal.seen .heat i:nth-child(46){animation-delay:0.880s}
      .reveal.seen .heat i:nth-child(47){animation-delay:0.894s}
      .reveal.seen .heat i:nth-child(48){animation-delay:0.908s}
      .reveal.seen .heat i:nth-child(49){animation-delay:0.922s}
      .reveal.seen .heat i:nth-child(50){animation-delay:0.936s}
      .reveal.seen .heat i:nth-child(51){animation-delay:0.950s}
      .reveal.seen .heat i:nth-child(52){animation-delay:0.964s}
      .reveal.seen .heat i:nth-child(53){animation-delay:0.978s}
      .reveal.seen .heat i:nth-child(54){animation-delay:0.992s}
      .reveal.seen .heat i:nth-child(55){animation-delay:1.006s}
      .reveal.seen .heat i:nth-child(56){animation-delay:1.020s}
      .reveal.seen .heat i:nth-child(57){animation-delay:1.034s}
      .reveal.seen .heat i:nth-child(58){animation-delay:1.048s}
      .reveal.seen .heat i:nth-child(59){animation-delay:1.062s}
      .reveal.seen .heat i:nth-child(60){animation-delay:1.076s}

    /* --- the grade is stamped, the dials cut in, the states snap --- */
    .grade{animation:stamp .28s steps(3) both; transform-origin:50% 50%}
    .rc-head .wk{animation:snapOn .01s steps(1) both .2s}
    .dial{animation:cutIn .3s steps(5) backwards}
      .dial:nth-child(1){animation-delay:0.050s}
      .dial:nth-child(2){animation-delay:0.130s}
      .dial:nth-child(3){animation-delay:0.210s}
      .dial:nth-child(4){animation-delay:0.290s}
      .dial:nth-child(5){animation-delay:0.370s}
      .dial:nth-child(6){animation-delay:0.450s}
    .dial .state{animation:stamp .22s steps(3) both}
      .dial:nth-child(1) .state{animation-delay:0.300s}
      .dial:nth-child(2) .state{animation-delay:0.380s}
      .dial:nth-child(3) .state{animation-delay:0.460s}
      .dial:nth-child(4) .state{animation-delay:0.540s}
      .dial:nth-child(5) .state{animation-delay:0.620s}
      .dial:nth-child(6) .state{animation-delay:0.700s}
    .rc-note{animation:snapOn .01s steps(1) both .5s}

    /* --- table rows snap in, top to bottom, on the book and the record --- */
    #panel-book .reveal.seen tbody tr,#panel-record .reveal.seen tbody tr{animation:snapOn .01s steps(1) both}
    #panel-book .reveal.seen tbody tr:nth-child(1),#panel-record .reveal.seen tbody tr:nth-child(1){animation-delay:0.200s}
    #panel-book .reveal.seen tbody tr:nth-child(2),#panel-record .reveal.seen tbody tr:nth-child(2){animation-delay:0.235s}
    #panel-book .reveal.seen tbody tr:nth-child(3),#panel-record .reveal.seen tbody tr:nth-child(3){animation-delay:0.270s}
    #panel-book .reveal.seen tbody tr:nth-child(4),#panel-record .reveal.seen tbody tr:nth-child(4){animation-delay:0.305s}
    #panel-book .reveal.seen tbody tr:nth-child(5),#panel-record .reveal.seen tbody tr:nth-child(5){animation-delay:0.340s}
    #panel-book .reveal.seen tbody tr:nth-child(6),#panel-record .reveal.seen tbody tr:nth-child(6){animation-delay:0.375s}
    #panel-book .reveal.seen tbody tr:nth-child(7),#panel-record .reveal.seen tbody tr:nth-child(7){animation-delay:0.410s}
    #panel-book .reveal.seen tbody tr:nth-child(8),#panel-record .reveal.seen tbody tr:nth-child(8){animation-delay:0.445s}
    #panel-book .reveal.seen tbody tr:nth-child(9),#panel-record .reveal.seen tbody tr:nth-child(9){animation-delay:0.480s}
    #panel-book .reveal.seen tbody tr:nth-child(10),#panel-record .reveal.seen tbody tr:nth-child(10){animation-delay:0.515s}
    #panel-book .reveal.seen tbody tr:nth-child(11),#panel-record .reveal.seen tbody tr:nth-child(11){animation-delay:0.550s}
    #panel-book .reveal.seen tbody tr:nth-child(12),#panel-record .reveal.seen tbody tr:nth-child(12){animation-delay:0.585s}
    #panel-book .reveal.seen tbody tr:nth-child(13),#panel-record .reveal.seen tbody tr:nth-child(13){animation-delay:0.620s}
    #panel-book .reveal.seen tbody tr:nth-child(14),#panel-record .reveal.seen tbody tr:nth-child(14){animation-delay:0.655s}
    #panel-book .reveal.seen tbody tr:nth-child(15),#panel-record .reveal.seen tbody tr:nth-child(15){animation-delay:0.690s}
    #panel-book .reveal.seen tbody tr:nth-child(16),#panel-record .reveal.seen tbody tr:nth-child(16){animation-delay:0.725s}
  }

  /* ---------- responsive ---------- */
  @media (max-width:760px){
    .bookgrid{grid-template-columns:1fr; gap:26px}
    .grade{font-size:38px; padding:9px 15px}
    .bar{grid-template-columns:52px 1fr 48px; gap:10px}
    .statusbar{gap:12px; font-size:8px}
  }
  @media (max-width:640px){
    /* eleven six-column tables do not fit a phone. Shrink the type, tighten the
       gutters, and let each one scroll on its own with the first column pinned. */
    table{font-size:10px}
    thead th{padding:6px 7px; font-size:8px; letter-spacing:.12em}
    td{padding:5px 7px}
    .tablewrap{position:relative; -webkit-overflow-scrolling:touch}
    .tablewrap table{min-width:480px}
    .tablewrap td.tk,.tablewrap thead th:first-child{position:sticky; left:0;
      background:var(--panel); box-shadow:1px 0 0 var(--line)}
    .tablewrap thead th:first-child{background:var(--panel-2)}
    .leadplate{grid-template-columns:auto minmax(0,1fr); gap:16px; padding:15px 16px}
    .leadplate .lgo{grid-column:1 / -1; justify-self:start}
    .leadplate .lg{font-size:46px}
    .theses{grid-template-columns:1fr}
  }
  @media (max-width:520px){
    .stats{grid-template-columns:1fr}
    .dials{grid-template-columns:1fr}
    .con{grid-template-columns:1fr}
    .cards{grid-template-columns:1fr}
    .mark{font-size:clamp(40px,12vw,58px); letter-spacing:.01em}
    .dateline{align-items:flex-start; text-align:left; color:var(--muted)}
    .dateline b{background:none; padding:0}
    .plate{flex-direction:column; align-items:flex-start; padding:18px 16px}
    .plate::before,.plate::after{display:none}
  }
</style></head>
<body>
<div class="wrap"><div class="sheet">
  <div class="plate">
  <header class="masthead">
    <div>
      <div class="mark">Pareidolia<span class="dot">.</span></div>
      <div class="tag">A private book run under pattern recognition.</div>
      __ORNAMENT__
    </div>
  </header>
  <div class="dateline"><span>Pareidolia LLC</span><span><b id="dlDate"></b></span><span>Est. October 2025</span></div>
  </div>
  <div class="tape" id="tape" aria-hidden="true"><div class="tapetrack" id="tapetrack"></div></div>
  <nav class="tabs" role="tablist" aria-label="Sections">
    <button class="tab active" data-panel="book" role="tab">The Book</button>
    <button class="tab" data-panel="record" role="tab">The Record</button>
    <button class="tab" data-panel="ideation" role="tab">The Lab</button>
    <button class="tab" data-panel="story" role="tab">The Story</button>
    <button class="tab" data-panel="dispatch" role="tab">The Dispatch</button>
  </nav>
  <div class="stage" id="stage">
  <div class="panel active" id="panel-book">
  <section aria-label="This week's grade"><div id="leadgrade"></div></section>
  <section aria-label="Headline returns"><div class="stats" id="stats"></div></section>
  <p class="asofline">Figures as of <b id="asof"></b></p>
  <section aria-label="Cumulative return">
    <p class="eyebrow">Return Curve</p>
    <div class="chart-card">
      <div class="chart-head"><h2>Cumulative return</h2><span class="sub" id="curvesub"></span></div>
      <div class="tlviews" id="tlviews" role="tablist" aria-label="Timeline range"></div>
      <canvas id="curve" role="img" aria-label="Cumulative time-weighted return over the selected timeline."></canvas>
      <div class="ctip" id="ctip"></div>
      <div class="marks" id="marks"></div>
    </div>
  </section>
  <div id="booksummary"></div>
  <div class="bookgrid">
  <section aria-label="Allocation">
    <p class="eyebrow">The Book · Allocation by Weight</p>
    <h2>Where the capital is committed</h2>
    <p class="tag" style="margin-top:6px;margin-bottom:18px">Weights as a share of net asset value. Totals may exceed 100% when margin is in use.</p>
    <div class="bars" id="bars"></div>
    <div class="legend-strat">
      <span><i class="swatch" style="background:var(--accent)"></i>Wheel — covered-call securities</span>
      <span><i class="swatch" style="background:var(--slate)"></i>Outright — held, not collateralized</span>
      <span><i class="swatch" style="background:var(--faint)"></i>Cash</span>
    </div>
  </section>
  <section aria-label="Holdings">
    <p class="eyebrow">Positions</p>
    <div class="tablewrap"><table><thead><tr><th>Ticker</th><th>Strategy</th><th class="r">Weight</th><th class="r">Position return</th></tr></thead><tbody id="ledger"></tbody></table></div>
  </section>
  </div>
  <section aria-label="The case for each position" id="thesissec" hidden>
    <p class="eyebrow">The Case</p>
    <h2>Why each position is held, and what would end it</h2>
    <p class="tag" style="margin-top:6px" id="thesisnote"></p>
    <div class="theses" id="theses"></div>
  </section>
  
  <section aria-label="Approach">
    <p class="eyebrow">Operations</p>
    <h2>How the book is run</h2>
    <div class="cards" style="margin-top:16px">
      <div class="appr"><h3><span class="idx">A</span>The Wheel</h3><p>The engine. We own liquid retail-momentum names and sell calls against them, laddering expiries and buying the contracts back cheap. Premium is the carry. The shares are collateral — they earn while they wait.</p><p class="ctl"><b>Limit</b> · 20% of NAV per name · tested weekly</p></div>
      <div class="appr"><h3><span class="idx">B</span>Forecast contracts <span class="tag">data run</span></h3><p>Short-dated, defined-risk positions on crypto ranges, FX fixings, index and commodity closes, across ForecastX and Kalshi. Wound down in August. It had carried most of the account's turnover and almost none of its P&amp;L. Reopened deliberately on Aug 24 to gather clean data for a systematic forecast strategy now under construction. Sized small and run for the record it produces, not for the return.</p><p class="ctl"><b>Status</b> · open · sanctioned for data · not scored</p></div>
      <div class="appr"><h3><span class="idx">C</span>Outright</h3><p>We take risk directly, and we take it rarely. These are investments, not trades. We hold them outright — no calls written against them. Thesis comes before size. We express conviction in the position and never talk it up after the fill.</p><p class="ctl"><b>Control</b> · thesis before size · held, not collateralized</p></div>
    </div>
    <p class="tag" style="margin-top:16px">Control framework: a 20% per-name limit, a 10% cash floor, stops marked before entry, and drawdowns cut rather than nursed. The limits are binding, not advisory — a breach goes into the weekly after-action whether or not the week made money.</p>
  </section>
  </div>
  <div class="panel" id="panel-record">
  <section aria-label="Annual report card" id="annualsec" hidden>
    <p class="eyebrow" id="aneyebrow"></p>
    <div class="rc-head" id="anhead"></div>
    <div class="rcscore" id="anscore"></div>
    <div class="anspread" id="anspread"></div>
    <p class="anspreadlab" id="anspreadlab"></p>
    <div class="stats" id="anpanel"></div>
    <p class="rc-note" id="annote"></p>
  </section>
  <section aria-label="Weekly report card">
    <p class="eyebrow">Weekly After-Action</p>
    <div class="rc-head" id="rchead"></div>
    <div class="rcscore" id="rcscore"></div>
    <div class="dials" id="dials"></div>
    <div class="rclists" id="rclists"></div>
    <p class="rc-note" id="rcnote"></p>
    <p class="hlabel">The last month — select a week to read the full report</p>
    <p class="hnote">Dashed cards were rebuilt from the trade record after the fact; solid cards were graded live that week. Everything older is in the heat map below: select any cell to open that week's after-action here.</p>
    <div class="hist" id="hist"></div>
  </section>
  <section aria-label="Weekly returns as heat">
    <p class="eyebrow">Every week since inception</p>
    <h2>The record as heat</h2>
    <p class="rc-note" style="margin-top:8px">One cell per Monday-to-Friday week, oldest first. Colour is the week's time-weighted return; the outline marks a week that breached a limit. Select a cell to open its after-action.</p>
    <div class="heat" id="heat"></div>
    <div class="heat-scale" id="heatscale"></div>
  </section>
  <section aria-label="Career trading stats">
    <p class="eyebrow">Service Record · Cumulative</p>
    <h2>Every engagement, booked</h2>
    <p class="tag" style="margin-top:6px" id="careersub"></p>
    <div class="stats" id="careerstats"></div>
    <div class="dials" id="careerbuckets" style="margin-top:14px"></div>
  </section>
  <section aria-label="Observations beyond the weekly cards">
    <p class="eyebrow">Between the After-Actions</p>
    <h2>What the weekly grade doesn't show</h2>
    <ul class="proselist" id="careerinsights"></ul>
    <p class="rc-note" id="careermeth"></p>
  </section>
  <section aria-label="Accolades">
    <p class="eyebrow">Accolades</p>
    <h2>What went right</h2>
    <div class="stats" id="accolades"></div>
  </section>
  <section aria-label="Failures">
    <p class="eyebrow">Failures</p>
    <h2>What went wrong</h2>
    <div class="stats" id="failures"></div>
  </section>
  <section aria-label="Discipline record">
    <p class="eyebrow">Discipline · the tally</p>
    <h2>How often the limits actually held</h2>
    <div class="stats" id="disc"></div>
  </section>
  <section aria-label="Single executions, best and worst">
    <p class="eyebrow">Single closes · measured against the book on the day</p>
    <h2>The largest marks, either way</h2>
    <div class="ttog" id="xtog" role="group" aria-label="Best or worst closes"></div>
    <div class="tablewrap"><table><thead><tr><th>Ticker</th><th>Date</th><th>Type</th><th class="r">Share of NAV</th></tr></thead><tbody id="xtbl"></tbody></table></div>
  </section>
  <section aria-label="Where money was made and lost">
    <p class="eyebrow">Shares of the whole record</p>
    <h2>Where the money was made and lost</h2>
    <div class="ttog" id="ntog" role="group" aria-label="Securities or event contracts"></div>
    <div class="tablewrap"><table><thead><tr><th id="nth0">Name</th><th class="r">Closes</th><th class="r">Win</th><th class="r">Profit factor</th><th class="r">Share of gains</th><th class="r">Share of losses</th></tr></thead><tbody id="ntbl"></tbody></table></div>
  </section>
  <section aria-label="What the engine charged and kept">
    <p class="eyebrow">The Engine · lifetime</p>
    <h2 id="yctitle"></h2>
    <div class="stats" id="yieldctr"></div>
    <p class="rc-note" id="ycnote"></p>
  </section>
  <section aria-label="The cost of one habit">
    <p class="eyebrow">Rule Cost · cumulative</p>
    <h2 id="rctitle"></h2>
    <p class="tag" style="margin-top:6px" id="rclede"></p>
    <div class="stats" id="rulecost"></div>
    <p class="rc-note" id="rccaveat"></p>
  </section>
  <section aria-label="How to read this">
    <p class="eyebrow">How to read this</p>
    <ul class="proselist" id="recnotes"></ul>
  </section>
  </div>
  <div class="panel" id="panel-ideation">
    <nav class="cnav" id="cnav" role="tablist" aria-label="Concepts"><div class="ctrack" id="ctrack">
      <button type="button" class="cbtn on" data-c="riskmgmt" role="tab">Concept 01<b>Investment Risk</b></button>
      <button type="button" class="cbtn" data-c="riskfinal" role="tab">Concept 02<b>Risk Management Final</b></button>
      <button type="button" class="cbtn" data-c="starbucks" role="tab">Concept 03<b>Starbucks Banking Paper</b></button>
      <button type="button" class="cbtn" data-c="analytics" role="tab">Concept 04<b>Data Analytics</b></button>
      <button type="button" class="cbtn" data-c="insops" role="tab">Concept 05<b>Insurance Operations</b></button>
      <button type="button" class="cbtn" data-c="market" role="tab">Concept 06<b>Market Overview</b></button>
    </div></nav>

    <div class="concept active" id="con-riskmgmt">
      <div class="eyebrow">Concept 01 &middot; portfolio risk &middot; Nov 27, 2022</div>
      <h2>Investment Risk Management</h2>
      <div class="lab-meta"><span>Written <b>November 27, 2022</b></span><span>Portfolio risk taxonomy</span></div>
      <p class="fs-kicker">Written thirteen days after FTX filed for bankruptcy, working through the wreckage while it was still moving. Runs the full taxonomy — emerging, international, overdiversification and concentration, management, market, liquidity and credit — and does not stop at the abstract: the concentration section names the position sizing in the author's own account at the time.</p>
      <p class="lab-verbatim">Reproduced verbatim · figures and positions as of Nov 2022</p>
      <div class="lab-body">
        <p class="prose">Investments are the life blood of any corporate entity or individual pursuing wealth acquisition over a set time frame. There are a variety of investments the most common of which are traditionally stocks, real estate, bonds, certificate deposits and treasury bills (Finra). There are also alternatives for the more risk tolerant investor such as crypto, trading cards, shoes and anything in between that one expects to store value and potentially increase in monetary value. Naturally with any investment there is risk associated with any returns, these portfolio risks include emerging risk, governance risk, overdiversification risk, concentration risk, market risk, interest rate risk, liquidity risk, credit risk, international risk and of course price risk, while every investor may be affected by risk differently the tools in managing risk are quite similar based on the type of risk (Successfully Treating Risk units 8 and 9).</p>
        <p class="prose">In mitigating risk within a portfolio, investors must be forward thinking in order to predict, quantify or qualify holdings, in doing so investors will avoid financial headache of losing their shirts. Emerging risk as defined by Swiss Re are the risks which 'are newly developing or changing risks that are difficult to qualify" (Swiss Re). One of the most recent emerging risks which came to pass in February was the "Russian Special Military Operation" which led to many American companies ceasing operation in Russia as a result and to penalize the Russian economy. An eager eyed investor would have seen the opportunity that arose due to this black swan event in Ukraine but would soon be restricted after June 6th 2022 due to an executive order from President Biden (U.S Department of Treasury). In doing so Americans can no longer purchase Russian securities which would have been an emerging risk at the beginning of the year but somewhat foreseeable following the invasion. To properly manage emerging risk investors, governments and business entities must adapt to the new world depending on any or all currently known variables. For example, when managing a family member's retirement portfolio, one theoretically takes a varying risk averse approach dependent on the age of the account holder. In this hypothetical a 20-year-old son is managing one of his father's accounts which has a quarter million in total value distributed among cash, securities and bonds which are soon to mature. The boy has been investing for a while and assumes that it is in his best interest to grow and manage the account's value as he believes it is his inheritance. The emerging risk for the boy is whether or not he sees a penny of what he assumes is his inheritance but for father the risk is the boy's management of his capital, what happens when the boy realizes it is or is not his inheritance and overall long-term performance. Pertaining to risk overall in investing emerging risk may potentially be foreseeable but is just the tip of the iceberg of investment risk.</p>
        <p class="prose">With investing internationally investors need to be aware of international risk. International risk is made up of other risks which include political, economic or transfer risks pertaining to operating in a foreign nation like Iran, Ukraine, Brazil, Russia or any other foreign nation an investor or business entity is looking to invest in to expand their wealth or grow their operations (Santander). The most common of the international risk is political risk pertaining to the political environment of foreign nation and foreign exchange risk relating to the fluctuations in a currency's value, for example a major political risk could be the nationalization of a major industry or the similar to Exxon expanding its operations in Guyana where a variety of risks are at play ranging from terrorism, pirates and various other political risks (Huchzermeyer). As mentioned earlier leaving a nation to minimize political risk and to some extent product relations with existing domestic customers leaving a nation is optimal akin to pulling out of Russia like McDonalds, Visa and several companies which left outright or phased out of the nation following its invasion of Ukraine. Additionally, if there is a political and economic vacuum a cartel could arise and capture influence of a portion of a nation like what the Sinaloa Cartel has done and continues to grow outward from Mexico into Latin America and other regions, surely there is opportunity for a more risk inclined investor but the character of an investor or a business entity's ethics will be brought into question for why they participate in investing in countries which have a less savory sense of ethics, lack of control and for providing liquidity to what some call thugs, criminals and terrorists (Felbab-Brown). Lastly returning to foreign exchange risk there is also a component which is transfer risk, foreign exchange risk as I mentioned earlier relates to the fluctuation in a currency's value where transfer risk picks up the slack and is the potential for loss in changing one currency for another essentially acting as a premium depending on the value of the currency favored for a transaction (Successfully Treating Risk unit 8, Santander). Naturally investors must be aware of cash flows to be able to overview how capital is utilized and see the gains and losses due to foreign exchange fluctuations usually shown within a company's financial statements.</p>
        <p class="prose">Within a personal investment portfolio or portfolio of operations the risk of overdiversification and concentration are important to be aware of for all investment ventures. In this investors and business entities must be fully aware of portfolio makeup and restricting expansion of positions and operations in a nation, target market, asset or equity. The most recent financial disaster which was a warning about concentrating positions in various portfolios was the financial crisis and most recently the crypto-commodity broker FTX which has filed for bankruptcy during the second week of November 2022. In the case of the Financial Crisis several major banks and financial institutions such as Goldman Sachs, AIG, Lehman, Bank of America and along with several other firms were concentrated in collateralized loans, ninja loans and other debt instruments which were being overleveraged to increase profitability (Gethard). While it is important to recognize leverage and improper due diligence along with over lending to unworthy borrowers contributed to the crisis, selling and packaging the mortgages as new products and essentially playing roulette with mortgage-backed securities and betting on red while ball lands on black and the House always wins. On the individual level I am concentrated in one of my brokerage accounts with one of my positions where a software firm I believe has long term value which is not realized by the market is the core of the account making up roughly 38-44% of my portfolio depending on the day and market consensus however in addressing the volatility and concentration I am diversified to some regard where I have the rest of the portfolio with various stalwart and conservative firms such as Exxon, McDonalds, JPMorgan, and a two other financial institutions and a marginal and growing position in a defense firm as a speculative investment. While my approach may be inappropriate for an older individual, I believe this was the best approach for short term wealth acquisition for the near future whereas with my retirement account which is a Roth IRA. In my IRA I am perfectly diversified just by holding the Vanguard Total World Stock Index Fund which is globally diversified while holding a tiny position in other individual stocks which are not at the core focus or philosophy with that account which is long term wealth accumulation. A side effect of this is my investment management style which every investor and investment manager has and with that pertaining to investing introduces management risk.</p>
        <p class="prose">In investing as a firm, board or individual decisions must be made, justified and argued then financed or acted on. This could be anything ranging from increasing pay within the firm presumably increasing overhead, cutting a losing position which has underperformed for the last few quarters or cancelling a project due to unknown cost constraints previously unknown when the project was initially approved or cut due to a decision made by the board or management. In investing in any firm, a piece of due diligence which investors must be aware of or at least familiar with is the makeup and potentially character of management in order to address management risk and be confident in their competency to perform their duties, tackle issues and have a firm operating and growing properly while also maximizing shareholder value (Tong). While the crypto market may be a bloodbath with the loss of a firm valued at $32 billion and the $1billion in customer funds which were held with FTX is the best example in recent years of negligent management in addressing operational risks and the decisions made by the former Chief Executive Officer Sam Bankman-Fried leading to the firm's collapse and bankruptcy while more information on the firm's exploits flood the press since last week. To lose $1billion of customers funds is inexcusable especially for a firm which was one of if not the largest crypto firms in the world prior to its collapse. With the information available at the time of November 17th FTX was overleveraged, participating in highly volatile crypto derivatives and not holding enough stable-coins which are pegged to the dollar or simply did not have enough cash on hand to mitigate the risks they were taking and it blew up in their faces. The nuclear explosion that was FTX's bankruptcy is still being looked into by journalists, crypto hobbyists and yes-men, bankers, lawyers, Wall Street along with anyone with an interest in finance (David Yaffe-Bellany). It is a shame that one firm, person or group's management, decision making and actions can turn a firm or portfolio into a golden goose or become a nuclear explosion wiping out everyone and thing that was involved with it just like FTX and Enron did, perhaps the crypto market should have expected this outcome due to their immense risk tolerance and high-risk appetites.</p>
        <p class="prose">In portfolio management market risk is prevalent in the daily fluctuations and the volatility of a stock's price fluctuating with how market factors such as interest rates, the overall market and commodity prices (Risk.net). With market risk there are a variety of factors that could cause fluctuations or price volatility akin to how interest rates can improve or destroy returns depending on how low or high the Federal Reserve sets interest rates at a given time in order to stimulate or constrict the American economy. In the case for returns overall with higher interest rates, returns will be reduced if not eliminated depending on how high interest rates are for an investor or firm reducing their return on investment or return on debt eliminating any benefits of leverage and reducing the amount of leverage therefore reducing how much capital can be utilized during a recession or depression. Contrarily with lower interest rates firms and investors will borrow and be more leveraged as the cost of debt can be justified with the additional return to a firm's or investor's portfolio increasing their return on investment and return on debt justifying the cost of the leverage. While leverage is important it is a decision by management to utilize the acknowledgement of cost of debt and the cost of debt and return relationship is important to identify with varying interest rates to simulate different economic scenarios within a portfolio to project returns of a portfolio or project and plan and act on. While interest is important to address and act around when the state of the economy is varying firms like the ones in the oil industry and its investors must know the factors which fluctuate and go into gas production such as steel and the chemicals which go into the oil products during the treatment process and production of oil derivatives. In the case of oil, a variety of factors go into the pricing at the pump ranging from commodity traders betting on the price of a barrel of oil, price of steel, war and whether or not if a nation increases or constricts its production of oil in recent years it usually is Saudi Arabia. In my own personal scenario within my portfolio each individual position has a variety of factors I am aware and unaware of however with a more volatile investment I watch every little factor and opportunity like a hawk because I am hedging the rest of the portfolio against it. As a result, if that firm falls an additional 20%, I will sell off a good chunk of that position but my intrigue has the better of me and I feel like I need to know how this firm will position itself for the future and would love to see the long-term implications of an Enterprise data solutions firm whose products are industry agnostic. Simply put supply and demand are the primary motivators of a stock's price action however the demand for their goods is a baseline the demand of a firm's stock could also be overbought or oversold but does not necessarily equate to the firm being over or undervalued. The overall market pushes the consensus in the equity markets that translates to a stocks nominal 'price' and whether Elon Musk tweeted something relevant to Tesla or Twitter. Being informed on every factor involved with an investment is necessity in order to not be blindsided by the price action of equities or to reinvest, reduce, exit or cancel a project as the internal rate of return, net present value or any other factor the project is dependent on becomes far too expensive to upkeep.</p>
        <p class="prose">In managing leverage there are liquidity and credit risk, liquidity being the measure of how quickly assets can be turned to cash in a worst-case scenario while credit worthiness measures and can verify whether a firm is able to pay its debts based on the cashflows from operations and other assets and collateral that can be used to construct a loan and repayment agreement. A healthy number of firms and investors are leveraged but the real trick is to utilize it properly, there best examples to realize the failure of improper leverage utilization are best the Financial Crisis, the FTX implosion and within the portfolios of anonymous investors on investment forums across the web. In the case of the financial crisis as mentioned earlier a variety of financial institutions were improperly leveraged and operating improperly by loaning to unqualified individuals, securitizing mortgages and selling the securities back to the market until it was discovered it was all a fugazi and rocked the financial world in 2008-2009. The best misappropriation of funds and leverage recently was the FTX fiasco which is still unfolding but an important lesson on mismanagement of leverage, derivative and destroying involved and tied to the firm, the caveat with the Financial crisis was that the Federal government created the TARPS program which gave banks cash for preferred stock in order to secure the stability of the financial sector whilst also upholding safety and soundness of the banking system while some firms were acquired, dissolved or allowed to collapse like the Lehman Brothers. Additionally, the most interesting part of the financial crisis was that the banks which were overleveraged were loaning out what they could under the reserve requirements as their primary profit centers come from lending and since 2008 the reserve has grown and shrunk under different political administrations. Within personal finances varying on the individual credit risk exposure is most likely a credit card or mortgage which is subsidized by ones income stream(s) in order to not default and face the financial repercussions, whereas similarly when using margin in an investment portfolio one borrows against his own equities, securities and 'cash' held within the account and the repercussions for that would god forbid get margin called where a improper amount of due diligence or sheer lack of reasonable risk management skills occurred and will obliterate a portfolio assuming a portion of it is still around due to the ability a brokerage may sell securities which are held by any investor. The only way to mitigate liquidity is to hold assets and cash on hand while credit or leverage must be utilized within what a firm or investor can tolerate without it being a burden. Utilizing margin is like playing with fire and the financial horror stories and firms that have collapsed due to improper utilization of debt serve as a warning to me and many other younger and less experienced investors.</p>
        <p class="prose">Like history there are a variety of instances where risks had to be taken or mitigated, occasionally they are unavoidable or side effects of risk mitigation strategies like the accidental burning of the Library of Alexandria during the Civil War between Julius Caesar and Pompey (Mid-Continent Public Library). The actual ability to manage risk and properly mitigate it or exploit it shows preparation, adaptability and fortitude of an investor or the management within a firm to not jump ship when a situation turns for the worst but steering through the storm of improper risk management with investments and projects. Whether an Investor is a degenerate gambler or a sophisticated investor, it is paramount to be aware of any or all risks associated with an investment.</p>
      </div>
      <details class="lab-cites"><summary>Works cited · 12 sources</summary><ol><li>"Emerging Risks." Swiss Re Group, 15 Sept. 2022.</li><li>Felbab-Brown, Vanda. "The Foreign Policies of the Sinaloa Cartel and CJNG – Part I: In the Americas." Brookings, 22 July 2022.</li><li>"Frequently Asked Questions - Newly Added." U.S. Department of the Treasury, 6 June 2022. Accessed 8 Nov. 2022.</li><li>Gethard, Gregory. "Falling Giant: A Case Study of AIG." Investopedia, 27 Feb. 2022.</li><li>"Historical Libraries: The Library of Alexandria." Mid-Continent Public Library. Accessed 22 Nov. 2022.</li><li>Huchzermeyer, Laura. "Surging Crude Export Volumes Confront Record Freight Rates." S&amp;P Global Commodity Insights, 3 Nov. 2022.</li><li>"International Risk Management: Exchange Rate Risk and Insurance Management." Santandertrade.com. Accessed 8 Nov. 2022.</li><li>Investment products. Investment Products | FINRA.org. (n.d.). Retrieved October 31, 2022.</li><li>"Market Risk Definition." Risk.Net. Accessed 22 Nov. 2022.</li><li>Successfully Treating Risk, 1st edition (ARM 402) The Institutes Collegiate Edition.</li><li>Tong, Scott. "How Shareholders Jumped to First in Line for Profits." Marketplace, 25 Apr. 2022.</li><li>Yaffe-Bellany, David. "How Sam Bankman-Fried's FTX Crypto Empire Collapsed." The New York Times, 14 Nov. 2022.</li></ol></details>
      <p class="fs-note">Research I run for myself, not advice. I am not a licensed financial advisor. Reproduced word for word as submitted in November 2022, so its figures, forecasts and positions reflect that date rather than a current view. Act on it and the risk is yours, not mine.</p>
    </div><!-- /con-riskmgmt -->

    <div class="concept" id="con-riskfinal">
      <div class="eyebrow">Concept 02 &middot; risk appetite &middot; Dec 7, 2022</div>
      <h2>Risk Management Final</h2>
      <div class="lab-meta"><span>Written <b>December 7, 2022</b></span><span>Risk tolerance &amp; treatment</span><span class="lab-badge">Proto-Pareidolia</span></div>
      <p class="fs-kicker">The first place the operating rule appears in writing: <b>one concentrated high-risk position, the rest of the book deliberately hedging against it.</b> Written ten days after Concept 01, while still job hunting and saying so plainly. Runs from Amazon fulfillment floors to eBay shipping economics to the decision to move a YouTube channel off the author's own name — risk treatment as a practice rather than a subject.</p>
      <p class="lab-verbatim">Reproduced verbatim · written Dec 2022</p>
      <div class="lab-body">
        <p class="prose">In life there are a variety of risks. Risk can be as simple as trying something new or going with what someone already enjoys or loves like a Diet Coke or trying something a new limited time flavor Coke or alternative Cola. While these examples are marginal to risk overall application of risk management and treating or reducing it depends on each individual.</p>
        <p class="prose">In the application of risk management individuals must decide the course of action given a risk or set of risks (or variables) and plan a course of action. So, what is risk? Risk according to Merriam Webster is the "possibility of loss…" meaning that going to a casino means you most likely risk whatever money you have while you're at the blackjack table. Risk is a good and bad thing but also depends on the person who is asked and how a situation is going based on variable circumstance. In my case I like risk when the risk and reward are justified for instance if I could have a 50 percent chance that I can bet 10 dollars and get 15 back and get a 5-dollar profit while there's also a 50 percent chance that I lose 5 dollars and only get back 5 I would not take the gamble. Whereas if the probability for a 5-dollar profit was 60-80 percent and loss probability was 20-40% I would be more inclined to take the risk. In taking risk there should be some level of justification in order to warrant an action in a scenario, in my life the risks I am taking to secure a job in my field of interest are going to college, job hunting and networking which I am currently failing at in securing a job. In other cases, as a workaholic there are cases where far too many things are ongoing and this or that will fall through the cracks and the real risk treatment is how you go forward with unforeseen events and failures.</p>
        <p class="prose">I personally successfully and unsuccessfully actively and passively manage and treat risk in investment portfolios I manage for my parents and myself, when I worked at an Amazon Fulfillment Center during the summer of 2021 and while I was an active seller on eBay between early 2020 through the middle of 2022. Managing risk in an investment portfolio is very individualistic and relies on the type of account and the individual's risk tolerance and risk appetite. Naturally a 22-year-old man has a higher risk tolerance and risk appetite than a 61-year-old man and creating a portfolio to address each investors needs and goals is the magic of making a long-term portfolio. In managing risk in portfolios, it is best to diversify positions and have the total value of a portfolio distributed among cash, securities and bonds at varying times to maturity. I hedge my positions with my risk tolerance and acceptance due to a concentration in a certain position in my personal portfolio. In the case of my investment portfolio, I have a high-risk tolerance with a concentration in one high risk position while the rest of the portfolio is hedging against that position in lower risk equities and unrelated industries. In managing an elder's portfolio and my retirement portfolio the risk tolerance is a polar opposite since the goal is risk mitigation while chasing wealth accumulation.</p>
        <p class="prose">While I worked at Amazon risk treatment varied case by case as there were many factors which were uncontrollable like being understaffed, heat, when a fulfillment center associate received training and when a specific pallet had to move. In some cases, process assistants and managers would have to obtain fulfillment center associates from another lane or remove an employee from their position to aide with a variable process during a shift, the most popular processes which needed more employees on hand were the position of water spider and to aide in transportation and the loading of pallets onto freight trucks. Additionally, successfully treating and managing risk on an e-commerce front is far too variable due to the multiple risks and strategies needed to act upon to in order to maintain a good standing on e-bay and effectively with customers while also ensuring that goods are shipped and delivered in a timely fashion along managing cash to cover business and operation expenses. The most interesting part of risk management while running a e-Bay store front is all the little variables that are unknown before you start operating a storefront where risk treatment will vary based on the item sold. For example, when selling various trading cards from games like Pokémon and Magic the Gathering the cost to ship a card would vary based on the price the card sold at in my case if a card sold for less than 4 dollars, I would mail out the card since my expense to mail out the product was 70 cents, while if the card was worth more than 4 dollars, I would get a bubble envelope and mail a card out with tracking in order to know where a product is throughout the shipping process. There were other items which were interesting to ship such as an Xbox one and all its peripherals, a handful of video games, textbooks and other items and trinkets I no longer needed or saw as junk that I could probably sell to get some spending cash. The largest risk factor that occurred and influenced me in minimizing my usage of e-bay and removing all the items I had listed was e-bays expenses which used to be a smaller rate back in 2020 and grew for low-cost items which forced me into losing money or breaking even prior to the expense hike and oddly enough before the relationship with PayPal was severed when that relationship was very convenient for me as a seller. Lastly with risk management of a YouTube channel which initially was tied to my name I was contemplating my career risk when I wanted to start a podcast so I moved all of my book club videos and deleted or moved a variety of other content and videos relating to my portfolio over to the podcast's channel. I believed that was the appropriate risk mitigation strategy due to my variety of interests which I rather have a potential employer not see directly attached to my name. I believe there is nuance when creating opinions on art and literature and a one size fits all approach will never work so I use the channel as a creative outlet of ideas and to gather my thoughts weekly or whenever I am able to record a podcast episode, discuss my most recently read book and see where I can go without being too vulgar or edgy while trying to maintain a high level of authenticity. In these various cases of risk treatment and application of risk management I tend to take a variable or better put adaptive approach with the situation presented to me and allow my intuition, problem solving and management skills allowing me come up with a solutions and moving forward with the approach that is most practical, strategic or objective when it comes to a complex scenario or a situation that must be given more thought than the approach to life I have of doing all that I can, failing when I do and never failing at something again, a break it and fix it approach if you will while never giving up and getting better at anything I set my mind to.</p>
        <p class="prose">From the course I personally enjoyed learning about the variety of risks that exist the most intriguing one to me at the moment is credit risk and part of the reason I am taking Credit Analysis next semester. I will definitely be using a varied approach to a myriad of events that occur in my life as a result of taking the course and integrating it into my own risk tolerance or what I would consider my own personal risk profile which is made up of experiences, successes, failures, ones' finances and a variety of other variables that make up someone's risk appetite, tolerance and how and why someone has a certain approach to life and risk overall. I usually tend to take a hedging strategy now and in the near future and take an all or nothing approach as it seems the most appropriate for my risk tolerance and what I want to achieve career, investment and business goals and ultimately get what I want to feel satisfied with life through actively problem solving and managing risk.</p>
      </div>
      <details class="lab-cites"><summary>Works cited · 1 source</summary><ol><li>Definition of Risk. Merriam-Webster. Accessed 28 Nov. 2022.</li></ol></details>
      <p class="fs-note">Research I run for myself, not advice. I am not a licensed financial advisor. Reproduced word for word as submitted in December 2022, so its figures, forecasts and positions reflect that date rather than a current view. Act on it and the risk is yours, not mine.</p>
    </div><!-- /con-riskfinal -->

    <div class="concept" id="con-starbucks">
      <div class="eyebrow">Concept 03 &middot; float &amp; fintech &middot; Dec 10, 2022</div>
      <h2>Starbucks Banking Paper</h2>
      <div class="lab-meta"><span>Written <b>December 10, 2022</b></span><span>Bank management · corporate analysis</span></div>
      <p class="fs-kicker">Takes the "Starbucks is secretly a bank" claim seriously enough to actually test it against the 10-K, and then refuses it. <b>$1.596bn sitting in gift card balances, lent to the company at 0% by its own customers, throwing off $164.5m of breakage revenue</b> — a float business by any honest reading. The conclusion lands somewhere better than the premise: not a bank, a coffee shop that dabbles in fintech, and unregulated as such.</p>
      <p class="lab-verbatim">Reproduced verbatim · figures from FY2021 filings</p>
      <div class="lab-body">
        <p class="prose">Coffee a staple beverage fueling many Americans mornings, has grown in popularity since 1773 as a result of the Boston Tea Party dumping British Tea into the Boston harbor in retaliation of taxes in the interest of what would become the United States (Avey). The preparation of coffee varies on personal preference ranging anywhere from a simple cup of black coffee to a sugar filled treat which requires diligent preparation and ingredient-based instructions. The need for consistent and quality coffee on the go in America has solidified Starbucks as a staple firm which offers convenient and practical locations and products for their consumers, in sustaining their position Starbucks has become a bank in parity from it's mix of customer and brand loyalty, gift card program and investments that fuel expansion.</p>
        <p class="prose">Every business requires customer loyalty in order to maintain its control over segments of operation, in regards to banking banks must offer a variety of services and financial products to target and acquire new customers while maintaining existing customers (Koch 24-26). Starbucks may call itself "the premier roaster, marketer and retailer of specialty coffee in the world," which operates in 84 markets but it also acts like a bank with their variety of products and services (Starbucks Corporation 5). Starbucks has maintained its customer and brand loyalty through marketing, its popularity and various locations ranging from universities, airports and anywhere in between a customer and their destination ensuring loyalty via the customer experience and the variety premium products offered (Tim Murphy). The experience of any Starbucks has the sense of modernity and convenience that allows anyone to work remotely, enjoy a cup of coffee or meet for romantic or the business needs of its clientele. In order to maintain and grow their clientele Starbucks merged two of its programs to create what the Starbucks Rewards program is today (Starbucks). In the progress of doing so Starbucks customized the customer experience by personalizing orders and offers by gamifying purchases in stores or within and through the app (Formation).</p>
        <p class="prose">The necessity of customer loyalty is paramount for maintaining, growing and sustaining operations and cashflows which Starbucks has done an excellent job on the surface since 2009 with the fusion of its Starbucks Card Rewards and Gold loyalty programs (Starbucks). In 2021 alone there was a total of 1.596 billion in gift cards alone almost a 10% increase since 2020 and may be lower than usual following the business interruption of the Coronavirus outbreak (Starbucks 46). Interestingly, gift cards act as an obligation of a service or goods and balances do not decay but may expire at a given point in the future and presumably are reissued once expired repeating the process of a customer potentially forgetting to use their balance for a 100% profit if a balance is never used (Crockett). Additionally, roughly 25% of operating cashflows are reinvested in property, plant and equipment presumably fueling domestic and international expansion and it can be quickly shown how drastic of an impact coronavirus had on Starbucks' cashflows during 2020 where nearly 93% of operating cashflows were spent in the same category (Starbucks 47). Although Starbucks gift cards are not conventional deposits akin to how a bank would hold its clienteles' cash, one can see the parallels between the two when gift card balances are loaded onto a customer's app balance acting as a source of funds for either institution until used.</p>
        <p class="prose">In operation the similarities between Starbucks and a bank continue with the utilization of capital for investment, growth and to fuel expansion. In essence with gift cards, Starbucks acts reminiscent of a thrift where balances are lent to Starbucks at a 0% interest rate by customers while Starbucks earns breakage revenue on balances totaling to 164.5 million effectively making 10% on every dollar held in gift card balances for the fiscal year of 2021 (Starbucks 53). Since Starbucks predominantly sells coffee instead of financial products and services like a bank calling Starbucks a bank is incorrect and the gift card segment is more comparable to companies like PayPal and Visa with their own prepaid gift card products (Visa 9). While Visa and PayPal's profit drivers are their payment systems, their gift card segments are an added benefit just as it is with Starbucks to their coffee business. The similarities with Starbucks and banks ends when one starts to look at it as a fintech firm that sells coffee, fintech firms are not under as much scrutiny and regulation as banks acting as a modern financial medium with access to a larger variety of investments and services which can the open doors to expedient growth unavailable to banks due to capital use restrictions.</p>
        <p class="prose">In addressing the daily caffeine needs of many Americans Starbucks is in a stellar position. Starbucks creatively manipulated its former programs into their Rewards program every American knows of today. Although there are similarities with Starbucks and banks, Starbucks cannot be called a bank. If anything, it should be considered a coffee shop that dabbles in fintech services to bolster its bottom line.</p>
      </div>
      <details class="lab-cites"><summary>Works cited · 8 sources</summary><ol><li>Avey, Tori. "The Caffeinated History of Coffee." PBS, Public Broadcasting Service, 8 Apr. 2013.</li><li>Crockett, Zachary. "What Happens to Unused Gift Card Money?" The Hustle, 21 Oct. 2020.</li><li>Formation. "How Starbucks Became the Leader in Customer Loyalty." Formation.</li><li>Koch, Timothy W., and S. Scott MacDonald. Bank Management. Cengage Learning, 2015, pp 24-26.</li><li>Starbucks Corporation. 2021 Annual Report. November 12, 2021.</li><li>Starbucks Corporation. "Rewarding Our Customers." Starbucks Archive.</li><li>Murphy, Tim. "Customer Loyalty vs. Brand Loyalty: What's the Difference?" SearchCustomerExperience, TechTarget, 29 July 2022.</li><li>Visa Corporation. 2021 Annual Report. September 30, 2021.</li></ol></details>
      <p class="fs-note">Research I run for myself, not advice. I am not a licensed financial advisor. Reproduced word for word as submitted in December 2022, so its figures, forecasts and positions reflect that date rather than a current view. Act on it and the risk is yours, not mine.</p>
    </div><!-- /con-starbucks -->

    <div class="concept" id="con-analytics">
      <div class="eyebrow">Concept 04 &middot; analytics &amp; underwriting &middot; Apr 27, 2023</div>
      <h2>Data Analytics for Risk Management</h2>
      <div class="lab-meta"><span>Written <b>April 27, 2023</b></span><span>Insurance underwriting &amp; investment management</span></div>
      <p class="fs-kicker">Written in April 2023 — five months after ChatGPT, before the capital cycle that followed, and before most of the industry had priced any of it in. Argues predictive modeling, machine learning and artificial intelligence as the working instruments of both sides of an insurer: the underwriting desk and the investment arm that funds the claims. Closes on Oppenheimer.</p>
      <p class="lab-verbatim">Reproduced verbatim · forecasts as cited in Apr 2023</p>
      <div class="lab-body">
        <p class="prose">In our daily lives people will assess risks that they face and act accordingly by accepting, mitigating or eliminating a given risk based on their life experiences and financial circumstances. However, when it comes to insurance vast amounts of data must be analyzed in order to price a soon-to-be insured party's risks. In achieving proper risk management, underwriters and investment analysts must use data analytics tools such as predictive modeling, artificial intelligence, machine learning and other data analytic processes to analyze, develop and refine data.</p>
        <p class="prose">In order to properly assess risk, underwriters must review data and predictive models in order to properly apply data, cull irrelevant data, acquire new data, integrate and utilize in order to have the most reliable model available for risk management. In doing so underwriters will "focus on key aspects for risk selection", for example following various projections it can be discovered that a potential client may be exposed to the possibility of a nuclear power plant failure in severity similar to the Fukushima due to the plants' location. Upon discovering this information an underwriter would either continue on with the client and provide limited coverage due to the potential severity of the claim or reject the client and defer them to another broker or a pool which specializes in nuclear energy insurance such as NEIL, EMANI, ELINI and the UK national pool known as the Nuclear Risk Insurers Limited. The application of Data Analytics will be variate in nature due to the variable types of risks involved in various business entities across the world in order to obtain enterprise insight into operational intricacies which will exist. To discover risks, the utilization of predictive modeling is used to project and forecast the a risk, machine learning in order to have an algorithm or artificial intelligence learn through application and analysis of a model.</p>
        <p class="prose">For an insurer to maintain profitability alongside underwriting, insurer's must invest capital from earned and excess premiums. The earned and excess premiums are invested as a means to have enough capital in reserves to payout claims once an accident has occurred to a client and to fulfill their promise to pay. While insurers are restricted in how and what they can invest in insurers will have their own investment managers, hedge funds, private equity or even asset management arms similar to some banks like as Morgan Stanley's hedge fund Front Point Partners in the financial drama the Big Short. In order to maximize returns and attain investment income to guarantee that claims will be paid, investment managers must use Data Analytics processes just like underwriters but will focus on data for investment analysis and risk management while staying compliant to internal risk management requirements and compliant to federal requirements mandated by each state. The NAIC has a recommended "Investment of Insurers Model Act" (MDL-280) which outlines recommended regulations along approved and prohibited investments. Each state will have their own nuanced laws for example, the state of Texas' insurance code requires "all investments made by the insurer under this section (434.052) does not exceed five percent of the insurer's assets" making it a challenge to make investment profits in the lone star state creating the necessity for predictive modeling for investment analysis, machine learning or artificial intelligence in order to visualize statistics and returns and train the application and analysis of models for investment managers.</p>
        <p class="prose">To underwrite risk, accurate predictive models and analysis software is required to build risk assessment models, a few public data analytics and management firms that enable insurers and reinsurers to assess their own data such as Palantir with its' partnership with Swiss Re. These types of partnerships seek to improve efficiency, reduce risk and optimize workflow in order to have a lasting impact on the insurance industry through leveraging data. Both firms have their own software and data platforms for various business sectors to address risks while having their own nuances. What makes the Swiss Re- Palantir partnership interesting is that Swiss Re created an analytic data model: Stargate to pool data, predict and assess likeness of events such as climate change and implement strategies to mitigate unexpected events in the ever-changing world. In a changing world especially where black swan events occur more frequently as a result of geopolitical tensions, global outbreaks, economic shocks and unprecedented global risks, data has become gold and the integration of new and accurate data is a necessity in adapting with changes and helps mitigate or modify new and unseen risks. Like the paintbrush, canvas and paint is to an artist; the predictive model and data are to the underwriter (actuary and data scientist) in order to model, assess and determine whether to write a policy or potential covenants and specific performance to receive coverage.</p>
        <p class="prose">As an investment manager one's own analysis will drive investment decisions along with a firm's risk-taking allowances and restrictions placed on their investment teams. In order to view trends for investment capital allocation to hedge the risk of loss and as an additional revenue stream, predictive models will improve investment performance where an investment manager or his team missed during their own analyses or team conversations. A good investment manager and portfolio risk manager will stress test the firms variety of scenarios to optimize a portfolio and investment allocations to maximize return and minimize risk, additionally to adhere to internal risk management concerns and in order to be compliant with regulatory requirements. One financial data analysis project that was required to be done for an Investment Management course gave five years of monthly returns data to the students to come up with their own analysis to create their optimal portfolios and allocations within nine different assets (specifically securities and bonds). In essence, the project served as a means to show how a predictive model will assign distributions to maximize the Sharpe ratio (maximize return and minimize variance). Optimally a keen student that took the course would apply the same analysis to stress test their own portfolios in order to maximize risk management and reduce personal bias which contaminate portfolio returns, returning to an investment manager if there is market bias with a specific security which has corrected off of fear rather than financial results, industry data and the upper management of a target investment. An investment manager and his team should capitalize off of the discount the market is giving the team or reevaluate with the current market valuation which has been "priced in" like that which occurred during March following the collapse of Silicon Valley Bank and reallocation out of middle market and regional bank stocks like Zions Bancorporation (to cherry-pick) which fell to a market value of 60% of what it was prior to SVB's failure and is still trading around that value a month later. In order to integrate such volatility a conservative approach must be taken in to reasonably assess risk when financial modeling and realizing risks involved within an opportunity, risk must be known and continuously assessed in order to prevent failures, collapses or terrible investment decisions that could lead to a portfolio to cannibalize itself and disable excessive risk taking and mitigate any negative snowball effects on the investment managers' team and the insurer.</p>
        <p class="prose">In order to maintain competitive edge and aid in management decisions, underwriters utilize machine learning to automate data collection, cost identification for claims processing and artificial intelligence to improve underwriting processes through automation, workforce training- augmentation. In essence machine learning is the process a machine, system or algorithm learns through integration and immersion of data to examine and assess it to the needs of its' owner or operator. By utilizing machine learning, certain processes can be automated away which allows underwriters, actuaries and data analysts to be focused on inputs and tooling data models for more effective and time efficient results creating an interdependence of data for operations and with a firm's workforce. As a result of implementing machine learning processes to data models and internal programs will lead to network effects creating a machine augmented workforce which will be more efficient at their jobs while optimally reducing their amount of 'grunt' work in cost identification along with other claims processes. While machine learning is important, it is a component of artificial intelligence which is frontier technology that is industry agnostic for implementation. The industry is being heavily invested in by various firms with technology firms taking the lead such as Microsoft and IBM, the global AI market to grow to $407 billion in 2027 from 2022's $86.9 billion. The nature of artificial intelligence is quite agnostic to where it has enterprise-wide application and can be molded into a sophisticated tool as long as it is programmed, trained or coded to the hearts' content of an operator. In the case of underwriters, data scientists or analysts and actuaries artificial intelligence can analyze processes to train its' operator and itself through data analytics, processing data and being trained to become more efficient and effective at their jobs. Artificial intelligence in this case could be utilized to discover flaws in a network, manage a firms' operation and help visual effects of operations data to discover ESG efficiencies and inefficiencies while not destroying a firms' value. As a result, one would expect an artificial intelligence to have a firm's ethics values integrated into its' programming and hopefully constraints which prevent the artificial intelligence from 'going rouge' like in several science fiction stories. While pondering on artificial intelligence is scary at times the current state of artificial intelligence is nowhere near Terminator and hopefully the firms developing artificial intelligence place constraints to limit how far the technology it will develop while being able to understand how to measure and oversee the technology's self-improvement and development. The drawbacks to not implementing machine learning and artificial intelligence will impact customer attrition and retention, effective ratemaking and operations reactivity which would have all improved with the tech's implementation.</p>
        <p class="prose">Naturally since machine learning and artificial intelligence will be used to aide and automate underwriting functions currently and will expand in the future, the same can be said for determining investments as an investment manager. Just like underwriting, machine learning can automate investment actions and components of investment analysis which investment managers will want to automate to refine their investment teams' focus on pitching investments and provide value to the overall portfolio. In a way, investment managers could reduce the size of their teams while also maximizing the skills of the overall whole. By utilizing machine learning an investment manager could oversee inefficient stock trades, options, futures, swaps and other investment tools in order to supplement and bolster an insurer's profitability. By being able to visualize and eliminate inefficient investments, investment managers will be able to maximize the portfolio's return by risk reduction and eliminate risks that may have existed within a portfolio. While the investments stated may make up an investment manager's portfolio, investments are restricted dependent on the state of operation as each state has its' own legislation and restrictions on investing operations as an insurer. While the effects of machine learning are more tangible the overall implications of artificial intelligence are broad as the industry and technology are in their infancy. While certain applications of artificial intelligence are speculative an artificial intelligence can act as a financial advisor, automated "Robo" investor like Q.AI (which Forbes holds a stake in), conduct thorough research and a variety of other applications for investment managers and their teams. Naturally artificial intelligence will be able to analyze all available information faster than an analyst but it may overlook certain investments and opportunities where panic and chaos become "priced in" a soundly operating firm which potentially will lead to a lower return than a human would have while both would operate within their own allowances to control risk and portfolio allocation. While artificial intelligence may miss some no brainers during volatile markets it is still a necessary instrument in an investment managers' toolbox.</p>
        <p class="prose">Pandora's box has been opened and there is no going back with business necessity and implications of integrating artificial intelligence into a firms' operations. The application of predictive modeling, machine learning and data analytic applications are a necessity to insurers and their investment managers. While the artificial intelligence industry is only in its' infancy, it will remain in the publics' spectacle as a tool for rapid technological development and economic progress. We can only wait to see if the concerns with artificial intelligence are warranted due to potential mass labor displacement where some individuals fear we could go too far while their opposers see artificial intelligence as the next technological step. Either way reality will lie between the pessimists and optimists views and speculations of artificial intelligence as it is a digital nuclear bomb. It only feels appropriate to close with Oppenheimer "we knew the world would not be the same" and if artificial intelligence develops unconstrained, we will become our own destroyers.</p>
      </div>
      <details class="lab-cites"><summary>Works cited · 13 sources</summary><ol><li>Alpaydin, Ethem. Introduction to Machine Learning. 2nd ed., MIT Press, 2010.</li><li>Aslanyan, Tatev. "Fundamentals of Statistics for Data Scientists and Data Analysts." Towards Data Science, Medium, 25 June 2019.</li><li>ESMA. ESMA50-164-2458: EU-wide stress test 2021, 2 Sept. 2021.</li><li>EY - US. "Underwriting Transformation." EY, 2021.</li><li>"Insurance Companies Investing the Float to Create a Stream of Revenue." Gaap Dynamics, 8 Feb. 2022.</li><li>"Liability for Nuclear Damage." World Nuclear Association, 2021.</li><li>MarketsandMarkets. "Artificial Intelligence Market by Offering (Hardware, Software, Services), Technology (Machine Learning, Natural Language Processing), Deployment Mode (Cloud, On-Premises), Organization Size, Vertical, and Region - Global Forecast to 2025." MarketsandMarkets, 1 Apr. 2020.</li><li>Moody's Analytics. "ESG and Insurance Underwriting - Moody's Analytics." Moody's Analytics, n.d.</li><li>NAIC. "Model Law Regarding Credit for Reinsurance." NAIC, National Association of Insurance Commissioners, March 2011.</li><li>Palantir. "Swiss Re - Palantir." Palantir, Palantir Technologies, 2021.</li><li>"Texas Constitution and Statutes." Texas Constitution and Statutes, Texas Legislative Council, 2021.</li><li>Toronto School of Management. "Key Components of Data Analytics." Toronto School of Management Blog, 29 Mar. 2021.</li><li>World Nuclear Association. "Fukushima Daiichi Accident." World Nuclear Association, 12 Mar. 2021.</li></ol></details>
      <p class="fs-note">Research I run for myself, not advice. I am not a licensed financial advisor. Reproduced word for word as submitted in April 2023, so its figures, forecasts and positions reflect that date rather than a current view. Act on it and the risk is yours, not mine.</p>
    </div><!-- /con-analytics -->

    <div class="concept" id="con-insops">
      <div class="eyebrow">Concept 05 &middot; operating plan &middot; May 5, 2023</div>
      <h2>Insurance Operations Final</h2>
      <div class="lab-meta"><span>Written <b>May 5, 2023</b></span><span>Feasibility study · founder's brief</span><span class="lab-badge">Origin document</span></div>
      <p class="fs-kicker">The one that started it. The assignment was open-ended — design an insurance firm, go from there — and what came back was <b>three functions under one roof: underwriting, risk consulting, and a captive investment group</b>, with the investment arm free to become an asset and wealth management business if state law constrained it. That is the structure the firm ended up being built on. Written and signed as the founder two years before there was one, and the only paper in four years to come back with a 100 on it.</p>
      <p class="lab-verbatim">Reproduced verbatim · written May 2023</p>
      <div class="lab-body">
        <p class="prose">Being hired by a group of Bauer graduates who are private equity investors I have been assigned to study the feasibility of starting up a new insurance company offering personal lines' insurance products to current Cougar students and alumni, along with commercial insurance policies for small businesses run by UH alumni.</p>
        <p class="prose">Naturally when starting a business there are external and internal constraints and barriers of entry to achieve our goal of being a soundly operating insurer. Every business owner will face challenges and will need to find a way to conquer them or at minimum survive by being profitable. External constraints that any insurer will face are regulation, rating agencies such as Moody's and S&amp;P, public opinion, competition and economic conditions which all influence operations, financial performance and market share. Additionally, there the internal constraints of inefficiency, lack of experience, firm size, financial resources and other internal constraints such as a damaged brand reputation. In our case we need to be aware of both and the barriers to entry especially as a up and coming insurer including how we financially structure our firm so that we earn a profit, along with meeting customer needs, legal compliance, diversifying risk and fulfilling our duty to society.</p>
        <p class="prose">In being profitable there are a variety of ownership structures for an insurer to be formatted in, such as a proprietary or cooperative insurer along with pools and government insurers. Since we will be started from the ground up, I believe we should be a proprietary insurer in order to generate a return to the private equity investors along with receiving capital initially. By being owned by the private equity investors in part, we can utilize their existing networks to source talent and capital initially and potentially go to the public markets during capital crunches and raise capital when necessary. An additional benefit of being a stock insurer is that their investment value may appreciate with the stock value on top of any dividends (if a dividend is issued). Lastly the most beneficial part of being a proprietary insurer is that we could participate in an insurance exchange like the American Lloyds' to underwrite any insurance or reinsurance bought at the exchange. As a member there is the perk of limited liability, belonging to a syndicate along with the delegation of operations to a syndicate manager. For our licensing status we intend to be a licensed (admitted) insurer to operate in Texas, starting in Houston and expanding as we are able to.</p>
        <p class="prose">In order to stay in operation, maintain a market share and expand we will initially use independent agencies and brokers then shift over time into a combination of direct writing and exclusive agencies. This structure would be to expand initially then "lock in" insureds through perks, discounts and benefits to our existing clientele. In order to expand naturally and get into the eyes of potential insureds we need to advertise. In doing so we would run commercials, run ads in the Houston chronical, social media and the sort for personal lines and advertise through word of mouth, direct to consumer for small business owners, syndication through Lloyds along with group marketing and financial institutions for our commercial lines as we are targeting two different types of customers.</p>
        <p class="prose">To reach our goals we will financial and performance goals which we will measure through revenue from premiums and investment income. We will strive to beat or meet market returns annually on investments with what we are restricted in investing and holding while striving to have earned premiums, underwriting performance and operations efficiency grow by a rate of 2% for earned premiums and a rate of 5% or greater annually for the other components, this is to stay efficient and lean while expanding as needed. Metrics we would use to track performance would be return on investments/assets/equity, our enterprise growth rate, loss ratio, expense ratio, combined ratio, net income and internally review quarterly and annual financial audits to oversee any changes or outlier activities that may incur during operations. In our operations we would like to have a loss ratio below 80% and optimally as close to 50% once we are established to maximize shareholder and societal returns while being profitable and setting aside a portion of our profits for our reserves to pay claims and dividends.</p>
        <p class="prose">To differentiate ourselves we will have a risk consulting function along with a captive investment group or private equity function to capture additional profits via investment income and capital appreciation. It is important to have additional functions if the firm would like to start as an insurer, then grow and mature into a vertically integrated financial services group to capture our market of Houston while also not constraining ourselves to one type of business. Having three functions will not only benefit our shareholders but also our insureds build trust and reserves that no matter what happens to an insured we can guarantee coverage via our cash reserves, capital set aside for claims and allowing our quarterly and annual financials publicly accessible. Pricing will vary based on a firm's or individual's scenario and priced appropriately based on the all risks being underwritten, consulting will vary as well but initially be priced at either a flat fee of dependent on the size of a firm or 2% of the gross benefit a firm sees after implementing any or all recommendations, and the investment function will also vary but easily grow into an asset and wealth management arm if investment returns and opportunities are too constricted by Texas law and must pivoted.</p>
        <p class="prose">As an insurance firm based in Texas, we would be regulated by the Texas department of Insurance, to keep in mind the NAIC and other regulatory bodies for our supporting functions. Regulation is a necessary part of operating and important to keep us in check with regulatory requirements and for our insureds, if we fail everyone that relied on us loses. To get approval for policies we will work with our regulators along with our initial Cougar alum investors to start then operate on our own unless a regulatory conflict occurs. In the future the approval for rates and policy structures will depend on the state where we expand and the holistic view of the risk environment that comes with operating in the state, we would like to extend our services to. If we were to go insolvent, we would honor our claims and work with regulators to cover outstanding policies and get portions of our book acquired by a 'rival' firm to survive or even acquired above or near book value as our debt or claims expenses probably cannibalized our firm.</p>
        <p class="prose">To ensure compliance we will have our own guidelines which will be outlined in our own code of ethics and underwriting handbooks. These guidelines must be followed and adhered to in addition to state requirements. Naturally to oversee performance and financial results we would conduct premiums audits along with financial stress testing for liquidity purposes. In order to see whether we are appropriately pricing premiums we will conduct premium audits, the purpose for premium audits will seek to bolster our position in a competitive market along with showing that we audit ourselves and are transparent with the pricing of our premiums. On top of those metrics, we will measure our claims department's performance via claims diaries and logs, access security and authority levels and claims tracking systems. We will also have supervisor and manager reviews and audits to improve their performance. Lastly, we will perform claims audits (internal and external) to review and verify if claims were appropriately handled.</p>
        <p class="prose">For ratemaking we will generate rates through the pure premium, loss ratio and judgement methods. The combination of the three is appropriate as in order to offer our services we have to look at some of, as many or all the risks we can determine to acquire business in our appetite while keeping sustainable expansion in our view. We will not reinsure initially as it opens us up to more risks, but depending on circumstance we would consider syndicating and pooling risk but only as a participant and not spearheading the transaction. In the future if we are adequately liquid and capitalized, we would reinsure a niche market and specialize in energy as a Houstonian firm.</p>
        <p class="prose">To provide an overview of us a proposed insurer we would like to provide a Swot analysis on ourselves. A strength of our business is our enterprise vision, focus on our core insurance functions and commitment to insureds that their policies will be honored if we fail. One of the weaknesses we have is auditing and the regulatory environment and inflation eating away at profits. We believe that while necessary our own audits may hinder operations when they are occurring which may affect financial performance. An opportunity we have is horizontal integration which we could pursue as an insurer and grow into a financial services group to bolster our bottom line financially, grow and improve what services we can provide while reinvesting in ourselves. Naturally we are threatened by competition and want to stay competitive and become a stalwart and not disappear and solely compete away either of our profits. We seek to differentiate ourselves as a Houstonian customer obsessed insurer that becomes horizontally integrated to offer services like asset management, wealth management, potentially banking, risk consulting and a variety of necessary functions to solidify and diversify our services and revenue streams.</p>
        <p class="prose">As the founder of our firm, I wish we appropriately conveyed our vision and are seeking seed money and hopefully partners to help us achieve our enterprise goals, we believe it can be achieved in time through our focus on customers and expand into a goliath.</p>
      </div>
      <details class="lab-cites"><summary>Works cited · 1 source</summary><ol><li>Connecting the Business of Insurance Operations, 1st edition (CPCU 520) The Institutes Collegiate Edition.</li></ol></details>
      <p class="fs-note">Research I run for myself, not advice. I am not a licensed financial advisor. Reproduced word for word as submitted in May 2023, so its figures, forecasts and positions reflect that date rather than a current view. Act on it and the risk is yours, not mine.</p>
    </div><!-- /con-insops -->

    <div class="concept" id="con-market">
      <div class="eyebrow">Concept 06 &middot; market brief &middot; Aug 31, 2023</div>
      <h2>Market Overview</h2>
      <div class="lab-meta"><span>Written <b>August 31, 2023</b></span><span>Interview brief · RIA final round</span></div>
      <p class="fs-kicker">Written the night before a final-round interview with the C-suite of a registered investment advisor — nobody asked for it. Put together in one sitting so there would be something on the table besides answers. Kept here as a reference for what a market read looked like at the end of August 2023.</p>
      <p class="lab-verbatim">Reproduced verbatim · figures as of Aug 31, 2023</p>
      <div class="con">
        <div class="box"><h4>State of the Economy and Financial Markets</h4><ul><li>Higher than normal inflationary environment compared to the 10-year average of roughly 2% (actual 1.88%).</li><li>Federal Reserve is hiking rates in order to tame inflation currently the Federal Funds Effective rate is 5.25-5.5%, last month per Fed St. Louis was 5.12%.</li><li>Rate hikes will probably continue to until inflation is contained, as a result liquidity has been withdrawn from the market.</li></ul></div>
        <div class="box"><h4>How did we get here</h4><ul><li>Financial crisis of 2008.</li><li>Low to nearly nonexistent interest rates for nearly 15 years (sub 2% from 2008-2022, excluding 2019).</li><li>Covid globally constricted economic activities.</li><li>Quantitative easing during 2020, while warranted currently looks like only worked as a short-term fix to stimulate the US economy.</li></ul></div>
        <div class="box"><h4>Market trends and issues in 2023</h4><ul><li>Artificial Intelligence (A.I.) and its initial implementation in the market.</li><li>2023 Banking crisis (SVB, First Republic Bank, Signature Bank)</li><li>Rising geopolitical tensions with China and Russia.</li><li>Reshoring of manufacturing domestically (US).</li></ul></div>
        <div class="box"><h4>Personal concerns in the current market</h4><ul><li>Market outlooks and sentiment appear to take a short-term view only interested in the current and following quarter.</li><li>Rising consumer debt, "Credit card debt hits 1 trillion"</li><li>Rising National debt</li></ul></div>
        <div class="box" style="grid-column:1/-1"><h4>Questions I have for the team</h4><ul><li>What brought you to the firm?</li><li>Has there ever been an investment which looked great across an analysis but went completely sideways following building a position?</li><li>How do you determine and minimize overall exposure to an individual equity if you invest in multiple funds with some level of overlap in their holdings?</li><li>How should an analyst look at markets?</li></ul></div>
      </div>
      <p class="fs-note">Research I run for myself, not advice. I am not a licensed financial advisor. Reproduced word for word as submitted in August 2023, so its figures, forecasts and positions reflect that date rather than a current view. Act on it and the risk is yours, not mine.</p>
    </div><!-- /con-market -->








  </div>
  <div class="panel" id="panel-story">
  <div id="story-blocks"></div>
  <div id="panel-concepts"></div>
  <div id="page-discipline-inline"></div>
  <section aria-label="Mandate and constraints">
    <p class="eyebrow">Mandate &amp; Constraints</p>
    <h2 id="con-title"></h2>
    <div class="con" id="con"></div>
    <p class="rc-note" id="connote"></p>
  </section>
  </div>
  <div class="panel" id="panel-dispatch"></div>
  </div>
  <footer>
    <p>Figures are time-weighted returns and portfolio weights. Absolute balances, share counts, and dollar P&amp;L are withheld by design — transparent on performance, silent on size.</p>
    <p class="meth">PAREIDOLIA LLC · PRIVATE BOOK · FOR REVIEW ONLY · NOT AN OFFERING OR SOLICITATION · PAST PERFORMANCE IS NOT INDICATIVE OF FUTURE RESULTS</p>
  </footer>
</div></div>
<div class="statusbar" id="statusbar" aria-hidden="true"></div>
<script>
(function(){
  "use strict";
  var DATA = __DATA_JSON__;
  var DISPATCH = __DISPATCH_JSON__;
  var MONTHS=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
  /* Charts are drawn on paper surfaces, which re-declare the palette for their
     own subtree; read the variables from there rather than from the night root
     or every line comes out in the light-on-dark values. */
  var css=function(n){
    var ref=document.querySelector(".chart-card")||document.documentElement;
    return getComputedStyle(ref).getPropertyValue(n).trim();};
  var fmt=function(v){return (v>=0?"+":"−")+Math.abs(v).toFixed(2)+"%";};
  var cls=function(v){return v>=0?"pos":"neg";};

  document.getElementById("asof").textContent=DATA.asOf;
  var dl=document.getElementById("dlDate"); if(dl) dl.textContent=DATA.asOf;
  document.getElementById("curvesub").textContent=DATA.curveLabel;

  (function(){
    var el=document.getElementById("stats");
    DATA.returns.forEach(function(s){
      var d=document.createElement("div"); d.className="stat";
      d.innerHTML='<div class="k">'+s.k+'</div><div class="v '+cls(s.v)+'">'+fmt(s.v)+'</div><div class="m">'+s.m+'</div>';
      el.appendChild(d);
    });
  })();

  /* --- the annual after-action, when there is one --- */
  (function(){
    var a=DATA.annual; if(!a) return;
    var sec=document.getElementById("annualsec"); if(!sec) return;
    function gcol(g){var t=g.charAt(0);return (t==="A")?"var(--up)":(t==="B")?"var(--accent)":(t==="C")?"var(--warn)":"var(--down)";}
    var c=gcol(a.grade);
    document.getElementById("aneyebrow").textContent=a.eyebrow||"Annual after-action";
    document.getElementById("anhead").innerHTML=
      '<div class="grade" style="background:'+c+';box-shadow:0 0 26px -6px '+c+'">'+a.grade+'</div>'+
      '<div><div class="wk">'+(a.label||"")+' &middot; '+a.window+
        '<span class="anniv">First anniversary</span></div>'+
      '<div class="wk">Return for the year <span class="wkret '+cls(a.ret)+'">'+fmt(a.ret)+'</span></div></div>';
    document.getElementById("anscore").innerHTML=
      '<div class="scorehead"><span class="sk">Score</span><span class="sv">'+a.score.toFixed(1)+
      '</span><span class="sm">out of 100 &middot; the same five axes as every week, weighted for a year</span></div>'+
      '<div class="comps">'+a.components.map(function(x){
        var w=Math.max(0,Math.min(100,x.score));
        var tone=(x.score>=70?" hi":(x.score<40?" lo":""));
        return '<div class="comp'+tone+'"><div class="ck">'+x.k+'</div>'+
               '<div class="ctrack"><i style="width:'+w+'%"></i></div>'+
               '<div class="cp">'+x.pts.toFixed(1)+' / '+x.max+'</div></div>';
      }).join("")+'</div>'+
      '<p class="anmethod">Four of the five axes are the mean of what the year’s weekly cards '+
      'scored on that axis, so the annual grade is the record’s own verdicts aggregated rather '+
      'than a second rubric. Performance is the exception: a year’s return is what compounded, '+
      'not what the weeks averaged, so it is scored on the figure the curve reports from inception. '+
      'The weights differ from a weekly card — 30/25/25/10/10 against 40/25/20/10/5 — '+
      'because a week may be dominated by its return and a year may not.</p>';
    /* the year's grades as one bar, each letter sized by how often it was earned */
    var tot=a.spread.reduce(function(n,x){return n+x.n;},0)||1;
    document.getElementById("anspread").innerHTML=a.spread.map(function(x){
      return '<i style="flex:'+x.n+' 1 0;background:'+gcol(x.g)+'" title="'+x.n+' weeks graded '+x.g+'">'+
             x.g+' '+x.n+'</i>';}).join("");
    document.getElementById("anspreadlab").textContent=
      "Every week of the year by grade \u2014 "+tot+" cards";
    var pn=document.getElementById("anpanel");
    a.panel.forEach(function(p){
      var el=document.createElement("div"); el.className="stat";
      el.innerHTML='<div class="k">'+p.k+'</div><div class="v">'+p.v+'</div><div class="m">'+p.m+'</div>';
      pn.appendChild(el);
    });
    var nt=document.getElementById("annote");
    if(a.note){ nt.innerHTML='<b>Assessment:</b> '+a.note.split("\n\n").join('</p><p class="rc-note">'); }
    else { nt.remove(); }
    sec.hidden=false;
  })();

  (function(){
    var reports=DATA.reports; if(!reports||!reports.length) return;
    var head=document.getElementById("rchead"), dl=document.getElementById("dials"),
        note=document.getElementById("rcnote"), strip=document.getElementById("hist");
    function gcol(g){var t=g.charAt(0);return (t==="A")?"var(--up)":(t==="B")?"var(--accent)":(t==="C")?"var(--warn)":"var(--down)";}
    function card(rc){
      var c=gcol(rc.grade);
      head.innerHTML='<div class="grade" style="background:'+c+';box-shadow:0 0 26px -6px '+c+'">'+rc.grade+'</div>'+
        '<div><div class="wk">'+rc.weekLabel+'</div>'+
        '<div class="wk">Return this week <span class="wkret '+cls(rc.weekRet)+'">'+fmt(rc.weekRet)+'</span></div>'+
        /* The insurance pair. Written is the premium charged the day the contract
           was sold - never negative, so no sign and no colour. Earned is what the
           option leg actually kept once it was managed to its end, which can go
           either way, so it takes the sign and the colour. */
        (rc.writtenYield==null?"":
          '<div class="wk">Written yield <span class="wkret">'+rc.writtenYield.toFixed(2)+
          '%</span> of net asset value</div>')+
        (rc.earnedYield==null?"":
          '<div class="wk">Earned yield <span class="wkret '+cls(rc.earnedYield)+'">'+
          fmt(rc.earnedYield)+'</span> of net asset value</div>')+
        (rc.recon?'<div class="rbadge">Reconstructed · not graded live</div>':'')+'</div>';
      /* Position size keeps the gauge. Cash and the sleeve become one-line facts:
         both have printed the same answer for weeks, and the weighted score
         below already carries each of them as a component, so a second
         full-size dial saying "still under the floor" is furniture. */
      dl.innerHTML=""; dl.className="dials lead";
      var RXD=/^Dial \d+ · /;
      var DT={pass:"Pass",warn:"Watch",fail:"Breach"},
          DC={pass:"var(--up)",warn:"var(--warn)",fail:"var(--down)"};
      var lead=rc.dials[0], rest=rc.dials.slice(1);
      if(lead){
        var el=document.createElement("div"); el.className="dial "+lead.state;
        el.innerHTML='<div class="dk">'+lead.key.replace(RXD,"")+'</div><div><span class="state '+lead.state+'">'+
          (DT[lead.state]||lead.state)+'</span></div><div class="dv">'+lead.value+'</div>'+
          '<div class="rule">'+lead.rule+'</div>';
        dl.appendChild(el);
      }
      var mini=document.getElementById("dmini");
      if(!mini){ mini=document.createElement("div"); mini.id="dmini"; mini.className="dmini";
        dl.parentNode.insertBefore(mini,dl.nextSibling); }
      mini.innerHTML=rest.map(function(d){
        return '<div><div class="mk">'+d.key.replace(RXD,"")+'</div>'+
          '<div class="mv"><i style="background:'+DC[d.state]+'"></i>'+d.value+'</div>'+
          '<div class="mr">'+d.rule+'</div></div>';
      }).join("");
      mini.style.display=rest.length?"":"none";
      var sc=document.getElementById("rcscore");
      sc.innerHTML = rc.components ?
        '<div class="scorehead"><span class="sk">Score</span><span class="sv">'+rc.score.toFixed(1)+
        '</span><span class="sm">out of 100 · weighted</span></div><div class="comps">'+
        rc.components.map(function(c){
          var w=Math.max(0,Math.min(100,c.score));
          var tone=(c.score>=70?" hi":(c.score<40?" lo":""));
          return '<div class="comp'+tone+'"><div class="ck">'+c.k+'</div>'+
                 '<div class="ctrack"><i style="width:'+w+'%"></i></div>'+
                 '<div class="cp">'+c.pts.toFixed(1)+' / '+c.max+'</div></div>';
        }).join("")+'</div>' : "";
      var lists=document.getElementById("rclists");
      var L=[["wins","What worked","good"],["watch","What to watch","bad"],["next","Next week","todo"]];
      var any=L.some(function(x){return (rc[x[0]]||[]).length;});
      lists.innerHTML = any ? L.map(function(x){
        var items=rc[x[0]]||[];
        if(!items.length) return "";
        return '<div class="rclist '+x[2]+'"><h4>'+x[1]+'</h4><ul>'+
               items.map(function(i){return "<li>"+i+"</li>";}).join("")+'</ul></div>';
      }).join("") : "";
      note.innerHTML='<b>Assessment:</b> '+rc.note+
        (rc.recon?'<div class="rbasis">Rebuilt after the fact from the executed trade record and weekly closing prices, not written that Friday. '+
        'Position size is measured; the cash line is inferred from how much of net asset value the equity book took up, '+
        'so it is stated as a bound rather than a figure. Where stock alone exceeded net asset value, the book was on margin '+
        'and the floor was breached beyond doubt.</div>':'');
    }
    /* The strip holds the last month. Fifty-nine chips was an archive wearing a
       navigator's clothes - nobody reads chip 23. The heat map below is the
       full-history index and drives this card directly; when it opens a week
       older than the window, that week is prepended so the selection is
       always visible. */
    var WINDOW=4;
    function chips(active){
      strip.innerHTML="";
      var idx=[], from=Math.max(0,reports.length-WINDOW);
      for(var k=from;k<reports.length;k++) idx.push(k);
      if(idx.indexOf(active)<0) idx.unshift(active);
      idx.forEach(function(i){
        var x=reports[i];
        var b=document.createElement("button"); b.type="button"; b.className="gcard"+(i===active?" active":"");
        b.setAttribute("aria-label",x.weekLabel+", grade "+x.grade);
        b.className+=(x.recon?" recon":"");
        b.innerHTML='<div class="gw">'+x.w+'</div><div class="gg" style="color:'+gcol(x.grade)+'">'+x.grade+'</div>'+
          '<div class="gr '+cls(x.weekRet)+'">'+fmt(x.weekRet)+'</div>'+
          (x.now?'<div class="gnow">now</div>':(x.recon?'<div class="grecon">rebuilt</div>':''));
        b.addEventListener("click",function(){ pick(i); });
        strip.appendChild(b);
      });
      return idx.indexOf(active);
    }
    function pick(i,scroll){ var at=chips(i); card(reports[i]);
      var el=strip.children[at];
      if(el&&scroll!==false) el.scrollIntoView({block:"nearest",inline:"center"}); }
    window.__pickWeek=function(i){ if(reports[i]) pick(i); };
    var def=0; reports.forEach(function(x,i){ if(x.now) def=i; });
    pick(def);
  })();

  (function(){
    var c=DATA.career; if(!c) return;
    document.getElementById("careersub").textContent=
      "Realized record since inception ("+c.sinceLabel+") — every closing execution, deduplicated, wins and losses alike. "+
      "Filed with the weekly after-action. Figures through "+c.asOfLabel+".";
    var st=document.getElementById("careerstats");
    c.headline.forEach(function(s){
      var d=document.createElement("div"); d.className="stat";
      d.innerHTML='<div class="k">'+s.k+'</div><div class="v">'+s.v+'</div><div class="m">'+s.m+'</div>';
      st.appendChild(d);
    });
    var TONE={up:"pass",warn:"warn",down:"fail"};
    var bk=document.getElementById("careerbuckets");
    c.buckets.forEach(function(b){
      var el=document.createElement("div"); el.className="dial "+(TONE[b.tone]||"");
      el.innerHTML='<div class="dk">'+b.name+'</div>'+
        '<div class="dv">'+b.win.toFixed(0)+'% win · '+b.pf.toFixed(2)+' PF</div>'+
        '<div class="rule">'+b.closes.toLocaleString("en-US")+' closes — '+b.note+'</div>';
      bk.appendChild(el);
    });
    var ul=document.getElementById("careerinsights");
    c.insights.forEach(function(x){
      var li=document.createElement("li"); li.textContent=x; ul.appendChild(li);
    });
    document.getElementById("careermeth").innerHTML=
      '<b>Method:</b> Counted per realized closing execution across the full account history, brokerage-reported. '+
      'Written yield is the exception: it counts the <em>sale</em>, not the close, because premium is charged the day a contract is sold. Earned yield is the same premium once the contract has been managed to its end — bought back, expired or assigned — so the gap between the two is what management cost — mostly rolls, since a call counts as newly written every time it is rewritten while only the net is ever earned. A name called away gives its option leg back here at zero and books the gain on the share leg instead, which is the wheel working, not the engine failing. '+
      'Dollar figures are withheld by design — rates, ratios, and counts only.';
  })();

  (function(){
    var wrap=document.getElementById("bars");
    var max=Math.max.apply(null,DATA.positions.map(function(p){return p.w;}));
    DATA.positions.forEach(function(p){
      var col=p.s==="wheel"?"var(--accent)":p.s==="dir"?"var(--slate)":"var(--faint)";
      var row=document.createElement("div"); row.className="bar";
      row.innerHTML='<div class="name">'+p.t+'</div><div class="track"><div class="fill" data-w="'+(p.w/max)+'" style="background:'+col+'"></div></div><div class="pct">'+p.w.toFixed(1)+'%</div>';
      wrap.appendChild(row);
    });
    window.__animBars=function(){
      Array.prototype.forEach.call(wrap.querySelectorAll(".fill"),function(f){
        f.style.transform="scaleX(0)";
        requestAnimationFrame(function(){requestAnimationFrame(function(){f.style.transform="scaleX("+f.getAttribute("data-w")+")";});});
      });
    };
    window.__animBars();
  })();

  (function(){
    var R=DATA.record; if(!R) return;
    function tiles(id,arr){
      var el=document.getElementById(id); if(!el) return;
      arr.forEach(function(x){
        var v=document.createElement("div"); v.className="stat";
        var c = x.v.charAt(0)==="+" ? "pos" : (x.v.charAt(0)==="−"||x.v.charAt(0)==="-") ? "neg" : "";
        v.innerHTML='<div class="k">'+x.k+'</div><div class="v '+c+'">'+x.v+'</div><div class="m">'+x.m+'</div>';
        el.appendChild(v);
      });
    }
    tiles("accolades",R.accolades); tiles("failures",R.failures); tiles("disc",R.discipline);
    function trows(id,arr){
      var tb=document.getElementById(id); if(!tb) return;
      arr.forEach(function(x){
        var tr=document.createElement("tr");
        tr.innerHTML='<td class="tk">'+x.t+'</td><td>'+x.d+'</td><td>'+x.s+'</td>'+
          '<td class="num r '+cls(parseFloat(x.v))+'">'+x.v+'</td>';
        tb.appendChild(tr);
      });
    }
    function tog(host,labels,pick){
      var h=document.getElementById(host); if(!h) return;
      labels.forEach(function(L,i){
        var b=document.createElement("button"); b.type="button";
        b.className="tlv"+(i===0?" active":""); b.textContent=L;
        b.setAttribute("aria-pressed", i===0?"true":"false");
        b.addEventListener("click",function(){
          [].forEach.call(h.children,function(c){
            c.classList.remove("active"); c.setAttribute("aria-pressed","false"); });
          b.classList.add("active"); b.setAttribute("aria-pressed","true"); pick(i);
        });
        h.appendChild(b);
      });
      pick(0);
    }
    tog("xtog",["Best closes","Worst closes"],function(i){
      var tb=document.getElementById("xtbl"); tb.innerHTML="";
      trows("xtbl", i ? R.losses : R.wins);
    });
    function nrows(id,arr){
      var tb=document.getElementById(id); if(!tb) return;
      arr.forEach(function(x){
        var pf = (x.pf===null||x.pf>50) ? "—" : x.pf.toFixed(2);
        var tr=document.createElement("tr");
        tr.innerHTML='<td class="tk">'+x.t+'</td><td class="num r">'+x.closes+'</td>'+
          '<td class="num r">'+x.win+'%</td><td class="num r">'+pf+'</td>'+
          '<td class="num r pos">'+x.g.toFixed(1)+'%</td><td class="num r neg">'+x.l.toFixed(1)+'%</td>';
        tb.appendChild(tr);
      });
    }
    tog("ntog",["Securities","Event contracts"],function(i){
      var tb=document.getElementById("ntbl"); tb.innerHTML="";
      document.getElementById("nth0").textContent=i?"Contract":"Name";
      nrows("ntbl", i ? R.events : R.names);
    });
    var ul=document.getElementById("recnotes");
    if(ul) R.notes.forEach(function(t){ var li=document.createElement("li"); li.textContent=t; ul.appendChild(li); });
  })();

  /* The engine's lifetime pair, and the cost of one habit. Both were buried in
     prose on individual cards; neither is legible until it is totalled. */
  (function(){
    var Y=DATA.yieldctr; if(!Y) return;
    document.getElementById("yctitle").textContent=Y.title;
    var host=document.getElementById("yieldctr");
    [["Premium charged",Y.written.toFixed(1)+"%","Of net asset value, each contract measured on the day it was sold"],
     ["Premium kept",(Y.earned>=0?"+":"\u2212")+Math.abs(Y.earned).toFixed(1)+"%","What the option legs held once managed to their end"],
     ["Share of it kept",Y.kept.toFixed(0)+"%","Earned against charged — the rest went back out in management"]
    ].forEach(function(s){
      var d=document.createElement("div"); d.className="stat";
      d.innerHTML='<div class="k">'+s[0]+'</div><div class="v">'+s[1]+'</div><div class="m">'+s[2]+'</div>';
      host.appendChild(d);
    });
    document.getElementById("ycnote").innerHTML='<b>Method:</b> '+Y.note;
  })();

  (function(){
    var C=DATA.rulecost; if(!C) return;
    document.getElementById("rctitle").textContent=C.title;
    document.getElementById("rclede").textContent=C.lede;
    var host=document.getElementById("rulecost");
    C.tiles.forEach(function(s){
      var neg=s.v.charAt(0)==="\u2212";
      var d=document.createElement("div"); d.className="stat";
      d.innerHTML='<div class="k">'+s.k+'</div><div class="v'+(neg?" neg":"")+'">'+s.v+
        '</div><div class="m">'+s.m+'</div>';
      host.appendChild(d);
    });
    document.getElementById("rccaveat").innerHTML='<b>Caveat:</b> '+C.caveat;
  })();

  (function(){
    var T=DATA.theses; if(!T||!T.rows) return;
    var sec=document.getElementById("thesissec"), host=document.getElementById("theses");
    document.getElementById("thesisnote").textContent=T.note;
    var n=0;
    DATA.positions.forEach(function(p){
      var r=T.rows[p.t]; if(!r) return;
      n++;
      var el=document.createElement("div"); el.className="th";
      el.innerHTML='<div class="tht"><span class="thk">'+p.t+'</span><span class="thr">'+r.role+'</span></div>'+
        '<p class="thc">'+r.case+'</p>'+
        '<dl><dt>Weight</dt><dd>'+p.w.toFixed(1)+'% of net asset value</dd>'+
        '<dt>Carry</dt><dd class="carry">'+r.carry+'</dd>'+
        '<dt>Exit</dt><dd>'+r.exit+'</dd></dl>';
      host.appendChild(el);
    });
    if(n) sec.hidden=false;
  })();

  (function(){
    var tb=document.getElementById("ledger");
    var CHIP={wheel:'<span class="chip wheel">Wheel</span>',dir:'<span class="chip dir">Outright</span>',cash:'<span class="chip">Cash</span>',event:'<span class="chip">Event</span>'};
    DATA.positions.forEach(function(p){
      var ret=(p.r===null)?'<td class="num r" style="color:var(--faint)">—</td>':'<td class="num r '+cls(p.r)+'">'+fmt(p.r)+'</td>';
      var tr=document.createElement("tr");
      tr.innerHTML='<td class="tk">'+p.t+'</td><td>'+(CHIP[p.s]||'')+'</td><td class="num r">'+p.w.toFixed(1)+'%</td>'+ret;
      tb.appendChild(tr);
    });
  })();

  (function(){
    var c=DATA.constraints; if(!c) return;
    document.getElementById("con-title").textContent=c.title;
    document.getElementById("con").innerHTML=
      '<div class="box ok"><h4>Permitted</h4><ul>'+c.permitted.map(function(x){return "<li>"+x+"</li>";}).join("")+'</ul></div>'+
      '<div class="box no"><h4>Restricted by broker</h4><ul>'+c.restricted.map(function(x){return "<li>"+x+"</li>";}).join("")+'</ul></div>';
    document.getElementById("connote").innerHTML='<b>Note:</b> '+c.note;
  })();

  (function(){
    function blocks(el, arr){
      if(!el||!arr) return;
      arr.forEach(function(b){
        var s=document.createElement("section"), h="";
        if(b.eyebrow) h+='<p class="eyebrow">'+b.eyebrow+'</p>';
        if(b.h) h+='<h2>'+b.h+'</h2>';
        if(b.p) b.p.forEach(function(x){ h+='<p class="prose">'+x+'</p>'; });
        if(b.ul) h+='<ul class="proselist">'+b.ul.map(function(x){return "<li>"+x+"</li>";}).join("")+'</ul>';
        s.innerHTML=h; el.appendChild(s);
      });
    }
    blocks(document.getElementById("booksummary"), DATA.book);
    var pg=DATA.pages||{};
    blocks(document.getElementById("panel-concepts"), pg.concepts);
    blocks(document.getElementById("page-discipline-inline"), pg.discipline);
    blocks(document.getElementById("story-blocks"), pg.story);
  })();

  /* Lead with the grade. The return tiles are what every finance page opens
     with; the grade is the thing nobody else publishes weekly, and it was
     sitting below the fold on a second tab. */
  (function(){
    var host=document.getElementById("leadgrade"), R=DATA.reports;
    if(!host||!R||!R.length) return;
    var rc=null; R.forEach(function(x){ if(x.now) rc=x; });
    if(!rc) rc=R[R.length-1];
    var tc=rc.grade.charAt(0);
    var c=(tc==="A")?"var(--up)":(tc==="B")?"var(--accent)":(tc==="C")?"var(--warn)":"var(--down)";
    var lead=(rc.dials||[])[0];
    host.className="leadplate";
    host.innerHTML='<div class="lg" style="background:'+c+';box-shadow:0 0 30px -8px '+c+'">'+rc.grade+'</div>'+
      '<div><div class="lk">'+rc.weekLabel+'</div>'+
      '<div class="lh">'+(rc.score!=null?rc.score.toFixed(1)+' out of 100':'Graded')+'</div>'+
      '<div class="lr">Return this week <b class="'+cls(rc.weekRet)+'">'+fmt(rc.weekRet)+'</b>'+
      (lead?' · '+lead.key.replace(/^Dial \d+ · /,"")+' <b>'+lead.value+'</b>':'')+'</div></div>'+
      '<button type="button" class="lgo">Read the after-action \u2192</button>';
    host.querySelector(".lgo").addEventListener("click",function(){
      var tab=document.querySelector('.tab[data-panel="record"]');
      if(tab){ tab.click(); var s=document.getElementById("rchead");
        if(s) s.scrollIntoView({block:"center",behavior:"smooth"}); }
    });
  })();

  var ALLD0=DATA.curve.dates;
  var ALLC=DATA.curve.cps, ALLD=DATA.curve.dates, cv=document.getElementById("curve"), ctx=cv.getContext("2d");
  var reduce=window.matchMedia("(prefers-reduced-motion:reduce)").matches;
  var marksEl=document.getElementById("marks"), subEl=document.getElementById("curvesub");
  /* The benchmark is stored as a map of dated closes, not a parallel array, so
     a refresh that extends the curve cannot silently knock it out of step -
     add the week's Friday SPY close under its date and it lines up again.
     Dates with no close stay null and the line simply spans them. */
  var BENCH=DATA.curve.bench||{};
  var ALLB=ALLD0.map(function(ds){ return (BENCH[ds]==null)?null:BENCH[ds]; });
  var vals=[], D=[], yMin=0, yMax=0, hoverIdx=-1, curGran="month";
  var bvals=[], showBench=false;
  var PADL=8,PADR=44,PADT=14,PADB=22, tip=document.getElementById("ctip");
  function ticks(){
    var o=[];
    if(curGran==="day"){
      for(var i=0;i<D.length;i++){o.push({i:i,label:MONTHS[parseInt(D[i].slice(4,6),10)-1]+" "+parseInt(D[i].slice(6,8),10)});}
      return o;
    }
    var seen={};
    for(var j=0;j<D.length;j++){var yy=D[j].slice(2,4),mm=D[j].slice(4,6),m=parseInt(mm,10),k=yy+mm;
      if(!seen[k]){seen[k]=1;o.push({i:j,label:MONTHS[m-1]+(m===1?" '"+yy:"")});}}
    return o;
  }
  function draw(p){
    var dpr=window.devicePixelRatio||1, W=cv.clientWidth, H=cv.clientHeight;
    cv.width=W*dpr; cv.height=H*dpr; ctx.setTransform(dpr,0,0,dpr,0,0); ctx.clearRect(0,0,W,H);
    var padL=PADL,padR=PADR,padT=PADT,padB=PADB, n=vals.length;
    var mut=css("--muted"),grid=css("--grid"),acc=css("--accent"),dn=css("--down");
    var X=function(i){return padL+(n<2?0.5:i/(n-1))*(W-padL-padR);};
    var Y=function(v){return padT+(1-(v-yMin)/(yMax-yMin))*(H-padT-padB);};
    ctx.font="11px "+css("--mono"); ctx.textBaseline="middle";
    var step=(yMax-yMin)/4;
    for(var g=yMin; g<=yMax+0.001; g+=step){
      var y=Y(g); ctx.strokeStyle=grid; ctx.lineWidth=1;
      ctx.beginPath(); ctx.moveTo(padL,y); ctx.lineTo(W-padR,y); ctx.stroke();
      ctx.fillStyle=mut; ctx.textAlign="left"; ctx.fillText((g>0?"+":"")+Math.round(g)+"%", W-padR+7, y);
    }
    var z0=Y(0); ctx.strokeStyle=mut; ctx.lineWidth=1.25; ctx.beginPath(); ctx.moveTo(padL,z0); ctx.lineTo(W-padR,z0); ctx.stroke();
    ctx.textAlign="left"; ctx.textBaseline="middle"; ctx.fillStyle=mut; ctx.fillText("0%", W-padR+7, z0);
    ctx.textAlign="center"; ctx.textBaseline="alphabetic"; ctx.fillStyle=mut;
    var tk=ticks(), prevR=-1e9;
    for(var ti=0;ti<tk.length;ti++){
      var tx=X(tk[ti].i), tw=ctx.measureText(tk[ti].label).width,
          al=(ti===0)?"left":(ti===tk.length-1?"right":"center"),
          le=(al==="left")?tx:(al==="right")?tx-tw:tx-tw/2;
      if(le>=prevR+8){ ctx.textAlign=al; ctx.fillText(tk[ti].label, tx, H-5); prevR=le+tw; }
    }
    /* The benchmark first, underneath, so the book's own line reads on top of
       it. Weekly closes, so it is drawn only where the axis is monthly - at
       day granularity a weekly series would be a flat lie. */
    if(showBench){
      var bl=Math.max(1,Math.floor(n*p)), started=false;
      ctx.beginPath(); ctx.setLineDash([5,4]);
      for(var bi=0;bi<bl;bi++){
        if(bvals[bi]==null) continue;
        var bx=X(bi), by=Y(bvals[bi]);
        started?ctx.lineTo(bx,by):ctx.moveTo(bx,by); started=true;
      }
      ctx.strokeStyle=css("--compare"); ctx.lineWidth=1.5; ctx.stroke(); ctx.setLineDash([]);
    }
    var last=Math.max(1,Math.floor(n*p)), zeroY=Y(0);
    var grad=ctx.createLinearGradient(0,padT,0,H-padB); grad.addColorStop(0,acc+"33"); grad.addColorStop(1,acc+"05");
    ctx.beginPath(); ctx.moveTo(X(0),zeroY);
    for(var i=0;i<last;i++){ctx.lineTo(X(i),Y(vals[i]));}
    ctx.lineTo(X(last-1),zeroY); ctx.closePath(); ctx.fillStyle=grad; ctx.fill();
    ctx.beginPath();
    for(var j=0;j<last;j++){var xx=X(j),yy=Y(vals[j]); j?ctx.lineTo(xx,yy):ctx.moveTo(xx,yy);}
    ctx.strokeStyle=acc; ctx.lineWidth=2; ctx.lineJoin="round"; ctx.stroke();
    if(p>=1){var ex=X(n-1),ey=Y(vals[n-1]); ctx.beginPath(); ctx.arc(ex,ey,4,0,Math.PI*2); ctx.fillStyle=css("--bg"); ctx.fill(); ctx.lineWidth=2; ctx.strokeStyle=dn; ctx.stroke();}
    if(hoverIdx>=0 && hoverIdx<n){
      var hx=X(hoverIdx), hy=Y(vals[hoverIdx]);
      ctx.setLineDash([3,3]); ctx.strokeStyle=css("--faint"); ctx.lineWidth=1;
      ctx.beginPath(); ctx.moveTo(hx,padT); ctx.lineTo(hx,H-padB); ctx.stroke(); ctx.setLineDash([]);
      ctx.beginPath(); ctx.arc(hx,hy,4.5,0,Math.PI*2); ctx.fillStyle=acc; ctx.fill();
      ctx.lineWidth=1.5; ctx.strokeStyle=css("--bg"); ctx.stroke();
    }
  }
  var start=null,DUR=850;
  function anim(ts){if(start===null)start=ts;var p=Math.min(1,(ts-start)/DUR);draw(p);if(p<1)requestAnimationFrame(anim);}
  function render(){ start=null; if(reduce){draw(1);}else{requestAnimationFrame(anim);} }
  window.__drawCurve=function(){render();};
  function setView(v){
    hoverIdx=-1; if(tip){tip.style.display="none";}
    curGran=v.gran||"month";
    var base=ALLC[v.startIdx];
    D=ALLD.slice(v.startIdx);
    vals=ALLC.slice(v.startIdx).map(function(c){return ((1+c)/(1+base)-1)*100;});
    var lo=Math.min.apply(null,vals), hi=Math.max.apply(null,vals);
    /* SPY over the same window, rebased off the last weekly close at or before
       the window opens. */
    bvals=[]; var bfin=null;
    if(ALLB.length){
      /* Nearest weekly close to the window edge, looking both ways. The book's
         line is rebased exactly at startIdx; taking only the close before it
         handed SPY up to four sessions of head start on every view whose start
         is not a Friday, which is most of them. */
      var base0=-1, k, back=-1, fwd=-1;
      for(k=v.startIdx;k>=0;k--){ if(ALLB[k]!=null){ back=k; break; } }
      for(k=v.startIdx;k<ALLB.length;k++){ if(ALLB[k]!=null){ fwd=k; break; } }
      if(back<0) base0=fwd;
      else if(fwd<0) base0=back;
      else base0=((v.startIdx-back)<=(fwd-v.startIdx))?back:fwd;
      if(base0>=0){
        var b0=ALLB[base0];
        for(k=v.startIdx;k<ALLB.length;k++){
          bvals.push(ALLB[k]==null?null:(ALLB[k]/b0-1)*100);
        }
        bvals.forEach(function(x){ if(x!=null) bfin=x; });
      }
    }
    var marks=bvals.filter(function(x){return x!=null;}).length;
    showBench=(curGran!=="day") && marks>=3;
    if(showBench){
      bvals.forEach(function(x){ if(x==null) return;
        if(x<lo) lo=x; if(x>hi) hi=x; });
    }
    yMin=Math.floor((lo-2)/5)*5; yMax=Math.ceil((hi+2)/5)*5; if(yMin===yMax){yMin-=5;yMax+=5;}
    marksEl.innerHTML='<span><i class="swatch" style="background:var(--up)"></i>Peak <b>'+fmt(Math.max.apply(null,vals))+'</b></span>'+
      '<span><i class="swatch" style="background:var(--down)"></i>Trough <b>'+fmt(Math.min.apply(null,vals))+'</b></span>'+
      '<span><i class="swatch" style="background:var(--accent)"></i>Current <b>'+fmt(vals[vals.length-1])+'</b></span>'+
      (showBench&&bfin!=null?'<span><i class="swatch" style="background:var(--compare)"></i>'+
        (DATA.curve.benchLabel||"SPY")+', same window <b>'+fmt(bfin)+'</b></span>':'');
    if(subEl){ subEl.textContent="Time-weighted · "+v.sub; }
    render();
  }
  (function(){
    function idxFrom(th){for(var i=0;i<ALLD.length;i++){if(parseInt(ALLD[i],10)>=th)return i;}return ALLD.length-1;}
    function mBack(n){var d=ALLD[ALLD.length-1],y=parseInt(d.slice(0,4),10),m=parseInt(d.slice(4,6),10)-n;while(m<1){m+=12;y-=1;}return y*10000+m*100+1;}
    function dBack(n){var d=ALLD[ALLD.length-1],dt=new Date(parseInt(d.slice(0,4),10),parseInt(d.slice(4,6),10)-1,parseInt(d.slice(6,8),10));dt.setDate(dt.getDate()-n);return dt.getFullYear()*10000+(dt.getMonth()+1)*100+dt.getDate();}
    var VIEWS=[
      {label:"Inception",startIdx:0,sub:"Since inception, Oct 2025"},
      {label:"1Y",startIdx:idxFrom(mBack(12)),sub:"Trailing 12 months"},
      {label:"YTD",startIdx:idxFrom(20260101),sub:"Year to date, 2026"},
      {label:"6M",startIdx:idxFrom(mBack(6)),sub:"Trailing 6 months"},
      {label:"3M",startIdx:idxFrom(mBack(3)),sub:"Trailing 3 months"},
      {label:"1M",startIdx:idxFrom(mBack(1)),sub:"Trailing month",gran:"day"},
      {label:"45D",startIdx:idxFrom(dBack(45)),sub:"Trailing 45 days",gran:"day"},
      {label:"21D",startIdx:idxFrom(dBack(21)),sub:"Trailing 21 days",gran:"day"},
      {label:"7D",startIdx:idxFrom(dBack(7)),sub:"Trailing 7 days",gran:"day"},
      {label:"1D",startIdx:Math.max(0,ALLD.length-2),sub:"Latest trading day",gran:"day"}
    ];
    var host=document.getElementById("tlviews");
    VIEWS.forEach(function(v,i){
      var b=document.createElement("button"); b.type="button"; b.className="tlv"+(i===0?" active":""); b.textContent=v.label;
      b.addEventListener("click",function(){
        Array.prototype.forEach.call(host.children,function(c){c.classList.remove("active");});
        b.classList.add("active"); setView(v);
      });
      host.appendChild(b);
    });
    setView(VIEWS[0]);
  })();
  function fmtDate(s){return MONTHS[parseInt(s.slice(4,6),10)-1]+" "+parseInt(s.slice(6,8),10)+" '"+s.slice(2,4);}
  function tipAt(idx){
    var W=cv.clientWidth,H=cv.clientHeight,n=vals.length,plotW=W-PADL-PADR;
    var x=PADL+(n<2?0.5:idx/(n-1))*plotW, y=PADT+(1-(vals[idx]-yMin)/(yMax-yMin))*(H-PADT-PADB);
    tip.innerHTML='<span class="tdate">'+fmtDate(D[idx])+'</span><span class="tval '+cls(vals[idx])+'">'+fmt(vals[idx])+'</span>';
    tip.style.display="block"; tip.style.left=(cv.offsetLeft+x)+"px"; tip.style.top=(cv.offsetTop+y-12)+"px";
  }
  if(tip){
    cv.addEventListener("mousemove",function(e){
      var n=vals.length; if(!n) return;
      var plotW=cv.clientWidth-PADL-PADR;
      var idx=(n<2)?n-1:Math.round(((e.offsetX-PADL)/plotW)*(n-1));
      idx=Math.max(0,Math.min(n-1,idx));
      hoverIdx=idx; draw(1); tipAt(idx);
    });
    cv.addEventListener("mouseleave",function(){ hoverIdx=-1; draw(1); tip.style.display="none"; });
  }
  var rt; window.addEventListener("resize",function(){clearTimeout(rt);rt=setTimeout(function(){draw(1);},120);});
  new MutationObserver(function(){draw(1);}).observe(document.documentElement,{attributes:true,attributeFilter:["data-theme"]});
  if(window.matchMedia){window.matchMedia("(prefers-color-scheme:dark)").addEventListener("change",function(){draw(1);});}

  (function(){
    var tabs=Array.prototype.slice.call(document.querySelectorAll(".tab"));

  /* ---------------- The Dispatch ----------------
     Built with textContent throughout: the articles are prose, never markup. */
  (function(){
    var root=document.getElementById("panel-dispatch"); if(!root||!DISPATCH) return;
    function el(tag,cls,text){ var e=document.createElement(tag); if(cls) e.className=cls; if(text!=null) e.textContent=text; return e; }
    var dd=DISPATCH.disclosure, s=el("section","disclose");
    s.appendChild(el("p","eyebrow","Read this first"));
    s.appendChild(el("h2",null,dd.h));
    dd.p.forEach(function(x){ s.appendChild(el("p","prose",x)); });
    root.appendChild(s);
    var arts=DISPATCH.articles||[];
    var ix=el("section"), ul=el("ul","dx-index");
    ix.appendChild(el("p","eyebrow",DISPATCH.title+" · "+arts.length+" articles"));
    arts.forEach(function(a){
      var li=el("li"), link=el("a",null,a.h); link.href="#dx-"+a.id;
      link.appendChild(el("span",null,a.kicker)); li.appendChild(link); ul.appendChild(li);
    });
    ix.appendChild(ul); root.appendChild(ix);
    arts.forEach(function(a){
      var sec=el("section","dx-art"); sec.id="dx-"+a.id;
      sec.appendChild(el("p","eyebrow",a.kicker));
      sec.appendChild(el("h2",null,a.h));
      sec.appendChild(el("p","dx-dek",a.dek));
      sec.appendChild(el("p","dx-by","Written by Claude, an AI model, at the operator's prompt · derived from the operator's own record"));
      a.p.forEach(function(x){ sec.appendChild(el("p","prose",x)); });
      var src=el("div","dx-src"), sl=el("ul","proselist");
      src.appendChild(el("h3",null,"Drawn from"));
      a.sources.forEach(function(x){ sl.appendChild(el("li",null,x)); });
      src.appendChild(sl); sec.appendChild(src); root.appendChild(sec);
    });
  })();

  /* ---------------- Ideation: concept switcher ---------------- */
  (function(){
    var nav=document.getElementById("cnav"); if(!nav) return;
    /* the tape: a second, inert copy of the keycaps rides behind the first so the loop never shows a seam */
    var track=document.getElementById("ctrack");
    [].slice.call(track.querySelectorAll(".cbtn")).forEach(function(b){
      var d=b.cloneNode(true);
      d.classList.add("dup"); d.setAttribute("aria-hidden","true"); d.setAttribute("tabindex","-1");
      track.appendChild(d);
    });
    /* a thumb holds the tape still long enough to land the tap */
    var hold;
    nav.addEventListener("touchstart",function(){ clearTimeout(hold); nav.classList.add("hold"); },{passive:true});
    nav.addEventListener("touchend",function(){
      clearTimeout(hold); hold=setTimeout(function(){ nav.classList.remove("hold"); },2600);
    },{passive:true});
    var btns=[].slice.call(nav.querySelectorAll(".cbtn"));
    btns.forEach(function(b){
      b.addEventListener("click",function(){
        var c=b.getAttribute("data-c");
        btns.forEach(function(x){x.classList.toggle("on",x.getAttribute("data-c")===c);});
        ["riskmgmt","riskfinal","starbucks","analytics","insops","market"].forEach(function(k){
          var el=document.getElementById("con-"+k);
          if(el) el.classList.toggle("active",k===c);
        });
      });
    });
  })();

    var ids=["book","record","ideation","story","dispatch"];
    var panels={}; ids.forEach(function(id){panels[id]=document.getElementById("panel-"+id);});
    /* The swap itself. Cheap, and safe to call at any point in the wipe. */
    function swap(id){
      tabs.forEach(function(t){t.classList.toggle("active",t.getAttribute("data-panel")===id);});
      ids.forEach(function(k){panels[k].classList.toggle("active",k===id);});
      if(id==="book" && window.__drawCurve) window.__drawCurve();
      if(id==="book" && window.__animBars) window.__animBars();
      window.scrollTo(0,0);
      if(window.__motion) window.__motion(panels[id]);
    }

    /* A hard cut. The sections of the new panel cut in on twos; the slab on
       the key rail slides. Nothing covers the frame. */
    function activate(id){ swap(id); }
    tabs.forEach(function(t){t.addEventListener("click",function(){activate(t.getAttribute("data-panel"));});});
  })();


  /* ---------------- the record as heat -------------------------------------
     46 weeks at a glance. Magnitude is scaled against the largest absolute
     week in the record, so the ramp uses its whole range instead of crushing
     everything into the middle. A dial in breach outlines the cell - the grade
     already says it, but the eye finds the clusters faster than the strip. */
  (function(){
    var host=document.getElementById("heat"); if(!host||!DATA.reports) return;
    var R=DATA.reports, max=0;
    R.forEach(function(r){ max=Math.max(max,Math.abs(r.weekRet||0)); });
    if(!max) max=1;
    function paint(v){
      var a=Math.min(1,Math.abs(v)/max)*0.82+0.10;
      return v>=0 ? "rgba(60,199,126,"+a.toFixed(3)+")" : "rgba(224,72,78,"+a.toFixed(3)+")";
    }
    R.forEach(function(r,i){
      var c=document.createElement("i");
      c.style.background=paint(r.weekRet);
      var breach=(r.dials||[]).some(function(d){return d.state==="fail";});
      if(breach) c.style.borderColor="var(--down)";
      c.title=r.weekLabel+"  "+r.grade+"  "+(r.weekRet>=0?"+":"\u2212")+
        Math.abs(r.weekRet).toFixed(2)+"%"+(breach?"  (limit breached)":"");
      c.addEventListener("click",function(){
        if(window.__pickWeek){
          window.__pickWeek(i);
          var sec=document.getElementById("hist");
          if(sec) sec.scrollIntoView({block:"nearest",behavior:"smooth"});
        }
      });
      host.appendChild(c);
    });
    var sc=document.getElementById("heatscale");
    if(sc){
      var ramp=[-max,-max*0.5,-max*0.15,max*0.15,max*0.5,max].map(function(v){
        return '<i style="background:'+paint(v)+'"></i>'; }).join("");
      sc.innerHTML='<span>\u2212'+max.toFixed(1)+'%</span><span class="ramp">'+ramp+
        '</span><span>+'+max.toFixed(1)+'%</span><span style="margin-left:auto">'+
        R.length+' weeks</span>';
    }
  })();

  /* ---------------- motion: tab marker, scroll line, reveals, counters ----- */
  (function(){
    var still = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;

    /* --- boot: the nameplate is struck a key at a time --- */
    if(!still){
      var mk=document.querySelector(".mark"), tx=mk&&mk.firstChild;
      if(tx&&tx.nodeType===3){
        var frag=document.createDocumentFragment(), t=tx.nodeValue;
        for(var ci=0;ci<t.length;ci++){
          var sp=document.createElement("span"); sp.className="ch"; sp.style.setProperty("--i",ci);
          sp.textContent=t.charAt(ci); frag.appendChild(sp);
        }
        mk.replaceChild(frag,tx);
        var dot=mk.querySelector(".dot"); if(dot){ dot.classList.add("ch"); dot.style.setProperty("--i",t.length); }
      }
      setTimeout(function(){ document.documentElement.classList.add("booted"); }, 1500);
      /* a revealed section gives its clip back so nothing inside is ever trapped */
      document.addEventListener("transitionend",function(e){
        var el=e.target; if(el&&el.classList&&el.classList.contains("reveal")&&e.propertyName==="clip-path") el.classList.add("done");
      });
    }

    /* The viewport height, or 0 when it genuinely cannot be measured — which
       happens in a hidden or prerendered tab. Every caller below treats 0 as
       "show it" rather than "hide it": content being visible is the safe
       failure, an unrecoverable blank panel is not. */
    var vport=function(){
      return window.innerHeight || document.documentElement.clientHeight || 0;
    };

    /* --- the slab that sits under the active tab --- */
    var bar=document.querySelector(".tabs");
    if(bar){
      var ink=document.createElement("span");
      ink.className="tabink";
      bar.appendChild(ink);
      bar.classList.add("hasink");
      var place=function(){
        var on=bar.querySelector(".tab.active");
        if(!on){ink.style.opacity=0;return;}
        ink.style.opacity=1;
        ink.style.left=on.offsetLeft+"px";
        ink.style.width=on.offsetWidth+"px";
        ink.style.top=on.offsetTop+"px";
        ink.style.height=on.offsetHeight+"px";
      };
      window.__tabInk=place;
      place();
      window.addEventListener("resize",place);
      /* fonts landing late can shift tab widths */
      if(document.fonts&&document.fonts.ready) document.fonts.ready.then(place);
    }

    /* --- scroll position as a hairline --- */
    if(!still){
      var prog=document.createElement("div");
      prog.className="scrollprog";
      document.body.appendChild(prog);
      var tick=false;
      var upd=function(){
        var h=document.documentElement.scrollHeight-vport();
        var p=h>0?Math.min(1,Math.max(0,window.scrollY/h)):0;
        prog.style.transform="scaleX("+p+")";
        if(window.__sweep) window.__sweep();
      };
      /* Coalesce to one run per scroll burst, but never depend on a frame
         arriving: requestAnimationFrame is paused in a background tab and in
         some throttled mobile browsers, and a sweep that never runs leaves
         every .reveal section clipped for the rest of the session. The timer
         is the guarantee; the frame is just the smooth path. Whichever lands
         first does the work and the other finds the flag already cleared. */
      var run=function(){ if(!tick) return; tick=false; upd(); };
      window.addEventListener("scroll",function(){
        if(tick) return;
        tick=true;
        requestAnimationFrame(run);
        setTimeout(run,120);
      },{passive:true});
      document.addEventListener("visibilitychange",function(){
        if(!document.hidden) upd();
      });
      upd();
    }

    /* --- sections below the fold settle in as they are reached ---
       Deliberately not an IntersectionObserver: elements added to a panel that
       was display:none a moment ago can be missed, and a missed element stays
       at opacity 0. This sweep runs on every scroll frame, so a section that
       is on screen is always visible. */
    var sweep=function(){
      var vh=vport() || 1e9;   /* unmeasurable: reveal rather than hide */
      [].forEach.call(document.querySelectorAll(".reveal:not(.seen)"),function(el){
        var r=el.getBoundingClientRect();
        if(r.top < vh*0.94 && r.bottom > 0) el.classList.add("seen");
      });
    };
    window.__sweep=sweep;
    window.__reveal=function(root){
      if(still) return;
      var h=vport();
      if(!h) return;            /* cannot measure: leave every section visible */
      var host=root||document;
      [].forEach.call(host.querySelectorAll("section, .chart-card"),function(el){
        if(el.dataset.rv) return;
        var r=el.getBoundingClientRect();
        if(r.top < h*0.94) return;                  /* already on screen: leave it */
        el.dataset.rv="1";
        el.classList.add("reveal");
      });
      sweep();
    };
    /* last resort: never leave anything hidden if the page is simply left alone */
    setTimeout(function(){
      [].forEach.call(document.querySelectorAll(".reveal:not(.seen)"),function(el){
        var r=el.getBoundingClientRect();
        if(r.top < (vport()||1e9)*1.6) el.classList.add("seen");
      });
    },4000);

    /* --- count-up on the headline figures ---
       Only numbers that parse cleanly are animated, and the original text is
       written back verbatim at the end, so the figure on screen at rest is
       always exactly what was rendered. */
    var countable=function(txt){
      var m=/^([^\d\-\u2212]*)(-|\u2212)?(\d[\d,]*)(\.(\d+))?(.*)$/.exec(txt.trim());
      if(!m) return null;
      var whole=m[3].replace(/,/g,"");
      if(whole.length>9) return null;
      var dec=m[5]?m[5].length:0;
      var val=parseFloat(whole+(m[5]?"."+m[5]:""));
      if(!isFinite(val)) return null;
      return {pre:m[1]||"", neg:!!m[2], val:val, dec:dec, post:m[6]||"",
              group:m[3].indexOf(",")>-1};
    };
    var fmt=function(c,v){
      var t=v.toFixed(c.dec);
      if(c.group){
        var parts=t.split(".");
        parts[0]=parts[0].replace(/\B(?=(\d{3})+(?!\d))/g,",");
        t=parts.join(".");
      }
      return c.pre+(c.neg?"\u2212":"")+t+c.post;
    };
    window.__countUp=function(root){
      if(still) return;
      var host=root||document;
      [].forEach.call(host.querySelectorAll(".stat .v"),function(el){
        if(el.dataset.ct) return;
        var final=el.textContent;
        var c=countable(final);
        if(!c){el.dataset.ct="skip";return;}
        el.dataset.ct="1";
        var t0=null, dur=760;
        var step=function(ts){
          if(t0===null) t0=ts;
          var k=Math.min(1,(ts-t0)/dur);
          var e=1-Math.pow(1-k,3);
          el.textContent=fmt(c,c.val*e);
          if(k<1) requestAnimationFrame(step);
          else{ el.textContent=final; el.classList.add("lit"); }  /* restore the rendered string exactly, then flare */
        };
        requestAnimationFrame(step);
      });
    };

    /* --- a shadow on a table that is scrolled sideways --- */
    [].forEach.call(document.querySelectorAll(".tablewrap"),function(w){
      var f=function(){w.classList.toggle("scrolled",w.scrollLeft>2);};
      w.addEventListener("scroll",f,{passive:true});
    });

    window.__motion=function(root){
      if(window.__tabInk) window.__tabInk();
      if(window.__reveal) window.__reveal(root);
      if(window.__countUp) window.__countUp(root);
    };
    window.__motion();
  })();


  /* ---------------- desk chrome: tape, function keys, status line ---------- */
  (function(){
    var sign=function(v){return (v>=0?"+":"\u2212")+Math.abs(v).toFixed(2)+"%";};
    var cls=function(v){return v>=0?"u":"d";};

    /* --- the tape: the book itself, then the headline numbers --- */
    var track=document.getElementById("tapetrack");
    if(track){
      var bits=[];
      /* positions are {t,s,w,r}: ticker, strategy, weight %, return % */
      (DATA.positions||[]).forEach(function(p){
        if(p.r===null||p.r===undefined) return;
        bits.push("<span><b>"+p.t+"</b> <span class='"+cls(p.r)+"'>"+
          sign(p.r)+"</span> <span class='sep'>"+(p.w!=null?p.w.toFixed(1)+"%":"")+
          "</span></span>");
      });
      (DATA.returns||[]).forEach(function(r){
        bits.push("<span><b>"+String(r.k).toUpperCase().replace(/RETURN \u00b7 /,"")+
          "</b> <span class='"+cls(r.v)+"'>"+sign(r.v)+"</span></span>");
      });
      if(!bits.length){                       /* nothing to say - say nothing */
        document.getElementById("tape").style.display="none";
      } else {
        /* doubled so the -50% keyframe wraps seamlessly */
        track.innerHTML=bits.join("")+bits.join("");
      }
    }

    /* --- function rail: number the tabs and bind the digits --- */
    var tabs=[].slice.call(document.querySelectorAll(".tab"));
    tabs.forEach(function(t,i){
      if(i>8) return;
      t.insertAdjacentHTML("afterbegin","<span class='fk'>"+(i+1)+"</span>");
    });
    document.addEventListener("keydown",function(e){
      if(e.metaKey||e.ctrlKey||e.altKey) return;
      var tag=(e.target.tagName||"").toLowerCase();
      if(tag==="input"||tag==="textarea"||tag==="select") return;
      var k=parseInt(e.key,10);
      if(k>=1&&k<=tabs.length){ tabs[k-1].click(); }
    });

    /* --- status line --- */
    var sb=document.getElementById("statusbar");
    if(sb){
      var ytd=(DATA.returns&&DATA.returns[0])?DATA.returns[0].v:null;
      /* cash is a row in the ledger, not a name */
      var names=(DATA.positions||[]).filter(function(p){return p.s!=="cash";}).length;
      var cash=null, dials=(DATA.reports&&DATA.reports.length)?
        DATA.reports[DATA.reports.length-1].dials:null;
      /* dials are {key,state,value,rule} */
      if(dials) dials.forEach(function(d){
        var m=/([\d.]+)%/.exec(d.value||""); if(/cash/i.test(d.key||"")&&m) cash=m[1]+"%";});
      var row=[["session","<span class='live'>live</span>"],
               ["as of","<b>"+(DATA.asOf||"\u2014")+"</b>"],
               ["ytd","<b class='"+(ytd>=0?"live":"")+"'>"+(ytd==null?"\u2014":sign(ytd))+"</b>"],
               ["book","<b>"+names+" names</b>"]];
      if(cash) row.push(["cash","<b>"+cash+"</b>"]);
      row.push(["keys","<b>1\u20137</b>"]);
      sb.innerHTML=row.map(function(r){return "<span>"+r[0]+" "+r[1]+"</span>";}).join("");
    }
  })();
  /* ---------------- stale-page check ----------------
     Pages sends max-age=600 on index.html and cannot be told otherwise, so a
     reader can sit on a ten-minute-old copy after a refresh. version.json is
     fetched uncached and compared against the hash baked in at build time. */
  (function(){
    var BUILD="__BUILD_ID__";
    if(!window.fetch||BUILD.charAt(0)==="_") return;
    function notice(){
      var d=document.createElement("div");
      d.className="stalebar";
      d.innerHTML="A newer edition is published. <button type='button'>Reload</button>";
      d.querySelector("button").addEventListener("click",function(){
        location.replace(location.pathname+"?v="+Date.now());
      });
      document.body.appendChild(d);
    }
    fetch("version.json?t="+Date.now(),{cache:"no-store"}).then(function(r){
      return r.ok?r.json():null;
    }).then(function(j){
      if(!j||!j.build||j.build===BUILD) return;
      var k="pb-stale-"+j.build;
      try{
        if(!sessionStorage.getItem(k)){
          sessionStorage.setItem(k,"1");
          location.replace(location.pathname+"?v="+encodeURIComponent(j.build));
          return;
        }
      }catch(e){}
      notice();          /* one reload did not clear it - stop, do not loop */
    }).catch(function(){});
  })();
})();
</script></body></html>"""

# Colourway: "note" is the banknote - cream stock, engraving green, gold and
# silver metallics. "night" is the brown-black ground with the gold band.
ORNAMENTS = {
    'none': '',
    'asanoha': '<svg class="rosette" viewBox="0 0 120 120" aria-hidden="true" focusable="false"><defs><clipPath id="omclip"><circle cx="60" cy="60" r="52"/></clipPath></defs><g clip-path="url(#omclip)" class="om om-asanoha"><path d="M1.0 1.0L31.0 1.0M1.0 1.0L23.5 14.0M31.0 1.0L8.5 14.0M16.0 27.0L16.0 1.0M1.0 1.0L23.5 -12.0M31.0 1.0L8.5 -12.0M16.0 -25.0L16.0 1.0M31.0 1.0L61.0 1.0M31.0 1.0L53.5 14.0M61.0 1.0L38.5 14.0M46.0 27.0L46.0 1.0M31.0 1.0L53.5 -12.0M61.0 1.0L38.5 -12.0M46.0 -25.0L46.0 1.0M61.0 1.0L91.0 1.0M61.0 1.0L83.5 14.0M91.0 1.0L68.5 14.0M76.0 27.0L76.0 1.0M61.0 1.0L83.5 -12.0M91.0 1.0L68.5 -12.0M76.0 -25.0L76.0 1.0M91.0 1.0L121.0 1.0M91.0 1.0L113.5 14.0M121.0 1.0L98.5 14.0M106.0 27.0L106.0 1.0M91.0 1.0L113.5 -12.0M121.0 1.0L98.5 -12.0M106.0 -25.0L106.0 1.0M121.0 1.0L151.0 1.0M121.0 1.0L143.5 14.0M151.0 1.0L128.5 14.0M136.0 27.0L136.0 1.0M121.0 1.0L143.5 -12.0M151.0 1.0L128.5 -12.0M136.0 -25.0L136.0 1.0M151.0 1.0L181.0 1.0M151.0 1.0L173.5 14.0M181.0 1.0L158.5 14.0M166.0 27.0L166.0 1.0M151.0 1.0L173.5 -12.0M181.0 1.0L158.5 -12.0M166.0 -25.0L166.0 1.0M16.0 27.0L46.0 27.0M16.0 27.0L38.5 40.0M46.0 27.0L23.5 40.0M31.0 53.0L31.0 27.0M16.0 27.0L38.5 14.0M46.0 27.0L23.5 14.0M31.0 1.0L31.0 27.0M46.0 27.0L76.0 27.0M46.0 27.0L68.5 40.0M76.0 27.0L53.5 40.0M61.0 53.0L61.0 27.0M46.0 27.0L68.5 14.0M76.0 27.0L53.5 14.0M61.0 1.0L61.0 27.0M76.0 27.0L106.0 27.0M76.0 27.0L98.5 40.0M106.0 27.0L83.5 40.0M91.0 53.0L91.0 27.0M76.0 27.0L98.5 14.0M106.0 27.0L83.5 14.0M91.0 1.0L91.0 27.0M106.0 27.0L136.0 27.0M106.0 27.0L128.5 40.0M136.0 27.0L113.5 40.0M121.0 53.0L121.0 27.0M106.0 27.0L128.5 14.0M136.0 27.0L113.5 14.0M121.0 1.0L121.0 27.0M136.0 27.0L166.0 27.0M136.0 27.0L158.5 40.0M166.0 27.0L143.5 40.0M151.0 53.0L151.0 27.0M136.0 27.0L158.5 14.0M166.0 27.0L143.5 14.0M151.0 1.0L151.0 27.0M166.0 27.0L196.0 27.0M166.0 27.0L188.5 40.0M196.0 27.0L173.5 40.0M181.0 53.0L181.0 27.0M166.0 27.0L188.5 14.0M196.0 27.0L173.5 14.0M181.0 1.0L181.0 27.0M1.0 53.0L31.0 53.0M1.0 53.0L23.5 66.0M31.0 53.0L8.5 66.0M16.0 78.9L16.0 53.0M1.0 53.0L23.5 40.0M31.0 53.0L8.5 40.0M16.0 27.0L16.0 53.0M31.0 53.0L61.0 53.0M31.0 53.0L53.5 66.0M61.0 53.0L38.5 66.0M46.0 78.9L46.0 53.0M31.0 53.0L53.5 40.0M61.0 53.0L38.5 40.0M46.0 27.0L46.0 53.0M61.0 53.0L91.0 53.0M61.0 53.0L83.5 66.0M91.0 53.0L68.5 66.0M76.0 78.9L76.0 53.0M61.0 53.0L83.5 40.0M91.0 53.0L68.5 40.0M76.0 27.0L76.0 53.0M91.0 53.0L121.0 53.0M91.0 53.0L113.5 66.0M121.0 53.0L98.5 66.0M106.0 78.9L106.0 53.0M91.0 53.0L113.5 40.0M121.0 53.0L98.5 40.0M106.0 27.0L106.0 53.0M121.0 53.0L151.0 53.0M121.0 53.0L143.5 66.0M151.0 53.0L128.5 66.0M136.0 78.9L136.0 53.0M121.0 53.0L143.5 40.0M151.0 53.0L128.5 40.0M136.0 27.0L136.0 53.0M151.0 53.0L181.0 53.0M151.0 53.0L173.5 66.0M181.0 53.0L158.5 66.0M166.0 78.9L166.0 53.0M151.0 53.0L173.5 40.0M181.0 53.0L158.5 40.0M166.0 27.0L166.0 53.0M16.0 78.9L46.0 78.9M16.0 78.9L38.5 91.9M46.0 78.9L23.5 91.9M31.0 104.9L31.0 78.9M16.0 78.9L38.5 66.0M46.0 78.9L23.5 66.0M31.0 53.0L31.0 78.9M46.0 78.9L76.0 78.9M46.0 78.9L68.5 91.9M76.0 78.9L53.5 91.9M61.0 104.9L61.0 78.9M46.0 78.9L68.5 66.0M76.0 78.9L53.5 66.0M61.0 53.0L61.0 78.9M76.0 78.9L106.0 78.9M76.0 78.9L98.5 91.9M106.0 78.9L83.5 91.9M91.0 104.9L91.0 78.9M76.0 78.9L98.5 66.0M106.0 78.9L83.5 66.0M91.0 53.0L91.0 78.9M106.0 78.9L136.0 78.9M106.0 78.9L128.5 91.9M136.0 78.9L113.5 91.9M121.0 104.9L121.0 78.9M106.0 78.9L128.5 66.0M136.0 78.9L113.5 66.0M121.0 53.0L121.0 78.9M136.0 78.9L166.0 78.9M136.0 78.9L158.5 91.9M166.0 78.9L143.5 91.9M151.0 104.9L151.0 78.9M136.0 78.9L158.5 66.0M166.0 78.9L143.5 66.0M151.0 53.0L151.0 78.9M166.0 78.9L196.0 78.9M166.0 78.9L188.5 91.9M196.0 78.9L173.5 91.9M181.0 104.9L181.0 78.9M166.0 78.9L188.5 66.0M196.0 78.9L173.5 66.0M181.0 53.0L181.0 78.9M1.0 104.9L31.0 104.9M1.0 104.9L23.5 117.9M31.0 104.9L8.5 117.9M16.0 130.9L16.0 104.9M1.0 104.9L23.5 91.9M31.0 104.9L8.5 91.9M16.0 78.9L16.0 104.9M31.0 104.9L61.0 104.9M31.0 104.9L53.5 117.9M61.0 104.9L38.5 117.9M46.0 130.9L46.0 104.9M31.0 104.9L53.5 91.9M61.0 104.9L38.5 91.9M46.0 78.9L46.0 104.9M61.0 104.9L91.0 104.9M61.0 104.9L83.5 117.9M91.0 104.9L68.5 117.9M76.0 130.9L76.0 104.9M61.0 104.9L83.5 91.9M91.0 104.9L68.5 91.9M76.0 78.9L76.0 104.9M91.0 104.9L121.0 104.9M91.0 104.9L113.5 117.9M121.0 104.9L98.5 117.9M106.0 130.9L106.0 104.9M91.0 104.9L113.5 91.9M121.0 104.9L98.5 91.9M106.0 78.9L106.0 104.9M121.0 104.9L151.0 104.9M121.0 104.9L143.5 117.9M151.0 104.9L128.5 117.9M136.0 130.9L136.0 104.9M121.0 104.9L143.5 91.9M151.0 104.9L128.5 91.9M136.0 78.9L136.0 104.9M151.0 104.9L181.0 104.9M151.0 104.9L173.5 117.9M181.0 104.9L158.5 117.9M166.0 130.9L166.0 104.9M151.0 104.9L173.5 91.9M181.0 104.9L158.5 91.9M166.0 78.9L166.0 104.9M16.0 130.9L46.0 130.9M16.0 130.9L38.5 143.9M46.0 130.9L23.5 143.9M31.0 156.9L31.0 130.9M16.0 130.9L38.5 117.9M46.0 130.9L23.5 117.9M31.0 104.9L31.0 130.9M46.0 130.9L76.0 130.9M46.0 130.9L68.5 143.9M76.0 130.9L53.5 143.9M61.0 156.9L61.0 130.9M46.0 130.9L68.5 117.9M76.0 130.9L53.5 117.9M61.0 104.9L61.0 130.9M76.0 130.9L106.0 130.9M76.0 130.9L98.5 143.9M106.0 130.9L83.5 143.9M91.0 156.9L91.0 130.9M76.0 130.9L98.5 117.9M106.0 130.9L83.5 117.9M91.0 104.9L91.0 130.9M106.0 130.9L136.0 130.9M106.0 130.9L128.5 143.9M136.0 130.9L113.5 143.9M121.0 156.9L121.0 130.9M106.0 130.9L128.5 117.9M136.0 130.9L113.5 117.9M121.0 104.9L121.0 130.9M136.0 130.9L166.0 130.9M136.0 130.9L158.5 143.9M166.0 130.9L143.5 143.9M151.0 156.9L151.0 130.9M136.0 130.9L158.5 117.9M166.0 130.9L143.5 117.9M151.0 104.9L151.0 130.9M166.0 130.9L196.0 130.9M166.0 130.9L188.5 143.9M196.0 130.9L173.5 143.9M181.0 156.9L181.0 130.9M166.0 130.9L188.5 117.9M196.0 130.9L173.5 117.9M181.0 104.9L181.0 130.9M1.0 156.9L31.0 156.9M1.0 156.9L23.5 169.9M31.0 156.9L8.5 169.9M16.0 182.9L16.0 156.9M1.0 156.9L23.5 143.9M31.0 156.9L8.5 143.9M16.0 130.9L16.0 156.9M31.0 156.9L61.0 156.9M31.0 156.9L53.5 169.9M61.0 156.9L38.5 169.9M46.0 182.9L46.0 156.9M31.0 156.9L53.5 143.9M61.0 156.9L38.5 143.9M46.0 130.9L46.0 156.9M61.0 156.9L91.0 156.9M61.0 156.9L83.5 169.9M91.0 156.9L68.5 169.9M76.0 182.9L76.0 156.9M61.0 156.9L83.5 143.9M91.0 156.9L68.5 143.9M76.0 130.9L76.0 156.9M91.0 156.9L121.0 156.9M91.0 156.9L113.5 169.9M121.0 156.9L98.5 169.9M106.0 182.9L106.0 156.9M91.0 156.9L113.5 143.9M121.0 156.9L98.5 143.9M106.0 130.9L106.0 156.9M121.0 156.9L151.0 156.9M121.0 156.9L143.5 169.9M151.0 156.9L128.5 169.9M136.0 182.9L136.0 156.9M121.0 156.9L143.5 143.9M151.0 156.9L128.5 143.9M136.0 130.9L136.0 156.9M151.0 156.9L181.0 156.9M151.0 156.9L173.5 169.9M181.0 156.9L158.5 169.9M166.0 182.9L166.0 156.9M151.0 156.9L173.5 143.9M181.0 156.9L158.5 143.9M166.0 130.9L166.0 156.9"/></g><circle class="omring" cx="60" cy="60" r="52"/><circle class="omring2" cx="60" cy="60" r="47"/></svg>',
    'shippo': '<svg class="rosette" viewBox="0 0 120 120" aria-hidden="true" focusable="false"><defs><clipPath id="omclip"><circle cx="60" cy="60" r="52"/></clipPath></defs><g clip-path="url(#omclip)" class="om om-shippo"><circle cx="4.8" cy="4.8" r="13.0"/><circle cx="4.8" cy="23.2" r="13.0"/><circle cx="4.8" cy="41.6" r="13.0"/><circle cx="4.8" cy="60.0" r="13.0"/><circle cx="4.8" cy="78.4" r="13.0"/><circle cx="4.8" cy="96.8" r="13.0"/><circle cx="4.8" cy="115.2" r="13.0"/><circle cx="23.2" cy="4.8" r="13.0"/><circle cx="23.2" cy="23.2" r="13.0"/><circle cx="23.2" cy="41.6" r="13.0"/><circle cx="23.2" cy="60.0" r="13.0"/><circle cx="23.2" cy="78.4" r="13.0"/><circle cx="23.2" cy="96.8" r="13.0"/><circle cx="23.2" cy="115.2" r="13.0"/><circle cx="41.6" cy="4.8" r="13.0"/><circle cx="41.6" cy="23.2" r="13.0"/><circle cx="41.6" cy="41.6" r="13.0"/><circle cx="41.6" cy="60.0" r="13.0"/><circle cx="41.6" cy="78.4" r="13.0"/><circle cx="41.6" cy="96.8" r="13.0"/><circle cx="41.6" cy="115.2" r="13.0"/><circle cx="60.0" cy="4.8" r="13.0"/><circle cx="60.0" cy="23.2" r="13.0"/><circle cx="60.0" cy="41.6" r="13.0"/><circle cx="60.0" cy="60.0" r="13.0"/><circle cx="60.0" cy="78.4" r="13.0"/><circle cx="60.0" cy="96.8" r="13.0"/><circle cx="60.0" cy="115.2" r="13.0"/><circle cx="78.4" cy="4.8" r="13.0"/><circle cx="78.4" cy="23.2" r="13.0"/><circle cx="78.4" cy="41.6" r="13.0"/><circle cx="78.4" cy="60.0" r="13.0"/><circle cx="78.4" cy="78.4" r="13.0"/><circle cx="78.4" cy="96.8" r="13.0"/><circle cx="78.4" cy="115.2" r="13.0"/><circle cx="96.8" cy="4.8" r="13.0"/><circle cx="96.8" cy="23.2" r="13.0"/><circle cx="96.8" cy="41.6" r="13.0"/><circle cx="96.8" cy="60.0" r="13.0"/><circle cx="96.8" cy="78.4" r="13.0"/><circle cx="96.8" cy="96.8" r="13.0"/><circle cx="96.8" cy="115.2" r="13.0"/><circle cx="115.2" cy="4.8" r="13.0"/><circle cx="115.2" cy="23.2" r="13.0"/><circle cx="115.2" cy="41.6" r="13.0"/><circle cx="115.2" cy="60.0" r="13.0"/><circle cx="115.2" cy="78.4" r="13.0"/><circle cx="115.2" cy="96.8" r="13.0"/><circle cx="115.2" cy="115.2" r="13.0"/></g><circle class="omring" cx="60" cy="60" r="52"/><circle class="omring2" cx="60" cy="60" r="47"/></svg>',
}

# Plate above the tab band: "gold" or "silver".
# Masthead ornament: "asanoha" (hemp leaf) or "shippo" (interlocking circles).
ORNAMENT = "none"

html = TEMPLATE
html = html.replace("__ORNAMENT__", ORNAMENTS[ORNAMENT])
html = html.replace("__DATA_JSON__", json.dumps(data, ensure_ascii=False))
html = html.replace("__DISPATCH_JSON__", json.dumps(dispatch, ensure_ascii=False))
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

# Hash the finished page (placeholder still in it) so an unchanged rebuild keeps
# the same id and never triggers a pointless reload.
import hashlib, datetime as _dt
build_id = hashlib.sha1(html.encode("utf-8")).hexdigest()[:12]
html = html.replace("__BUILD_ID__", build_id)

# Layout invariant: one width for the whole page. Every ragged edge this site
# has had came from widening or narrowing individual elements, so the build
# refuses to ship a page that has started doing it again.
_broken = []
if "tablewrap bleed" in html:
    _broken.append("a .bleed opt-in is back in the markup")
if "--sbw" in html:
    _broken.append("scrollbar-width machinery is back")
if "max-width:1120px" in html:
    _broken.append("the sheet is capped again")
if "text-align:center}" in html and "thead th,tbody td,th.r,td.r{text-align:center}" in html:
    _broken.append("table cells are being centred again")
if _broken:
    sys.exit("layout invariant broken: " + "; ".join(_broken)
             + "\n  one width for the page - see README, Layout")

with open(os.path.join(HERE, "index.html"), "w", encoding="utf-8") as f:
    f.write(html)
with open(os.path.join(HERE, "version.json"), "w", encoding="utf-8") as f:
    json.dump({"build": build_id,
               "builtAt": _dt.datetime.now().strftime("%Y-%m-%d %H:%M")}, f)
print("built index.html (" + str(len(html)) + " bytes) from data.json")
