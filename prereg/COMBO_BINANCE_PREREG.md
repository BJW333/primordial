# COMBO-BINANCE (small-coin pre-jump) PRE-REGISTRATION -- sign BEFORE --explore

## Question
On Binance's small coins, does any combination of up to three simple
conditions, all known at the close of an hour, pick out coins about to jump
-- well enough to make money after costs?

## Standing against this run, stated now
- Buying a spike after it shows is dead (pump v2, 2026-10-26: -0.39% at
  30 min, 65% down). This run only counts if it fires BEFORE the move.
- Sub-hour crypto is closed at ~70 bps round trip. This run holds up to 4
  hours and needs +10% moves, the one place the cost bar might be cleared.
- Every published effect behind these conditions is small, gross of costs,
  or contradicted by another paper (see claude/2026-11-16 design doc).
- 298 rules are tried at once. Without the shuffle test some rule WILL look
  good by luck. The shuffle test and the locked holdout are the test.
- Prior looks at this data: pump_study v1/v2 used Binance hourly bars
  2018 -> 2026-05 for after-the-spike trades only. No rule, condition or
  return in this prereg was computed on real data before signing. Seen
  before signing: file counts, dates, and how often each condition fires.
- Expected outcome: FAIL. A pass is a lead, not a strategy (see "After a
  pass").

## Data
Binance public archive (data.binance.vision), hourly bars, every USDT spot
pair incl. delisted, 2021-01 -> 2026-10. scripts/combo_binance.py --fetch.
No fallback source: Coinbase has no trade counts or buyer volume (2 of 12
conditions) and no delisted coins, so it would be a different test.

Fetched 2026-11-16: 582 usable coins (397 still trading, 185 delisted or
ended), 17.5M hourly bars. Universe rows: 10.66M (explore 9.34M, holdout
1.32M), about 225 coins an hour (133 in 2026).
Seen before signing, no returns involved -- share of rows where each
condition is true: dip_count 5.6%, small_buyers 12.1%, hidden_buying 8.6%,
not_pumped 98.0%, rotation 16.1%, volume_waking 5.7%, us_daytime 33.3%,
quiet_climb 4.5%, quiet_dip 0.3%, leader_moved 1.0%, repeat_jumper 41.8%,
down_on_week 23.7%. 223 of 298 rules reach the trade floor in explore.
Thresholds were NOT adjusted after seeing these (not_pumped is nearly
always true, so its combos mostly repeat other rules -- left as is).

## Universe (decided each day from prior days only)
USDT pair; not a stablecoin, leveraged token, wrapped BTC/ETH/gold, or a
tokenized stock (name ends in B, first traded on/after 2026-06-01); median
daily dollar volume over the prior 30 days >= $1M (needs 20+ days of
history); not among the 20 most-traded coins that day.

## The trade (frozen, same for every rule)
Signal at an hour's close -> buy next hour's open -> sell at +10% if touched
within 4 hours (booked exactly +10%), else at the close 4 hours after the
buy; if the coin's data ends first, at its last price. One trade per coin
per 5-hour block. Cost 0.35% per side; double-cost shown too.

## Conditions and rules (frozen; thresholds in scripts/combo_binance.py)
dip_count, small_buyers, hidden_buying, not_pumped, rotation,
volume_waking, us_daytime, quiet_climb, quiet_dip, leader_moved,
repeat_jumper, down_on_week. Every single, pair and triple = 298 rules.

## Verdict (one look each)
EXPLORE = 2021-06-01 .. 2025-10-31.
  Score = average daily TOTAL profit (sum of that day's trades; a day with
  no trade = 0) / (day-to-day wobble / sqrt(days)).
  Winner = best score among rules with >= 1,000 trades on >= 250 days.
  Shuffle test: 300 runs, each coin's conditions slid to random times at
  least 750 hours away (30-day look-back + 24h + the trade).
  PASS = winner's score beats 95% of the shuffled best scores AND average
  trade > 0 after costs AND > 0 at double costs.
HOLDOUT = 2025-11-01 .. 2026-10-31, winner only, one look.
  FINAL PASS = >= 100 trades AND average trade > 0 after costs AND
  score >= 2.
Anything else = FAIL and the family is closed on this ground.
Printed, not judged: controls ALL / SPIKE / RANDOM; winner by year.

## Not allowed after any look
Changing thresholds, the target, the hold, costs, the universe or the rule
list; promoting the second-best rule; re-running explore; testing a flipped
version of a losing rule. Any of these is a new family, new prereg, and
this holdout is spent for it.
--force exists only for a crashed run; using it is recorded here as a
process violation.

## After a pass (not part of this verdict)
1. Re-check the winner on coins Coinbase lists (where it can be traded).
2. Only then start scripts/pumpfun_recorder.py and the pump.fun version
   (prereg/COMBO_PREREG.md, parked 2026-11-16).

## Known weak points, stated now
- US accounts cannot trade Binance; a pass is evidence, not a deployable rule.
- Hourly bars: "buy at the open" and "sold at +10% if touched" assume fills
  a thin coin may not give. Flat 0.35% a side understates tiny-coin spreads.
- leader_moved is tested at one hour; the paper behind it found the effect
  lasts about ten minutes.
- Day-by-day scoring treats days as independent; crypto moods last longer.

## Self-test before signing
python3.10 scripts/combo_binance.py --smoke -> SMOKE OK (trade booking, no
look-ahead, majors excluded, noise fails, planted rule found).
False-alarm check on fake pure-noise data, costs off, 60 runs: 4 passes at
the 5% bar (6.7%); 18% under 0.2; 47% under 0.5 -> as it should be.
Two flaws were found by that check and fixed BEFORE any real return was
computed: (1) the shuffle could slide a condition onto the very prices it
was computed from (now kept 750+ hours away); (2) scoring daily AVERAGES
flattered rules that keep buying after a loss (now daily totals). With
those flaws the false-pass rate on noise was 12-23% instead of 5%.

## Sign-off
NOT hand-signed. Blake authorized the run in chat on 2026-11-16 at 10:56 ET
("do it now") after being shown the rules above; Claude copied the files in
and ran explore on that instruction. Recorded as it happened, not as a
signature.
Code frozen before the run (sha256, first 16): combo_binance.py
ecc6964187457c70, combo_screen.py 3e74d66fcb80782f.
Added after the first draft, before any real return: --budget (run the
shuffle test in several sittings; each shuffle uses fixed random numbers,
verified identical to a single sitting).

Signed: ______________________   Date: ____________
