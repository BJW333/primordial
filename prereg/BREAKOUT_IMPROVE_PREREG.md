# BREAKOUT_IMPROVE -- six changes meant to make the breakout ride steadier and safer

Written 2026-11-16, before any of the six was run on real data.
Script: scripts/breakout_improve.py (base logic imported unchanged from
majors_screen.py; the script checks it reproduces the registered row first).

## Why
BREAKOUT_5Y: the rule made 18% a year over 2021-11 .. 2026-10 with a 36% worst
drop, two years under water, the profit in about ten trades, and only one
setting working; the held-back year failed its bar. Blake, 17:13 ET: "come up
with some ideas to improve it to align with my goal of a steady safe algo and
then test them as you go". Goal on file: about 17% a year, worst drop near 10%.

## The six changes (frozen; every number below was fixed before running)
1. vol_size: slot x min(1, 0.60 / the coin's yearly swing), swing = standard
   deviation of the last 30 daily returns x sqrt(365), fixed when the trade opens.
2. btc_trend: new buys only if Bitcoin's daily close is above its 200-day
   average (at least 100 days of history); open trades exit by the normal rule.
3. book_vol: the whole book x min(1, 0.15 / its own yearly swing over the last
   30 days, through yesterday); resizing pays the same 0.10% cost.
4. ensemble: equal average of six settings (10/5, 15/8, 20/10, 30/15, 40/20,
   55/20) -- the same six already shown as "neighbouring settings".
5. top5: the 5 most-traded coins instead of 10, 5 equal slots.
6. safe: 1 + 2 + 3 + 4 together.
Not included, on purpose: picking a single better setting; picking coins that
won (SOL, XRP, DOGE); anything needing futures or shorting.

## Two periods
- DESIGN 2021-11-01 .. 2026-10-31: fully seen; the changes were thought up
  after reading its year-by-year and coin-by-coin tables. A change helping
  here proves little.
- CHECK 2018-01-01 .. 2020-12-31: run so far only with the base rule and the
  six single settings. This is the period that can say something.

## Verdict rules (frozen)
Holding less always shrinks drops (the CHIMERA lesson), so size-free measures:
- Sharpe of daily profit;
- return per unit of worst drop = average yearly profit / worst drop, both as
  plain sums.
IMPROVES = in BOTH periods, Sharpe >= base + 0.10 AND return-per-drop > base.
GOAL MET = in BOTH periods, at the largest size whose worst drop is 10% (total
invested never above 100%), yearly return >= 17%.
Six variants are tried; with both periods required, one passing by luck is
possible but not likely; a pass is a lead to confirm on another venue's data,
not a finished strategy.

## Stated before the run
- The base rule's return per unit of worst drop is about 0.5-0.9; the goal
  needs about 1.7 held in both periods. Prior odds that any variant meets the
  goal: under 1 in 10. Prior odds that at least one "improves": about 1 in 3.
- A market filter of this kind failed on CHIMERA (S&P under its 200-day
  average), and volatility targeting failed there too.
- After this, both periods are spent for these changes as well.

## Sign-off
NOT hand-signed. Blake asked for improvements to be designed and tested in chat
on 2026-11-16 at 17:13 ET; the list and the rules were set by Claude without
his review.

Code frozen before the run (sha256, first 16): breakout_improve.py
e9a3a97f21a5ba2b, majors_screen.py 6b4bd3b212976da5, majors_confirm.py
ba9f10f984d1ab5b.

Signed: ______________________   Date: ____________
