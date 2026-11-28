# Research summary -- every idea tested, in plain English

Start here. One line per idea: what it was, whether it worked, and where the detail is.
- Full numbers, rules and "what is not allowed next": `MECHANISM_MAP.md` (repo root), one entry per test.
- Every script and what it does: `scripts/INDEX.md`. Rules and pass bar are at the top of each script.
- Raw output of each run: `logs/` and `logs/archive/`. Signed rule sheets: `prereg/`.
- Last updated 2026-11-28 (TETRAD v3 paper trading; industry_rotation stopped for a slot; strategy-set comparison added). Add a line here whenever a test closes.
- Signal ideas: `docs/SIGNAL_IDEAS.md` (50 ideas with sources). Batch 1 (22 judged by `scripts/signal_bench.py`): 3 kept as candidates
  (overnight-persistence picker -- not usable as tested; late-evening Bitcoin timing; pension rebalancing), 19 no, 27 not testable yet.
- Checked 2026-11-16: 88 stored results were re-run from the cached data; none changed verdict
  (`docs/AUDIT_2026-11-16.md` section 8).

The pass bar used for "a second strategy next to CHIMERA" (since 2026-11-04): Sharpe at least 0.5 up
to late 2021 and at least 0.7 since; a half-and-half mix with CHIMERA must beat CHIMERA alone (1.42 on
monthly returns); still positive at double trading costs. Every test also carries a random version
that must fail. Goal since 2026-11-16: about 17% a year with a worst drop near 10%, low correlation
to CHIMERA and the S&P, in markets that can take $10M+.

## What is running
| Strategy | What it is | Status |
|---|---|---|
| CHIMERA | Monthly momentum on liquid US stocks; size set by a market-regime rule (100 / 70 / 35%); the rest in gold, or managed futures / T-bills when stressed; locks gains after +30% in a year | QuantConnect paper trading. Backtest 2017-2026: about 25% a year, Sharpe 0.96, worst drop 21% |
| TETRAD | Four published leveraged-fund timing strategies at 25% each, on 35% of the account with two risk dials, rest in T-bills (`docs/QUAD_ENSEMBLE.md`) | QuantConnect paper trading since 2026-11-28 ($10,000, file `qc/quad_ensemble_v3.py`). Backtest 2020-2026: 27.4% a year, worst drop 9.3%; plan on about 16% |
| industry_rotation | Monthly momentum rotation across 20 US industries through sector funds (`docs/STRATEGY.md`) | STOPPED 2026-11-28 to free a QuantConnect slot for TETRAD (paper from 2026-08-13; its 24-rebalance test not completed, not graded, not a failure). Backtest 2010-2026: 15.1% a year, worst drop 35%; 0.82 correlated with the S&P 500 and 0.57 with CHIMERA (`docs/STRATEGY_SET.md`) |
| deep_state | Buy-the-dip rule on stocks (the first survivor) | SHUT DOWN. Blake, 2026-11-16: it did badly over about two months of paper trading after the summer and was replaced by CHIMERA (QuantConnect copy closed 2026-11-03). Never graded against its registered 60-trade rule. Its backtest passes were all on lists of surviving companies |

