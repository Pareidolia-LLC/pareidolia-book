# PAREIDOLIA — Handoff

*A private book run under pattern recognition.*
**Site:** https://pareidoliatrading.com · **Repo:** Pareidolia-LLC/pareidolia-book · **Owner:** Pareidolia LLC, est. Oct 2025
**Status of this file:** corrected September 2026 from a second-model draft. The voice sections (§3, §5, §8–10) are that draft's, with its two self-contradictions fixed. §1–2, §4, §6–7 were rewritten against `build.py` and `data.json` and describe what is actually built. **The site was redesigned in December 2026** — §2 describes that build.

---

## 1. What this is

A public-facing private trading book. One operator. The site is the ledger, the after-action file, and the research notebook in one place. Not a fund, not a newsletter, not a blog — a performance record with the hood open.

**Core promise:** transparent on performance, silent on size. Absolute balances, share counts, and dollar P&L are withheld by design. Everything else is visible, failures included.

## 2. Design system — what is actually there

### 2.1 Nagel and Tartakovsky

Only those two. No fire, no gold, no heraldry. The reference for the face is Nagel's *Blue Sweater* and *Yellow Sweater*.

- **Nagel:** white skin with no outline and almost no shading, a big soft pile of short black hair swept across the forehead with loose wisps, thin arched brows, cool eyes, one dark mouth, dusty flat colour. Keep the face short and the nose barely there: a long face with a hard nose line reads masculine. Cool, not flirty. **Tartakovsky:** extreme close-up against a tiny figure, hard cuts, one colour script per scene.
- **One face, reused.** `masthead.FACE` is the only portrait; the other tabs crop into it (`masthead.cuts()`). It is an original drawing and must stay one: never trace a Nagel print or a real person.
- **Every tab is a scene** with its own `--slab`, `--disc`, `--pop`, `--deep` and `--shade` in `style.css`: Book pale blue, Record dark red, Lab pale yellow, Story dusty pink, Dispatch cobalt.
- **The masthead is data.** The black ridge is the book's curve, the yellow one SPY, on one scale; the walker stands on the last session. Keep the ridges honest.
- **The curve is two flat colours** that meet at zero: teal above, red below, a bone line on top.

**Colour means something** in figures: teal made money or passed, rose lost or breached, yellow is a watch, bone is a C. Scene colours are scenery and carry no verdict.

**Type:** Impact for display, Bahnschrift or DIN for labels, Palatino or Iowan for reading. Nothing under 12px.

**Motion:** the tape (with a pause button), the stare (a tab change cuts to black, holds on her eyes for about a third of a second, then opens; 620ms in all), the stamped grade, the traced curve. Nothing hides content until a scroll. All of it stops under reduced motion.

**Cut in this build, on purpose:** the fixed status bar (it said *live* on a page that updates weekly), the crawling concept keycaps (a moving target is not a button), scroll reveals, film grain, the four-week strip (every week is on one board now), and separate allocation, positions and thesis sections (one list now, each name opens to its case).

### 2.2 Layout

- One HTML file, about 320 KB, no outside requests. Parts live in `site/`; see README.
- Five tabs with real addresses: `#record`, `#record/2026-12-18` for one week, `#lab/starbucks`, `#dispatch/settlement`. Back works. Digits 1 to 5 and the arrow keys work.
- The masthead shrinks on every tab but The Book.

### 2.3 Banker formatting — non-negotiable

Unit in the column header, not the cell. Negatives in brackets `(3.6)`, positives unsigned. Missing = em dash `—`. Percentages one decimal. Multiples one decimal + `×`. Market cap `$1.2B` / `$450M`.

### 2.4 Stale-page guard

GitHub Pages serves `index.html` with `max-age=600` and cannot be told otherwise. `build.py` writes `version.json` (`{build, builtAt}`) and bakes the same hash into the page. On load the page fetches `version.json` uncached; on mismatch it reloads once with a cache-buster, and if that does not clear it, shows a "newer edition is published" bar rather than looping.

## 3. Voice and tone

Terse, objective, unsentimental. An after-action report written by someone who was there and does not need to impress anyone. Confident, never boastful. Honest about failure with the same rigour as success. First person for agency (*we take risk directly*), third person for mechanics (*the engine owns liquid names*). "We" for a single-operator book is a deliberate choice already made in The Story — keep it consistent.

**Cadence rules**

1. One thought, one sentence. Default to 20–25 words. Break long sentences — *except* in the weekly after-action notes, which deliberately stack clauses to build pressure before the punch. Do not flatten those.
2. Active voice for agency.
3. Fragments for punch, not confusion. *"The engine."* is an established label and is fine as an opener; the sentence after it must deliver.
4. No accidental echoes — the same word twice in close proximity.
5. End on the punch, not the qualification.
6. Semicolons are rare. This voice goes for the fist.
7. No jargon clunkers: *in build* → *under construction*; *plays into* → *serves*.

