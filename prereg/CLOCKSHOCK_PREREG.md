# CLOCKSHOCK -- time-of-day and crash-rebound on the 10 biggest coins (pre-registration)

Written 2026-11-16, before any real return of this family was computed.
Script: scripts/clockshock_screen.py (data, universe, slots, shuffle and scoring
come from scripts/majors_screen.py).

## Why
Blake (16:08 ET): "there has to be some higher frequency structural strategy
that works in crypto". Already closed in this repo and not re-run: funding-rate
carry and cash-and-carry (yields collapsed), funding-extreme absorption,
Kalshi/Polymarket cross-venue gaps, 5-minute spike riding, minute-scale dip
timing on BTC (real but 3-16 bp against ~70 bp costs), grids (three times).
Two structural effects with a published source that the hourly data on disk can
test:
- CLOCK. Quantpedia (Gemini hourly BTC, 2015-2022, later extended): returns
  bunch into 21:00-23:00 UTC, when every major stock market is closed; and
  NYSE-hours returns were stronger and steadier than the rest of the day.
- SHOCK. Miralles-Quiros & Miralles-Quiros (J. Applied Economics 2022): Bitcoin
  overreacts after large negative hourly moves, with the reversal building over
  6-24 hours. Mechanism: forced liquidation of leveraged longs.

## What is tested (frozen)
Universe, slots, data: as MAJORS (10 most-traded USDT coins each day, 10 equal
slots, long only, a hole > 24h ends a coin).
- K1 late_us: hold every top-10 coin during the bars starting 21:00 and 22:00 UTC.
- K2 us_hours: hold during the bars starting 15:00..20:00 UTC, Monday-Friday.
- Crash hour: hourly return <= -2% AND <= -4 x the trailing 168h standard
  deviation of hourly returns (prior hours only), coin in the top 10.
- S1 rebound_6h: buy at the crash hour's close, hold 6 hours.
- S2 rebound_24h: hold 24 hours.
- S3 rebound_mkt: S2, only if BTC's same hour was <= -2% and <= -3 x its own
  trailing deviation.
  A new crash while holding extends the hold.
Costs 0.10% a side (judged). Printed for information: Sharpe before costs, at
double costs (part of the bar), and for rebound rows entered one hour late.

## Verdict rules (frozen)
- EXPLORE 2021-06-01 .. 2025-10-31. Score = annualised Sharpe of daily profit.
  Rebound rows are judged only with >= 100 trades. Winner = best judged score.
- Shuffle test, 200 runs, as MAJORS (standardised hourly moves re-dealt in one
  common random order, real volatility path kept); best judged row each run.
- EXPLORE PASS = p <= 0.05 AND Sharpe >= 0.7 AND profit > 0 in each half AND
  Sharpe > 0 at double costs.
- HOLDOUT 2025-11-01 .. 2026-10-31, winner only, ONE look: Sharpe >= 0.7 and
  profit > 0.

## Not allowed after the look
Other hours, other weekdays, other crash sizes or holds, other costs, promoting
a non-winner, a short version. Each would be a new family.

## Checked on fake data before the run (--smoke)
Hand-made prices (clock rows earn exactly their bars; coin-only vs market-wide
crash; crash hour never earned; late entry; costs paid twice per trade); no
look-ahead; noise: 5 of 100 runs under the 5% bar (8 under 10%, 14 under 20%,
51 under 50%; 4 of 100 met every pass condition, which is the false-pass rate
of explore by itself); planted clock drift and planted bounce each found by the
right row.

## Known weaknesses, stated before the run
- Arithmetic first: K1 trades in and out every day, so it pays 0.20% a day in
  costs. The published effect is about 0.04-0.05% an hour. K1 is expected to
  fail after costs; the before-cost column says whether the effect is there.
- This explore window has now been used by MAJORS (same coins): the grid rows
  there lost money buying dips against a 20-day average, which is a (slower)
  cousin of the rebound rows. Seen before designing this.
- Hourly closes: a real crash-buyer fills inside the hour, better or worse.
- Crash trades are few and bunch into a handful of days.
- Prior odds stated before the run: K1/K2 pass ~1 in 30; a rebound row passes
  explore ~1 in 6.

## Sign-off
NOT hand-signed. Blake stated the goal in chat (16:08 ET) but did not ask for
this specific test; design and thresholds set by Claude without his review.

Code frozen before the run (sha256, first 16): clockshock_screen.py
bb53a7ee67ca1d88, majors_screen.py 6b4bd3b212976da5, combo_binance.py
ecc6964187457c70.

Signed: ______________________   Date: ____________
