# VOLRIDE2 -- eight altered versions of the volume-spike ride (pre-registration)

Written 2026-11-16, before any real return of this family was computed.
Script: scripts/volride2_binance.py. Data: data/binance_1h (same files as
COMBO_BINANCE and VOLRIDE). Engine pieces reused: combo_binance.py (data cache,
universe filters).

## Why
VOLRIDE (round 1, same day): buy volume-spiked coins a trend indicator likes,
sell at +10% / +15%. Every one of 126 versions lost about the fee; the average
trade before costs was zero. Blake (15:02 ET): "come up with some ideas to alter
my idea to make it work and test them". This is that test. It is a NEW family
with its own rules; nothing here re-scores a round-1 rule.

## What is tested (frozen)
Base universe and "spiked" exactly as round 1: USDT coins, no stable / wrapped /
stock tokens, >= $1M a day (median of the prior 30 days), 20 biggest left out;
spiked = 3h volume >= 2x own pace (median hour of the prior 7 days), among the
100 biggest spikes that hour.

Eight entry signals, each known at the hour's close:
1. trend -- spiked, up 5%+ over 24h, above its 24h average, Bitcoin up over 24h.
2. extreme -- spiked at 8x pace or more, up 3%+ over 3h.
3. washout -- spiked, down 8%+ over 3h.
4. second_leg -- highest close of the last 48h is 25%+ above the close 96h ago,
   a 2x volume spike happened in the last 48h, price now 10%+ below that high
   and 5%+ above the 96h-ago close, and this hour closed up. (In the universe;
   need not be spiked right now.)
5. young -- spiked, up 3%+ over 3h, first Binance bar 90 days ago or less.
6. hot_market -- spiked, up 3%+ over 3h, and the share of universe coins at 2x
   pace this hour is at or above the 90th percentile of the prior 90 days.
7. top3 -- one of the 3 biggest spike ratios this hour (and >= 2x), up 3%+ over 3h.
8. base_break -- spiked, close above the highest close of the prior 7 days, and
   the prior 7 days' closes spanned 20% or less.

Two exits (buy next hour's open; 0.35% each way, double cost shown):
- A cap: resting sell +10%; sold at an hourly close 10%+ below the buy;
  else the close 12h after buying. One trade per coin per 13h block.
- R run: no cap; sold at the first hourly close 15%+ below the highest close
  since buying (buy price = first high); else the close 168h after buying.
  One trade per coin per 169h block.

Tests = 8 signals x 2 exits, minus trend + cap (round 1's winner) = 15.

## Verdict rules (frozen)
- EXPLORE 2021-06-01 .. 2025-10-31. A trade may only start if its longest
  possible life ends before 2025-11-01 (no holdout price is touched).
- Score = mean of daily total profit after costs / (its standard deviation /
  sqrt(days)), all days of the window counted, no-trade day = 0.
- Winner = best score among tests with >= 500 trades on >= 150 days.
- Shift test, 300 runs: all signals moved later by one common random number of
  hours (750 .. window-750, wrapping), all 15 re-scored, best kept.
  p = (1 + shifted bests >= winner) / 301.
- EXPLORE PASS = p <= 0.05 AND mean trade > 0 after costs AND > 0 at 2x costs.
- HOLDOUT 2025-11-01 .. 2026-10-31: winner only, ONE look.
  FINAL PASS = >= 60 trades, mean trade > 0 after costs, score >= 2.
- Controls printed, not judged: every universe coin-hour, and every spiked
  coin-hour, with each exit.
- The full 15-row table is saved in out/volride2_explore.json.

## Not allowed after the look
Changing any threshold, target, stop, hold, cost, or universe; promoting a
non-winner; flipping a signal; adding a signal. Each would be a new family.

## Checked on fake data before the run (scripts/volride2_binance.py --smoke)
- Both exits book hand-made trades correctly (8 cases).
- Dropping all later data leaves every earlier signal unchanged.
- Fake noise with a shared market move, wild spells, volume tied to price
  moves, staggered listings; costs off: 5 of 200 runs under the 5% bar
  (2.5%; under 10%: 8, under 20%: 16, under 50%: 76) -- slightly strict.
- Same noise WITH costs fails. A planted bounce after washouts is found.
- Stress, not a pass/fail check: adding a 60-day stretch where every coin
  drifts up 0.15% an hour gave 16 of 200 under the bar, 15 of them
  second_leg + run. Reading: if a signal fires mostly inside a strong bull
  stretch and the stretch continues, the shift test counts that as skill. So a
  PASS must be read with the by-year line, and the holdout is the judge.
- Sittings (cache + checkpoint) give results identical to a single run.

## Known weaknesses, stated before the run
- Third family on this explore window today (298 + 126 + 15 tests). The explore
  p-value covers these 15 only.
- The signals were chosen AFTER seeing explore-window results of the first two
  families (a +10% hour was followed by -1.2% before costs; "quiet_dip" was in
  10 of the top 12 combo rules; round-1 trend rules were ~0). washout and
  second_leg lean on that. Their explore numbers are therefore flattered; only
  the holdout is clean.
- Hourly bars, no lows: stops act on closes; real stops would differ.
- Trades of one coin can overlap across a block boundary; many coins trade the
  same days. The score works on daily totals, which handles the second, not
  fully the first.
- 0.35% a side is a guess for $1M-a-day coins; washout entries (panic) and
  top3 / extreme entries (thin, fast) likely cost more than average.
- Prior odds stated before the run: about 1 in 4 that anything passes explore;
  about 1 in 10 that something passes explore and the holdout.

## Sign-off
NOT hand-signed. Blake authorized the test in chat on 2026-11-16 at 15:02 ET
("come up with some ideas to alter my idea to make it work and test them").
Design, thresholds and verdict rules were set by Claude without Blake's review
before the run; recorded here as such.

Code frozen before the run (sha256, first 16): volride2_binance.py
3d2775bd3d05a33b, combo_binance.py ecc6964187457c70.

Signed: ______________________   Date: ____________
