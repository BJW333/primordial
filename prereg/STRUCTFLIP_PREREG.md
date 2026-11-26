# STRUCTFLIP (SMC fib engine) -- test plans, rounds 1-6 (2026-11-25)

Each plan below was written in chat before that round's run and is copied here unchanged. None was committed to the repo before
its run (violation of the commit-first rule, recorded in `MECHANISM_MAP.md` -> STRUCTFLIP). Times are approximate.
Write-up: `docs/STRUCTFLIP.md`.

---

## SMC Fib engine — test plan written before the improvement runs (2026-11-25, about 13:05 ET)

Already seen before this was written (stage 1, "is it real"): replication on his 7 tickers, long/short split,
circular-shift luck test, the same rules on 19 other ETFs and 9 other coins.

### Stage 2 rules (fixed now)
Costs: equities 1 bp a side, crypto 35 bp a side. Windows: H1 2021-2023, H2 2024-2026.
Sets: U = his 7 tickers; E = 19 other ETFs (2021 to 2026-05); A = 9 other coins (2022 to 2026-05).
Baselines (clean code, no orphan adds): I = brackets as written (stop, 3R, 12R); S = stop-and-reverse on structure failure, no brackets.
Score = Calmar (yearly return / worst drop), Sharpe as tiebreak.
KEEP a change only if: on U it raises Calmar in BOTH halves vs its baseline AND Calmar does not fall on the outside set it applies to
(E for equity changes, A for coin changes, both for general changes). Passing on U alone = fitted to the 7 tickers, not trusted.
One parameter value per change, chosen now, no sweeps. Kept changes are combined once; no tuning after.

### Changes
1 long only | 2 stop to entry after first target (I) | 3 trail 3 ATR after +2R, no 12R cap (I) | 4 time stop 30 bars if under +0.5R (I)
5 own 150-day trend gate | 6 own 50-day trend gate | 7 coins: longs only while BTC > 50-day avg, shorts only below (catalog finding D)
8 REGIME size dial on equities x1.43 / 1.0 / 0.5 (drawdown-cut doc) | 9 max 3 open positions | 10 6-bar cooldown after a stop (I)
11 drawdown throttle: half risk at -5%, quarter at -10% | 12 his dynamic risk manager | 13 his regime-score filter
14 portfolio vol target 10%, 21 days, cap 1.5 | 15 weak-close dip sleeve on SPY and QQQ (catalog finding A), 30% each for one day
Fragility (not an improvement, a realness check): swing length 6-14, fib zone 3 settings, stop 1-3 ATR.

