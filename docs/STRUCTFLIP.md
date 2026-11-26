# STRUCTFLIP (SMC fib engine): is it real, what improves it, and the QuantConnect result (2026-11-25)

Blake brought a QuantConnect algorithm (SMCFibEngine: break of structure + fib pullback zone, with a dynamic risk manager) on
2026-11-25 and asked: is it real, and can it be made steadier without losing the return? This doc is the whole run in order:
what the code really did, every change tested (about 80), what was kept, the asset tests, and the first QuantConnect backtest
of the final version. It was done in chat with a Python replication, not with PRIMORDIAL's engine: off-ledger, no trials charged.
Ledger entry: `MECHANISM_MAP.md` -> "STRUCTFLIP". Rule sheets: `prereg/STRUCTFLIP_PREREG.md`. Scripts: `scripts/structflip/`
(see its README). Raw output: `logs/structflip/`. QuantConnect files: `qc/structflip_v4.py` (final), `qc/smc_fib_original.py` (as received).
QuantConnect project name: STRUCTFLIP.

## Result in one paragraph
The original backtest did not run the strategy as written: stops and targets were mostly never placed and positions stacked, so it
was an always-in trend follower with a -30% drop. With the faults fixed and four add-ons (no profit targets, a risk dial on new
trades, coin-specific entry and stop rules, a one-day dip sleeve in the S&P and Nasdaq funds), the final file made 30.0% a year on
QuantConnect 2015-2026 with a worst drop of -17.4% ($100k -> $2.28M), and 19.5% a year / -17.1% over 2021-2026, close to the
Python test's 22.6% / -17.5%. The timing skill is in Bitcoin and Ether (and the most-traded coins); the stock and metal trades add
exposure more than skill; nothing was gained by adding other stocks, funds, coins or commodities. It is fitted to 2021-2026 by
construction (about 80 looks at the same years). Forward guess stated to Blake: about 12-15% a year, a 10-12% drop in a normal year,
20-25% as the bad case, a losing year about one in four.

## What the final algorithm is (`qc/structflip_v4.py`, defaults)
1. Trades SPY, QQQ, AAPL, GLD, SLV, BTC, ETH on 4-hour bars (hourly data, consolidated).
2. Trend from swing points (10 bars each side): a close above the last swing high = up. A close back below the 70% retracement of
   the move = structure failed, trend flips down (and the reverse).
3. Entries: a flip to up buys. Stocks and metals also buy a pullback into the 60-70% zone while the trend is up; coins do not.
4. Exits: stop 2 ATR beyond the zone (or beyond the bar for flip entries), or the trend flipping. No profit targets.
   On coins the stop moves to 2 ATR under the last swing low after each new break in the trade's direction.