## What passed a test, and what happened next
| Idea | Result | Where it stands |
|---|---|---|
| Regime sizing for momentum (calm / normal / stressed) | Worst drop 31% -> 19% at the same return | In CHIMERA |
| TSY_CAL: Treasury futures around month-end and 10-year auctions | Passed the screen; the first QuantConnect run had no trading costs and a broken contract roll; corrected run Sharpe 0.56 since 2021 (needs 0.7) | Shelved 2026-11-16 |
| GAPSTEP: step out of momentum stocks for the day after a 1% gap up | Passed, weak evidence (rule shaped after seeing 2020); it is CHIMERA's picks without its risk controls | Shelved 2026-11-15, `docs/NIGHT_GAPSTEP.md` |
| Hype fade: short hyped small / mid caps with a weak trend, cover at +50% | Passed on 2026-10-27 against an equal-weight average of similar stocks, which nobody can buy and which itself gained 21.7% per trade. Against IWM the same 1,002 trades make +1.8% each before borrow and trading costs (-0.6% to 2021, +4.2% since) | Dead: a benchmark artifact. Dropped from CHIMERA in October; the ledger was only corrected 2026-11-16. Puts version failed too |
| Bitcoin / Ether: buy a break above the day's expected range | Passed the bar as first run (filled at the level, weekends, 10 bp a side). On a version one could trade (buy after the breaking hour, futures hours and fees) Sharpe 0.40 since Nov 2021; Bitcoin-correlated; nothing left with Bitcoin hedged out or on other large coins | Closed 2026-11-16 (Blake's decision); fails the 17% / 10% goal |
| Two-way trend on futures, stacked on momentum | Passed offline on ETFs 2026-10-27; the futures version lost 6% a year on QuantConnect | Dropped |
| Spinoffs bought 20 days after listing | Passed as frozen, weak on clean data | Not pursued |
| Long-term portfolio: S&P 500 + gold, levered ~1.45x, stock half sized by CHIMERA's REGIME rule (2026-11-25) | 2005-2026: 15.2% a year, worst drop 31% (S&P 500: 10.5%, 55%); luck test p 0.012; simple 45% SPY + 55% GDE version 14.3%, worst drop 44% | Survivor as a long-term holding, not a CHIMERA companion; `docs/PORTFOLIO_SPY_GOLD.md` |
| STRUCTFLIP: Blake's SMC fib engine, repaired (2026-11-25). Trend flips on 4-hour bars in SPY QQQ AAPL GLD SLV BTC ETH, no profit targets, risk dial, plus a one-day dip sleeve | Original ran with no working stops: 25.8% a year, worst drop 30%. Final file on QuantConnect 2015-2026: 30.0% a year, worst drop 17.4%; 2021-2026 19.5% / 17.1% (Python test 22.6% / 17.5%). About 80 changes and 110 extra assets tested; skill is in BTC and ETH, the rest is exposure plus the dip bounce | Candidate, fitted to 2021-2026; QuantConnect backtest done, not yet paper traded; `docs/STRUCTFLIP.md` |
| Kalshi perpetual futures as a trading bot (2026-11-24 / 25): 8 catalog signals, 7 chart setups, 8 positioning setups | Nothing fast survives the spread; market making loses before fees; chart setups are no better than random entries. Three slow ideas hold: coin crash bounce (passed on unseen 2018-2020 at half size), S&P bounce after weak days, fading the crowd's long/short ratio (about 7% a year at a 10% worst drop on 2024-26). None meets the goal alone | Forward paper test running since 2026-11-24 / 25, first reads 2027-05; `docs/KALSHI_PERP_BOTS.md`, `scripts/kperp/forward.py` |
| QuadEnsemble / TETRAD: four published leveraged-fund strategies at 25% each (2026-11-25) | Timing is real (luck test p < 0.0005; 94% a year on 2013-19) but it is one bet: 221% a year with a 70% worst drop and a 40% worst day. The drawdown can only be sized down. Original had a share-count fault on QuantConnect. Repaired file at 35% size with two dials: 27.7% a year, worst drop 9.3% in the Python test | QuantConnect backtest matches the test (27.64% a year, worst drop 9.3%, same days). The live version (v3, decides before the open) is paper trading since 2026-11-28. Plan on about 16% a year, not 28%; `docs/QUAD_ENSEMBLE.md` |