**Already applied (Sept 2026):** the three Desk cards, the control-framework echo, all "in build" copy, and the concept disclaimers. Do not re-litigate them.

## 4. Information architecture — the five tabs

The redesign prototype's skeleton, kept when the paper skin was dropped. The function rail numbers the tabs 1–4 and binds those digits as keyboard shortcuts. Internal panel ids in the second column. The landing tab is The Book.

| # | Tab | Panel | What it holds, in order |
|---|---|---|---|
| 01 | **The Book** | `book` | Grade and three returns · the curve · posture and concept of operations (from `book`) · what it holds: weight bars with the 25% and 35% lines, each opening to its case, carry and exit (from `theses`) · how the book is run |
| 02 | **The Record** | `record` | Jump links · weekly after-action · every week as a board · career ledger · right and wrong · where the money was made and lost · the engine and what one habit cost · year one |
| 03 | **The Lab** | `ideation` | Six papers from 2022–23, verbatim, picked from a rack of covers |
| 04 | **The Story** | `story` | Origin, intent, About me (the trading journey, rebuilt from the deck), contact (from `pages.story`, into `#story-blocks`) · doctrine — what we hold to be true, mental models, target set (from `pages.concepts`, into `#panel-concepts`, which is now a plain container, not a panel) · discipline blocks (from `pages.discipline`) · Mandate & Constraints (from `constraints`) |
| 05 | **The Dispatch** | `dispatch` | Articles written by an AI model at the operator's prompt, drawn from the operator's own record (from `dispatch.json`, not `DATA`). Opens with the disclosure; every article carries a byline saying who wrote it and a *Drawn from* list. See README, "The Dispatch" |


**Weekly after-action conventions.** One card per Monday–Friday week, dated the week's last trading day. Solid chip = graded live that Friday. Dashed chip marked *rebuilt* = reconstructed after the fact from the trade record (`recon: true`), badged on the card and carrying a basis note. Three dials — position size (25% watch, 35% breach), cash buffer (2–20% band), event sleeve. **The event dial is omitted entirely in weeks with no forecast trades.** In reconstructed weeks it is graded on what the sleeve returned (closes, win rate, profit factor), not on today's rules. Since Aug 24 2026 the sleeve is sanctioned for data collection and the dial reports it without scoring it.

**Futuresight (Concept 11) rule:** no backtest, ever. The roster was chosen knowing what had happened; a historical curve would measure hindsight.

**Order rule:** concepts stay in chronological order by the date each was written or opened. A new concept is inserted by date and everything after it renumbers.

**Grading rule (rewritten 2026-09-20):** the letter is a weighted score out of 100 - performance 40, wheel execution 25, risk craft 20, liquidity 10, event sleeve 5 - not a breach count. Concentration is a band (25% clean / 25-35% watch / 35%+ breach, +5 for a covered name) and its *direction* is scored; cash is a 2-20% band, not a floor. A week worse than -5% caps at C-, worse than -10% at D+. `grade_model.py --write` rescores every card every run and also writes `score`, `components`, `wins`, `watch`, `next`.

**Generated blocks:** `career` comes from `career_stats.py --write`, `record` from `record_stats.py --write` (run career first - record reads its buckets). Both leave the hand-written prose (`insights`, bucket notes, `record.notes`) alone.

**Event sleeve rule:** graded on what it returns (restored 2026-09-20 and applied back to Aug 24), minimum 100 contracts per action, reviewed at year end. Scoring a week means netting both legs: the BUY ticket carries the cost, a separate settlement row carries the payout (SELL at 1) or the wipeout (SELL at 0), and those outcome rows lag the trade by up to a week - see README, "The event sleeve".

**Archive rule:** Concepts 01 to 06 are reproduced verbatim. Never correct, update or rewrite their text; only the framing note, dateline and disclaimer around them are site copy.

## 5. Content formats

**After-action card**

```
Week of Mon d – Fri d, YYYY · Grade · Week return
Dial 1 · Position size   pass|warn|fail · value · rule
Dial 2 · Cash buffer     pass|warn|fail · value · rule
Dial 3 · Event sleeve    (omitted if no forecast trades) · value · rule
Assessment: narrative
[Reconstructed cards append a basis note.]
```

**Concept:** `Concept 0N · status · tracking method` → name → thesis → honesty paragraph → methodology → table/matrix → disclaimer.

**Disclaimer, every concept, verbatim:**

