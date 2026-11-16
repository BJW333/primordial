# COMBO (memecoin pre-jump) PRE-REGISTRATION -- sign BEFORE the explore look

PARKED 2026-11-16 (Blake): the Binance-history version runs first
(prereg/COMBO_BINANCE_PREREG.md). Start the recorder and sign this only if
that one finds something. The shared engine changed since (faster rule
evaluation; score = daily totals; shuffle kept 301+ snapshots away). The
false-alarm check for THIS version must be re-run before signing.

## Question
Among coins on the pump.fun trending list, does any combination of up to
three simple conditions, all known at the moment, pick out coins about to
jump -- well enough to make money after real costs?

## Standing against this run, stated now
- Buying a spike after it shows up is dead (pump v2, 2026-10-26: -0.39%
  at 30 min, 65% down). This run only counts if it fires BEFORE the move.
- Outside tests of pump.fun signals are bleak: 11 hypotheses closed in one
  public bench; a model that scored 0.86 on its own data scored 0.46 on the
  next two weeks; insiders take most of the profit.
- 298 rules are tried at once. Without the shuffle test, some rule WILL
  look good by luck. The shuffle test and the locked holdout are the test.
- Expected outcome: FAIL. A pass is a lead to paper-trade, not a strategy.

## Data (recorded forward; there is no free history of the trending list)
scripts/pumpfun_recorder.py, GeckoTerminal public API, every 5 minutes:
the top 100 trending Solana pools; coins whose address ends in "pump".
Coins leaving the list are followed 3 more hours. Recorder start:
____-__-__ __:__ UTC (fill in). Day 1 = the first full UTC day after start.

## Universe (decided at each snapshot, never in hindsight)
On the trending list at that snapshot, address ends in "pump", pool
>= $20,000, pool >= 1 hour old, recorder cycle complete.

## The trade (frozen, same for every rule)
Signal at a snapshot -> buy at the next snapshot (5 min later) -> sell at
the first snapshot >= +25% (booked exactly +25%), else 60 min after the
buy. One trade per coin per 65-minute block. $500 a trade.
Costs: fee per side 1.25% (<= $300k market value) sliding to 0.30%
(>= $20M) + price moved by the order ($500 / half the pool) + 0.25% per
side tips. Pool under $1,000 or coin no longer listed at the exit = -100%.

## Conditions and rules (frozen; thresholds in scripts/combo_screen.py)
12 conditions: dip_count, small_buyers, hidden_buying, not_pumped,
rotation, volume_waking, us_daytime, quiet_climb, quiet_dip, leader_moved,
repeat_jumper, down_on_day. Rules = every single, pair and triple = 298.
Adapted to pump.fun data from the 2026-11-16 design: leader = Solana's coin
(not Bitcoin/Ether); "down on the week" became "down 20%+ over 24h" (most
coins are days old); jump = +25% within 60 min (was +10% within 4h, set
for Binance-size moves and Binance-size costs).

## Verdict (one look each)
EXPLORE = days 1-30. Needs >= 20 days with 80%+ recorder coverage.
  Score = average daily TOTAL profit (a day with no trade = 0) /
  (day-to-day wobble / sqrt(days)).
  Winner = best score among rules with >= 200 trades on >= 15 days.
  Shuffle test: 1,000 runs, each coin's conditions slid to random times.
  PASS = winner's score beats 95% of shuffled best scores AND average
  trade > 0 after costs AND > 0 at double costs.
HOLDOUT = days 31-44, winner only, one look.
  FINAL PASS = >= 50 trades AND average trade > 0 after costs AND score >= 2.
Anything else = FAIL and the family is closed on this ground.
Controls printed, not judged: ALL, SPIKE (+10% in 5 min), RANDOM.

## Not allowed after any look
Changing thresholds, the target, the hold time, costs, the universe, or the
rule list; promoting the second-best rule; re-running explore with more
data; testing a flipped version of a losing rule. Any of these is a new
family with a new prereg and new recorded days.
--force exists only for a crashed run; using it is written here as a
process violation.

## Known weak points, stated now
- Trending list = GeckoTerminal's Solana trending, not pump.fun's own page.
- Prices are 5-minute snapshots: a spike and fall inside 5 minutes is not
  seen, and a real bot could enter faster than "next snapshot".
- Fee schedule is an approximation; the $500 price-impact model is simple.
- 44 days is one market mood.
- Recorder gaps drop trades (not counted either way).

## Self-test before signing
python3.10 scripts/combo_screen.py --smoke  -> SMOKE OK (trade booking,
no look-ahead, noise fails, planted rule found). Verified 2026-11-16.

Signed: ______________________   Date: ____________