### Round 2 (written about 13:08 ET after seeing round 1; so these are post-hoc ideas and say so)
Seen in round 1: only the dip sleeve met the rule. The -30% drop of the no-bracket version is Jan-Mar 2026: silver alone cost 14.5% of equity
(a position sized for a 0.5% loss, with no stop working, through a 20% one-day fall), plus coins and gold.
Round-2 changes, one value each, same KEEP rule, baseline S unless noted:
16 S + disaster stop at 2x the planned stop distance | 17 S + position cap 20% of equity | 18 I with no profit targets (stop + structure exit only)
19 I at 1.0% risk (does scaling the bracket version reach S's return with less drop?) | 20 16+17 together
21 best kept structure + dip sleeve + vol target 10% (the combination, run once)

---

## SMC Fib engine — round 3 plan, written before any round-3 run (2026-11-25, about 14:37 ET)

Already seen: everything in `2026-11-25-smc-fib-engine.md` (rounds 1-2, fragility, combinations). So round 3 is chosen knowing those results;
all of it is on the same 2021-2026 history. Passing here = candidate, not proof.

### Fixed rules (same as round 2 unless stated)
Costs: equities 1 bp a side, coins 35 bp a side. Halves: H1 2021-2023, H2 2024-2026.
Sets: U = his 7 tickers; E = 19 other ETFs; A = 9 other coins; NEW P = BTC + ETH 2016-06 to 2020-12 (older history, coin changes only).
Baseline N = clean code, stop + structure exit, no profit targets (round-2 #18), stocks long+short, coins long only (Coinbase spot cannot short).
Score = Calmar (yearly return / worst drop). KEEP only if: Calmar up in BOTH halves on U vs N AND not lower on each outside set the change touches
(E for stock changes, A and P for coin changes, all for general ones). One value per change, fixed below, no sweeps.
Sleeves (things added on top) are also judged alone: positive in both halves by themselves.
Kept changes are combined ONCE. Final builds also get: yearly returns, worst month, and the swing-length spread (8/10/12).

### Entry / structure changes (on N)
31 no pullback-zone entries (structure-flip entries only)
32 breakout entry: when flat and a break of structure prints, enter with the trend at once (stop 2 ATR past the bar)
33 higher-timeframe agreement: longs only while the same structure rule on DAILY bars (swing 5) says up, shorts only while it says down
34 strong breaks only: a break counts only if that bar's range is at least 1.5 x ATR
35 sweep-and-reclaim entry (new): flat, bar trades below the last swing low and closes back above it -> long (mirror for shorts), stop 2 ATR past the bar
36 pyramid: while in profit by 1R+, each new break in the trade's direction adds a half-size lot and lifts the stop to 2 ATR under the last swing low (max 2 adds)
37 structure trail only (36 without the adds)
51 relative strength: longs only in the top half of the set by 63-day return, shorts only in the bottom half

### Risk / portfolio changes (on N)
38 swing-length ensemble: three books (swing 8, 10, 12) at one-third size each
39 timeframe ensemble: half 4-hour bars, half daily bars (swing 10 on each)
40 risk dial as orders: each new trade's risk x (10% / the book's own 21-day realized vol), clipped 0.5 to 1.5, read the day before
41 position cap: no position above 30% of equity
42 cluster sizing: a new trade's risk is divided by (1 + number of open same-direction positions in the same group: stock funds / coins / each other fund alone)
43 idle cash in T-bills (SGOV) — shown as a separate line, not a "pass": it is interest, not skill

### Add-ons from the catalog (overlays; each also judged alone)
44 dip sleeve, realistic fill: SPY+QQQ 30% each; signal read at 15:50 from 5-minute bars, bought at the close, sold next close (round 2 read the final close)
45 month-end stock sleeve (#665): SPY 50% for the last 4 trading days of a month in which SPY trails TLT month-to-date
46 month-end bond sleeve (#55): TLT 50% for the last 4 trading days of every month (expected to fail: negative in 10 of the last 13)
47 coin crash-bounce sleeve (#596): a coin that fell 6%+ in 6 hours is held 6 hours, 10% of equity per event, at 35 bp a side (expected thin at spot fees)
48 swap the stock/commodity legs for the tested holding: SPY x REGIME dial + gold (drawdown-cut doc R2), sized to the SMC legs' average exposure; coins stay on SMC

### Not tested this round (say so in the write-up)
Quiet-coin selection (#140, #297: needs funding/futures-volume history), option-based signals, anything needing volume (hourly files here carry prices only).

### Round 3b (written about 14:40 ET after seeing the round-3 single-change table; post-hoc, and labelled so)
Seen: by the strict rule only T-bill interest passed. Near misses: 31 no zone entries (better on both outside coin sets and other ETFs, worse on his H2),
37 structure trail (better on all three outside sets, worse on his H1), 40 risk dial (better in both his halves and on old BTC/ETH; worse on the two
outside sets, where a fixed 10% target just pins a coin book at the floor), dip sleeve (adds return in both halves, deepens the 2022 drop).
The -17.5% drop (Jan-Mar 2026) is mostly open profit handed back on positions still held, not stopped trades (closed trades in the window: -4%).
Follow-ups, one value each, same KEEP rule vs N:
B1 no zone entries on coins only (scope coin) | B2 structure trail on coins only (scope coin)
B3 scale-free risk dial: new-trade risk x (median of the book's 21-day vol over the past year / current 21-day vol), clipped 0.5-1.5
B4 constant-risk trim: at each 4h bar, if ATR is 25%+ above ATR at entry, cut the position to entry size x (ATR at entry / ATR now); never adds back
B5 weight cap, rebalanced: any position above 30% of equity is trimmed back to 30% at the next bar
B6 profit ratchet: once a trade has been 5R in profit, the stop is kept at half of the best open profit
Then ONE combined build from whatever passes (plus T-bills), and one "best guess" build from the near misses, shown separately and named as such.

### Round 3c (written about 14:41 ET after round 3b; post-hoc)
Seen in 3b: B2 passed (effect on his 7 near zero, large on old BTC/ETH). The 2026 drop is one trade: a silver long at 30% of equity carried through a
~40% fall (-12.2% of equity) because after a long run both the stop and the structure exit sit far below. The 5R ratchet (B6) and the weight cap (B5) did not catch it.
C1 give-back limit: a position is closed at the next bar once its profit has fallen 6R (3% of equity at 0.5% risk) from its best level. One value. Same KEEP rule.
Builds, each run once, fixed now:
 RULE build  = N + every change that passed the rule (B2, T-bill interest, C1 if it passes).
 GUESS build = RULE build + near misses: B1 (no zone entries on coins), 40 (risk dial 10% on new trades), dip sleeve 15:50 read, C1 if it is better in both his halves.
 Both get: yearly returns, halves, worst month, swing 8/10/12 spread, and the outside sets. GUESS is fitted to this history by construction.

### Round 3d (written about 14:43 ET after the builds and checks; post-hoc; last round)
Four more ideas from earlier Primordial work, one value each, same KEEP rule vs N; also shown added to the GUESS build. No build is changed unless one passes the rule.
D1 yearly 30% lock (CHIMERA): once the book is up 30% in a calendar year, new-trade risk is halved until Jan 1
D2 coin trend gate (catalog D, #407): coin longs only while Bitcoin is above its 50-day average (failed on his 7 in round 2; re-read here because old BTC/ETH is a set it has not seen)
D8 shorts only in stress: stock/commodity shorts allowed only while the REGIME dial reads stressed
D9 dip sleeve held until the first up close (#374, the best-scoring form in the catalog) in place of the one-day hold
F1 (added with 3d, before running): fair-value-gap entry in place of the fib-zone entry. While the trend is up, a 3-bar gap (this bar's low above the high two bars back)
is remembered; flat and price trades back into the gap and closes above its bottom -> long, stop 2 ATR under the gap; mirror for shorts. Same KEEP rule vs N.
Robustness reads on the GUESS build (not selections; nothing is re-picked from them): risk-dial target 8/12/15%, per-trade risk 0.35/0.75%, 2,000 block-bootstrap paths for the worst drop.

---

## SMC Fib engine — round 4 plan: more assets (written before any round-4 run, 2026-11-25 about 15:04 ET)

Already seen: rounds 1-3. Known going in: the rules showed no skill on 19 other ETFs, some on 9 other coins (losing 2025-26), real skill on BTC/ETH.
Baseline G = the v3 file rules on his 7 tickers, stocks long only (file default), structure book only (no dip sleeve, no cash interest: those are the same whatever is added).
Costs: stocks/funds 1 bp a side, coins 35 bp a side. Halves: 2021-23 and 2024-26. Each test is compared with G over the same dates.

### Asset groups (each defined by what it is, not by how it did)
G1 old Coinbase coins: every USD coin already listed before Oct 2020 and still listed (20 besides BTC/ETH; coins that were delisted since are missing)
G2 large newer coins: SOL, ADA, DOGE, AVAX, DOT (picked knowing they became large: hindsight, flagged)
G3 bonds and dollar: TLT, LQD, HYG, UUP | G4 foreign stocks: EEM, EFA | G5 US broad: DIA, IWM | G6 US sectors: 11 sector funds incl. SMH
G7 single stocks: the 59 stocks in his intraday cache (mostly mid caps, alphabetical sample, hourly 2016-2025). Also read alone on 2016-2020, the only pre-2021 stock history here.
G8 everything together
KEEP a group only if (a) its own stand-alone book is positive in both halves and beats the same positions shifted in time (p < 0.10), and
(b) his 7 + the group has higher Sharpe AND higher Calmar than G in both halves. One run each.

### Ways to pick or size inside a big pool (run on G8 and on his 7 + all coins; same test (b) vs G)
S1 only the top half of the pool by 60-day volatility | S2 only the top half by 120-day trend efficiency (net move / path length)
S3 self-check: an asset trades only while its own paper trades over the past 365 days sum to more than 0R (fewer than 3 paper trades = allowed)
S4 class budget: per-trade risk = min(0.5%, 1.0% / number of assets in its class); classes: coins, US stocks and funds, metals, bonds/dollar, foreign
S5 cluster sizing (round-3 #42) | S6 at most 10 open positions
S7 added coins trade long only while Bitcoin is above its 50-day average (BTC and ETH themselves ungated)
S8 of the added coins, only the 6 with the highest 30-day dollar volume

### Dip sleeve on more funds (judged alone: both halves positive and higher Sharpe than the SPY+QQQ sleeve in both halves; total weight stays 60%)
P1 SPY, QQQ, IWM, DIA at 15% each | P2 those four + 11 sectors at 4% each | P3 SPY, QQQ, IWM, DIA, EFA, EEM at 10% each

Combinations: whatever passes is combined once. If nothing passes, the best near miss is shown and named as such.

### Round 4b (written about 15:08 ET after the group and selection tables; post-hoc)
Seen: no group passed. Old Coinbase coins, bonds, foreign, US broad funds and the 59 stocks show no timing skill (luck p 0.37 to 1.0). Sector funds raise return and
Sharpe when added, but their own luck test fails (p 0.24) and average exposure goes from 0.5 to 1.1: looks like extra long stock exposure, not skill.
The 5 large newer coins pass the luck test (p 0.008) but were picked with hindsight and add more drop than return. In pools only S7 (Bitcoin gate on added coins) stood out, with a -34% drop.
Combinations, each once, same test (b) vs G:
K1 his 7 + all coins, S7 gate + S4 class budget | K2 S7 gate + S8 six most-traded | K3 S7 + S8 + S4 | K4 S7 gate + S5 cluster sizing
K5 his 7 + 5 large newer coins with S7 gate | K6 K5 + S4 class budget
K7 his 7 + sectors with sector trades at half risk (is the sector gain just size?) | K8 G with all stock-fund trades at double risk (same question from the other side)
K9 his 7 + sectors + 5 large coins with S7 gate and S4 class budget (the "diversified" candidate)

### Round 4c (written about 15:10 ET after the K table; post-hoc; one test)
Seen: K2 (Bitcoin gate + only the 6 most-traded added coins) was the one large gain (28.6% / -11.9%; Sharpe a hair under G in 2024-26), but its pool of 25 coins
contains the 5 picked with hindsight, and those are the most-traded ones. The fair version:
L1 pool = every USD coin on Coinbase today (stablecoins, wrapped and staked tokens, gold token left out). Each day the 6 with the highest trailing 30-day dollar volume
(BTC and ETH aside; a coin needs 30 days of history) may open new longs, and only while Bitcoin is above its 50-day average. v3 coin rules otherwise. BTC, ETH and the
5 stock/metal tickers unchanged. Test (b) vs G; luck test on the added-coin legs. L2 = L1 with the top 3 instead of 6, L3 = top 10 (to see whether 6 is a knife-edge; not selections).
Coins Coinbase delisted are missing from its API, so this is still survivor-tilted.

---

## SMC Fib engine — round 5 plan: large stocks alongside AAPL (written before any run, 2026-11-25 about 15:19 ET)

Why: Blake asked for other stocks like Apple; round 4 only had 59 mostly mid-cap stocks. Hourly bars for large caps come from Yahoo, which only goes back to
2023-12-29 (the same span AAPL itself has in every earlier test). So: trading window 2024-03 to 2026-11, halves 2024-03..2025-06 and 2025-07..2026-11. Short; said so in the result.
Lists fixed by what was knowable at the start of 2024 (no picking by later results):
T1 the "Magnificent 7" as named in 2023: AAPL + MSFT, GOOGL, AMZN, NVDA, META, TSLA
T2 the 20 largest US stocks at end-2023: AAPL MSFT GOOGL AMZN NVDA META TSLA BRK-B LLY AVGO JPM V UNH XOM MA JNJ PG HD COST MRK
T3 the Dow 30 as of 2024-01-01: AAPL AMGN AXP BA CAT CRM CSCO CVX DIS DOW GS HD HON IBM INTC JNJ JPM KO MCD MMM MRK MSFT NKE PG TRV UNH V VZ WBA WMT (any with no data are listed)
Rules: v3 file rules for stocks, long only, 1 bp a side. Baseline G = his 7 over the same dates.
For each list: (a) the added stocks alone: return, drop, Sharpe, both halves, luck test (same positions shifted in time), and against simply holding them at the same average weight;
(b) his 7 + the list at full risk per trade, at half risk, and with a stock risk budget (1% of equity shared across all stocks).
KEEP only if (a) positive in both halves with luck p < 0.10 and (b) Sharpe AND Calmar above G in both halves. Also shown with stock shorts on (one line each), and stock by stock for T1.

---

## SMC Fib engine — round 6 plan: commodities (written before any run, 2026-11-25 about 15:29 ET)

Data: the Alpaca route through Blake's Mac was blocked (folder request for the repo was refused by the app's safety check), so hourly bars are Yahoo's, which start 2023-12-29.
Hourly window therefore 2024-03 to 2026-11 (halves to 2025-06 / from 2025-07), the same as the large-stock test. To get a long history as well, a second read uses DAILY bars
(Yahoo, 2012-2026, halves 2012-2018 / 2019-2026) with the same rules on daily bars. Daily is a cousin of the algorithm, not the algorithm (round 3: daily bars alone 7.9% vs 17% on his 7).
Funds fixed by what they are (all listed long before 2024), costs 3 bp a side for commodity funds (wider spreads), long only, v3 stock rules:
C1 other precious metals: PPLT, PALL | C2 energy: USO, BNO, UNG, UGA | C3 industrial and farm: CPER, DBB, DBA, CORN, WEAT, SOYB | C4 broad baskets: DBC, PDBC, GSG
C5 miners and producers (stocks, not commodities): GDX, GDXJ, SIL, XME, COPX, URA | CA = C1+C2+C3+C4 (15 commodity funds)
For each group, hourly: alone (return, drop, Sharpe, halves, luck test, vs holding at the same weight); his 7 + group at full risk, half risk, and with one shared 1% budget for all metals+commodities.
Daily 2012-2026: each group alone and GLD+SLV alone, with the luck test.
KEEP a group only if: hourly alone positive in both halves with luck p < 0.10, AND his 7 + group has Sharpe and Calmar above G in both halves, AND the daily long-history book is positive in both halves.
If a group passes it is added to v3 as an option and the combined year-by-year is shown. If none pass, the best near miss is named as such.
