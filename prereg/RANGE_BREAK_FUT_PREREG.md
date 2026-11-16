# RANGE_BREAK_FUT -- RANGE_BREAK at futures fees and futures hours (pre-registration)

Written 2026-11-16, before this version was run on real prices.
Script: scripts/range_break_futures.py. Blake, 18:30 ET: "ig we can test it with
futures"; 18:38: "test them".

## What this is and is not
The same rule on the same two coins and years RANGE_BREAK already used (it passed the
house bar on spot prices at 10 bp a side and failed goal fit). This is NOT new evidence
that the effect exists. It is an implementation estimate: what is left at futures fees,
without weekends, with the cautious entry.

## Rule (frozen; full text in the script header)
Binance spot hourly bars for BTC and ETH cut into CME sessions (6pm -> 5pm New York,
Monday-Friday). Expected move = standard deviation of the last 30 session returns x
1.13. ceiling = last session's close x (1 + expected move); session opens under it;
break = first hour whose high is over it; buy at the CLOSE of that hour (not in the
last hour); sell at the session close. Long only, 1% / expected move, BTC + ETH equal
weight, 5 bp a side.

## Verdict (frozen): PASS only if all six hold
1. At least 100 trades in each window.
2. Sharpe >= 0.5 in 2017-11 -> 2021-10.
3. Sharpe >= 0.7 in 2021-11 -> 2026-10.
4. 50/50 equal-risk monthly blend with CHIMERA > 1.42.
5. Whole-period Sharpe > 0 at double costs.
6. Luck test: whole Sharpe above 95% of 500 RANDOM books (same number of trades per
   coin, random sessions, bought at the close of the real trades' hours).
GOAL FIT, reported with any pass: daily correlation with Bitcoin <= 0.30; yearly return /
worst drop >= 1.7.
Info rows, not judged: each coin alone; filled at the ceiling; 2 and 10 bp a side; all
seven days; Yahoo's futures bars.
- A PASS means the rule is worth a forward paper test on micro futures. It does not
  make it a main-strategy candidate unless goal fit also holds.
- Not licensed after the look: other look-backs, widths, exits, sessions, promoting an
  info row.

## Stated before the look
- Seen data throughout. Known: on spot, filled at the level, 10 bp a side: Sharpe 2.05
  (2017 -> 2021-03) and 0.75 after; buying the breaking hour's close made +64 / +29 bp
  (BTC) and +67 / +32 bp (ETH) before costs; Bitcoin correlation 0.41. So I expect this
  to pass legs 1-6 and to fail goal fit on the Bitcoin correlation.
- Spot hourly prices stand in for futures prices. Not modelled: the futures premium
  changing within a session, CME holidays, thin liquidity in the overnight hours, and
  contract rolls. Yahoo's futures daily bars were tried and dropped as the main data
  (median 46 bp gap between one close and the next open; unclear bar hours).
- First version of this script used a fake-data generator that did not match the rule's
  volatility estimate and gave 14 false passes of 20 on noise; it was replaced before
  any real return was seen. With entry at an hour's close there is no fill-at-level
  assumption left to go wrong: noise gives +4.6 bp, 0 false passes of 16.
- "Filled at the level" shows +24 bp on noise fake data (hourly steps jump the level);
  it is an info row.
- Prior odds: PASS about 2 in 3; PASS with goal fit about 1 in 10.

## From counts alone (no return seen)
2,402 sessions per coin, 2017-08-17 -> 2026-10-30. Tradable breaks (not in the last
hour): BTC 467 (early 197, recent 270), ETH 439 (177 / 262). With weekends kept there
would be 732 and 754 breaks: weekends are about a third of them. Breaks cluster 8am-noon
New York.
One fix made from counts alone: a session with an exchange outage blanked the close,
which switched the rule off for the next 30 sessions (2018-2021 lost about 45% of
sessions). The close is now the last hour's close whenever that bar exists and the
30-session window tolerates up to 5 gaps. BREAK_COINS, already run, has the same flaw
for about 130 days of 2021 (recorded in its ledger entry; not rerun).

## Sign-off
NOT hand-signed. Blake asked for the test in chat on 2026-11-16. Windows and legs were
set by Claude without his review.

Code frozen before the run (sha256, first 16): range_break_futures.py de14e278a82b2647.

Signed: ______________________   Date: ____________
