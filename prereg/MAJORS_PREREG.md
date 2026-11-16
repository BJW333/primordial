# MAJORS -- the video grid vs the trend ride on the biggest coins (pre-registration)

Written 2026-11-16, before any real return of this family was computed.
Script: scripts/majors_screen.py. Data: data/binance_1h (same files as the
memecoin screens; the big coins in it were excluded from every earlier test
today, apart from Bitcoin's 24-hour direction used as a condition).

## Why
Blake (15:43 ET): target BTC / ETH / SOL etc. too, and apply the MP4 video idea
(TikTok gold grid bot: buy each step down, no stop) to crypto.
Already known and NOT re-litigated here:
- fx_grid (2026-11-15): the same grid on the AUD/NZD gap failed in both windows.
- HYDRAGRID head-to-head backtest (Jul 2026, 15-minute bars, Jun 2021 -> Jun
  2026, SOL/ETH/LINK/AVAX): -29%/yr with no gate, -17%/yr with a trend gate,
  -20%/yr desktop version, vs holding -5%/yr. The bot was shut down Aug 31.
- Research sweep (same day): big liquid coins trend, small ones reverse.
So the prior is: the grid loses on big coins; the trend ride is the open
question. Both are tested side by side on identical data and costs.

## What is tested (frozen)
Universe each day: the 10 USDT coins with the highest median daily dollar volume
over the prior 30 days (20+ days of history, >= $1M), no stable / wrapped /
stock tokens. Outside the top 10: no new buys, open positions still managed.
Ten equal slots, no leverage. Decisions at closes, traded one hour later.
- G1 grid_no_stop: anchor = 480h mean of log price; step = 0.5 x std of the
  24h log change over the prior 1,440h; unit j (1..5) is held from the moment
  price is j steps below the anchor until it is back to j-1 steps; unit = 1/5
  of the slot.
- G2 grid_stop: G1 + sell everything at 6 steps below, locked until within 1 step.
- G3 grid_stop_up: G2 + new units only while price > its 4,800h (200-day) mean.
- T1 breakout: in when the daily close is above the highest close of the prior
  20 days; out when below the lowest close of the prior 10 days.
- T2 above_avg: in while the daily close is above its 50-day mean.
Costs: 0.10% each way (judged), 0.20% (double, part of the bar), 0.35% printed.
Not judged: HOLD (own every top-10 coin), and each row's profit vs HOLD scaled
to the same average amount invested.

## Verdict rules (frozen)
- EXPLORE 2021-06-01 .. 2025-10-31. Score = annualised Sharpe of daily profit.
  Winner = best of the five rows.
- Shuffle test, 200 runs: each coin's hourly returns divided by its trailing
  168h volatility, re-dealt in one common random order, multiplied back by the
  real volatility path; prices rebuilt; all five rows re-run; best Sharpe kept.
  p = (1 + shuffled bests >= winner) / 201.
- EXPLORE PASS = p <= 0.05 AND Sharpe >= 0.7 AND profit > 0 in each half AND
  Sharpe > 0 at double costs.
- HOLDOUT 2025-11-01 .. 2026-10-31: winner only, ONE look. FINAL PASS = Sharpe
  >= 0.7 AND profit > HOLD's profit x (winner's average invested share / HOLD's).

## Not allowed after the look
Changing step, anchor, unit count, stop, look-backs, costs, the top-10 rule, or
promoting a non-winner. Each would be a new family.

## Checked on fake data before the run (--smoke)
- Hand-made prices: the grid holds 2 units at 2.5 steps, sells one per step back,
  never exceeds 5, the stop sells all and locks; no buys outside the top 10; the
  trend rows enter and exit where they should.
- Dropping all later data leaves every earlier position unchanged.
- Fake coins with drift, a shared market move and wild spells but no pattern:
  1 of 80 runs under the 5% bar (9 under 10%, 17 under 20%, 40 under 50%).
- Planted snap-back -> a grid row wins and passes; planted trends -> a trend row
  wins and passes.
- Running the shuffle test in sittings gives the identical result.

## Known weaknesses, stated before the run
- History on disk starts 2021-01: one and a half crypto cycles. Binance has
  BTC/ETH back to 2017; not fetched.
- Hourly closes only: real grid orders fill inside the hour, better or worse.
- 0.10% a side assumes limit-order fills on big coins; a US retail venue may
  charge more (see the 0.35% column).
- The top-10 list is by Binance volume, which is not what a US venue lists.
- Long only. A row can "work" by sitting out bear markets; the shuffle test and
  the same-size HOLD comparison are there to separate that from luck.
- Prior odds stated before the run: grid rows pass ~1 in 20; a trend row passes
  explore ~1 in 4, explore and holdout ~1 in 8.

## Sign-off
NOT hand-signed. Blake proposed the idea in chat on 2026-11-16 at 15:43 ET
("what if we applied that idea to crypto"); he did not explicitly say to run it.
Design, thresholds and verdict rules were set by Claude without his review.

Code frozen before the re-run (sha256, first 16): majors_screen.py
6b4bd3b212976da5, combo_binance.py ecc6964187457c70. (First, voided run: commit c55e55b.)
Copy fault, recorded: commit 3fb5d1a says it holds the fix, but the fixed script had not
reached the Mac (the old file was still in place), so the 'second' run at ~16:55 ET was the
old code again: same void table, stopped at 69 of 200 shuffles, nothing new seen. Its
checkpoint was deleted. The fixed script is in the commit after 3fb5d1a.

Signed: ______________________   Date: ____________
