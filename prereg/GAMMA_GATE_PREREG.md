# GAMMA_GATE -- alteration B: fade the S&P's expected range only when option market makers are positioned against moves (pre-registration)

Written 2026-11-16, before the gate was applied to any real trade.
Script: scripts/gamma_gate.py. Blake, 18:03 ET: "test all of them".

## What is tested, and what is not
- Tested: a daily, whole-market estimate of market-maker positioning (SqueezeMetrics'
  GEX series, free CSV, 2011-05 on) used as an on/off gate on the FLOOR_TOUCH_X trade
  in SPY.
- NOT tested: the per-strike ceiling / floor ("walls") from option chains, and real
  dealer positions (Cboe Open-Close, paid). The GEX series is built from open interest
  with the usual guess that dealers are long the calls and short the puts, and it
  cannot see same-day options opened that day.

## Rule (frozen; full text in the script header)
Trade: SPY, floor = yesterday's close x (1 - yesterday's VIX / 100 / sqrt(252)); day
opens above it; resting buy at the floor, filled at the floor when the day's low is
under it; sold at the close; sized 1% / expected move; 1 bp a side.
Gate: HIGH = yesterday's GEX above the median of the 252 trading days ending
yesterday; LOW = at or below. Judged row HIGH = take the floor buy only on HIGH days.

## Verdict (frozen): PASS only if all six hold
1. At least 100 trades.
2. Sharpe >= 0.5 in 2012-07 -> 2021-10.
3. Sharpe >= 0.7 in 2021-11 -> end.
4. 50/50 equal-risk monthly blend with CHIMERA > 1.42.
5. Whole-period Sharpe > 0 at double costs.
6. Luck test: whole Sharpe above 95% of 1,000 books that keep the same number of
   floor fills chosen at random.
EFFECT (second, weaker verdict): the gate SORTS trades if average HIGH trade minus
average LOW trade is positive with t >= 2.
Info rows, not judged: LOW, ALL, TOP FIFTH, HIGH on both sides, HIGH ceiling short,
LOW-FOLLOW (buy a break of the top on LOW days), HIGH / LOW on QQQ, IWM, DIA.
- PASS -> owed: the per-strike version on option chains and data not used here.
- FAIL with SORTS -> the mechanism shows up but is not a strategy; the per-strike
  version stays worth a look.
- FAIL without SORTS -> the free form of the market-maker half is closed. The
  per-strike and real-positions versions are then a new decision for Blake, with this
  as the prior.
Not licensed after the look: other look-backs, other thresholds, GEX level instead of
rank, promoting an info row, flipping the gate.

## Stated before the look
- The ungated SPY trade is known: -2.0 bp a trade before costs on 521 fills.
- LATE_TREND (the mirror effect, with a VIX stand-in for positioning) was zero.
- The research found the mechanism in 10-minute volatility and order flow, not in a
  reversal held to the close.
- One judged row. On 20 pure-noise fake histories: 0 false passes, 1 false "sorts".
- Prior odds: SORTS about 1 in 5; PASS about 1 in 15.

## From counts alone (no return seen)
Days from 2012-07: HIGH 1,974, LOW 1,640. Floor fills: HIGH 233 (early 143, recent 90),
LOW 288 (179 / 109). Ceiling fills: HIGH 183, LOW 337. TOP FIFTH floor fills 84.
(Floors are hit less often on HIGH days, as the calmer-market research predicts.)

## Checked on fake data before the run (--smoke)
Noise: HIGH FAILS, gate does not sort. Bounce planted on HIGH days only (about +33 bp a
trade): HIGH PASSES, gate sorts. 20 noise histories: 0 false passes, 1 false "sorts".

## Sign-off
NOT hand-signed. Blake asked for the test in chat on 2026-11-16 at 18:03 ET. The gate
definition and the legs were set by Claude without his review.

Code frozen before the run (sha256, first 16): gamma_gate.py 5c56bda4cbed0d93.

Signed: ______________________   Date: ____________
