"""
signal_catalog.py -- writes docs/SIGNAL_CATALOG.md: every signal created in Primordial's signal scorecard
(batches 1-10), its numbers and its verdict, from the per-signal result files in out/signal_bench*/.
The verdicts are the ones each batch recorded at the time; the second-look notes are from the ledger.

  python3.10 scripts/signal_catalog.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "archive"))
import signal_bench as sb  # noqa: E402

ROOT = sb.ROOT
BATCH = [("1", "signal_bench", "5e28332"), ("2", "signal_bench2", "ea91c5a"), ("3", "signal_bench3", "176a2cf"),
         ("4", "signal_bench4", "b36dc09"), ("5", "signal_bench5", "6b96b35"), ("6", "signal_bench6", "edf21e1"), ("7", "signal_bench7", "d8665f8"),
         ("8", "signal_bench8", "e4ed806"), ("9", "signal_bench9", "607dafd"),
         ("10", "signal_bench10", "b5ee233")]
KEEP = {1, 39, 3, 55, 65, 69, 67, 112, 137, 102, 140, 201, 211, 221, 287, 251, 297, 301, 302, 312, 350, 342, 345, 346, 334, 330, 349, 341, 303, 309,
        351, 352, 353, 354, 355, 357, 363, 364, 365, 366, 367, 368, 369, 370, 372, 373, 374, 377, 378, 379, 380, 384, 385, 386, 387, 389, 390, 392, 393,
        394, 395, 401, 407, 408, 409, 410, 411, 413, 418, 419, 421, 425, 426, 427, 483, 496,
        539, 541, 568, 596,
        601, 607, 608, 609, 611, 613, 614, 615, 617, 618, 619, 620, 621, 622, 623, 625, 627, 636, 643, 646, 648,
        658, 659, 664, 665, 666, 667, 671, 677, 679, 680, 683, 685, 687, 688, 689, 690, 695,
        705, 726, 731, 748,
        29, 113, 212, 240, 278, 305, 340, 358, 362}   # last line: pass with one cut over all 650 (audit 2026-11-17); #668 no longer does
LEG = {38: "first half negative", 110: "negative at double costs", 139: "second half negative", 202: "second half negative",
       391: "second half negative; negative at double costs", 382: "second half negative", 403: "second half negative",
       417: "second half negative", 420: "second half negative",
       504: "negative at double costs", 506: "first half negative", 529: "too few trades", 567: "second half negative; negative at double costs",
       570: "second half negative; negative at double costs", 571: "second half negative", 575: "second half negative; negative at double costs",
       624: "96 active periods against the 100 required", 645: "second half negative; negative at double costs",
       655: "second half negative; negative at double costs", 656: "negative at double costs", 697: "second half negative",
       709: "second half negative", 721: "second half negative; negative at double costs", 725: "second half negative; negative at double costs"}
WORK = {  # finding -> [(id, what it is, numbers, catch)]
    "A. US stock funds bounce the day after a weak day": [
        (302, "Index funds (SPY, QQQ, IWM, DIA) the day after a close in the bottom fifth of the day's range", "+0.19% next day against +0.01%; every third of 2000-2026; still +0.67 bought at the next open", "The cleanest form of the finding"),
        (211, "S&P fund for one day after three down days in a row", "+0.26% against +0.03%; 32 of 34 years; +5.3% a year for being invested 8% of days; worst drop 18%", "Buys at the close; known trader's rule; absent before the 1990s"),
        (301, "Index funds the day after RSI(2) is under 10", "+0.24% against +0.02%", "Mostly #211's own days"),
        (350, "Index funds the day after three of five dip signs agree", "+0.35% on 6% of days", "Second half weak when bought at the next open"),
        (330, "Index funds the day after a close in the bottom quarter of the 20-day range", "+0.15% against +0.02%; holds bought at the next open", ""),
        (303, "Index funds the day after a close under the lower Bollinger band", "+0.26% on 5% of days", "Weaker bought at the next open"),
        (312, "Weak close on 24 funds", "Stock funds (sectors, foreign, property): score +0.94", "Nothing in bonds, commodities or currencies"),
        (374, "Index funds from a weak close until the first up close", "Score +0.87, every third; +0.62 bought at the next open", "The best-scoring form in batch 6"),
        (377, "Weak close on 9 US sector funds, 1999-2026", "+0.14% next day against +0.02%; +0.65 bought at the next open", "Second half weaker"),
        (385, "Weak close on 11 foreign stock funds, 2004-2026", "+0.22% next day against 0.00%; alone +9.6% a year, Sharpe 1.01, worst drop 16%, 20 of 23 years", "Only +0.32 bought at the next open: most of it is the overnight gap, so it must be bought at the close"),
        (541, "INTRADAY: index funds held overnight after an up day that closed under its average price", "+0.088% a trade after costs; 57% of trades gain; Sharpe 1.18 alone; 10 of 11 years; 2.5 trades a week over 4 funds", "Small: +2.8% a year alone"),
        (539, "INTRADAY: index funds held overnight after the last half hour fell 0.3%+", "+0.188% a trade after costs; 59% gain; 9 of 11 years; 1.8 trades a week", "Much the same nights as the weak close"),
        (392, "The 10 largest US stocks the day after three down days", "+0.22% against +0.06%; +0.47 bought at the next open", "5 bp a side assumed; the weak close itself does not survive costs in single stocks"),
        (618, "Index funds the day after a weak close while under the 200-day average", "+0.34% next day against +0.11% for a weak close above the average; score +0.68 against +0.32",
         "Shows where the bounce is biggest (also rough months, VIX jumps, month-end); read off the same history, so not a filter to trade on yet"),
    ],
    "B. Scheduled and forced flows in bonds": [
        (3, "Pension rebalancing: bonds do better into month-end when stocks beat bonds during the month", "Small, steady in both halves of 2002-2026", "Small"),
        (55, "Long Treasury fund (TLT) on the last 4 trading days of the month", "+3.8% a year, Sharpe 0.65, 19 of 25 years", "Negative in 10 of the 13 month-ends to October 2026"),
        (102, "Corporate-bond fund (LQD) on the last 4 trading days", "+2.8% a year, Sharpe 0.70", "Same bet as #55 (correlation 0.70)"),
        (621, "TLT on the last 4 trading days, only in months when stocks beat bonds (#55 with #3's trigger)", "+0.43% a month-end against +0.20% without the trigger; 20 of 25 years",
         "Skipping the other months lowers the total: +3.2% a year against +4.1%; lost 7.5% over the last 8 such month-ends"),
        (658, "Treasury and aggregate bond funds (IEF, AGG) on the last 4 trading days", "+0.23% and +0.19% a month; 61% and 67% of months positive; every third",
         "The same flow as #55; lost about 1% over the last 13 month-ends"),
        (659, "Junk and emerging-market bond funds (HYG, EMB) on the last 4 trading days", "+0.24% and +0.29% a month", "EMB has faded: +0.63% / +0.17% / +0.06% by third"),
        (667, "TLT the day after stocks outran bonds over 5 days by a top-tenth margin (rebalancing on a threshold)",
         "+0.12% that day against +0.01%; +0.10% / +0.20% / +0.07% by third; same with month-end days left out; +2.9% a year, Sharpe 0.61, worst drop -9%", "Small; in the market 10% of days"),
        (671, "TLT always, but out on the 3 days ending on a 10- or 30-year auction", "TLT -0.18% over those 3 days (486 auctions) against +0.05% for an average 3 days; -0.14% / -0.09% / -0.30% by third",
         "An avoid rule; the rebound after auctions is gone since 2020"),
    ],
    "C. Avoid the coins speculators are crowded into": [
        (67, "Coins in their first month on Binance lag", "New coins trail seasoned ones by about 11% a month", "An avoid rule, not a trade"),
        (137, "The 10 longest-listed of the 30 most-traded coins", "+31% a year against -7% for the 30", "No better than Bitcoin alone; worst drop 83%"),
        (140, "The 3 of 13 large coins with the lowest futures funding", "Sharpe 1.07 against Bitcoin's 0.55", "Mostly 2021 and 2024; worst drop 87%"),
        (297, "The 3 of 13 large coins with the least futures against spot volume", "+83% a year against +52% for the 13; 5 of 6 years", "Worst drop 69%; one exchange"),
        (622, "#140's picks held only while Bitcoin is above its 50-day average (findings C and D together)", "+72% a year, Sharpe 1.29, worst drop -52%; without the gate +75%, 1.12, -87%",
         "The gain is one bear market (2022); the gate costs return in strong years; 2021 is most of it"),
        (623, "#297's picks with the same gate", "+88% a year, Sharpe 1.51, worst drop -40%; without the gate +82%, 1.20, -69%",
         "Same. CORRECTED in batch 9: these worst drops had the gate read on Mondays; read every day they are about -59% (#622) and -48% (#623), and 2022 is -46% and -35%, not -23% and -12%"),
        (688, "#137's picks (old coins) held week by week only while Bitcoin is above its 50-day average", "+29% a year, Sharpe 0.77; without the gate +6%, 0.44; Bitcoin with the gate +19%",
         "Worst drop still -63% (-83% without the gate); 2022 -47%"),
    ],
    "D. A trend filter on Bitcoin and Ether": [
        (342, "Hold Bitcoin and Ether only while above the Ichimoku cloud", "Same +54% a year as holding; Sharpe 1.23 against 0.76; worst drop -48% against -88%", "The gain is two bear markets avoided; relative of the closed 200-day switch"),
        (341, "Hold them only while above the 20-day average", "Sharpe 1.13 against 0.78; worst drop -50%", "Same idea, weaker since 2022"),
        (407, "Hold Bitcoin and Ether only while above the 50-day average", "+62% a year against +56% holding; Sharpe 1.33 against 0.79; worst drop -55% against -88%; still passes a day late and on 2022-26 alone", "The simplest form; trails holding in strong years"),
        (427, "Hold 8 large coins only while Bitcoin is above its cloud", "+82% a year against +78%; Sharpe 1.58 against 1.03; worst drop -49% against -78%", "2020-2026 only: one bear market"),
        (695, "8 coins while more than 30% above the 50-day average (the steepest part of an uptrend)", "+1.15% next day against +0.14%; a day late +1.09%; alone +35% a year, Sharpe 1.40, worst drop -20%",
         "2021 is 772 of 1,434 coin-days and nearly all the return; the 10 best days are 44%; buys blow-offs; +0.57% a day since 2022"),
        (278, "Ether while Ether/Bitcoin is above its 50-day average, else Bitcoin", "+75% a year against +56% for the two held; score +1.04 / +0.49 / +0.61 by third; +0.47 since 2022",
         "Passed only when the cut was taken over all 650 (audit); always in the market, so the worst drop is a coin's"),
        (726, "8 coins for 5 days after a close above a round price level (1, 2, 5, 10, 20, 50...) not closed above in 30 days", "+9.8% over the 5 days (88 events) against +3.8% after a new 30-day high that crossed no level",
         "2021 (+70%) and 2024 (+20%) are all of it; Dogecoin +29.7% a time, Bitcoin and Litecoin about zero; in the market 2% of coin-days"),
        (731, "8 coins while under 10% of the past 180 days' volume traded above today's close (little supply overhead)", "+0.51% next day; near the high but with supply overhead -0.02%",
         "96% of its days are within 10% of the 180-day high: the coin trend again; 2021 +75%, 2024 +56%, 2025 -13%"),
    ],
}
WORK["E. Large coins bounce in the hours after a fast fall"] = [
    (596, "INTRADAY: any of 8 large coins for 6 hours after it falls 6%+ in 6 hours", "+0.74% a trade after 10 bp a side; 61% gain; 5.3 trades a week; positive on 7 of 8 coins; 71% of it left entered an hour late",
     "Thin: one pass, with two failed relatives (#287, #401); +86% of its summed return in 2021 against +14, +17, +28, -1, +6 since; needs fills in a falling market (46% left at 30 bp a side)"),
]
WORK["F. The stock side of month-end (mixed: part dip bounce, part month-end flow)"] = [
    (665, "S&P fund on the last 4 trading days of a month in which stocks trailed bonds", "+1.02% over the 4 days (70% positive) against -0.05% when stocks led; 21 of 25 years; +4.6% a year, Sharpe 0.73, worst drop -10%",
     "It is stocks having fallen, not bonds (+1.47% after down months, +0.08% otherwise); half of it comes on days after a weak close; the same rule mid-month shows half the gap"),
    (666, "S&P fund always, but out on the last 4 days of a month in which stocks led", "Those 4 days made -0.05% against +1.02%", "The mirror of #665"),
    (687, "S&P fund on the first 3 days after a month in which stocks led", "+0.43% (66% positive) against +0.12% after months when stocks trailed", "The weakest pass of the batch (luck p 0.023)"),
]
REL = {  # relatives that passed in batch 6: the same finding seen another way
    "A. US stock funds bounce the day after a weak day": [351, 352, 354, 357, 363, 364, 365, 366, 367, 368, 369, 370, 372, 373, 378, 379, 384, 393, 394, 395,
                                                          353, 355, 380, 386, 387, 389, 390,
                                                          611, 613, 614, 615, 617, 619, 620, 627, 636, 643,
                                                          677, 679, 680, 683, 685,
                                                          705, 748, 305, 358, 362],
    "D. A trend filter on Bitcoin and Ether": [408, 409, 410, 411, 413, 418, 419, 421, 425, 426, 496, 568, 340],
    "E. Large coins bounce in the hours after a fast fall": [625, 648, 689, 690],
}
CLOSE_ONLY = {353, 355, 380, 386, 387, 389, 390}
NOT_NOW = {39: "Crypto late-evening hours: only improves the timing of trades made anyway; tested without costs",
           65: "Bitcoin funding carry with a switch: off since early 2025",
           1: "Overnight-persistence stock picker: the picks are tiny speculative stocks",
           69: "Overnight persistence across 48 funds: fading; costs eat it",
           112: "Financial-conditions size dial: unverified, the index is rewritten each week with later data",
           334: "Range-forecast dial: no better than a plain volatility dial; hurts on CHIMERA's picker",
           345: "Pattern table: learned the dip bounce (finding A); weaker than the plain rule",
           346: "Logistic model on index funds: learned the dip bounce; weaker than the plain rule",
           349: "Look-alike days: learned the dip bounce; nearly gone at double costs",
           401: "A coin the day after it falls 8%+: mostly 2021 and Dogecoin; weak acted on a day late",
           601: "Dip rule on 24 funds that trades a fund only while it paid there: the plain weak close scores higher on the same days",
           608: "Best of six dip signs over the past year: weaker than the plain weak close",
           609: "Dip rule only while the market is choppy: weaker than the plain weak close; the days it skipped bounced as much",
           607: "Three-down-days bounce since 1929 with a self-check: the check kept it off through 1960-92, when the rule lost, and costs a little since 1993",
           646: "On a weak S&P day, the 3 sectors that fell most: no better than the S&P fund itself on those days",
           664: "TLT out on the first 3 days of a month (the month-end gain handed back): -0.32% a month until 2018, 0.00% since",
           29: "S&P fund on Fed decision days and jobs-report Fridays: passes by a hair (luck p 0.025 against a cut of 0.0255); second half +0.04",
           113: "Credit-spread size dial: the dial lowers the return (+11.2% a year against +11.6%); nothing since 2022",
           212: "Stocks in the winter half of the year (since 1926): nothing before 1960, +0.18 since 1993, negative since 2022",
           240: "Long bonds when the yield curve is steep: +0.44 / +0.53 / -0.06 by third; gone since about 2018"}
NOT_REAL = {201: "Same-month seasonality in 49 industries: nothing in 1960-89 or since 2010",
            221: "Small caps in January: dead since the 1990s",
            287: "Bitcoin bounce after a 3% hourly fall: nothing since 2022",
            251: "Last week's 20 worst large stocks: market exposure, +2.7% a year once removed",
            309: "Overbought exit: fails bought at the next open; nothing in 2009-2018",
            483: "Inside day on 24 funds: nothing in the middle third; gone bought at the next open"}


def main():
    rows, tested = {}, 0
    for b, d, _ in BATCH:
        p = os.path.join(ROOT, "out", d)
        rows[b] = [json.load(open(os.path.join(p, f))) for f in sorted(os.listdir(p)) if f.endswith(".json")]
        rows[b] = sorted([r for r in rows[b] if "missing" not in r], key=lambda r: r["id"])
        for k, r in enumerate(rows[b]):                              # batches 1-2: the audit's re-run with 2,000 broken versions, where there is one
            rj = os.path.join(ROOT, "out", "signal_audit", f"rejudge_{r['id']}.json")
            if os.path.exists(rj):
                rows[b][k] = dict(json.load(open(rj)), name=r["name"])
        tested += len(rows[b])
    name = {r["id"]: r["name"] for b in rows for r in rows[b]}
    unt = {i: v for i, v in sb.NOT_RUN.items() if i not in name}
    work = sum(len(v) for v in WORK.values()) + sum(len(v) for v in REL.values())
    relids = {i for v in REL.values() for i in v}
    byid = {r["id"]: r for b in rows for r in rows[b]}
    assert work + len(NOT_NOW) + len(NOT_REAL) == len(KEEP), (work, len(NOT_NOW), len(NOT_REAL))
    o = ["# Signal catalog: every signal created in Primordial", "",
         "Written by `scripts/signal_catalog.py` from the result files in `out/signal_bench*/`. Re-run it after any new batch.",
         "Ideas, sources and the reasoning behind each signal: `docs/SIGNAL_IDEAS.md`. Full write-up of each batch: `MECHANISM_MAP.md`.", "",
         "## Count", "| | Signals |", "|---|---|",
         f"| Ideas written down | {tested + len(unt)} |", f"| Tested on the scorecard | {tested} |", f"| Passed the test rule | {len(KEEP)} |",
         f"| Work today after a second look | {work} ({len(WORK)} separate findings) |",
         f"| Passed and real, but not usable now or nothing extra | {len(NOT_NOW)} |", f"| Passed the rule, not real | {len(NOT_REAL)} |",
         f"| Beat luck but failed one leg of the rule | {len(LEG)} |", f"| Written down, not testable on free data | {len(unt)} |", "",
         "The scorecard: each signal's return is compared with holding the same thing at a fixed size. To pass it must beat 2,000 broken",
         "versions of itself (same positions moved in time, or random picks) at a 10% false-discovery cut across every signal tested so far,",
         "be positive in both halves of its history and at double trading costs, earn a positive return of its own, and have 100+ active",
         "periods. Rules are frozen in a commit before the real run. A pass is a candidate, not a strategy: none has had its own",
         "pre-registered strategy test yet, and nothing reaches 17% a year with a 10% worst drop on its own.", "",
         f"## 1. Work today ({work} signals, {len(WORK)} findings)"]
    for k, v in WORK.items():
        o += ["", f"**{k}**", "| # | Signal | Numbers | Catch |", "|---|---|---|---|"] + [f"| {i} | {a} | {b} | {c} |" for i, a, b, c in v]
        if k in REL:
            o += ["", f"The same finding seen another way ({len(REL[k])} more passes; score in brackets"
                  + ("; * = holds only when bought at the close, not at the next open" if k.startswith("A") else "") + "): "
                  + ", ".join(f"#{i} {name[i]} ({byid[i]['T']:+.2f}){'*' if i in CLOSE_ONLY else ''}" for i in REL[k]) + "."]
    o += ["", "Finding A is stock exposure taken on weak days: its monthly correlation with CHIMERA is about +0.45, so it is not a diversifier.",
          "Finding F is stock exposure after falls and should be expected to move with A.",
          "", f"## 2. Passed and real, but not usable now or nothing extra ({len(NOT_NOW)})", "| # | Signal and why not |", "|---|---|"]
    o += [f"| {i} | {v} |" for i, v in NOT_NOW.items()]
    o += ["", f"## 3. Passed the rule, not real on a second look ({len(NOT_REAL)})", "| # | Signal and why not |", "|---|---|"]
    o += [f"| {i} | {v} |" for i, v in NOT_REAL.items()]
    o += ["", f"## 4. Beat luck but failed one leg of the rule ({len(LEG)})", "| # | Signal | Failed on |", "|---|---|---|"]
    o += [f"| {i} | {name[i]} | {v} |" for i, v in LEG.items()]
    o += ["", "## 5. Every tested signal, with its numbers",
          "Score: for most signals, the Sharpe of (signal minus the comparison); for size dials, Sharpe with the dial minus Sharpe at a fixed size.",
          "Luck: the share of broken versions that scored at least as well (lower is better). Verdict: as recorded when the batch was run."]
    for b, d, fr in BATCH:
        o += ["", f"### Batch {b} ({len(rows[b])} signals; `scripts/{d}.py`, log `logs/{d}.txt`, rules frozen at {fr})",
              "| # | Signal | Kind | From | To | Score | 1st half | 2nd half | 2x costs | Own Sharpe | Luck | Verdict |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in rows[b]:
            i = r["id"]
            v = ("PASS" + (": works today" if (i in relids or any(i == x[0] for w in WORK.values() for x in w)) else ": not usable now" if i in NOT_NOW else ": not real")
                 if i in KEEP else "beat luck, failed a leg" if i in LEG else "close" if r["p"] < 0.05 and r["T"] > 0 else "no")
            o.append(f"| {i} | {r['name']} | {r['kind']} | {r['start'][:4]} | {r['end'][:4]} | {r['T']:+.2f} | {r['T_h1']:+.2f} | {r['T_h2']:+.2f} | {r['T_2x']:+.2f} |"
                     f" {r['own_sh']:+.2f} | {r['p']:.4f} | {v} |")
    o += ["", f"## 6. Written down, not testable on free data ({len(unt)})", "| # | Signal | What it needs |", "|---|---|---|"]
    o += [f"| {i} | {v[0]} | {v[1]} |" for i, v in sorted(unt.items())]
    o += ["", "## 7. What the tests say",
          "- The passes are few findings seen many ways. Batches 5 to 8 added 84 passes and no new finding: they widened and explained the known ones.",
          "- Batch 9 (patterns with a mechanical reason): month-end buying is in every bond fund tested (TLT, IEF, AGG, LQD, HYG, EMB, TIP, MUB); bonds rise the",
          "  day after stocks outrun them (#667) and fall into 10- and 30-year auctions (#671); the S&P fund is strong into month-end after a month in which",
          "  stocks trailed bonds (#665), about half of it the known dip bounce. The night earns more than the day in US funds, gold and bonds, but night-only",
          "  holding does not survive two trades a day (0 of 7). The bounce after a weak close is small after a Friday, after a first weak close and in",
          "  option-expiry week; it is not collected in a short-volatility fund or junk bonds. In coins the crash bounce does not need Bitcoin to have fallen.",
          "- CORRECTION (batch 9) to batch 8: the gated coin picks' worst drops of -52% and -40% had the gate read on Mondays. Read every day: about -59% and -48%.",
          "- Batch 10 (structure without scheduled flows: twins and baskets, carry, stale prices, anchors, coin market structure, capital structure): 4 of 50 pass and",
          "  none is a new finding. The S&P fund cheap to its sectors (#705) and country twins (#748) are the dip bounce seen through a spread; a coin's close above",
          "  a round number (#726) and little supply overhead (#731) are the coin uptrend. Carry: 0 of 9. Stale bond funds, share-class twins, holders' cost: close, no.",
          "- AUDIT (2026-11-17, scripts/signal_audit.py, logs/signal_audit.txt). Every signal rebuilt with all data cut at 2024-06-28: 612 give the same results before the",
          "  cut, 32 could not be cut by the test (none of them works today), 6 could not be rebuilt (none passed); no signal uses later data. The main passes worked",
          "  out again from the raw files with separate code match. Applying the pass rule once over all 650 (instead of batch by batch) changes 10 verdicts: #668 no",
          "  longer passes; #29, #113, #212, #240, #278, #305, #340, #358, #362 now do. Caveats that stand: daily rules assume a trade at the same close the signal is",
          "  read from (#667 keeps +0.07% of its +0.12% bought at the next open); the 8 and 13 large coins and the 10 largest stocks were chosen knowing which grew large.",
          "- Batch 8: the dip bounce is paid for fear. After a weak close the next day made +0.34% under the 200-day average against +0.11% above it,",
          "  +0.27% in rough months against +0.12% in calm ones, +0.30% when the VIX jumped 10%+ against +0.04% when it did not rise, +0.27% in the last",
          "  4 days of a month against +0.02% in the first 4.",
          "- Batch 8: the coin findings stack. The quiet-coin picks held only while Bitcoin is above its 50-day average keep their return with the worst",
          "  drop cut from -87% and -69% to -52% and -40%. A rule that checks itself is not improved by it. New data (implied correlation, dispersion,",
          "  yield-curve hump, Bitcoin order book) showed nothing. Pruning CHIMERA's picks by beta or by correlation makes it worse.",
          "- The dip bounce is in US index funds, sector funds, foreign stock funds (at the close) and the largest single stocks. It belongs to",
          "  the market's fall, not to the laggard: a sector, stock or coin that falls while its market rises does not bounce.",
          "- Holding coins only in an uptrend passes with a dozen different trend rules and on 8 coins: about the same return as holding with",
          "  roughly half the worst drop. The same rules do nothing on stock, bond or commodity funds or on large stocks (0 of 39).",
          "- What works is forced or paid flow (month-end bond buying), a crowd habit in stock funds (the bounce after weak days), avoiding",
          "  whatever is new, hot or crowded in coins, and stepping out of coins in downtrends.",
          "- Intraday (batch 7): the dip bounce is earned the night after and in the next session from 10:30 on; weakness late in the day is",
          "  bought back overnight. Nothing else intraday survives costs: momentum, same-session dips, time-of-day windows, volume, range,",
          "  session lead-lag and fast trend rules are all negative. Intraday weakness tends to continue into the close.",
          "- Trend rules outside coins: 0 of 39. Bar patterns: 0 real of 50. Size dials: 2 of 34. Macro and cross-market lead-lag: 0 of about 17.",
          "  Sky, weather and calendar lore: 0 of 8. Fear gauges: 0 of 12. Company events from filings: 0 of 9.",
          "- A fake-price run kept 1 signal of 100 from pure noise: expect about one false pass per large batch, so every pass is taken apart.",
          "", "## 8. Open follow-ups (none started)",
          "1. Finding A on QuantConnect: the weak close (#302, #374) and three down days (#211) on index, sector and foreign stock funds, at-the-close",
          "   and next-open orders, rules fixed in advance. For a strategy trading about 10 times a week: buy index funds at the close after late-day",
          "   weakness (#502, #539, #541) and sell at the next open, tested with real closing- and opening-auction fills.",
          "2. One \"quiet coins\" test (#137, #140, #297) on another exchange's coins, with and without the trend gate (#622, #623 passed here on one bear market).",
          "3. One \"bond flows\" test: month-end across TLT, IEF, AGG, LQD, the day after stocks outrun bonds (#667), stepping aside into auctions (#671); on bond",
          "   futures as well as funds, and on 1990-2002 Treasury yields.",
          "4. #112 on as-published data (needs a free FRED API key).", ""]
    open(os.path.join(ROOT, "docs", "SIGNAL_CATALOG.md"), "w").write("\n".join(o))
    print(f"  docs/SIGNAL_CATALOG.md written: {tested} tested, {len(KEEP)} passed, {work} work today in {len(WORK)} findings, {len(unt)} untested")


if __name__ == "__main__":
    main()
