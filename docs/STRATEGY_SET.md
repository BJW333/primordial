# The strategy set: how TETRAD, STRUCTFLIP, CHIMERA and industry_rotation move together (2026-11-28)

From the four QuantConnect backtest result files Blake downloaded on 2026-11-28 (not committed; each is 5-11 MB):
TETRAD v2 "Adaptable Fluorescent Pink Dolphin" (2020 to 2026-11-27), STRUCTFLIP "Square Red Bat" (2015 to 2026-11-27),
CHIMERA "Square Brown Alpaca" (2017 to 2026-06-01, its coded end date), industry_rotation "Alert Fluorescent Orange Alligator" (2010 to 2026-06-01).
Script `scripts/quad/multi_compare.py` (daily closes from each file's equity chart; its midnight points carry the previous close).
Output `logs/quad/four_strategies.txt`, `logs/quad/three_strategies.txt`. Window all four share: 2020-01 to 2026-05-29, 1,609 days.
It ends before the October-November 2026 selloff, TETRAD's worst stretch. Sharpe figures use a zero rate.

## Each one's own QuantConnect backtest
| | Period | Yearly return | Worst drop | QuantConnect Sharpe |
|---|---|---|---|---|
| TETRAD (v3, as deployed) | 2020 to 2026-11 | 27.4% | 9.3% | 1.59 |
| STRUCTFLIP | 2015 to 2026-11 | 30.0% | 17.4% | 1.28 |
| CHIMERA | 2017 to 2026-06 | 26.2% | 19.7% | 0.99 |
| industry_rotation | 2010 to 2026-06 | 15.1% | 35.0% | 0.60 |
industry_rotation by year 2010-2026: 16, -13, 17, 41, 12, -3, 13, 19, -6, 21, 24, 28, 8, 14, 21, 24, 26 (to June).

## On the shared window
| | Yearly return | Worst drop | Sharpe | Worst month | Years 2020-26 |
|---|---|---|---|---|---|
| TETRAD | 31.1% | -7.3% | 2.5 | -4.7% | 24, 32, 16, 30, 61, 19, 18 |
| STRUCTFLIP | 27.0% | -17.0% | 1.6 | -9.4% | 71, 7, -4, 33, 54, 27, 1 |
| CHIMERA | 31.2% | -19.1% | 1.4 | -13.8% | 36, 66, -6, 1, 41, 36, 38 |
| industry_rotation | 22.4% | -35.0% | 1.0 | -14.1% | 24, 28, 8, 14, 21, 24, 26 |
| S&P 500 (SPY) | 15.9% | -33.7% | 0.8 | -12.5% | 18, 29, -18, 26, 25, 18, 11 |

Daily correlation (monthly in brackets):
| | TETRAD | STRUCTFLIP | CHIMERA | Rotation | SPY |
|---|---|---|---|---|---|
| TETRAD | | 0.27 (0.29) | 0.25 (0.17) | 0.29 (0.27) | 0.30 (0.35) |
| STRUCTFLIP | | | 0.35 (0.18) | 0.49 (0.45) | 0.53 (0.56) |
| CHIMERA | | | | 0.57 (0.57) | 0.47 (0.39) |
| Rotation | | | | | 0.82 (0.82) |
Share of an S&P move each takes on (beta): TETRAD 0.16, STRUCTFLIP 0.40, CHIMERA 0.49, Rotation 0.94; the three-way mix 0.35 (correlation 0.61).

Average return of each (columns) on the 30 worst days of the one in the row:
| | TETRAD | STRUCTFLIP | CHIMERA | Rotation | SPY |
|---|---|---|---|---|---|
| TETRAD | -2.01 | -0.85 | -1.52 | -1.37 | -1.38 |
| STRUCTFLIP | +0.36 | -3.02 | -1.50 | -2.41 | -2.37 |
| CHIMERA | -0.23 | -1.34 | -4.21 | -2.70 | -2.14 |
| Rotation | +0.12 | -1.41 | -2.22 | -4.77 | -3.70 |
| SPY | +0.22 | -1.39 | -1.99 | -4.21 | -4.44 |
Worst drops fall at different times: TETRAD 2020-09, CHIMERA 2022-01, STRUCTFLIP 2022-07, Rotation 2020-03 (CHIMERA then at -17%).
All four down in the same month: 4 of 77. 2022 (SPY -18%): TETRAD +16, STRUCTFLIP -4, CHIMERA -6, Rotation +8.

## Mixes, re-set monthly
| Mix | Yearly return | Worst drop | Sharpe | Worst month | Years 2020-26 |
|---|---|---|---|---|---|
| All four, a quarter each | 28.6% | -16.8% | 1.97 | -6.5% | 38, 32, 4, 20, 44, 27, 20 |
| TETRAD + STRUCTFLIP + CHIMERA, a third each | 30.4% | -11.1% | 2.33 | -7.0% | 43, 34, 2, 21, 52, 28, 18 |
| Three without TETRAD | 27.5% | -20.2% | 1.59 | -8.0% | 43, 32, 0, 16, 38, 29, 21 |
| Three without STRUCTFLIP | 28.8% | -19.6% | 1.82 | -7.7% | 28, 42, 7, 15, 41, 27, 27 |
| Three without CHIMERA | 27.3% | -17.0% | 1.96 | -6.6% | 39, 22, 7, 26, 45, 23, 15 |
| TETRAD + STRUCTFLIP | 29.3% | -8.7% | 2.48 | -4.4% | 46, 19, 6, 32, 58, 23, 9 |
| TETRAD + CHIMERA | 31.7% | -13.0% | 2.18 | -9.1% | 31, 49, 5, 15, 51, 28, 28 |
| STRUCTFLIP + CHIMERA | 29.7% | -13.2% | 1.81 | -8.4% | 53, 34, -4, 17, 47, 32, 18 |
TETRAD + STRUCTFLIP through 2026-11-25 (the two files that reach it): correlation 0.28, half each 26.9% / -8.7%.

## Reading
- industry_rotation is close to the S&P (0.82, beta 0.94) and overlaps CHIMERA (0.57). In the mix it raises the worst drop from 11% to 17% and lowers the return.
- TETRAD does the most for the set (without it the worst drop goes from 11% to 20%). It is about flat on CHIMERA's and the S&P's worst days.
- The earlier guess that TETRAD would fall with CHIMERA ("expected high" in `docs/QUAD_ENSEMBLE.md`) was wrong: 0.25 daily, 0.17 monthly.
- The three-way mix is still 0.61 correlated with the S&P: blending cancels each one's own noise and leaves what they share (long US stocks).
  It does not meet the 2026-11-16 goal of low correlation to the S&P. A fourth strategy that is not long US stocks is the open slot;
  the crowd fade (forward test, `docs/KALSHI_PERP_BOTS.md`) and month-end bond flows (catalog finding B) are the nearest, neither built.
- A third each is the neutral split; any other split would be picked from this history.

## Limits
All four are backtests shaped on this history; TETRAD and STRUCTFLIP have no paper record. 2022 is the only bear market in the window and
TETRAD's rules were shaped on it. The window stops 2026-06-01 because CHIMERA's file does (re-run it with a later end date to see the
October-November selloff). Plan on a worst drop of 15-20% for the three-way mix and well under 30% a year.

## Decisions (Blake, 2026-11-28)
- industry_rotation: QuantConnect paper deployment liquidated about 14:48 ET to free a live slot. Ran 2026-08-13 to 2026-11-28 (107 days up).
  STOPPED FOR A SLOT, NOT FAILED: its 24-rebalance test was not completed and is not graded. Final paper equity not recorded here.
- TETRAD v3 deployed to paper in that slot at 15:19 ET ($10,000). Chosen before STRUCTFLIP: least linked to CHIMERA, does most for the set,
  verified day by day, daily bars only.
- STRUCTFLIP: next when a slot opens. CHIMERA: unchanged, paper since 2026-11-03.
