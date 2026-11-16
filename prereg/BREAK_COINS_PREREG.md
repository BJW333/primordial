# BREAK_COINS -- the break-of-the-top rule on large coins other than Bitcoin and Ether, with three combinations (pre-registration)

Written 2026-11-16, before any of these rules was run on real prices of these coins.
Script: scripts/break_coins.py. Blake, 18:38 ET: "test them" (the batch in
claude/2026-11-16-range-break-combos.md).

## Why these coins
RANGE_BREAK used up Bitcoin and Ether history for this rule. The coins here (the 10
most-traded on Binance each day after BTC and ETH: SOL, BNB, XRP, DOGE, ADA and
whatever else was large at the time, 93 coins in all) were never run through it.

## Rules (frozen; full text in the script header)
Expected move = standard deviation of the last 30 daily returns x 1.13. ceiling =
yesterday's close x (1 + expected move); the day opens under it; break = first hour
whose high is over it; BUY AT THE CLOSE OF THAT HOUR (not at the level); sell at the
day's close (midnight UTC). Long only, 1% / expected move in one of 10 slots, 10 bp a
side. Binance hourly bars, 2021-03-01 -> 2026-10-31.
- PLAIN: the base rule.
- NO_PUSH: only when taker-buy share of the breaking hour's dollar volume <= 0.50
  (aggressive sellers at least matched aggressive buyers while price broke up).
- QUIET: only when the last 7 days' volatility <= 0.75 x the last 30 days'.
- MINUS_BTC: PLAIN with the same dollars of Bitcoin short from entry to the day's
  close; 20 bp a side in total.

## Verdict (frozen), per row: PASS only if all six hold
1. At least 100 trades in each window.
2. Sharpe >= 0.5 in 2021-03 -> 2023-12.
3. Sharpe >= 0.7 in 2024-01 -> 2026-10.
4. 50/50 equal-risk monthly blend with CHIMERA > 1.42.
5. Whole-period Sharpe > 0 at double costs.
6. Luck test (300 books) share <= 0.05: PLAIN and MINUS_BTC against random coin-days
   from the same universe at the real entry hours; NO_PUSH and QUIET against books that
   keep the same number of PLAIN trades at random.
NO_PUSH and QUIET count as an improvement only if they pass AND beat PLAIN's whole Sharpe.
EFFECT (weaker, per row): CONFIRMED if the average trade before costs is above the
row's round trip with t >= 2 on daily totals and luck share <= 0.05.
GOAL FIT, reported for every row: daily correlation with Bitcoin <= 0.30; yearly return /
worst drop >= 1.7. A pass that misses either is not a main-strategy candidate.
Info rows, not judged: PLAIN filled at the level; PLAIN at 35 bp a side; PUSH and LOUD
(the trades the filters drop); by coin; by year.
Not licensed after the look: other thresholds, look-backs, exits, list sizes, dropping
coins, promoting an info row, flipping a filter.

## Stated before the look
- Known from earlier work on these same coins and years: a 20-day breakout rule on
  Binance's top 10 made about +35% a year 2021-2025 and moved with Bitcoin (0.6-0.7);
  holding the top-10 list loses heavily; on small coins outside the top 20, chasing a
  +10% hour lost money. So "breaks continue in large coins" is not a blind guess.
- Four judged rows on one history: roughly a 1-in-5 chance one passes by luck if each
  had a 5% chance alone. On noise: 0 false passes of 24.
- The thresholds 0.50 and 0.75 were written before the counts and kept. Counts: NO_PUSH
  777 trades (370 / 407), QUIET 1,107 (515 / 592).
- NO_PUSH comes from a study at a horizon of minutes; here the hold is hours.
- The memecoins in the list (PEPE, WIF, SHIB) trade at wider spreads than 10 bp a side
  assumes in fast markets.
- Power on fake data: PLAIN fails at a planted +26 bp a trade (Sharpe 0.35) and passes
  at +56; MINUS_BTC needs about +85. Hence the EFFECT verdict.
- "PLAIN at the level" shows +34 bp on pure-noise fake data (hourly steps jump over the
  level). It is an info row for that reason; on real BTC / ETH the breaking hour closed
  only 2 to 12 bp above the level.
- Prior odds: PLAIN effect confirmed about 1 in 2, PLAIN passes about 1 in 4, with goal
  fit about 1 in 12; NO_PUSH or QUIET an improvement about 1 in 8 each; MINUS_BTC passes
  about 1 in 10.

## From counts alone (no return seen)
3,995 breaks on 93 coins (1,839 / 2,156 by window). Most traded: SOL 457, BNB 440, XRP
413, DOGE 322, ADA 221, SUI 166, PEPE 162. Breaks cluster at 12:00-17:00 UTC.

## Checked on fake data before the run (--smoke)
Noise: all four fail (PLAIN -2.4 bp). Own-coin continuation planted after every break:
PLAIN and MINUS_BTC pass. Planted only after no-push breaks: NO_PUSH passes and beats
PLAIN. 6 noise histories: 0 false passes of 24.

## Sign-off
NOT hand-signed. Blake asked for the test in chat on 2026-11-16 at 18:38 ET. Rows,
thresholds and legs were set by Claude without his review.

Code frozen before the run (sha256, first 16): break_coins.py a1422681084cae95.

Signed: ______________________   Date: ____________
