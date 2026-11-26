# Long-term portfolio research: S&P 500 + gold with leverage (2026-11-24 / 25)

Blake asked (2026-11-24) for a script to backtest a basket ("tranche") of stocks and ETFs over 5-10 years,
then for the best-returning portfolio that holds up without hindsight. This doc is the whole run in order:
what was tried, what failed, what survived, and how to replicate the result.
Ledger entry: `MECHANISM_MAP.md` -> "LONG-TERM PORTFOLIO". Rule sheets: `prereg/PORTFOLIO_V2_PREREG.md`,
`prereg/BIGWINNERS_PREREG.md`, `prereg/DDCUT_PREREG.md`. Scripts: `scripts/portfolio/` (see its README).

## Result in one paragraph
Stock picking of every kind failed once tested without hindsight. What survived is a fixed mix of the
S&P 500 and gold, levered about 1.45x, with the stock half sized monthly by the same REGIME rule
CHIMERA uses. 2005-01 -> 2026-11: 15.2% a year, Sharpe 0.80, worst drop -31% (S&P 500: 10.5%, 0.53, -55%).
The simple two-ETF version (45% SPY + 55% GDE) made 14.3% a year with a -44% worst drop (monthly).
Off-ledger: this is a portfolio for long-term money, not a CHIMERA companion; it does not meet the
17% / 10% next-strategy goal.

## 1. Tool: `scripts/portfolio/tranche_bt.py`
Backtests any basket on Yahoo total-return prices: presets (aristocrats, div_etfs, high_yield, div_growth,
reits, core), `SYM:weight` tickers or a file; rebalance none / monthly / quarterly / yearly; monthly
contributions; fees; benchmarks; CAGR, vol, Sharpe, Sortino, max drawdown, Calmar, calendar years,
per-holding stats, CSVs and a chart.
`python3 scripts/portfolio/tranche_bt.py --preset div_etfs --compare div_growth --bench SPY QQQ --years 10`