## Everything else, by family (all failed unless marked)
| Family | What was tried | Why it failed |
|---|---|---|
| Stock momentum add-ons | Big-cap and volatility-managed momentum, residual momentum, 12m+6m blend, four staggered rebalance dates, weekly regime checks, per-stock and portfolio stops, drawdown dimmer, avoid-hyped filter, 3,300 crash-warning rules | Nothing beats plain steady momentum plus regime sizing; drawdown rules give up about as much return as the drop they save |
| What to hold beside momentum | 37 funds scanned; gold, managed-futures funds (DBMF, KMLM), bonds, 9 baskets for the locked period | No listed fund adds more than about 0.1 Sharpe; gold raises return but falls in the same crashes |
| Stock pickers | Earnings surprises, 13F "best ideas", buybacks, same-month seasonality, S&P 500 deletions, distressed share issuers, tax-loss selling, blow-up scans, top-20 factor portfolio | No edge after costs on survivorship-clean data |
| Insider buying | Clusters in liquid stocks; insider buys after a dip; small stocks only | +0.3% over 30 days against a 3% cost; closed in every size |
| Buying dips in stocks | Monthly lows, 5% one-day drops, volatility-scaled drops, gap vs intraday drops, drop-size bands, the MACD dip-buy (deep_state) | Bounces were market beta or survivorship; drop size stays open only pending delisting-clean data |
| Hype / attention | Wikipedia page-view spikes: same-day, slow growth, rebounds, bottom signals, year-two recovery, crypto and futures versions | No rebound signal exists; the fade itself turned out to be a benchmark artifact (see above) |
| Chart indicators | ADX, OBV, CMF, advance-decline breadth, common chart shapes with 1,850 rule combinations, a "smart money" gold setup, pivot points (daily and weekly, bounces and breaks), the edge of the option-implied daily range, and the two combined | No better than random entries with the same stops; support levels are not floors in any asset class, and they hold no better when a pivot and the options range agree. A weekly break above resistance looked good once and failed on fresh data |
| The day's expected range (Blake's idea, 2026-11-16) | Fade the edge: S&P, 19 assets in 7 classes, with a market-maker gate (free estimate), with a market-state filter on 99 stocks. Go with the break: 18 funds and stocks 2000-2026, 10 large coins with order-flow / quiet-week / Bitcoin-hedge versions, Bitcoin and Ether on futures hours | The edge is not a wall anywhere. Breaks of the top used to continue in every market (+15 bp a trade in the early 2000s) and have been competed away (+1 bp now); crypto is the same effect, now about the size of its fees. Closed 2026-11-16. Untested: Bitcoin option market-maker positioning (paid data) |
| Trading within the day | Opening gaps, opening-range breakouts on 10 futures, Nasdaq mean reversion, S&P intraday trend ("noise band"), last half hour, the 20 busiest stocks at the open (minute and tick data), holding stocks only overnight | The effects are real but a few basis points wide; trading costs and stop-order slippage are larger |
| Futures and commodities | Calendar seasonality (a contract-roll artefact), trend strength, producer hedging, inventories, six published factors, crack / crush / grain / Treasury-curve spreads, a genetic search on 16 commodity funds | Published factors did not hold up 2010-2026; spreads earn about zero |
| Currencies | 14 ideas: linked-currency gaps, grids, weekly reversal across 18 currencies, home-hours, month-end, Fed days, Tokyo payment days, the daily fixing pattern, risk-on/off spillover | 0 of 14; two real effects, both smaller than costs |
| Selling insurance (options) | Stock volatility futures, options on oil / gold / bonds / silver, Bitcoin options, options on the dip-buy, puts on hyped stocks | The premium exists but is lost in single shocks that hit in CHIMERA's bad months; options do not rescue a slow drift |
| Small structural ideas | Closed-end fund discounts, low-volatility stocks, mine blasts on seismographs as an output gauge | Fund discounts close to the bar but short of it; the seismic catalogue does not track output |
| News sentiment | Daily long / short on a vendor's sentiment scores | Zero before costs, -11% a year after |
| Crypto | 15-minute rules, funding extremes, multi-horizon trend vote, dip timing and dip counts, pump fades, small-coin "before the jump" combinations, volume-spike rides, grids, time-of-day, crash rebounds, breakout ride on the 10 biggest coins | Dips bounce by about the cost of trading; nothing predicts the jump; the breakout ride made 18% a year over five years with a 36% drop and failed its held-back year |
| Kalshi Bitcoin up / down contracts (15-minute and hourly), 2026-11-24 | 25 rule-based indicators judged against shuffled versions on 45 days of Kalshi prices; a scalper that buys at the ask and sells a minute later; the same on hourly contracts; a rough test of resting orders. Code and data in `~/Desktop/kalshi_scalper`, not in this repo | Three indicators pass and are one effect (the last minute's move carries on for one more minute, +0.3c to +0.5c). In and out costs about 3.8c, so the scalper loses about 3c a trade on both. Resting orders (free on this market) land between -0.8c and +0.9c a contract depending on the place in the line; that version was shelved without a tick-data test. Closed 2026-11-25 (Blake's decision) |
| Long-term stock picking and weighting (2026-11-24) | Dividend and Aristocrat baskets, "smooth climbers", 672k weight permutations, point-in-time momentum sleeves 2000-2026 (momentum, frog-in-the-pan, 52-week high, composite, vol and trend overlays), a 2-year-doubler model on SEC fundamentals | Dividend funds trail the S&P; smoothness is not predictable; optimised weights pile into bonds and broke in 2022; momentum sleeves 0 of 16 on point-in-time data; the doubler model is weak (2.2x hit rate, not significant) and leans on volatility, where missing delisted names flatter it. `docs/PORTFOLIO_SPY_GOLD.md` |

