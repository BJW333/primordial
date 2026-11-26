# Kalshi perpetual futures: what works as a trading bot (2026-11-24 / 25)

Blake asked (2026-11-24) for a bot that trades the way a trader would, more actively, on structural signals, on Kalshi's perpetual
futures. Five rounds of tests in chat over two days, then a forward paper test. This doc is the record of all of it.
Ledger entries: `MECHANISM_MAP.md` -> "KALSHI PERPS" (five entries). Forward test: `scripts/kperp/forward.py`.
Source: the chat write-ups, kept in the Claude project as `claude/2026-11-24-kalshi-perp-bot-tests.md`, `-kalshi-survivors-round2.md`,
`-chart-setups-kalshi.md`, `-positioning-setups.md`, `claude/2026-11-25-crowd-fade-split-test.md`, `claude/kperp-forward-test.md`.
This doc was compiled from those on 2026-11-25; the numbers were not re-run for it.
NOT in the repo: the test code, logs and rule sheets of rounds 1-5. They were sent to Blake in chat as `kperp_tests.zip`,
`kperp_round2.zip`, `kperp_round3.zip`, `kperp_round4.zip` (round 5: `scripts/p11_walkforward.py` in that chat's workspace).
Rule sheets were frozen by hash before each run, not by a git commit (recorded deviation): PREREG d025b583, PREREG2 6b58f583,
PREREG3 79e6586b, PREREG4 169d847b, PREREG5 ac53cd69.

## Result in one paragraph
Nothing fast works: at Kalshi's spreads (0.3-0.8 bp on BTC and ETH) every quick effect that is real is worth 2 bp or less, and
market making loses before fees. Standard chart setups (sweeps, break of structure, fair-value gaps, order blocks) are no better
than random entries. Three slow ideas hold up: buying coins for 6 hours after a 6% fall in 6 hours (crash bounce), buying the
S&P 500 perp for a day after weak days (the catalog's finding A), and fading the crowd's long/short account ratio for 24 hours.
None meets the goal alone (17% a year at a 10% worst drop). All three are in a forward paper test that started 2026-11-24 / 25.

## The market (Kalshi public API and CFTC filings, read 2026-11-24)
| | BTC perp | ETH perp | SOL perp | US500 perp |
|---|---|---|---|---|
| Spread, median | 0.33-0.45 bp | 0.6-0.8 bp | 4.2 bp | 0.9 bp at every hour |
| Traded a day | about $300M | about $250M | $40-60M | about $30M |
Fees (schedule filed 2026-10-19): crypto 4 bp taker / 2 bp maker at entry level, 2 / 0 after $10M of 30-day volume; index and metals
perps 0.24 / 0.12 bp. Until 2026-12-31 a program rebates 98% of taker and 100% of maker fees. Not checked: that Blake's account is
on this schedule (one signed `GET /margin/fee_tiers` call). Liquid coin perps: BTC, ETH, SOL, then XRP, ZEC, NEAR at $3-6M a day;
the other nine trade under $2M a day with 5-14 bp spreads.

## Round 1: eight catalog signals as an active bot -- 0 of 8 pass (2026-11-24)
Pass rule: at 2 bp a side, mean net per trade positive, positive in both halves and at double the fee, 100+ trades, luck test
(same signal moved in time, 2,000 times) clearing a 10% false-discovery cut over the eight.
| # | Idea | Primary cell | Net per trade | Luck p | Verdict |
|---|---|---|---|---|---|
| P1 | Dip count (4th lower-low dip, hold 30 min) | BTC perp, 1,451 trades | -4.6 bp | 0.125 | FAIL: real, worth 1-2 bp |
| P2 | Crash bounce #596 (6% fall in 6h, hold 6h) | 8 coin perps, 42 trades | +163 bp | 0.0005 | FAIL on count only (42 of 100 trades) |
| P3 | Hourly trend gate #568 | BTC and ETH perps | no timing gain | 0.59 / 0.39 | FAIL |
| P4 | Premium lean (perp rich or cheap to spot) | BTC perp, 5,861 trades | -3.7 bp | 0.0085 | FAIL on costs: +1.0 bp before them |
| P5 | Late-evening hours #39 | Binance BTC, last 12 months | -1.8 bp | 0.149 | FAIL |
| P6 | Binance lead (trade the lag) | BTC perp, 17,401 trades | -3.9 bp | 0.998 | FAIL: Kalshi's quotes do not lag |
| P7 | S&P weak close #302 on the US500 perp | SPY 2021-26, 282 trades | +9.6 bp | 0.117 | FAIL on luck over 5 years (0.0005 over 2000-26) |
| P8 | Market-making bot | BTC perp, 14 days | -0.95 bp per $ filled, before fees | n.a. | FAIL: 0 winning days of 14 |
- Crash bounce on Binance 2021-26, same eight coins: 1,602 trades, +77 bp, by year +105, +37, +122, +117, +3, +89. Deeper falls bounce
  more (4% +32 bp, 6% +77, 8% +105, 10% +210). Seven coins not in the original eight: +39 bp, luck p 0.02.
- Three down days (#211) on the S&P is stronger than the weak close: +35 bp net, luck p 0.0005, 24 trades a year. The US500 perp costs
  about 2.5 bp a round trip and tracked SPY at 0.996.
- Market making: resting orders lose before fees (BTC -0.06 bp a fill, -0.53 bp per dollar after 10 seconds). The market makers there
  are paid by Kalshi's liquidity programs, not by the spread.

## Round 2: the two survivors tested further (2026-11-24)
| # | Test | Result | Verdict |
|---|---|---|---|
| H1 | Crash bounce on unseen years: Binance 2018-2020, original 8 coins, 10 bp a side | 882 trades, +23 bp net, halves +15 / +31, luck p 0.0055 | PASS (all five legs) |
| H2 | Position size that keeps the worst drop within 10% (hourly marks, 15 coins) | none: at 1/40 a trade +8.7% a year, worst drop 12.8% | FAIL |
| H3 | S&P bounce as a US500-perp bot (3 down days or weak close) | +8.7% a year, worst drop 22% over 2000-26; 2018 -15% | no size meets the goal |
| H4 | Both on one account | 2021-26 +20% a year, drop 14%; 2018-26 +16%, drop 22% | short of the goal |
- H1 is the first idea in this search to pass on years it was not found on, at about half its 2021-26 size. Weak spots: ETH lost
  45 bp a trade; March 2020 -76 bp a trade (88 trades); entered an hour late it lost 18 bp; BTC ETH SOL XRP alone made +11 bp.
- The worst drops are crashes that keep going (2020-03-13, China mining ban week 2021-05, Luna 2022-05): every coin fires at once.
- Correction to round 1: its "worst drop 18%" counted closed trades only. Marked every hour it is 30% (8 coins at 1/8), 46% with 15 coins.

## Round 3: chart-structure setups -- 0 of 7 pass (2026-11-24)
BTC, ETH, SOL, Binance 1-minute bars 2021-01..2026-11, long and short, stop and 2-to-1 target, Kalshi costs.
| Setup | Trades a day | Before costs (random entries) | Net | 2021-23 / 2024-26 | Luck p |
|---|---|---|---|---|---|
| Sweep of yesterday's high or low, fade it | 2.3 | +3.7 bp (+0.6) | -2.4 | +1.8 / -6.7 | 0.066 |
| Sweep of the Asia-session range, fade it | 2.9 | +3.5 (+0.7) | -2.5 | +0.8 / -5.9 | 0.063 |
| Break of structure, follow it | 6.7 | +2.4 (+1.0) | -3.7 | -7.2 / -0.2 | 0.34 |
| Fair-value gap | 18.4 | +0.7 (+0.5) | -5.4 | -5.1 / -5.6 | 0.40 |
| Order block | 14.3 | -1.0 (+0.5) | -7.1 | -7.0 / -7.1 | 0.86 |
| Break of yesterday's high or low to the day's end | 2.3 | -1.2 (+0.1) | -7.3 | -6.1 / -8.6 | 0.59 |
| Break and retest | 2.0 | -4.2 (+0.9) | -10.2 | -10.9 / -9.6 | 0.94 |
With a 2-to-1 target a coin flip wins 33%; every setup wins 33-36%. The bracket sets the win rate; the setup moves it a point or two.
Engine lesson: a random-walk control caught a +4 bp look-ahead (an unfilled resting order blocking later signals); fixed before real data.
(STRUCTFLIP, `docs/STRUCTFLIP.md`, later found the same for fair-value-gap and sweep entries on 4-hour bars.)

## Round 4: positioning setups -- 1 of 8 passes (2026-11-24)
Binance USDT-futures positioning every 5 minutes (open interest, share of accounts long vs short, large accounts, aggressive volume),
BTC from 2021-01, ETH and SOL from 2021-12. Thresholds are percentiles of the coin's own last 30 or 90 days. Fixed-time exits.
| # | Setup | Trades a day | Net | 2021-23 / 2024-26 | Luck p | Verdict |
|---|---|---|---|---|---|---|
| 1 | FLUSH: worst-1% hour with open interest collapsing -> long 4h | 0.97 | -1.2 bp | +8.2 / -8.9 | 0.13 | FAIL (a plain price dump does better) |
| 2 | FLUSH_BIG: same over 4 hours -> 12h | 0.29 | +9.9 | +25.0 / -3.7 | 0.12 | FAIL |
| 3 | BUILD: price dumps while open interest jumps -> follow | 0.71 | -5.0 | -11.5 / -0.7 | 0.46 | FAIL |
| 4 | ABSORB: heavy selling, price holds -> long | 4.07 | -7.9 | -5.5 / -9.2 | 0.84 | FAIL |
| 5 | CROWD: crowd most short in 30 days -> long 24h; most long -> short | 0.76 | +42.9 | +59.6 / +29.5 | 0.0005 | PASS |
| 6 | BIG_ACCOUNTS: large accounts most long -> long 24h | 0.66 | +6.1 | +21.1 / -2.0 | 0.18 | FAIL |
| 7 | FUNDING: shorts paying most -> long 8h | 2.52 | -6.3 | -4.4 / -9.3 | 0.37 | FAIL |
| 8 | TRAPPED_SWEEP: sweep of yesterday's low with open interest rising | 0.79 | -11.0 | -17.6 / -6.3 | 0.87 | FAIL |
CROWD (fade the global long/short account ratio at its 30-day 5% extremes, hold 24h): 1,640 trades, +42.9 bp net, +38.9 at double
fees; by year +108, +51, +46, +45, -6, +54. Six fresh coins (registered before running): 3,130 trades, +15.3 bp, luck p 0.0005, three
of six positive. Not price in disguise (price extremes traded the same way make -27 to +6 bp). Not sensitive to settings. As an account
at a third per coin: +42% a year, worst drop 36% (June 2025), 2025 -12%. Limits: no unseen years (the files start late 2020); it depends
on a ratio Binance chooses to publish; well-known trader lore.
Research on a model choosing which setups to take (meta-labeling): mixed; a filter can only sort trades by an edge that already exists.

## Round 5: crowd fade chosen on 2021-23, judged on 2024-26 (2026-11-25)
Ranked on 2021-2023 only, CROWD is first of the eight (t 3.49). On 2024-2026: 907 trades, +29.5 bp net, luck p 0.0035; by year +45, -6, +54.
Sized on 2021-23 for a 10% worst drop (8% of the account a trade): +7.1% a year on 2024-26 with a 9.7% worst drop. Entered at 03:00 UTC
the next day (what a US bot reading Binance's public daily file can do): +7.9% a year, worst drop 18.7%.
Read: the edge about halved. At a 10% worst drop this is a 7% a year strategy. 2024-26 had already been seen, so this is not a blind test.

## Forward paper test (the only blind test) -- `scripts/kperp/forward.py`
It replays Kalshi's recorded bid and ask, so it gives the same ledger whenever it is run; nothing has to stay switched on.
| Bot | Rule | Counting from | First read |
|---|---|---|---|
| Crash bounce | 15 coin perps, long 6h after a 6% fall in 6h, 4 bp a side, 1/40 of the account a trade | 2026-11-24 22:30 UTC | 50 trades or 2027-05-24 |
| S&P bounce | US500 perp for a day after three down closes or a weak close, bought at 16:00 New York, 1x | 2026-11-24 22:30 UTC | with the crash bounce |
| Crowd fade | BTC ETH SOL, 24h, filled two minutes after the stamp, 4 bp a side, 10% of the account a trade per coin | 2026-11-25 07:00 UTC | 100 trades or 2027-05-25 |
Continue only if: crash-bounce mean net above zero with a worst marked drop of 10% or less and S&P mean net above zero; crowd-fade mean
net above zero with a worst marked drop of 10% or less. Do not edit the rules; a change is a new registration.
Arm B of the crowd fade (entered 03:00 UTC next day) is information only: Binance blocks the live ratio from US locations.
Run 2026-11-26 00:30 UTC: no trades yet in any bot.

## All three on one account (seen years 2021-26, after the fact: a description, not a forecast)
Crowd fade at three-tenths size + crash bounce at 1/40 + S&P bounce at 1x: +34% a year, worst drop 18%; by year +52, +39, +33, +34, +11, +32.

## Open
1. The forward test's first reads (dates above).
2. One signed `GET /margin/fee_tiers` call to confirm Blake's fee schedule.
3. One registered test of "sweep of yesterday's high or low, fade it, only when open interest is not rising" on unseen coins.
4. The round 1-5 code and logs (four zips sent in chat) are not in the repo.
