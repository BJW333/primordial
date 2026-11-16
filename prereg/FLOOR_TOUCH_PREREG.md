# FLOOR_TOUCH, stage 1 -- buy the S&P 500 at the bottom of the day's expected range (pre-registration)

Written 2026-11-16, before any of these rules was run on real prices.
Script: scripts/floor_touch.py. Blake, 17:38 ET: "test the idea".

## The idea (Blake, 2026-11-16)
Option prices give the day's expected range; option market makers' positions give
a ceiling and a floor; when a ceiling or floor lines up with the edge of the
range, trade the reversal. He also asked whether mechanisms that sorted trades
in earlier Primordial work could be built in.

## What stage 1 tests, and what it does not
- Tested: the expected range from the VIX (free), on the SPY 1-minute bars on
  disk, floor side, long only, plus two carry-overs from the combo screen
  (quiet volume, dip count) and volatility sizing from the breakout work.
- NOT tested: the market-maker ceiling / floor. That needs option-chain history
  (QuantConnect) and is stage 2. The VIX range stands in for "option pricing";
  historical volatility is not used separately.

## Rules (frozen; full text in the script header)
floor = yesterday's close x (1 - yesterday's VIX / 100 / sqrt(252)); the day must
open above it; touch = first 1-minute low at or under it, 9:30 -> 3:29pm.
- BASE: buy at the next minute's close, sell at the 3:59 close.
- QUIET: BASE, only when the 30-minute volume ratio at the touch is under the
  median ratio of all earlier touches (20 needed).
- DIPCOUNT: buy one minute after the 5-minute bar confirming the third or later
  lower low in a row that closed at or under the floor.
- BOTH: DIPCOUNT, only when its volume ratio is under the median of all earlier
  DIPCOUNT signals (20 needed).
Every trade sized to 1% / the day's expected move. Costs as E-mini futures
(1 tick + $2.50 a side). One trade a day at most; flat overnight.
Info rows, not judged: BASE_FLAT, HALF (0.5x), WIDE (1.5x), CEIL (short the top).
Control, must fail: RANDOM (BASE's trade count, random days, BASE's clock times).

## Verdict (frozen), per judged row: PASS only if all hold
1. At least 100 trades.
2. Sharpe >= 0.5 in 2016-01 -> 2021-10.
3. Sharpe >= 0.7 in 2021-11 -> end.
4. 50/50 equal-risk monthly blend with CHIMERA > 1.42.
5. Whole-period Sharpe > 0 at double costs.
QUIET / DIPCOUNT / BOTH count as an improvement only if they pass AND beat
BASE's whole-period Sharpe.
- Any judged row passes -> stage 2 is owed (rebuild the market-maker floor from
  option chains and test the days where it lines up with the range). A pass
  here is not a strategy.
- No row passes -> stage 1 closed. Stage 2 is then not owed; running it anyway
  would be a new pre-registered test on real chain data, Blake's call.
Not licensed after the look: other range widths, other exit times, stops, other
volume windows or dip counts, promoting an info row, flipping a rule.

## Stated before the look
- KILL-ONLY. Two other rules were already run on these same minutes
  (spy_noise_band, late_trend). I know that leaving the normal intraday range
  tended to continue slightly and that a VIX stand-in for dealer positioning
  separated nothing. A pass on seen years would still need unseen years.
- Four judged rows, one history: about a 1-in-6 chance that some row passes by
  luck if each had a 5% chance alone. On pure-noise fake histories the measured
  rate was 0 of 48.
- The long side buys on down days, so the blend leg and the average in
  CHIMERA's bad months are where it is most likely to fail even with an edge.
- Prior odds: BASE passes about 1 in 10; any row passes about 1 in 6.

## One change made from counts alone (no return seen)
QUIET was first "volume ratio under 1.0". The --counts mode (trade counts only)
showed that fires on 11% of touches (42 trades; BOTH 27), under the 100-trade
floor: the market is rarely quiet in absolute terms while falling to the floor.
Changed to "quieter than the median earlier touch" (181 trades; BOTH 158).
Counts as frozen: BASE 368, QUIET 181, DIPCOUNT 298, BOTH 158, of 2,704 full
days 2016-01-04 -> 2026-11-09.

## Checked on fake data before the run (--smoke)
Random-walk minutes: all four rows FAIL, RANDOM fails. Bounce planted after a
floor touch: BASE passes (and the others, none better than BASE), RANDOM fails.
Bounce planted only on quiet touches: QUIET passes and beats BASE. 12 further
noise histories: 0 false passes of 48. Dropping later days leaves the earlier
trades unchanged (no look-ahead).

## Sign-off
NOT hand-signed. Blake asked for the test in chat on 2026-11-16 at 17:38 ET
("test the idea"). The rows and the five legs were set by Claude without his
review.

Code frozen before the run (sha256, first 16): floor_touch.py 3c8dcee1e4382ac9.

Signed: ______________________   Date: ____________
