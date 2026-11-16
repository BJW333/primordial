# VOLRIDE (volume-spike ride) PRE-REGISTRATION -- frozen BEFORE --explore

## Question (Blake's idea, 2026-11-16)
Take the coins whose volume just spiked. Buy the ones a trend indicator
likes, take +10% or +15%, get out. Does any trend indicator pick the
winners well enough to make money after costs?

## Standing against this run, stated now
- Chasing has lost three times here: +10% hour -1.92%/trade (combo screen,
  this morning); 5-minute volume spike -0.39% at 30 min (pump v2); trend
  vote and breakouts dead on daily crypto.
- This morning's top rules on the same data were all dips, not trends.
- A capped winner (+10/+15%) against an open-ended loser needs a high hit
  rate: about 54% for +10% and 43% for +15% with a -10% stop at 0.7% costs.
- One thing in its favour, untested: a paper found bounce-back profits sit
  in thinly traded coins, so heavy-volume moves may be where trends continue.
- Prior looks at this data: combo screen explore (2021-06 .. 2025-10) on
  other conditions; pump studies. Seen from those: buying every coin with a
  +10%/4h exit earns about 0 before costs. Nothing in this prereg was
  computed on real data before freezing. The 2025-11 .. 2026-10 holdout has
  never been looked at.
- Expected outcome: FAIL.

## Data and base universe
data/binance_1h (fetched 2026-11-16, 582 coins, 185 delisted). Same base
universe as COMBO_BINANCE: USDT pair; no stablecoin / leveraged / wrapped /
tokenized stock; 30-day median volume >= $1M a day; 20 most-traded left out.

## Spiked universe (each hour, past data only)
3-hour volume >= 2x the coin's own normal (3 x median hour of the prior 7
days). If more than 100 coins qualify in an hour, the 100 largest ratios.

## The trade (frozen)
Signal at an hour's close -> buy next hour's open. Resting sell at +10%
(exit A) or +15% (exit B). At each hourly close, if price is 10%+ below the
buy, sell at that close. Otherwise sell at the close 12 hours after buying
(last price if the coin's data ends). One trade per coin per 13-hour block.
Cost 0.35% a side; double cost shown.
The stop level (-10%) was Claude's stated default; Blake said "try it".

## Conditions and rules (thresholds in scripts/volride_binance.py)
up_3h, up_24h, above_avg, new_high, buyers_lead, steady_climb, market_up.
Every single, pair and triple = 63 rules x 2 exits = 126.

## Verdict (one look each)
EXPLORE = 2021-06-01 .. 2025-10-31. Score = average daily TOTAL profit /
(day-to-day wobble / sqrt(days)). Winner = best score over all 126 with
>= 1,000 trades on >= 250 days. Shuffle test, 300 runs: each coin's
conditions slid at least 200 hours along its own full history, then read
at the spiked hours; best score over all 126 kept.
PASS = winner beats 95% of shuffled winners AND average trade > 0 after
costs AND > 0 at double costs.
HOLDOUT = 2025-11-01 .. 2026-10-31, winner only, one look.
FINAL PASS = >= 100 trades AND average trade > 0 AND score >= 2.
Anything else = FAIL; family closed on this ground.
Printed, not judged: buy every coin; buy every spiked coin; winner by year.

## Not allowed after any look
Changing the spike rule, targets, stop, hold, costs, conditions or rule
list; promoting another rule; flipped rules; re-running. Each is a new
family, and this holdout is spent for this family either way.

## After a pass (not part of the verdict)
Check on Coinbase-listed coins; only then the pump.fun recorder version.

## Known weak points
- Hourly bars: "+10% touched" assumes the resting order fills; the stop is
  only checked once an hour. Flat 0.35% a side understates thin-coin spreads.
- This is exchange-listed small coins, not pump.fun coins (costs there are
  about 3.5% a round trip, which would need far higher hit rates).
- US accounts cannot trade Binance.

## Self-test (fake data)
python3.10 scripts/volride_binance.py --smoke -> SMOKE OK (trade booking
incl. stop/target order, no look-ahead, top-100 cap, noise fails, planted
rule found).
False-alarm check, pure noise, costs off, 100 runs: 4 passes at the 5% bar;
11% under 0.1; 24% under 0.2; 51% under 0.5 -> as it should be.
A flaw was found by that check and fixed before any real return: sliding
conditions only among a coin's spiked hours gave nearly the same shuffle
every time (27 false passes in 100). Conditions are now slid along the
coin's full hourly history.

## Sign-off
NOT hand-signed. Blake authorized the run in chat on 2026-11-16 at 14:15 ET
("try it") and again at 14:43 ET. Claude wrote the rules, froze them here,
and ran explore.
Added after the first draft, before any real return: --budget (run the
shuffle test in several sittings; each shuffle uses fixed random numbers,
verified identical to a single sitting).

Code frozen before the run (sha256, first 16): volride_binance.py
92d0e57d83d4393d, combo_screen.py 3e74d66fcb80782f, combo_binance.py
ecc6964187457c70.

Signed: ______________________   Date: ____________
