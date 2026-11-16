# BREAK_X -- buy a break of the top of the day's expected range in stock, bond, metal and oil funds and big stocks (pre-registration)

Written 2026-11-16, before this rule was run on any price before 2012-07.
Script: scripts/break_x.py. Blake, 18:32 ET: "why are we just testing this idea with
crypto tho why nit other asset classes"; 18:38: "test them".

## What is already known
FLOOR_TOUCH_X's info rows (2012-07 on, option-index range): shorting this break lost a
few bp a trade in these 17 assets (simple average 4.5 bp; 15 of 17 the same sign), so
buying it made that before costs. That window is SEEN. Nothing before 2012-07 was
looked at: UNSEEN (2000-01 -> 2012-06).

## Rule (frozen; full text in the script header)
Expected move = standard deviation of the last 30 daily returns x 1.13. ceiling =
yesterday's close x (1 + expected move); the day opens under it; buy-stop at the
ceiling filled AT the ceiling when the day's high is over it; sold at the close. Long
only, sized 1% / expected move. Costs 1 or 2 bp a side plus 1 bp a trade for the stop
filling above the level. 18 assets in 6 classes (SPY is included this time). Yahoo
adjusted daily bars 1999 -> 2026-11-13.
Judged rows: BOOK (six classes, equal weight) and NONSTOCK (metals, oil, bonds).

## Verdict (frozen), per row: PASS only if all six hold
1. At least 100 trades in each window.
2. Sharpe >= 0.5 in 2000-01 -> 2012-06 (unseen).
3. Sharpe >= 0.7 in 2012-07 -> 2026-11 (seen).
4. 50/50 equal-risk monthly blend with CHIMERA > 1.42.
5. Whole-period Sharpe > 0 at double costs.
6. Luck test: whole Sharpe above 95% of 300 RANDOM books (per asset the same number of
   trades, random days, open to close).
EFFECT (weaker): CONFIRMED on unseen years if their average trade before costs is above
4 bp with t >= 2 on daily totals.
Info rows: each class; the last five years; per asset by window.
Not licensed after the look: other look-backs or widths, exits, dropping assets,
promoting a class or an asset.

## Stated before the look
- I expect a FAIL on leg 3: the seen window's effect (about 4.5 bp) is the size of the
  costs here. The open question is only how big it was before 2012.
- The published S&P version (spy_noise_band) scored Sharpe 0.37 on our data against
  1.33 in the paper and about zero since mid-2024.
- The fill at the level is optimistic. On real BTC / ETH the breaking hour closed 2 to
  12 bp above the level; for these assets a few bp is the whole effect. A pass here
  would owe a minute-bar check before anything else.
- Daily highs from Yahoo for 1999-2008 contain bad prints. A false high makes a fill
  that then loses to the close, so the error works against the rule.
- Long only in mostly stock funds: correlated with the market by construction.
- Prior odds: effect confirmed on unseen years about 1 in 2; either row passes about
  1 in 20.

## From counts alone (no return seen)
Fills per asset: unseen 234 to 695, seen 397 to 812; about 20,000 in all.

## Checked on fake data before the run (--smoke)
Noise: both rows FAIL (+2.4 and -2.5 bp). Bull market with no continuation: both FAIL.
Planted continuation: both PASS. 0 false passes of 20.

## Sign-off
NOT hand-signed. Blake asked for the test in chat on 2026-11-16. Windows and legs were
set by Claude without his review.

Code frozen before the run (sha256, first 16): break_x.py bb551228f2c42e10.

Signed: ______________________   Date: ____________