## Add-ons: what improved an idea, and what did not (compiled 2026-11-16 from the ledger)
None of these is a strategy. They are changes laid on top of one. "Helped" means it improved the
result where it was tried; only regime sizing was kept, and none has passed a clean test of its own.

Helped more than once
| Add-on | Where it was tried | What it did |
|---|---|---|
| Size each position by its own volatility | Coin breakout (both periods); momentum picks (last 5 years only); the old three-engine stack | Coin breakout worst drop -36% -> -25% and -46% -> -28% at about the same return. Missed its formal margin (Sharpe gain +0.04, needed +0.10). In momentum it won 2021-26 and lost 2017-21 |
| Size the whole book by market stress (REGIME) | CHIMERA; GAPSTEP | Worst drop 31% -> 19% at the same return; GAPSTEP -41% -> -22%. Luck test p 0.15. In CHIMERA |
| Hold overnight only / step aside after a 1% gap up | CHIMERA's picks | Sharpe 0.80 -> 1.07 and 1.00. Shelved; one decade seen |
| Only buy dips in stocks above their 200-day average | deep_state vs distress; month-low dips | Helped where weak small companies exist to exclude (S&P 600), nothing on large caps. deep_state itself failed live |
| Hold dips longer | Distress, month-low | 40 days paid; cutting to 15-20 days lost about two thirds |
| A trend exit on coins (sell a 10-day low; below the 200-day average) | Coin breakout, crypto sleeve | Cut the loss in every bad year (2022: -20% against -87% holding) |
| Stop-loss on a SHORT | Hype-fade short book | Turned the book from flat to positive at every stop level. The book itself was a benchmark artifact |
| Keep a holding until it falls well down the ranking | Momentum (keep while top 60); industry rotation | Half the trading for about 1% a year less return |

Did nothing or hurt (each tried at least once, most several times)
- Stops, trailing stops and buy-back rules on LONG momentum: every one lowered return.
- Drawdown dimmers and book-level volatility targets: the same as simply holding less, or helped one period and hurt the other.
- Volume confirmation (volume surge, relative volume, order-flow share): nothing, or the wrong way round.
- Indicator filters (ADX, RSI, MACD, moving-average reclaims, 64,875 combinations): nothing.
- A Bitcoin-trend filter on coin trades; fewer coins; averaging several settings: hurt or mixed.
- Option-positioning gate, two levels agreeing, trend-consistency vote: did not sort trades.
- Dropping hyped stocks from momentum: hurt (the hyped picks were the winners).
- Checking the regime weekly instead of monthly: worse.
- "Quiet" (low-volume) dips: sorted trades in small coins (+0.5% before costs), not on the S&P or Nasdaq.

Pattern: the add-ons that helped change HOW MUCH is held according to risk. The ones that try to
choose WHEN to get in or out almost never helped. What sizing buys is a smaller drop, not more return.