5. Size: 0.5% of equity at risk per trade x (10% / the account's own 21-day realized volatility, annualized), clipped 0.5x-1.5x.
   Applies to new trades only. Margin cap on size.
6. Long only by default (`AllowEquityShorts=true` turns stock shorts on; coins never short). Coins pay 0.35% a side.
7. Dip sleeve: when IVV / QQQM is in the bottom fifth of its day's range 2 minutes before the close, hold 30% of equity in it for
   one day. Run in IVV and QQQM so it never mixes with the trend positions in SPY and QQQ.
8. Option, off by default: `ExtraTickers=GDX,GDXJ,SIL,XME,COPX,URA` at `ExtraRiskScale=0.5` (miners).

## Numbers side by side
| Version | Window | Return / worst drop | Sharpe | Source |
|---|---|---|---|---|
| Original as QuantConnect ran it (zero coin fee) | 2021-01..2026-11 | 25.8% / -29.7% | 1.43 | Python replication |
| Original with real coin fees | same | 22.4% / -30.1% | 1.26 | Python |
| v2: faults fixed, stop only, long only | same | 17.3% / -16.8% | 1.31 | Python |
| v3/v4 defaults (long only) | same | 22.6% / -17.5% | 1.48 | Python |
| v3/v4 with stock shorts on | same | 23.3% / -13.0% | 1.61 | Python |
| Best build (shorts + cash interest, not in the file) | same | 25.8% / -14.9% | 1.73 | Python |
| **v4 defaults on QuantConnect** | **2015-01..2026-11** | **30.0% / -17.4%** | **1.29 (QC's figure)** | **QuantConnect** |
| v4 defaults on QuantConnect | 2021-01..2026-11 | 19.5% / -17.1% | | QuantConnect |
| v4 defaults on QuantConnect | 2015-01..2020-12 | 41.4% / -16.7% | | QuantConnect |
| S&P 500 fund held | 2021-01..2026-11 | 13.4% / -24.5% | 1.00 | Yahoo |

## What was found, in order
1. Rounds 1-2, is it real: two code faults (entry fill handled before the ticket exists, so stops and targets are skipped; a flip
   while positioned adds a lot and cancels the old stop). Coins traded at zero fee. The pullback-zone entries earn nothing; all
   profit is the flip trade, long side. 20 changes tested; only the dip sleeve met the keep rule; "stop only, no targets" and a
   10% volatility target were near misses.
2. Round 3, improve it: 31 more changes. By the strict rule only T-bill interest and a structure trail on coins passed. The
   build that combines the near misses (no zone entries on coins, risk dial on new trades, dip sleeve) kept the original's return
   with half the drop. Everything aimed at protecting open profit failed. The -17.5% drop of early 2026 was one silver trade.
3. Round 4, more assets: 20 old Coinbase coins, 5 large newer coins, bonds, foreign funds, broad US funds, 11 sectors, 59 single
   stocks, all 110 together, eight ways to pick or size inside a pool. Nothing passed. Sectors only added long exposure.
   Best near miss: the six most-traded Coinbase coins with a Bitcoin 50-day gate.
4. Round 5, large stocks beside AAPL (2024-03 on only): Magnificent 7, the 20 largest, the Dow. No timing skill; on two of
   three lists holding the stocks beat trading them.
5. Round 6, commodities (2024-03 on only, plus daily bars 2012-2026): energy, farm, industrial metals and baskets fail. Miners
   pass narrowly and are an off-by-default option; they are the same gold and silver bet.
6. QuantConnect run of v4: no errors, stops on every coin entry, results in line with the Python test. First look at 2015-2020:
   coins carry it; gold and silver trades made about zero from 2015 to 2023; stock trades small until 2020.

## Corrections made along the way
- Round 1 said the rules also worked on 9 other coins (luck p 0.0005). Those 9 were picked for being large today. On every coin
  listed at Coinbase before Oct 2020 the rules lose money (p 0.37). The skill is in BTC, ETH and whatever is most traded.
- Rounds 4-5: Sharpe of fund-only and stock-only books ("alone" columns) was annualized on 365 days, about 20% too high. Books
  with coins were right. No verdict changed. Round 6 uses 252.
- Round 3: T-bill interest was first counted on cash the dip sleeve was using; corrected (25.8% not 26.1% for the best build).

## Process notes (recorded, not fixed after the fact)
- Each round's plan was written in chat before that round's run, but not committed to the repo first: violation of the commit-first rule.
- Rounds 3b, 3c, 3d, 4b, 4c and every combined build were chosen after seeing earlier rounds on the same 2021-2026 history.
  The final build is fitted by construction. BTC/ETH 2016-2020 was used as a check set in round 3, so it is not untouched either.
- Plan timestamps are approximate; several were first written from memory and then corrected to the sandbox clock.
- The Python replication uses 9:30-13:30 / 13:30-16:00 bars from 5-minute data; QuantConnect's 4-hour bars have other edges.
  AAPL and SLV had hourly history only from 2024 in the Python tests.
- Rounds 5-6 rest on 2.7 years of Yahoo hourly bars. Long hourly history could not be fetched that day (Dukascopy was answering
  too slowly; Blake did not want to run a download script).

## Not licensed
Re-tuning swing length, fib zone, stop distance, dial target or sleeve weight on 2021-2026; turning miners on by default before a
long-history run; adding any asset group from rounds 4-6 because of its return; reading 2015-2020 as untouched evidence for the
coin rules; quoting 30% a year as the expectation.

## Open
1. QuantConnect runs with `AllowEquityShorts=true` and with the miners option (first long-history look at miners).
2. Paper trading of the default. A few months tests the mechanics only; the return needs a year or more (about 35 trend trades a year).
3. The six-most-traded-coins leg, if wanted, as a separate paper test, not inside this file.

Below: each round as written at the time. Later rounds and the QuantConnect run supersede earlier "next" lists and "not yet run" notes.
File names in the round write-ups are the chat names: `smc_fib_engine_v2/v3/v4.py` = `qc/structflip_v4.py` and its earlier versions (not kept);
"test bundle" = `scripts/structflip/` and `logs/structflip/`; `PREREG_SMCFIB*.md` = `prereg/STRUCTFLIP_PREREG.md`.

---

## SMC Fib engine (QuantConnect): is it real, and what cuts the drawdown — 2026-11-25

Blake's QC algorithm: 4-hour bars on SPY, QQQ, AAPL, GLD, SLV, BTC, ETH. Break of a swing high/low sets a trend; buy the 60-70% pullback zone;
stop 2 ATR past the zone; targets 3R and 12R; a close through the zone ("structure failure") closes and reverses.
Tested with a Python replication (not LEAN): hourly bars, 2021-01 to 2026-11; AAPL and SLV only from 2024 (hourly data limit).
Costs: equities 1 bp a side, coins 35 bp a side unless stated. Plan and keep-rule written before the improvement runs: `PREREG_SMCFIB.md` (below).
Columns everywhere: yearly return / worst drop.

### Verdict
Partly real, and not for the reason the code says.
- The backtest does not run the strategy as written (two code faults, below). What it runs is an always-in trend follower with no working stops that keeps adding.
- The pullback-zone entries earn nothing (-0.4% of equity over 6 years); all the profit is the reverse-on-structure-failure trade.
- Shorts lose (-2%/yr, -32% worst drop alone). The long side is the whole return.
- Coins: timing is real. Same rules on 9 other coins beat the same positions shifted in time (p 0.0005, 8 of 9 coins); BTC+ETH 2016-2020 positive every year. This is the coin trend finding already in the catalog (D). But the 11-coin book made +111%, +115%, then -14% (2025) and -30% (2026 to May).
- Stock/commodity funds: no timing skill. On 19 other ETFs the rules do no better than the same exposure shifted in time (p 0.5 to 0.95). On his 5 the gain is being long QQQ, gold and silver while they rose.
- Settings matter a lot: swing length 6 / 8 / 10 / 12 / 14 gives 2% / 10% / 11% / 10% / 14% a year on his tickers.

### Code faults (v2 file fixes all four)
1. Stops and targets are mostly never placed. In a backtest a market order fills inside `MarketOrder()`, so `OnOrderEvent` runs before `self.entry_ticket` is assigned and the entry branch is skipped. Affects every coin entry and every equity entry sent while the market is open. (Known QC behaviour; check the Orders tab: BTC entries with no stop/limit order after them.)
2. A structure flip while already positioned the same way adds a new lot and cancels the old lot's stop. Positions stack with no stop.
3. Coins trade at zero fee (default brokerage model) and can be shorted; Coinbase spot can't short.
4. Tickers were picked knowing they went up.

### Replication, his 7 tickers
| Version | Return / worst drop | Sharpe |
|---|---|---|
| What QC runs (faults 1+2), zero coin fee | 25.8% / -29.7% | 1.43 |
| Same, real coin fee | 22.4% / -30.1% | 1.26 |
| As the code intends (brackets work), real fee | 14.1% / -13.9% | 1.15 |
| Zone entries only | 3.7% / -12.6% | 0.63 |
| Long only / short only (QC version) | 23.4% / -31.3% ; -2.3% / -32.2% | |
| Hold SPY ; hold 5 equally | 13.2% / -24.5% ; 22.3% / -47.8% | 0.83 ; 0.81 |

Years (QC version, zero fee): 2021 -2, 2022 +11, 2023 +54, 2024 +70, 2025 +19, 2026 +15.
The -30% drop is Jan-Mar 2026: silver alone cost 14.5% of equity (a position sized to lose 0.5%, no stop, through a 20% one-day fall).

### Improvement tests (rule: better return/drop in both halves on his tickers AND not worse on the outside ETFs / coins)
Baselines, clean code: I = brackets as written 11.2% / -13.2%; S = reverse on structure, no brackets 20.1% / -30.4%.
| Change | His 7 | Passed rule |
|---|---|---|
| Dip sleeve (catalog A: SPY+QQQ 30% each, day after a weak close) on I | 15.8% / -13.4% | yes (sleeve alone +4.1%/yr, -7.6%; it is additive, so the outside sets are not independent proof) |
| Stop kept, profit targets removed (#18) | 18.7% / -20.5% | near miss (both halves and coins better; other ETFs 0.05 -> 0.04, flat at zero) |
| Vol target 10% on S | 18.5% / -14.4% | near miss (first half 0.84 vs 0.93) |
| Long only | 9.9% / -12.1% (I) | no |
| Own 50-day / 150-day trend gate | 6.3% / 6.0% | no |
| Coin gate BTC > 50-day (catalog D) | 8.5% / -12.1% | no |
| REGIME size dial on equities (drawdown-cut doc) | 10.5% / -14.2% | no |
| Max 3 positions ; drawdown throttle ; cooldown | 7.7% ; 7.5% ; 10.9% | no |
| His dynamic risk engine | 6.8% / -7.4% | half size, same ratio |
| His regime-score filter | 8.0% / -11.9% | no, worse on both outside sets |
| Stop to entry after first target ; trail 3 ATR ; time stop | 10.0% ; 2.0% ; 7.4% | no |
| Disaster stop at 2x ; 20% position cap (on S) | 20.0% / -23.0% ; 18.6% / -29.5% | no |

Combinations, run once (post-hoc, his tickers, so optimistic):
| Build | Return / worst drop | Sharpe | Years 2022-26 |
|---|---|---|---|
| Stop only, long only (v2 file default) | 17.3% / -16.8% | 1.31 | -7, 29, 49, 25, 7 |
| Stop only, long+short | 18.7% / -20.5% | 1.35 | 13, 30, 46, 18, 7 |
| Stop only, long+short + vol target 10% | 18.4% / -10.8% | 1.56 | 12, 34, 40, 15, 7 |
| Stop only + dip sleeve | 23.6% / -21.1% | 1.57 | 17, 35, 51, 25, 13 |
| Stop only + dip sleeve + vol target | 19.6% / -10.7% | 1.63 | 7, 30, 43, 17, 13 |
| Brackets + dip sleeve | 15.8% / -13.4% | 1.45 | 17, 26, 29, 10, 9 |

### Limits
Python replication, not LEAN: fills and bar edges differ a little; the fault-1 behaviour is inferred from QC's documented order flow, not run.
Vol target and dip sleeve were applied to daily returns as overlays, not as orders; the dip sleeve buys at the close it reads.
Only 2021-2026; hand-picked tickers; the 11 coins are survivors; round 2 and the combinations were chosen after seeing round 1.

### Next
1. Run `smc_fib_engine_v2.py` on QC and compare with the table (17% / -17% expected for the default).
2. If continuing: a coin-only version on perps (shorts and 5 bp fees: 11 coins 49% / -36% vs 34% / -46% spot), judged on 2025-26 where it lost.
3. The equity legs add exposure, not skill; SPY + gold with REGIME (drawdown-cut doc) is the tested way to hold that.

---

## SMC Fib engine, round 3: making it steadier without losing the return — 2026-11-25

Follows `2026-11-25-smc-fib-engine.md` (is it real, code faults, rounds 1-2). Same Python replication, hourly bars, 2021-01 to 2026-11, his 7 tickers
(SPY, QQQ, AAPL, GLD, SLV, BTC, ETH). Costs: stocks 1 bp a side, coins 35 bp a side. Plan written before each round: `PREREG_SMCFIB_R3.md` (bottom).
Numbers are yearly return / worst drop. "Calmar" = yearly return divided by worst drop.

### Result
| Version | Return / worst drop | Sharpe | Years 2021-26 |
|---|---|---|---|
| Original, as QC actually runs it (zero coin fee) | 25.8% / -29.7% | 1.43 | -2, 11, 54, 70, 19, 15 |
| Same with real coin fees | 22.4% / -30.1% | 1.26 | -5, 9, 48, 66, 16, 12 |
| v2 file (faults fixed, stop only, long only) | 17.3% / -16.8% | 1.31 | 8, -7, 29, 49, 25, 7 |
| N = round-3 baseline (v2 + stock shorts, coins long only) | 17.1% / -17.5% | 1.32 | 5, -1, 26, 44, 19, 12 |
| RULE build: only what passed the test rule | 18.8% / -17.3% | 1.43 | 5, 1, 29, 46, 21, 14 |
| **GUESS build: RULE + the near misses** | **25.8% / -14.9%** | **1.73** | 11, 5, 45, 54, 23, 20 |
| GUESS, stocks long only | 25.0% / -21.1% | 1.59 | 15, -6, 52, 60, 28, 11 |
| v3 QC file, defaults (long only, no cash interest) | 22.6% / -17.5% | 1.48 | 15, -2, 45, 53, 24, 6 |
| v3 QC file, AllowEquityShorts=true | 23.3% / -13.0% | 1.61 | 12, 10, 38, 47, 20, 15 |

GUESS keeps the original's return with half the worst drop. It is a combination picked after seeing 31 tests on this same history, so expect less live.
Strictly, only two things passed the rule, and neither changes much on his tickers. The honest claim is "N is hard to beat; these four add-ons are the best-supported ones".

### What GUESS is (all in `smc_fib_engine_v3.py`, each with a switch)
| Part | What it does | Effect alone on N | Evidence |
|---|---|---|---|
| Dip sleeve (catalog finding A) | SPY and QQQ at 30% each for one day after a close in the bottom fifth of the day's range, read at 15:50 | +5.0%/yr (2021-23 +2.2, 2024-26 +7.9), its own worst drop -9% | Near miss: deepens the 2022 drop. Still works read 20 min before the close (+4.9%/yr) |
| Risk dial on new trades | New-trade risk = 0.5% x (10% / the book's 21-day realized vol), between 0.5x and 1.5x. Open trades untouched | 17.6% / -13.0% | Near miss: better in both his halves and on 2016-20 BTC/ETH; worse on the outside ETFs and coins |
| Coins: no fib-zone entries | BTC/ETH take structure-flip entries only | 17.2% / -17.2% | Near miss on his 7 (2024-26 a little worse). Other 9 coins Calmar 0.41 -> 0.81; BTC/ETH 2016-20 1.39 -> 2.33 |
| Coins: structure trail | A new break in the trade's direction lifts the stop to 2 ATR under the last swing low | 17.2% / -17.5% | PASSED. ~Zero on his 7; BTC/ETH 2016-20 worst drop -29% -> -14% |
| T-bill interest on idle cash | Average exposure is 0.68, so a third of the cash sits idle | +1.5%/yr | PASSED, but it is interest, not skill. Not in the QC file |

Taking one part out of GUESS: without dip sleeve 20% / -12%; without dial 25% / -15% (2021-23 weaker); long only 25% / -21% (2022: -6%).

### Why the worst drops happen
- Jan-Mar 2026 (-17.5% on N): one trade. A silver long at 30% of equity was carried through a ~40% fall = -12.2% of equity. Closed trades in the window lost only 4%.
  After a long run the stop and the structure exit both sit far below price, so open profit is handed back. Tested fixes: 5R ratchet, 30% weight cap,
  6R give-back limit, constant-risk trim. None passed: they cost more return than the drop they saved (give-back limit: 2024 +32% instead of +44%; the trim halves both).
  The risk dial is what took the 2026 drop down to -10.6% in GUESS (-15.3% with the dial off).
- Sep 2021-Jul 2022 (-15% on GUESS, -8% on N): N's loss was stopped coin and gold longs; GUESS adds the dip sleeve's weak 2022 (-2%) and a dial that can run 1.5x after quiet spells.
  GUESS stayed below its old high for 489 days (Sep 2021 to Jan 2023).
- The stock shorts lose money overall (-23% of start equity in closed trades) but they are the 2022 hedge: long only turns 2022 from +5% to -6%.

### All 31 single changes (vs N: 17.1% / -17.5%; halves Calmar 1.17 / 1.42; outside sets Calmar: 19 ETFs 0.04, 9 coins 0.41, BTC/ETH 2016-20 1.39)
Keep rule: better Calmar in both halves on his 7 AND not worse on each outside set the change touches.
| # | Change | His 7 | Halves | ETFs / coins / old BTC-ETH | Verdict |
|---|---|---|---|---|---|
| 31 | No zone entries | 15.6 / -16.6 | 1.52 / 1.17 | 0.19 / 0.81 / 2.33 | near miss (his 2024-26) |
| 32 | Enter on the break itself | 17.5 / -22.1 | 0.74 / 1.21 | 0.08 / 0.39 / 0.68 | no |
| 33 | Daily-bar structure must agree | 9.6 / -16.6 | 0.45 / 0.90 | -0.21 / 0.26 / 1.04 | no |
| 34 | Strong breaks only (bar range 1.5 ATR+) | 13.5 / -23.9 | 0.48 / 0.91 | 0.06 / 0.39 / 0.77 | no |
| 35 | Sweep of the swing low and reclaim (new entry) | 14.9 / -19.3 | 0.97 / 1.09 | 0.12 / 0.26 / 0.44 | no |
| 36 | Pyramid: add on each new break + structure trail | 21.0 / -21.2 | 0.95 / 1.47 | 0.05 / 0.38 / 3.33 | no (more return, more drop) |
| 37 | Structure trail, all tickers | 16.4 / -17.5 | 0.75 / 1.45 | 0.09 / 0.42 / 2.44 | near miss (his 2021-23) |
| 51 | Relative-strength gate (top half by 63-day return) | 5.7 / -15.2 | 0.12 / 0.67 | -0.09 / 0.30 / 1.33 | no |
| F1 | Fair-value-gap entry in place of the fib zone | 15.7 / -22.8 | 0.44 / 1.16 | -0.02 / 0.45 / 0.71 | no |
| 38 | Three swing lengths (8/10/12) at a third each | 17.3 / -18.4 | 0.82 / 1.44 | 0.09 / 0.41 / 0.96 | no |
| 39 | Half 4-hour, half daily bars | 12.5 / -16.6 | 1.03 / 1.10 | 0.05 / 0.38 / 0.60 | no (daily alone 7.9 / -16.6) |
| 40 | Risk dial on new trades, 10% target | 17.6 / -13.0 | 1.22 / 1.71 | -0.08 / 0.24 / 1.70 | near miss (outside ETFs, coins) |
| 41 | Position cap 30% at entry | 16.4 / -17.5 | 1.24 / 1.31 | 0.06 / 0.41 / 1.39 | no |
| 42 | Smaller size when same-group positions are open | 12.9 / -17.2 | 0.75 / 1.18 | 0.09 / 0.29 / 1.34 | no |
| 43 | Idle cash in T-bills | 18.6 / -17.3 | 1.35 / 1.54 | 0.04 / 0.52 / 1.39 | PASS (interest) |
| 44 | Dip sleeve, 15:50 read | 22.9 / -15.8 | 0.76 / 2.20 | 0.23 / 0.71 / - | near miss (2022 drop) |
| 45 | Month-end stock sleeve (#665), SPY 50% | 18.5 / -17.3 | 1.25 / 1.51 | 0.08 / 0.45 / - | small: +1.1%/yr alone; not added |
| 46 | Month-end bond sleeve (#55), TLT 50% | 18.8 / -17.3 | 1.45 / 1.52 | 0.12 / 0.48 / - | small: +1.4%/yr alone; not added |
| 47 | Coin crash-bounce sleeve (#596) at spot fees | 17.5 / -17.5 | 1.17 / 1.40 | - / 0.13 / 1.45 | no (other coins -7.5%/yr alone) |
| 48 | Swap stock/gold legs for SPY x REGIME + gold | 12.5 / -14.2 | 0.55 / 1.81 | - | no (18.4 / -18.6 at double size) |
| B1 | No zone entries, coins only | 17.2 / -17.2 | 1.39 / 1.33 | - / 0.81 / 2.33 | near miss (his 2024-26) |
| B2 | Structure trail, coins only | 17.2 / -17.5 | 1.18 / 1.43 | - / 0.42 / 2.44 | PASS (tiny on his 7) |
| B3 | Risk dial against the book's own 1-year vol | 16.7 / -13.7 | 1.00 / 1.70 | -0.09 / 0.34 / 1.76 | no |
| B4 | Trim when ATR rises 25%+ above entry ATR | 9.1 / -9.6 | 0.45 / 1.60 | 0.23 / -0.07 / 2.11 | no (halves drop and return) |
| B5 | Weight cap 30%, trimmed back each bar | 16.3 / -17.3 | 1.27 / 1.31 | 0.06 / 0.42 / 1.40 | no |
| B6 | Profit ratchet: after 5R keep half the best profit | 16.8 / -16.7 | 1.09 / 1.46 | 0.11 / 0.19 / 2.20 | no |
| C1 | Close after giving back 6R from the best level | 15.8 / -15.8 | 1.26 / 1.38 | 0.04 / 0.27 / 2.97 | no (his 2024-26) |
| D1 | Yearly 30% lock (CHIMERA): half risk after +30% | 17.0 / -17.5 | 1.17 / 1.40 | 0.04 / 0.39 / 1.26 | no |
| D2 | Coin longs only while BTC > 50-day (catalog D) | 15.2 / -16.3 | 0.95 / 1.46 | - / 0.99 / 1.20 | no (helps other coins, hurts BTC/ETH) |
| D8 | Stock shorts only when REGIME reads stressed | 17.5 / -16.8 | 0.87 / 1.57 | 0.55 / - / - | no (his 2021-23) |
| D9 | Dip sleeve held to the first up close (#374) | 26.0 / -17.0 | 1.35 / 2.06 (vs 0.76 / 2.20) | 0.38 / 0.84 / - | near miss; +7.6%/yr alone |

### Checks on GUESS
- Double costs: 23.8% / -15.8%.
- Swing length 6 / 8 / 10 / 12 / 14: 14% / -18%, 24% / -17%, 26% / -15%, 24% / -17%, 29% / -14%. Swing 6 is the weak one, as before.
- Dial target 8-15%: 24-29% / -14 to -16%. Stop 1.5-3 ATR: 26% / -13 to -16%. Risk per trade 0.35% / 0.75% / 1.0%: 22% / -14%, 31% / -15%, 35% / -18%.
- Fib zone is the sensitive setting: 0.50-0.618 gives 17% / -14%; 0.618-0.786 gives 23% / -11%.
- Reshuffled history (2,000 paths, 30-day blocks): worst drop typically -13%, one path in four -15% or worse, one in twenty -19% or worse.
- Luck test (same positions shifted in time, 2,000 shifts): his 7 p 0.001; his 5 stock/commodity legs p 0.03 (QQQ 0.01, SLV 0.07, GLD 0.13, AAPL 0.37, SPY 0.69);
  19 other ETFs p 0.96; 9 other coins p 0.05; BTC/ETH 2016-20 p 0.004. So: coin timing real, QQQ maybe, SPY none, and nothing on ETFs he did not pick.
- Where it earns (share of closed-trade profit): ETH 30%, GLD 22%, SLV 21%, BTC 16%, QQQ 14%, AAPL 2%, SPY -4%. 28% of trades win; average win 4.9R, average loss 0.8R; about 42 trades a year.
- Structure only (no sleeve, no interest) on the outside sets: 9 other coins 0, +43, +52, -5, -15 (2022-26); 19 other ETFs -1.9%/yr; BTC/ETH 2016-20 +8, +59, 0, +53, +43.
- Monthly correlation with SPY 0.40.

### Research notes
- Vol-scaled sizing: real-time versions generally do not beat the unscaled portfolio (Cederburg et al., "On the performance of volatility-managed portfolios": https://experts.arizona.edu/en/publications/on-the-performance-of-volatility-managed-portfolios/). Matches here: the dial helped his tickers, not the outside sets. Treat it as a drawdown tool, not extra return.
- Trend systems lose often and are paid by a few large wins (positive skew; "Tail protection for long investors: trend convexity at work": https://arxiv.org/pdf/1607.02410). Matches here: 28% winners, and every profit-capping exit tested (targets, ratchet, give-back, trim) cost more than it saved.

### Limits
Python replication, not LEAN; the v3 QC file compiles but has not been run. Sleeve and interest are added to daily returns, not traded as orders; margin interest is not charged
(gross reaches about 1.95x on dip days; average 0.66). The QC file runs the sleeve in IVV and QQQM so it cannot mix with the SMC positions in SPY and QQQ, and reads 2 minutes before the close.
One history (2021-2026), hand-picked tickers, AAPL and SLV hourly only from 2024. 31 changes tried on it; GUESS is fitted by construction.
Not tested: quiet-coin selection (#140, #297: needs funding history), anything needing volume or options.

### Next
1. Run `smc_fib_engine_v3.py` on QC with defaults, then with AllowEquityShorts=true; compare with the two v3 rows above. Check the Orders tab for stop updates on BTC/ETH and IVV/QQQM sleeve trades.
2. Decide long only (-21% in a 2022) or stock shorts on (-15%).
3. If it matches: paper trade it; judge on the coin legs and the dip sleeve, which carry the evidence.

---

## SMC Fib engine, round 4: more assets, and the year-by-year record — 2026-11-25

Follows `2026-11-25-smc-fib-round3.md`. Same Python replication (not LEAN), hourly bars, costs: stocks/funds 1 bp a side, coins 35 bp a side.
Plan written before each step: `PREREG_SMCFIB_R4.md` (in the test bundle). Numbers are yearly return / worst drop; "Sharpe" = return per unit of day-to-day swing.

### Verdict on adding assets
Nothing passed the rule. The rules only show timing skill on BTC, ETH, the most-traded coins, and (weakly) QQQ and the metals. Everywhere else they are either flat or just long exposure.
- 20 old Coinbase coins (every coin listed before Oct 2020, so no hindsight): -0.3%/yr, -60% drop, no better than luck (p 0.37). Adding them takes the book to 10.6% / -52%.
- Bonds/dollar, foreign funds, DIA/IWM: about zero alone (p 0.54 to 1.0); each lowers Sharpe when added.
- 59 single stocks (his intraday cache, 2016-2025): no skill in either period (p 0.85 for 2021-25, p 0.98 for 2016-20); drop -31%.
- 11 sector funds: the one group that raised both Sharpe and Calmar in both halves (24.2% / -15.9%). But its own luck test fails (p 0.24), average exposure doubles (0.5 -> 1.1),
  and simply holding the 11 sectors at the same weight made 13.5% vs the rules' 11.9%. It is extra long stock exposure with a smaller drop, not timing.
- Everything together (110 assets): 35.8% / -61%.
- Best near miss: **most-traded coins with a Bitcoin gate** (L1 below): +7 points of return, same worst drop, Sharpe lower in 2024-26, coins lost in 2026. Not added.
- Dip sleeve on more funds: steadier (no losing year) but smaller; fails the rule in 2024-26. Not changed.
This also corrects round 1: "the same rules work on 9 other coins" was on coins picked for being big today. On a no-hindsight coin list the skill is in the liquid ones only.

### Groups (G = his 7, v3 rules, long only, structure book only: 17.9% / -14.0%, Sharpe 1.41; halves Sharpe 1.19 / 1.61)
| Group | Alone | Luck p | His 7 + group | Sharpe halves | Verdict |
|---|---|---|---|---|---|
| G1 20 old Coinbase coins | -0.3% / -60.3% | 0.37 | 10.6% / -51.6% | 0.49 / 0.42 | no |
| G2 SOL ADA DOGE AVAX DOT (hindsight picks) | 11.9% / -28.2% | 0.008 | 21.9% / -25.3% | 1.02 / 1.08 | no |
| G3 TLT LQD HYG UUP | 0.4% / -14.9% | 0.57 | 17.0% / -20.0% | 0.96 / 1.59 | no |
| G4 EEM EFA | 1.2% / -13.3% | 0.54 | 17.6% / -18.5% | 0.92 / 1.65 | no |
| G5 DIA IWM | -1.0% / -11.5% | 1.00 | 16.8% / -17.3% | 0.96 / 1.54 | no |
| G6 11 sector funds | 11.9% / -12.4% | 0.24 | 24.2% / -15.9% | 1.21 / 1.72 | beats G, fails luck test: exposure |
| G7 59 single stocks (to 2025-12) | 10.3% / -31.4% | 0.85 | 20.2% / -31.5% | 0.61 / 1.08 | no |
| G8 all 110 (to 2025-12) | | | 35.8% / -60.6% | 0.72 / 1.08 | no |
59 stocks alone 2016-2020: 7.9% / -40.3%, luck p 0.98 (years +35, +21, -23, +14, +2).

### Picking and sizing inside a pool (his 7 + all 25 added coins; untreated pool = 13.7% / -56.3%)
| Rule | Result | Sharpe halves |
|---|---|---|
| S1 top half by 60-day volatility | 8.2% / -50.7% | 0.74 / -0.12 |
| S2 top half by 120-day trend efficiency | 4.5% / -41.6% | 0.45 / 0.11 |
| S3 trade a coin only while its own paper trades are positive over a year | 14.8% / -37.4% | 0.76 / 0.49 |
| S4 class risk budget | 13.0% / -11.4% | 0.94 / 1.40 |
| S5 smaller size when same-group positions are open | 15.0% / -22.0% | 0.85 / 1.07 |
| S6 at most 10 open positions | 7.2% / -43.4% | 0.74 / -0.12 |
| S7 added coins only while Bitcoin > 50-day average | 40.8% / -33.6% | 1.14 / 1.18 |
| S8 only the 6 most-traded added coins | 17.6% / -25.8% | 0.62 / 1.12 |
On the 110-asset pool every one of these still had a drop of -25% to -52%.

### Combinations (each once; G Sharpe halves 1.19 / 1.61, Calmar 1.03 / 1.95)
| Build | Result | Sharpe halves | Years 2021-26 |
|---|---|---|---|
| K1 all coins: Bitcoin gate + class budget | 15.0% / -9.8% | 1.16 / 1.65 | 12, -5, 22, 41, 22, 2 |
| K2 all coins: Bitcoin gate + 6 most traded | 28.6% / -11.9% | 1.30 / 1.58 | 20, -6, 73, 69, 31, 2 |
| K3 K2 + class budget | 10.1% / -6.4% | 1.04 / 1.55 | 5, -2, 17, 28, 12, 2 |
| K4 all coins: Bitcoin gate + cluster sizing | 22.1% / -18.7% | 1.29 / 1.50 | 22, -3, 44, 57, 19, 2 |
| K5 his 7 + 5 large coins, Bitcoin gate | 25.7% / -13.3% | 1.66 / 1.41 | 19, -5, 78, 66, 17, -1 |
| K6 K5 + class budget | 17.3% / -9.8% | 1.59 / 1.56 | 9, -5, 44, 44, 19, 0 |
| K7 his 7 + sectors at half risk | 21.1% / -13.7% | 1.20 / 1.73 | 20, -9, 42, 56, 19, 8 |
| K8 his 7 with stock trades at double risk (no new assets) | 20.6% / -13.4% | 1.35 / 1.55 | 24, -7, 41, 53, 17, 3 |
| K9 his 7 + sectors + 5 large coins, gate + budget | 16.4% / -8.9% | 1.43 / 1.58 | 5, -5, 43, 45, 17, 1 |
K7 is the only one above G in both halves, and K8 shows most of that is size: doubling the stock trades he already has does nearly the same.

### The fair coin test (L): every coin on Coinbase, no hindsight in the list
Each day the 6 coins with the highest 30-day dollar volume (BTC/ETH aside, 387 coins ranked) may open longs, only while Bitcoin is above its 50-day average.
| Build | Result | Sharpe halves | Calmar halves | Years |
|---|---|---|---|---|
| G | 17.9% / -14.0% | 1.19 / 1.61 | 1.03 / 1.95 | 12, -5, 40, 48, 18, 1 |
| L1 top 6 + Bitcoin gate | 24.9% / -11.8% | 1.33 / 1.38 | 2.23 / 2.05 | 23, -6, 73, 53, 19, 1 |
| L2 top 3 | 19.3% / -15.2% | 1.17 / 1.39 | | 17, -5, 51, 47, 16, -1 |
| L3 top 10 | 33.6% / -12.8% | 1.65 / 1.30 | | 28, -7, 142, 63, 16, 2 |
| top 6 without the Bitcoin gate | 18.2% / -25.8% | 0.70 / 1.18 | | 16, -6, 41, 42, 14, 7 |
L1's added coins alone: 8.5% / -12.7% (2021-23 +12.6%/yr, 2024-26 +4.0%/yr); luck p 0.075; 139 trades in 25 coins; two coins (LINK, DOGE) are most of the profit;
closed P&L by year +11.5, -1.3, +17.1, +43.8, +6.9, -7.3 (% of start equity). In the top 6 most often: SOL 89% of days, DOGE 71%, XRP 55%, LINK 55%, ADA 46%, SHIB 44%.
Fails the rule on 2024-26 Sharpe (1.38 vs 1.61). With the dip sleeve on top: 29.9% / -16.9%, Sharpe 1.46 (v3 default: 22.6% / -17.5%, 1.48).
Delisted coins are missing from Coinbase's data, so even this list leans toward survivors.

### Dip sleeve on more funds (alone, total weight 60%)
| Funds | Per year | Sharpe | Worst drop | Halves (per year) | Years 2021-26 |
|---|---|---|---|---|---|
| SPY + QQQ, 30% each (current) | 5.0% | 0.80 | -9.2% | 2.2 / 7.9 | 2.2, -2.1, 6.5, 7.4, 7.4, 8.2 |
| P1 SPY QQQ IWM DIA, 15% each | 4.2% | 0.80 | -6.8% | 2.9 / 5.6 | 4.4, 1.7, 2.6, 3.6, 5.7, 7.1 |
| P2 those + 11 sectors, 4% each | 3.8% | 0.82 | -6.0% | 2.7 / 5.0 | 2.8, 2.4, 2.8, 3.4, 6.0, 5.1 |
| P3 four index + EFA EEM, 10% each | 3.9% | 0.79 | -7.4% | 2.2 / 5.7 | 4.3, 1.3, 1.0, 3.8, 4.4, 8.4 |

### Year by year (his 7 tickers)
v3 file as delivered (long only, dip sleeve read at the close, no cash interest): 22.6%/yr, Sharpe 1.48, worst drop -17.5%, 68% of months up.
| Year | Return | Sharpe | Worst drop inside the year | Worst month | Best month | Months up | Trades closed | Avg invested |
|---|---|---|---|---|---|---|---|---|
| 2021 | +15.3% | 1.13 | -10.9% | -7.5% | +5.3% | 10 of 12 | 29 | 0.49 |
| 2022 | -1.8% | -0.05 | -16.3% | -8.0% | +6.7% | 5 of 12 | 30 | 0.36 |
| 2023 | +45.2% | 2.69 | -5.7% | -2.3% | +21.1% | 7 of 12 | 24 | 0.49 |
| 2024 | +52.8% | 2.73 | -8.5% | -0.3% | +14.3% | 11 of 12 | 31 | 0.79 |
| 2025 | +24.3% | 1.62 | -10.2% | -1.3% | +5.2% | 10 of 12 | 32 | 0.64 |
| 2026 (to Nov 25) | +6.4% | 0.57 | -11.0% | -5.1% | +4.7% | 5 of 11 | 38 | 0.38 |
Pieces: structure book +12.5, -4.9, +39.7, +47.9, +17.6, +1.4; dip sleeve +2.6, +3.4, +4.0, +3.5, +6.0, +5.0.
Closed-trade profit by class (% of start equity): coins 2.7, 0.3, 23.8, 41.4, 1.9, 3.0; metals -1.6, -1.7, 0.3, 31.7, 19.1, 17.0; stocks 7.3, 0.8, 1.9, 6.8, 12.4, -0.2.
Win rate / average R by year: 31% / 0.37, 23% / -0.02, 33% / 1.37, 45% / 3.36, 38% / 0.95, 24% / 0.88.

| Year | v3, AllowEquityShorts=true | Best build (shorts + cash interest) | Original as QC runs it | SPY |
|---|---|---|---|---|
| 2021 | +11.6% (Sharpe 0.90, drop -11.0%) | +11.2% (0.88, -11.3%) | -2.4% (-0.12, -15.1%) | +28.7% (2.01, -5.1%) |
| 2022 | +9.7% (0.76, -8.8%) | +5.0% (0.43, -9.4%) | +11.2% (0.78, -10.0%) | -18.2% (-0.71, -24.5%) |
| 2023 | +38.3% (2.42, -7.0%) | +44.6% (2.70, -6.9%) | +53.7% (2.59, -6.6%) | +26.2% (1.86, -10.0%) |
| 2024 | +47.1% (2.76, -5.7%) | +54.2% (3.13, -4.7%) | +69.9% (3.24, -8.9%) | +24.9% (1.83, -8.4%) |
| 2025 | +20.1% (1.50, -7.0%) | +23.4% (1.58, -7.0%) | +18.9% (1.26, -16.5%) | +17.7% (0.94, -18.8%) |
| 2026 | +14.7% (1.16, -13.0%) | +20.2% (1.47, -10.6%) | +14.9% (0.76, -29.7%) | +5.9% (0.49, -11.5%) |
| All | 23.3% / -13.0%, 1.61 | 25.8% / -14.9%, 1.73 | 25.8% / -29.7%, 1.43 | 13.4% / -24.5%, 1.00 |

### Round 5: large stocks alongside AAPL (added 15:25 ET; plan `PREREG_SMCFIB_R5.md` written first)
Blake asked for other stocks like Apple; round 4 only had mid caps. Large-cap hourly bars come from Yahoo and start 2023-12-29 (the same span AAPL has in every test),
so the window is 2024-03 to 2026-11, under 3 years. Lists fixed by what was known at the start of 2024. Long only, v3 rules. Halves: to 2025-06 / from 2025-07.
G over the same dates: 16.4% / -11.0%, Sharpe 1.31 (halves 1.76 / 0.85), average invested 0.61. AAPL inside G: 10 trades, +4.9% of equity.
| List | The added stocks alone | Luck p | Just holding them at the same weight | His 7 + list, full risk | Sharpe halves | Avg invested |
|---|---|---|---|---|---|---|
| T1 other six "Magnificent 7" (MSFT GOOGL AMZN NVDA META TSLA) | 7.4% / -15.0% | 0.59 | 10.6% / -13.8% | 20.6% / -16.3%, Sharpe 1.29 | 1.67 / 0.98 | 0.78 |
| T2 19 other largest stocks at end-2023 | 13.6% / -15.6% | 0.68 | 19.8% / -17.3% | 28.1% / -18.9%, Sharpe 1.45 | 1.48 / 1.46 | 1.28 |
| T3 28 other Dow stocks (as of Jan 2024; WBA has no data) | 16.7% / -17.7% | 0.62 | 15.6% / -19.5% | 25.9% / -19.1%, Sharpe 1.31 | 1.51 / 1.05 | 1.50 |
Other sizings (his 7 + list): half risk on the added stocks 18.4% / -12.5%, 23.5% / -14.3%, 22.7% / -14.5%; one shared 1% stock budget 16.5% / -10.9%, 16.5% / -10.3%, 16.0% / -9.6%.
With stock shorts on: 17.6% / -14.4%, 15.0% / -14.3%, 13.7% / -14.6% (shorts on the added stocks alone: 2.9%, 1.3%, 5.3% a year).
T1 by stock (% of equity): GOOGL +13.0, NVDA +9.3, MSFT +2.4, TSLA -0.4, META -0.8, AMZN -2.6.
Verdict: none pass. No timing skill on large stocks (p 0.59 to 0.68); on two of three lists the rules made less than simply holding the same stocks at the same weight.
Adding them raises the return by raising how much is invested (0.61 -> 0.78 to 1.50) and deepens the worst drop from -11% to -16 / -19%. The second half improves, the first half gets worse.
Shorting large stocks with these rules loses. Caveat: under 3 years, and a period when large stocks mostly rose.

### Limits
Same as round 3, plus: ETF hourly bars after May 2026 are Yahoo's spliced onto the Alpaca cache; the 59-stock file was not split-adjusted (5 splits found and fixed by ratio);
more commodity funds (oil, copper, miners, platinum) could not be tested: no hourly history before late 2024 here. Round 4 adds about 40 more looks at the same years.

### Next
1. Unchanged from round 3: run `smc_fib_engine_v3.py` on QC.
2. If a bigger coin leg is wanted: L1 is the only defensible form (volume-ranked, Bitcoin-gated). Paper-trade it beside v3 rather than inside it; judge it on 2026-27, where it has been flat to losing.
3. Commodity funds are the one untested group. Needs Alpaca hourly bars for USO, CPER, GDX, PPLT, DBC, URA from 2021.

---

## SMC Fib engine, round 6: commodities — 2026-11-25

Follows `2026-11-25-smc-fib-round4-assets.md` (rounds 4-5). Same Python replication, v3 rules, long only. Plan written before the run: `PREREG_SMCFIB_R6.md` (in the test bundle).
Numbers are yearly return / worst drop.

### Data (why the window is short)
Hourly bars for commodity funds before 2024 could not be had today without Blake doing something:
- Alpaca through his Mac: the request to open the Primordial repo folder was refused by the app's safety check.
- Dukascopy (free hourly history from 2017 for SPY, QQQ, AAPL, GLD, SLV, GDX, GDXJ, USO and large stocks; it has none of the other commodity funds): reachable, but its server was answering one file every 10-30 seconds with frequent refusals. About 60 of 1,300 files came through. Abandoned for today.
- Stooq: bot wall. Twelve Data, Alpha Vantage, Polygon, FMP: need an account.
So hourly bars are Yahoo's: 2024-03 to 2026-11 (2.7 years), halves to 2025-06 / from 2025-07. A second read uses DAILY bars 2012-2026 with the same rules (a cousin of the algorithm, weaker by construction).
Commodity funds cost 3 bp a side.

### Result
G (his 7) over the hourly window: 16.4% / -11.0%, Sharpe 1.31 (halves 1.76 / 0.85). GLD+SLV inside G: 12 trades, +29.2% of equity.
| Group | Alone (hourly) | Halves /yr | Luck p | Holding at the same weight | His 7 + group, full risk | His 7 + group, half risk | Daily 2012-26, halves /yr | Verdict |
|---|---|---|---|---|---|---|---|---|
| C1 platinum, palladium (PPLT PALL) | 9.8% / -19.5% | 5.3 / 13.9 | 0.13 | 2.4% / -15.9% | 21.7% / -14.4% | 19.6% / -12.3% | +0.7 / -0.2 | near miss (all PPLT) |
| C2 energy (USO BNO UNG UGA) | -2.2% / -17.9% | -7.8 / 3.4 | 0.94 | 4.2% / -4.8% | 12.8% / -11.0% | 14.9% / -9.4% | -1.7 / +1.9 | no |
| C3 industrial and farm (CPER DBB DBA CORN WEAT SOYB) | 4.5% / -14.7% | 7.0 / 2.3 | 0.28 | 3.4% / -9.6% | 19.4% / -13.6% | 19.0% / -10.1% | -2.3 / +3.6 | no (copper is all of it) |
| C4 broad baskets (DBC PDBC GSG) | 13.4% / -8.3% | 3.8 / 22.8 | 0.20 | 8.3% / -9.7% | 25.9% / -11.7% | 22.6% / -9.9% | -0.7 / +2.2 | beats G both halves; fails luck test and 2012-18 |
| CA all 15 commodity funds | 17.2% / -18.5% | 8.9 / 25.2 | 0.23 | 13.5% / -16.8% | 27.3% / -17.1% | 23.8% / -13.2% | -4.1 / +6.8 | no |
| C5 miners and producers (GDX GDXJ SIL XME COPX URA) | 18.4% / -16.1% | 25.8 / 11.8 | 0.08 | 13.4% / -18.9% | 29.6% / -17.7% | 24.9% / -13.9% | +1.0 / +3.5 | PASSES, narrowly |
Keep rule: alone positive in both halves with luck p < 0.10, his 7 + group above G on Sharpe and Calmar in both halves, daily long history positive in both halves.
A shared 1% risk budget across metals and commodities made every group worse than G (it shrinks the gold and silver trades).
Daily bars 2012-2026, his own tickers for reference: GLD+SLV 1.1%/yr (halves -1.1 / +3.0, luck p 0.52); SPY+QQQ+AAPL 3.9%/yr (luck p 0.34). No timing skill shows on daily bars anywhere.

### Miners: checks
- Swing 8 / 10 / 12 / 14: 15.8%, 18.4%, 15.9%, 22.5% a year alone. Double costs: 18.2%.
- Luck p 0.080 to 0.095 over three 4,000-shift runs: borderline. By fund only GDX stands out (p 0.08; the others 0.20 to 0.53). All six made money.
- Weekly correlation with the gold+silver legs: 0.72. It is more of the same metals bet.

Full v3 file (trend trades + dip sleeve), 2024-03 on:
| Build | Result | Sharpe | 2024 (Mar-Dec) | 2025 | 2026 (to Nov 25) | Avg invested |
|---|---|---|---|---|---|---|
| v3 as is (long only) | 22.3% / -11.0% | 1.46 | +34.1% (drop -8.5%) | +24.3% (-10.2%) | +6.4% (-11.0%, worst month -5.1%) | 0.61 |
| v3 + miners at half risk | 31.2% / -14.5% | 1.59 | +35.0% (-9.7%) | +51.1% (-11.1%) | +5.4% (-14.5%, worst month -8.8%) | 0.70 |
| v3 + miners at full risk | 36.0% / -17.1% | 1.56 | +36.5% (-10.9%) | +70.0% (-12.1%) | +2.4% (-17.1%, worst month -10.7%) | 0.76 |
| v3 shorts on | 23.7% / -13.0% | 1.62 | +32.8% (-5.7%) | +20.1% (-7.0%) | +14.7% (-13.0%) | 0.80 |
| v3 shorts on + miners half risk | 32.9% / -14.9% | 1.77 | +35.7% (-7.3%) | +41.8% (-8.1%) | +15.7% (-14.9%) | 0.92 |
Closed profit by group with miners at half risk (% of equity): gold+silver 32.7, miners 23.5, coins 7.2, stocks 6.9. So 56 of 70 points come from metals and metal miners.

### Verdict
- Real commodity funds (energy, farm, industrial metals, broad baskets) do not pass. Broad baskets are the closest.
- Miners pass the rule as written and are in `smc_fib_engine_v4.py` as an option, OFF by default: `ExtraTickers=GDX,GDXJ,SIL,XME,COPX,URA`, `ExtraRiskScale=0.5`.
- Off by default because: 2.7 years; the gain is one year (2025); the worst drop deepens (-11% to -14.5%) and 2026 was worse with it; and it concentrates the book in gold and silver.

### Correction to rounds 4-5
The Sharpe of fund-only and stock-only books ("alone" columns: sectors, bonds, foreign, stocks) was annualized on 365 days and is about 20% too high (sectors alone 1.21 -> about 1.0).
Books that include coins are right. Both sides of every comparison used the same scale, so no verdict changes. Round 6 uses 252 days.

### Next
The long history exists on QuantConnect itself: `smc_fib_engine_v4.py` starts in 2015. Two backtests settle both open questions on real hourly bars:
defaults (is v3/v4 what the Python test says, and how did 2015-2020 go), and with `ExtraTickers=GDX,GDXJ,SIL,XME,COPX,URA` (do miners hold up before 2024).

---

## STRUCTFLIP (SMC Fib engine v4): first QuantConnect backtest — 2026-11-25

Blake ran `smc_fib_engine_v4.py` on QuantConnect with defaults (long only, miners off), 2015-01-01 to 2026-11-24, $100k start. Backtest name "Energetic Apricot Albatross".
Read from the result file he exported. Earlier Python work: `2026-11-25-smc-fib-round3.md`, `-round4-assets.md`, `-round6-commodities.md`.

### Headline (QuantConnect's own figures)
30.0% a year, worst drop -17.4%, Sharpe 1.29, $100k -> $2.28M, 2,359 orders, fees $137k, 493 days longest recovery. No runtime errors.

### It matches the Python test
| 2021-01 to 2026-11 | Return / worst drop | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|
| Python test | 22.6% / -17.5% | +15.3 | -1.8 | +45.2 | +52.8 | +24.3 | +6.4 |
| QuantConnect | 19.5% / -17.1% | +7.9 | -3.9 | +33.2 | +54.4 | +28.1 | +4.6 |
Same worst drop and same episode (Sep 2021 to Jul 2022). QuantConnect is about 3 points a year lower, mostly 2021 and 2023. Likely causes: different 4-hour bar edges,
and AAPL and SLV have full history there (the Python test only had them from 2024).

### Year by year on QuantConnect
| Year | Return | Worst drop in year | Worst month | Months up | Coins | Metals | Stocks | Dip sleeve |
|---|---|---|---|---|---|---|---|---|
| 2015 | +15.0% | -14.1% | -4.4% | 4/11 | +2.5 | -5.7 | -4.5 | +0.2 |
| 2016 | +31.6% | -15.5% | -1.2% | 10/12 | +36.3 | +7.2 | +2.9 | +2.7 |
| 2017 | +90.0% | -12.2% | -0.6% | 11/12 | +71.1 | -1.2 | +8.3 | +1.8 |
| 2018 | -6.7% | -16.7% | -8.1% | 6/12 | -1.5 | -0.8 | +2.8 | -1.7 |
| 2019 | +74.7% | -10.8% | -2.3% | 10/12 | +56.7 | +0.4 | +0.1 | +1.4 |
| 2020 | +70.2% | -12.5% | -3.8% | 10/12 | +31.3 | +2.1 | +20.7 | +11.9 |
| 2021 | +7.9% | -9.9% | -5.1% | 8/12 | +7.8 | -1.0 | +2.7 | +1.0 |
| 2022 | -3.9% | -17.0% | -9.5% | 7/12 | +0.3 | -0.2 | +1.9 | +1.5 |
| 2023 | +33.2% | -7.9% | -3.0% | 8/12 | +17.0 | -1.5 | +2.8 | +3.9 |
| 2024 | +54.4% | -9.6% | -1.9% | 10/12 | +24.7 | +13.8 | +7.0 | +6.1 |
| 2025 | +28.1% | -11.2% | -2.5% | 10/12 | +3.9 | +5.1 | +12.3 | +10.2 |
| 2026 | +4.6% | -10.7% | -5.4% | 8/11 | +2.0 | +4.3 | +0.4 | +6.1 |
Last four columns: closed-trade profit as % of start-of-year equity (open positions at year end fall in the next year, so rows do not sum exactly to the return).
By period: 2015-2020 41.4% a year, worst drop -16.7%; 2021-2026 19.5% a year, -17.1%. Share of closed profit 2015-2020: coins 71%, stocks 18%, sleeve 10%, metals 1%.
2021-2026: coins 35%, sleeve 25%, stocks 21%, metals 19%. Trend trades win 36-38% of the time; sleeve trades 58-62%.

### What the code checks show
- Stops work: every BTC and ETH buy has a stop order (BTC 100 buys, 100 stops; ETH 70 buys, 70 stops). No shorts anywhere.
- Dip sleeve trades: IVV 452 round trips, QQQM 245 (QQQM only exists from late 2020).
- 5 QQQM sleeve orders were rejected for lack of buying power (2021-2024). Harmless; the sleeve just skipped those days.
- Stock/fund exposure averaged 59% and peaked at 174%, so it needs a margin account. Coins averaged 10%, peak 65%.
- Largest losses are sleeve trades: April 2025 (-$32k IVV, -$31k QQQM, about -3% of equity together) and June 2022.

### How to read 2015-2020
- New evidence: the stock and metal trades and the dip sleeve had never been tested before 2021. Result: they added little before 2020 (metals about zero for nine years, 2015-2023;
  stocks small until 2020). The sleeve was positive in 5 of 6 years but small until 2020.
- Not new: BTC and ETH 2016-2020 were used as a check set while choosing the coin rules in round 3, so the big early years (2017, 2019) are not a clean out-of-sample result.
- So the 30% a year is mostly Bitcoin and Ether trend-following in their biggest years. 2021-2026 (19.5%) is the better guide to what to expect, and 2021-23 alone was 11.4%.

### Next
1. Same backtest with `AllowEquityShorts=true` and with `ExtraTickers=GDX,GDXJ,SIL,XME,COPX,URA` (first long-history look at miners).
2. Paper trade the default.
