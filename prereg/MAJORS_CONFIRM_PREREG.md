# MAJORS_CONFIRM -- the breakout ride on unseen years (pre-registration)

Written 2026-11-16, before the 2017-2020 data was downloaded.
Script: scripts/majors_confirm.py (all trading logic imported unchanged from
scripts/majors_screen.py as committed in 2f6e3b0).

## Why
MAJORS (same day): breakout = buy a 20-day closing high, sell a 10-day closing
low, on the 10 most-traded coins, 10 equal slots, long only, 0.10% a side.
2021-06 .. 2025-10: +35.1% a year, Sharpe 1.05, worst drop -36%, both halves up,
but the luck test over five rows gave p = 0.184 -> EXPLORE FAIL, "not proven".
The MAJORS close-out licensed exactly one follow-up: the frozen row on data not
yet fetched or seen. Blake (16:23 ET): "explain what that is to me and run it".

## What is run (frozen)
- Data: Binance public archive, hourly, every USDT pair, 2017-08 .. 2020-12,
  saved to data/binance_1h_early (the 2021+ folder is not touched).
- Judged window 2018-01-01 .. 2020-12-31. 2017-08 .. 2017-12 is warm-up.
- One row: breakout. Nothing about it, the universe, the slots or the cost is
  changed. The other four MAJORS rows are computed by the shared code but are
  not printed, scored or looked at.
- One data rule, fixed before seeing the data: an hour in which no coin on the
  exchange has a bar is an exchange outage; every coin gets a flat bar for it.
  A hole of more than 24 hours in one coin while others trade still ends that
  coin (the LUNA rule from MAJORS).

## Verdict (frozen) -- one row, one look
CONFIRMED only if all five hold:
1. Sharpe >= 0.7 over the judged window;
2. profit > 0 in each half (2018-01 .. 2019-06 and 2019-07 .. 2020-12);
3. Sharpe > 0 at double costs (0.20% a side);
4. total profit > HOLD's total profit x (breakout's average invested share /
   HOLD's) -- it must beat simply owning the same coins at the same size;
5. luck test p <= 0.05: 200 runs with every coin's standardised hourly moves
   re-dealt in one common random order (real volatility path kept), the breakout
   row re-run each time; p = (1 + runs with Sharpe >= real) / 201.
Anything else: NOT CONFIRMED, and the row is closed on this exchange's data.

## If CONFIRMED
Nothing is traded and the held-back year (2025-11 .. 2026-10) is NOT opened
automatically. Opening it is a one-time look and is Blake's decision.

## Not allowed after the look
Other look-backs, exits, top-N, sizing, costs, windows, a different exchange's
data to "try again", or reading off the other four rows.

## Checked on fake data before the run (--smoke)
The outage rule (a 30-hour hole in every coin is bridged, a 40-hour hole in one
coin still splits it, prices otherwise untouched); noise with drift: 1 of 40
runs under the 5% luck bar, 6 under 20%, 0 confirmed outright; planted trends:
confirmed.

## Known weaknesses, stated before the run
- This period is inside the sample of published trend-following papers
  (Zarattini-Pagani-Barbon 2015-2025), so a good result is partly expected and
  is weaker evidence than a result on years after publication.
- Binance listed few USDT coins in 2017-2018, so "top 10" may be most of the
  list early on and some slots may sit empty.
- Three years, one exchange, hourly closes, long only.
- HOLD lost heavily in 2018; a rule that simply sat out would pass leg 4. Legs
  1, 2 and 5 are there for that.
- Prior odds stated before the run: about 1 in 3 that all five legs hold.

## Sign-off
NOT hand-signed. Blake asked for this run in chat on 2026-11-16 at 16:23 ET.
The pass bar was set by Claude without his review.

Code frozen before the download and the run (sha256, first 16): majors_confirm.py
ba9f10f984d1ab5b, majors_screen.py 6b4bd3b212976da5, combo_binance.py
ecc6964187457c70.

Signed: ______________________   Date: ____________