## Signal scorecard (2026-11-16 / 17): 650 signals judged the same way, audited
`docs/SIGNAL_CATALOG.md` lists every signal and its verdict; `docs/SIGNAL_IDEAS.md` has the ideas, sources
and results by batch. 673 ideas; 650 were testable on free data and were judged by `scripts/signal_bench.py`
(22), `signal_bench2.py` (28), `signal_bench3.py` (50), `signal_bench4.py` (100), `signal_bench5.py` (50),
`signal_bench6.py` (150), `signal_bench7.py` (100, intraday), `signal_bench8.py` (50) and
`signal_bench9.py` (50, structural) and `signal_bench10.py` (50, structure without scheduled flows). 131 pass the
rule applied once over all 650 (audit, below); 105 hold up on a second look; none is a strategy yet. They are four findings
seen many ways, a thin fifth (the coin crash bounce) and a mixed sixth (the stock side of month-end):
- Stocks bounce the day after the market has a weak day (#211, #302, #374 and about 55 relatives). In US
  index funds, sector funds, industry funds, the largest single stocks, and foreign stock funds. Cleanest
  form: the weak close. About two-thirds of it is left when bought at the next open, except in foreign
  funds, where it is mostly the overnight gap and needs an order at the close. It belongs to the market's
  fall: a sector, stock or coin that falls while its market rises does not bounce. It is paid for fear
  (batch 8): after a weak close the next day made +0.34% under the 200-day average against +0.11% above
  it, +0.27% in rough months against +0.12% in calm ones, +0.30% when the VIX jumped against +0.04% when it
  did not rise, +0.27% in the last 4 days of a month against +0.02% in the first 4. It is small after a
  weak Friday (+0.03%), after a first weak close (+0.06%) and in option-expiry week (+0.05%; batch 9:
  leads, not rules). It is not collected in a short-volatility fund or in junk bonds. It is stock exposure
  on weak days, so it moves with CHIMERA.
- Scheduled and forced flows in bonds (batch 9 widened this):
  - Bond funds rise into month-end: TLT, IEF, AGG, LQD, HYG, EMB, TIP, MUB each made +0.13% to +0.34% over
    the last 4 days of an average month (#3, #55, #102, #621, #658, #659). Treasuries and corporate bonds
    lost over the last 13 month-ends. Month-ends after stocks beat bonds pay twice as much, but trading
    only those lowers the yearly total. The give-back in the first 3 days (#664) is gone since 2018.
  - Bonds rise the day after stocks outrun them over 5 days (#667): TLT +0.12% against +0.01%, in every
    third, not a month-end effect; +2.9% a year, worst drop 9%. Rebalancing on a threshold.
  - Bonds fall into auctions (#671): TLT -0.18% over the 3 days ending on a 10- or 30-year auction, in
    every third. An avoid rule. The rebound after auctions is gone since 2020.
- The stock side of month-end (#665, #666, #687; batch 9; mixed): the S&P fund made +1.02% over the last
  4 days of months in which stocks trailed bonds, -0.05% when they led; 21 of 25 years. Half of it is the
  weak-close bounce, and the same rule mid-month shows half the gap, so it is partly a plain bounce after
  a bad month. Stock exposure after falls.
- "Avoid the coins speculators are in": new listings, young coins, high funding, heavy futures trading
  (#67, #137, #140, #297). Long-only, deep drops.
- Holding coins only in an uptrend (#342, #407, #427 and relatives): about the same return as holding
  with roughly half the worst drop, whatever trend rule is used, on two coins or eight. Rests on two or
  three bear markets sat out. The pay is in the steepest part of the uptrend (#695: more than 30% above
  the 50-day average, +1.15% a day against +0.14%), nearly all of it 2021.
- The last two stack (#622, #623, #688): quiet-coin picks held only while Bitcoin is above its 50-day
  average keep or raise the return with a smaller worst drop. CORRECTED in batch 9: the -52% and -40% worst
  drops reported in batch 8 came with the gate read on Mondays; read every day they are about -59% and
  -48% (ungated -87% and -69%). The gain is the 2022 bear market; the gate costs return in strong years.
Also passed, not usable or nothing extra: the overnight pattern (#1, #69), crypto carry and late-evening
hours (#65, #39), two size dials (#112 unverified, #334 harmful on CHIMERA), three direction models that
only re-learned the dip bounce, a coin dip rule that is mostly 2021, four self-checking rules that score
below the plain rule they check (#601, #607, #608, #609), a sector pick that does no better than the index
fund (#646), the bond give-back that has faded (#664).
Passed the rule but did not hold up: industry seasonality, small caps in January, Bitcoin liquidation
bounce, last week's losers, the overbought exit, the inside day.
Tallies: trend rules outside coins 0 of 39; bar patterns 0 real of 50; size dials 2 of 34; macro and
cross-market lead-lag 0 of about 17; sky, weather and calendar lore 0 of 8; fear gauges 0 of 12; company
events from filings 0 of 9; new data and cross-market rules in batch 8 (implied correlation,
dispersion, yield-curve hump, 9-day fear, Bitcoin order book, VIX with stocks, coins against stocks) 0 of 11;
prunings of CHIMERA's picks 0 of 2; night-only holding 0 of 7 (the night earns more than the day in US
funds, gold and bonds, but two trades a day cost 5% a year). Batch 4's fake-price run kept one signal of
100 from noise: expect about one false pass per large batch.
- Thin: large coins bounce in the 6 hours after a 6% fall in 6 hours (#596; relatives #625, #648, #689,
  #690). Most of it in 2021, twice as large in an uptrend, and it does not need Bitcoin to have fallen too
  (the opposite of stocks). It needs fills in a falling market.
Intraday (batch 7, 30-minute bars of index funds and hourly bars of coins, for a strategy trading about
10 times a week): the dip bounce is earned about 40% the night after a weak close and about half in the
next session from 10:30 on, none in the first hour. Late-day weakness is bought back overnight (#541,
#539): about 6 trades a week over four funds at about +0.08% a trade after costs. Weakness during the
session continues into the close. Nothing that trades inside the session survives costs: momentum,
same-session dips, time-of-day windows, volume, range, fund against fund, session lead-lag in coins,
fast coin trends.
Self-checks (batch 8): trading a rule only where it paid over the past year does not improve a working
rule and does not rescue a failing one. Its one use: it would have kept the three-down-days rule switched
off through 1960-1992, when that rule lost.
Batch 10 (structure that is not a scheduled flow: twins and baskets, carry, stale prices, anchors, coin
market structure, capital structure): 4 of 50 pass, none a new finding. The S&P fund cheap to its own
sectors (#705) and country twins (#748) are the dip bounce seen through a spread; a coin's close above a
round number (#726) and little supply overhead (#731) are the coin uptrend. Carry 0 of 9, stale prices 0
of 8, coin market structure 0 of 7, capital structure 0 of 6.
AUDIT (2026-11-17, `scripts/signal_audit.py`, `logs/signal_audit.txt`): every signal rebuilt with all data
cut at 2024-06-28: 612 give identical results before the cut, 32 could not be cut by the test (none works
today), 6 could not be rebuilt (none passed): no signal uses later data. The main passes worked out again
from raw files with separate code match the logs. The pass rule applied once over all 650 changes 10
verdicts: #668 drops; #29, #113, #212, #240, #278, #305, #340, #358, #362 pass (#278, Ether or Bitcoin by
their ratio's trend, is a real relative of the coin trend; four of the nine are not usable). Caveats that
stand: daily rules trade at the close they read (#667 keeps +0.07% of +0.12% at the next open); the large
coins and stocks were chosen with hindsight, so coin returns are survivors' returns; coin histories hold
one or two bear markets.
What survives has a mechanical reason: a forced or scheduled flow, or a premium for holding what others
are afraid to. Bar patterns and trend rules outside coins,
which have no such reason: 0 real of 89. The next step is pre-registered
strategy tests, not more signals: the dip bounce with closing- and opening-auction orders on QuantConnect;
one "bond flows" test (month-end across bond funds, the day after stocks outrun bonds, stepping aside
into auctions); the quiet coins with the trend gate on a second exchange's data, the reading day fixed in
advance.

## Add-ons: every change bolted onto an idea to improve it, and what it did (compiled 2026-11-16)
Detail for each is in `MECHANISM_MAP.md` under the script named. "Helped" means on the test as run.

In CHIMERA now
| Add-on | Effect (QuantConnect, 2017-2026) | Evidence |
|---|---|---|
| Lock: after +30% in a calendar year, move to sector funds | Sharpe 0.64 -> 0.75, worst drop -56% -> -43%, same return | 25 / 30 / 35% all beat plain |
| Hold 70% (rest T-bills) | worst drop -43% -> -31%, return 25.2% -> 24.0% | this is simply holding less |
| REGIME size (100 / 70 / 35% by market state, monthly) | worst drop -31% -> -19% at the same return | smaller drop in 1927-89, 1990-2016 and 2017-26; luck test p 0.15 |
| GUARD sleeve (gold; managed futures or T-bills when stressed) | +1.6% a year, same drop | missed its bar; Blake's choice |

Helped on a test, not adopted
| Add-on | On what | Effect | Why not adopted |
|---|---|---|---|
| Size each position by its volatility | coin breakout | worst drop -36% -> -25% and -46% -> -28%, same return | missed its margin in one period; family closed |
| Step out for the day after a 1% gap up, with an on/off switch (GAPSTEP) | momentum picks | Sharpe 0.80 -> 1.00 | switch designed after seeing 2020; shelved |
| Hold overnight only (NIGHT) | momentum picks | +36% a year before costs against +26% | failed at double costs; shelved |
| Weight picks by inverse volatility; prefer smooth climbers (FIP) | momentum | beat the S&P 2021-26 | lost to plain momentum 2017-21 |
| Keep a pick while it is in the top 60 | momentum | about the same return, half the trades | not a gain |
| Hold 40 days instead of 15 | dip buys | 15 days lost two-thirds of the edge | the dip idea itself did not survive |
| Only buy dips above the 200-day average | dip buys | small gain in small caps, none in large | same |
| Cover a short at +50% | hype fade | fixed the squeezes | the fade is dead |
| Quiet-volume dip condition | small coins | sorted trades, +0.5% before costs | under the 0.7% cost |
| 20% Bitcoin / Ether trend sleeve | momentum | passed | all from 2017 |

Did nothing or hurt
- Stops and exits: trailing stops (20%, 35%, volatility-based), 50-day-average exit, -20 / -25% stop with a
  buy-back, Blake's stop + volume + trend buy-back, 10-day-high buy-back, eight buy-back switches, profit
  floor, lock into T-bills, +5% take-profit, letting winners run in coins, wider targets, stops on grids.
- Size dials: volatility targeting of the momentum book, drawdown dimmers (two versions), regime x dimmer,
  weekly or faster regime, leverage (more return, more drop), book-level volatility target on coins.
- Market filters: S&P under its 200-day average -> T-bills, Bitcoin-trend filter, market on/off switch.
- Crash warnings: about 3,800 rules in five searches (price signs, credit, yield curve, jobs, crowding, the
  momentum gap, hype among losers). None beat luck.
- Entry filters: volume confirmation, trend-strength filters (ADX, alone and with volume or commodity data),
  trend-consistency vote, option-dealer positioning gate, market-holding-up gate, quiet-week filter,
  order-flow filter, two levels agreeing (option range + pivot), dip counts, insider buying on a dip,
  dip depth, sector cap, avoid-hyped filter (it removed the winners).
- Different picks: residual momentum, 52-week high, slow-and-steady ranking, 12 + 6 month blend, staggered
  tranches, value blend, big caps only, quality, low volatility, earnings surprise, top 40 / 60, top 5 coins.
- Other things to hold: managed-futures fund sleeve, long-only trend sleeve, industry rotation as sleeve /
  crash switch / lock target, any basket other than the 11 sectors after the lock.
- Hedges and options: Bitcoin hedge on coin breaks, puts on the fade, options on deep_state.
- Cheaper execution: lower fees and futures venues did not rescue any failed idea.
Pattern: only changes to HOW MUCH is held, or WHEN it is held at all, ever helped. Nothing that tried to
predict (filters, warnings, stops, confirmations) did.

## Lessons that keep repeating
1. Fast edges are real and smaller than costs. Anything trading many times a day is decided by a few basis points of fill price.
2. Rules that cut drawdown give up about the same amount of return. Sizing changes the shape, not the quality.
3. Published strategies reproduce at the paper's own costs and fail at real ones, or stopped working after publication.
4. Results on today's index members are flattered by the companies that disappeared. Small-stock results need delisting-clean data.
5. Things that pay in normal times (insurance premiums, carry, discounts) lose in the same months as stocks.
6. The best row of many always looks good. Only the row chosen before the run counts.