## 2. Dividend baskets (2016-11 -> 2026-11, survivor lists)
| Basket | CAGR | MaxDD |
|---|---|---|
| 8 dividend ETFs | 11.4% | -35% |
| 4 dividend-growth ETFs | 12.5% | -34% |
| 67 Aristocrats (today's list) | 12.2% | -33% |
| SPY / QQQ | 14.4% / 19.4% | -34% / -35% |
Dividend funds miss the mega-cap growth names and lean to staples, utilities, energy, banks; they helped
only in 2022 (-2.5% vs -18%). The Aristocrats list is today's members (survivorship-biased, optimistic).

## 3. "Smooth climbers" (Blake's idea): FAILED out of sample
Score = R-squared of log price trend x CAGR / ulcer index, filters R2 >= 0.85, CAGR >= 12%, MaxDD >= -40%,
80% up years, 3 per sector. Combo = 40% climbers / 30% smooth Aristocrats / 30% SCHD-VIG-DGRO-QUAL.
- Hindsight (picked and tested on 2016-26): combo 19.3%/yr, climbers 24.9%.
- Honest (picked on 2016-21, held 2021-26): combo 4.6%/yr, climbers -0.3%/yr, SPY 10.5%.
- Yearly re-pick, no lookahead: rank correlation of past-3y smoothness with next-year smoothness 0.08
  (momentum 0.04, low-vol 0.05), sign flips in 2022, 2023, 2026. Price smoothness is not predictable.

## 4. Weight permutations: FAILED
672,000 portfolios (2-4 of 22 assets, 10% grid) optimised on 2017-21 by Sharpe, worst-half Sharpe and
Calmar with DD <= 15%: every winner was bond-heavy (QQQ + IEF/TLT); 2022-26 they made 1-4%/yr, Sharpe ~0.
Weight optimisation overfits as badly as stock picking.

## 5. Inclusion bias found and fixed
A 15-stock yearly momentum sleeve made 38%/yr 2022-26 because it bought CVNA, PLTR, APP, HOOD, SMCI
before they joined the S&P 500 (today's list used backwards). Restricting to Wikipedia "Date added"
cut 2024 from +102% to +53%.

## 6. Point-in-time momentum sleeves 2000-2026: CLOSED (prereg PORTFOLIO_V2)
PIT S&P 500 membership from github.com/fja05680/sp500 (1,135 ever-members since 1999). Departed-name
Yahoo coverage only 16-56% -> absolute stock results VOID under the coverage rule; primary metric was
excess vs an equal-weight basket of the same available members. 50-name sleeves, monthly, 10 bp a side.
Variants from the literature: 12-1 momentum, frog-in-the-pan (Da, Gurun, Warachka), 52-week high
(George, Hwang), composite; overlays vol-scaling (Barroso, Santa-Clara) and SPY 10-month trend.
- Train 2000-20: all 16 cells negative excess (-2.1% to -5.6%/yr), 0 pass, best deflated Sharpe 0.06.
- Bias check: available EW 12.5%/yr vs RSP 10.7% (2003-20) -> the benchmark was inflated ~1.8%/yr by
  missing dead losers; even adding that back plain momentum ~ -0.8%/yr. 2009: MOM +11% vs EW +47%.
- Holdout 2021-26 (one look): MOM +2.4%/yr excess (t 0.37); trend overlay -7 to -8%/yr (2022-23 whipsaw).
- Concentration check on the survivor version: 10 names 29%/yr, 15 names 21.5%, 30-50 names ~16%.

## 7. Portfolios from the same prereg (no sleeve passed, so SPY replaced it)
| 2005-01 -> 2026-11, monthly | CAGR | Sharpe | Sortino | MaxDD | Worst yr | Yrs > SPY |
|---|---|---|---|---|---|---|
| P1 2/3 SPY + 1/3 GLD | 11% | 0.77 | 1.22 | -33% | -24% | 12/22 |
| P3 50 SPY / 50 GEM | 9% | 0.64 | 0.95 | -31% | -18% | 5/22 |
| P2 GEM dual momentum (Antonacci) | 8% | 0.55 | 0.83 | -20% | -18% | 5/22 |
| SPY | 10% | 0.63 | 0.95 | -51% | -37% | - |
Process violation (recorded, not hidden): gold entered P1 because of the earlier look at 2022-26 data.
Mitigant: P1 train 2005-20 Sharpe 0.77 vs SPY 0.61, before that period.

## 8. Getting more return out of P1 (2005-20 train / 2021-26 holdout, borrow T-bill + 0.5%)
| | Train CAGR / Sharpe | Holdout CAGR / Sharpe | MaxDD |
|---|---|---|---|
| P1 1.0x | 10% / 0.77 | 13% / 0.79 | -33% |
| P1 x1.25 | 12% / 0.76 | 15% / 0.78 | -40% |
| 100 SPY + 50 GLD (x1.5) | 14% / 0.75 | 17% / 0.78 | -47% |
| 133 SPY + 67 GLD (x2) | 17% / 0.75 | 21% / 0.77 | -59% |
| 80 SPY / 20 GLD | 10% / 0.72 | 13% / 0.76 | -41% |
| 2/3 QQQ + 1/3 GLD (hindsight-prone) | 14% / 0.93 | 14% / 0.70 | -32% |
| SPY + small value (IJS) + GLD | 10% / 0.68 | 12% / 0.69 | -33% |
| 15% PIT momentum slice inside x1.5 | 13% / 0.73 | 17% / 0.76 | -47% |
Only leverage on the diversified mix raised return at the same Sharpe. Implementation: GDE (WisdomTree,
90% S&P 500 + 90% gold futures); 45% SPY + 55% GDE ~ 94.5% stocks + 49.5% gold: 14.3%/yr, Sharpe 0.77,
MaxDD -44% monthly (-49% daily), assumed 0.20% fee, simulated before GDE's 2022 launch.

## 9. Predicting big winners (2-year doublers): OPEN-weak (prereg BIGWINNERS)
PIT S&P 500 + SEC EDGAR XBRL frames (fundamentals lagged 90 days), 9,318 stock-dates, 12 features.
| Holdout 2021-06 .. 2024-06 | Top-10% hit | Lift | 24m vs universe |
|---|---|---|---|
| Momentum only | 14.5% | 2.3x | +22 pts (t 1.5) |
| Logistic | 14.3% | 2.2x | +12.5 pts (t 1.2) |
| Gradient boosting (best in train: 2.9x) | 8.2% | 1.3x | -0.8 pts |
Logistic meets the pre-set bar but is not significant (7 overlapping formations). Main driver is high
volatility, exactly where missing delisted names flatter results. Needs Norgate before any use.

## 10. Cutting the drawdown (prereg DDCUT, daily, borrow T-bill + 0.5%, 2 bp per exposure change)
Judge (judge.py logic): beat a FIXED-size base scaled to the same train return on Sharpe above T-bills
AND worst drop; luck test = 500 random circular shifts of the monthly signal.
| | Full CAGR / Sharpe / MaxDD | Holdout CAGR / MaxDD | 2008 / 2022 | Verdict |
|---|---|---|---|---|
| Base 94.5% SPY + 49.5% gold | 14.4% / 0.67 / -49% | 17.0% / -27% | -33.0 / -18.4 | - |
| **REGIME on the stock leg** | **15.2% / 0.80 / -31%** | 17.2% / -22% | -14.6 / -12.2 | **PASS, luck p 0.012** |
| REGIME on both legs | 14.4% / 0.76 / -29% | 17.5% / -25% | -15.6 / -10.7 | judge pass, luck p 0.060 FAIL |
| Vol target 17%, 21d, monthly, cap 1.5 | 15.8% / 0.78 / -34% | 20.0% / -24% | -23.5 / -16.7 | round-1 pass; weekly twin lost return (timing-sensitive) |
| Vol target weekly 20d / 63d | 14.0% / -34%; 13.3% / -33% | | | FAIL |
| 200-day trend, both legs / stock leg | 11.1% / -19%; 12.0% / -23% | | | FAIL (return) |
| 30% yearly lock -> 1.0x | 14.0% / 0.65 / -49% | 16.2% / -27% | | FAIL |
REGIME failed its luck test on CHIMERA (p 0.148) but passes here on the simpler SPY + gold book.

## Final portfolio and how to replicate it
Version 1, simple: 45% SPY (or VOO / IVV) + 55% GDE, rebalanced quarterly or on a 5-point drift,
ideally in a Roth/IRA. 14.3%/yr, Sharpe 0.77, MaxDD -44% (monthly), worst year -34% (2008).
Version 2, needs futures or margin: gold fixed at 49.5%; stock exposure set each month-end:
1. SPY 21-trading-day volatility, annualised; rank it against the last 60 month-end readings.
2. Calm (lowest 20% AND SPY up over 12 months) -> stocks 135%.
3. Stressed (highest 20% OR SPY down over 12 months) -> stocks 47%.
4. Otherwise -> stocks 94.5%. Gross 0.97x-1.85x (e.g. micro MES + MGC futures).
15.2%/yr, Sharpe 0.80, MaxDD -31%, holdout 2021-26 17.2%/yr with MaxDD -22%.

Version 2, year by year (%): 2005 11.8, 2006 24.9, 2007 17.9, 2008 -14.6, 2009 30.6, 2010 33.5,
2011 6.0, 2012 19.8, 2013 16.5, 2014 8.0, 2015 -6.2, 2016 15.1, 2017 35.9, 2018 -3.2, 2019 29.1,
2020 21.3, 2021 24.2, 2022 -12.2, 2023 24.0, 2024 35.4, 2025 45.9, 2026 (to Nov 23) -4.8.

## Risks and limits
- Depends on gold staying uncorrelated with stocks; gold's 2022-26 rally flatters recent numbers.
- Leverage magnifies drops; REGIME is slow back in after crashes (2009, 2020).
- Free Yahoo data; stock-level conclusions are VOID-grade until rerun on Norgate with delisted names.
- The preregs were written in the chat session before each run but not signed or committed first
  (process violation, recorded).

## Not licensed next
- Re-tuning REGIME's 20/80 cutoffs, 60-month window or 1.43 / 0.5 multipliers on 2005-2026.
- Stacking vol-targeting on top of REGIME (same mechanism, double-dipping).
- Any stock-picking sleeve without Norgate PIT data.
- Picking between the 1.25x / 1.5x / 2x levels by backtest; that is a risk choice, not a result.
Open: managed futures (DBMF / KMLM) as a third leg (history only from 2019-20); a small bitcoin slice.