> Research I run for myself, not advice. I am not a licensed financial advisor. *[the screen's specific limitation]*. Act on it and the risk is yours, not mine.

Short, explicit, punchy — all three on purpose. *"Not mine"* keeps the liability disclaim explicit.

## 6. Data — what actually drives the page

Two layers, both merged by `build.py` into one `index.html`.

### 6.1 `data.json` → embedded as `var DATA`

Top-level keys, exactly: `asOf · curveLabel · returns · reports · career · positions · constraints · book · pages · curve · record`.

```
asOf        "Sep 5, 2026"                 the page date; career.asOfLabel MUST equal it or build.py exits
curveLabel  str
returns     [{k, v, m}]                   v is a number (percent); m is the subtitle
reports     [{w, weekLabel, grade, score, weekRet, dials:[{key,state,value,rule}],
              components:[{k,pts,max,score}], wins:[str], watch:[str], next:[str], note, now?, recon?}]
              oldest -> newest · state in pass|warn|fail · exactly one card has now:true
              recon:true marks a rebuilt week; a live card simply has NO recon key (there is no recon:false)
              dials may have 2 or 3 entries
              dial rule = "<verdict> · <detail>", verdict from a fixed set per dial,
              " · " the only separator, no em dashes - see README "Dial wording"
career      {sinceLabel, asOfLabel, headline:[{k,v,m}], buckets:[{name,tag,tone,win,pf,closes,note}], insights:[str]}
              headline/bucket figures are script-owned (career_stats.py --write); insights and bucket notes are hand-written
positions   [{t, s, w, r}]                s in wheel|dir|cash · w,r percent · r null hides the return
constraints {title, permitted:[str], restricted:[str], note}
book        [{eyebrow, h?, p?:[str], ul?:[str]}]      three blocks
pages       {story:[block], concepts:[block], discipline:[block]}   same block shape
curve       {cps:[fraction], dates:["YYYYMMDD"]}      inception TWR series, parallel arrays
record      {accolades, failures, discipline:[{k,v,m}], wins, losses:[{t,d,s,v}], names, events:[{t,closes,win,pf,g,l}], notes:[str]}
              g/l are each name's share of ALL realized gains / losses; pf null or >50 renders as an em dash
```

Weekly refresh touches only `data.json` (returns, positions, a new report, curve tail, book prose) plus `career_stats.py --write`. From Oct 16, 2026 the trailing-12M tile is no longer the since-inception figure; `build.py` checks it against the curve and refuses to build if it is stale. Schema detail and the settlement check live in `README.md`.

### 6.2 Concept datasets

`futuresight*.json`, `valuescan.json`, `growthscan.json` and `roulette.json` are still committed but nothing reads them. The concepts they fed were cut on Dec 6, 2026.

## 7. Technical notes

- `noindex,nofollow` stays. No analytics, no cookies, no tracking.
- Deploy = `git push` → GitHub Pages serves `index.html` from the repo root (`CNAME` = pareidoliatrading.com).
- `build.py` is standard-library Python. It refuses to build if `career.asOfLabel != asOf`.
- Trade dumps and reconstruction working files live in `../data/`, outside the repo, because they contain dollars.
- `guard.py` runs inside every build. It is the rule about silence on size, enforced. README, Security.
- Local preview: `.claude/launch.json` serves the folder with `python -m http.server`. Do not verify from `file://` — it snapshots stale renders.

## 8. Do

Preserve the voice. Fix cadence where it is off. Banker formatting everywhere. Every concept carries its limitation and its disclaimer. Anything visual follows §2.1. Add rules in place in `site/style.css`; do not start an override layer. New content goes in one of the five tabs using the existing block/table patterns. Flag value traps, currency artefacts, and cyclical distortions — never quietly exclude them.

## 9. Do not

Soften the voice. Hide a loss. Add a backtest to Futuresight. Remove a disclaimer. Add a page, an external dependency, a custom font, or a tracker. Remove `noindex`. Rewrite the after-action notes for sentence length.

## 10. Before → after (applied Sept 2026)

**The Wheel** — *The engine. We own liquid retail-momentum names and sell calls against them, laddering expiries and buying the contracts back cheap. Premium is the carry. The shares are collateral — they earn while they wait.*

**Forecast contracts** — *Wound down in August. It had carried most of the account's turnover and almost none of its P&L. Reopened deliberately on Aug 24 to gather clean data for a systematic forecast strategy now under construction.*

**Outright** — *We take risk directly, and we take it rarely. These are investments, not trades. We hold them outright — no calls written against them. Thesis comes before size. We express conviction in the position and never talk it up after the fill.*

**Control framework** — *The limits are binding, not advisory — a breach goes into the weekly after-action whether or not the week made money.*

## 11. Footer

> Figures are time-weighted returns and portfolio weights. Absolute balances, share counts, and dollar P&L are withheld by design — transparent on performance, silent on size.
> PAREIDOLIA LLC · PRIVATE BOOK · FOR REVIEW ONLY · NOT AN OFFERING OR SOLICITATION · PAST PERFORMANCE IS NOT INDICATIVE OF FUTURE RESULTS
