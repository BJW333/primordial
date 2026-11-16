# RANGE_BREAK -- alteration C: in Bitcoin and Ether, buy a break of the top of the day's expected range (pre-registration)

Written 2026-11-16, before this rule was run on the 2017-01 -> 2021-03 window.
Script: scripts/range_break_crypto.py. Blake, 18:03 ET: "test all of them" (alterations
A, B, C from claude/2026-11-16-floor-touch-alterations.md).

## Where it comes from (what is already known)
FLOOR_TOUCH_X, today: shorting the top of the option-implied range lost 34.8 bp a
trade in BTC (t -3.0, 406 trades) and 41.2 bp in ETH (t -2.6, 462) before costs, on
Binance, 2021-03 -> 2026-10. Buying that break therefore made the same before costs
on those years. That window is SEEN. This is a flip chosen after a failed result, so
the test is whether it holds on years that run never touched.

## Rule BREAK (frozen; full text in the script header)
Expected move = standard deviation of the last 30 daily returns x 1.13 (Deribit's
option index does not exist before 2021-03; 1.13 is the average amount option prices
have run above actual movement since 2021, from the Bitcoin insurance screen).
ceiling = yesterday's close x (1 + expected move); a resting buy-stop there is filled
AT the ceiling on any day whose high is over it; sold at that day's close (midnight
UTC). Long only, one trade per coin per day, sized 1% / expected move. 10 bp a side.
BOOK = BTC and ETH, equal weight. Coinbase daily bars (UTC), 2016-09 -> 2026-10.

## Verdict (frozen): PASS only if all six hold
1. At least 100 trades in each window.
2. Sharpe >= 0.5 in the UNSEEN window 2017-01-01 -> 2021-03-24.
3. Sharpe >= 0.7 in the SEEN window 2021-03-25 -> 2026-10-31.
4. 50/50 equal-risk monthly blend with CHIMERA > 1.42.
5. Whole-period Sharpe > 0 at double costs.
6. Luck test: whole Sharpe above 95% of 500 RANDOM books (same number of trades per
   coin, random days, same sizing, bought at the open, sold at the close).
EFFECT (second, weaker verdict): CONFIRMED if the unseen window's average trade before
costs is above the 20 bp round trip with t >= 2 on daily totals. Confirmed-but-not-PASS
= real and too small to be a strategy at these costs.
GOAL FIT, reported with any pass: daily correlation with Bitcoin <= 0.30; yearly
return / worst drop >= 1.7. A pass that misses either is not a main-strategy candidate.
Info rows, not judged: each coin alone; the option index as the range (2021-03 on);
35 bp a side; FADE (short the break).
Not licensed after the look: other look-backs or range widths, other exits, stops,
other coins, dropping a coin, promoting an info row.

## Stated before the look
- The unseen window is unseen for THIS rule only. I know Bitcoin's path over it, and
  that a 20-day breakout rule on Binance's top coins made +39% a year in 2018-2020
  (2018 -17%, 2019 +37%, 2020 +138%). BREAK is a relative of that rule.
- Coinbase is not independent of Binance for the seen years: the same coins on the
  same days. Only the 2017-01 -> 2021-03 window is new information.
- The trigger differs from FLOOR_TOUCH_X's (actual movement x 1.13 instead of the
  option index), so the seen window is also slightly different from what was looked at.
- The fill is optimistic: a buy-stop in a fast market fills above the level, and daily
  bars cannot show by how much. Double costs (leg 5) is the only allowance for it.
- At Blake's current Coinbase fee tier (about 35 bp a side) a +35 to +41 bp trade
  loses money. The judged cost (10 bp a side) assumes exchange fees at scale.
- Power, measured on fake data: a planted continuation of +36 to +44 bp a trade (the
  size seen in 2021-2026) gives a whole Sharpe near 0.65 and FAILS the bar; about +50 bp
  or more is needed. So PASS is unlikely even if the effect is real. That is why the
  EFFECT verdict is stated.
- BTC and ETH are close to one bet.
- Prior odds: EFFECT confirmed about 1 in 2; PASS about 1 in 8; PASS with goal fit
  about 1 in 15 (the rule is long crypto on up days).

## From counts alone (no return seen)
Fills: BTC 344 unseen / 447 seen; ETH 347 / 446; about 80 a year per coin. With the
option index as the range (2021-03 on): 413 and 465, against 406 and 462 on Binance.

## Checked on fake data before the run (--smoke)
Noise FAILS; a bull market with no continuation FAILS; planted continuation of about
+97 bp PASSES; 0 false passes in 20 noise / bull histories. Bug found and fixed on fake
data: the fake ceiling used a slightly different volatility estimate from the rule's,
so fills landed just above a crossing and every noise history passed (+60 bp a trade).
With the same estimate, noise gives -0.2 bp.

## Sign-off
NOT hand-signed. Blake asked for the test in chat on 2026-11-16 at 18:03 ET. Windows,
legs and the EFFECT rule were set by Claude without his review.

Code frozen before the run (sha256, first 16): range_break_crypto.py cf1729d18071590e.

Signed: ______________________   Date: ____________
