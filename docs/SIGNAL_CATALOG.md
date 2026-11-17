# Signal catalog: every signal created in Primordial

Written by `scripts/signal_catalog.py` from the result files in `out/signal_bench*/`. Re-run it after any new batch.
Ideas, sources and the reasoning behind each signal: `docs/SIGNAL_IDEAS.md`. Full write-up of each batch: `MECHANISM_MAP.md`.

## Count
| | Signals |
|---|---|
| Ideas written down | 273 |
| Tested on the scorecard | 250 |
| Passed the test rule | 30 |
| Work today after a second look | 16 (4 separate findings) |
| Passed and real, but not usable now or nothing extra | 9 |
| Passed the rule, not real | 5 |
| Beat luck but failed one leg of the rule | 4 |
| Written down, not testable on free data | 23 |

The scorecard: each signal's return is compared with holding the same thing at a fixed size. To pass it must beat 2,000 broken
versions of itself (same positions moved in time, or random picks) at a 10% false-discovery cut across every signal tested so far,
be positive in both halves of its history and at double trading costs, earn a positive return of its own, and have 100+ active
periods. Rules are frozen in a commit before the real run. A pass is a candidate, not a strategy: none has had its own
pre-registered strategy test yet, and nothing reaches 17% a year with a 10% worst drop on its own.

## 1. Work today (16 signals, 4 findings)

**A. US stock funds bounce the day after a weak day**
| # | Signal | Numbers | Catch |
|---|---|---|---|
| 302 | Index funds (SPY, QQQ, IWM, DIA) the day after a close in the bottom fifth of the day's range | +0.19% next day against +0.01%; every third of 2000-2026; still +0.67 bought at the next open | The cleanest form of the finding |
| 211 | S&P fund for one day after three down days in a row | +0.26% against +0.03%; 32 of 34 years; +5.3% a year for being invested 8% of days; worst drop 18% | Buys at the close; known trader's rule; absent before the 1990s |
| 301 | Index funds the day after RSI(2) is under 10 | +0.24% against +0.02% | Mostly #211's own days |
| 350 | Index funds the day after three of five dip signs agree | +0.35% on 6% of days | Second half weak when bought at the next open |
| 330 | Index funds the day after a close in the bottom quarter of the 20-day range | +0.15% against +0.02%; holds bought at the next open |  |
| 303 | Index funds the day after a close under the lower Bollinger band | +0.26% on 5% of days | Weaker bought at the next open |
| 312 | Weak close on 24 funds | Stock funds (sectors, foreign, property): score +0.94 | Nothing in bonds, commodities or currencies |

**B. Bond funds rise into month-end**
| # | Signal | Numbers | Catch |
|---|---|---|---|
| 3 | Pension rebalancing: bonds do better into month-end when stocks beat bonds during the month | Small, steady in both halves of 2002-2026 | Small |
| 55 | Long Treasury fund (TLT) on the last 4 trading days of the month | +3.8% a year, Sharpe 0.65, 19 of 25 years | Negative in 10 of the 13 month-ends to October 2026 |
| 102 | Corporate-bond fund (LQD) on the last 4 trading days | +2.8% a year, Sharpe 0.70 | Same bet as #55 (correlation 0.70) |

**C. Avoid the coins speculators are crowded into**
| # | Signal | Numbers | Catch |
|---|---|---|---|
| 67 | Coins in their first month on Binance lag | New coins trail seasoned ones by about 11% a month | An avoid rule, not a trade |
| 137 | The 10 longest-listed of the 30 most-traded coins | +31% a year against -7% for the 30 | No better than Bitcoin alone; worst drop 83% |
| 140 | The 3 of 13 large coins with the lowest futures funding | Sharpe 1.07 against Bitcoin's 0.55 | Mostly 2021 and 2024; worst drop 87% |
| 297 | The 3 of 13 large coins with the least futures against spot volume | +83% a year against +52% for the 13; 5 of 6 years | Worst drop 69%; one exchange |

**D. A trend filter on Bitcoin and Ether**
| # | Signal | Numbers | Catch |
|---|---|---|---|
| 342 | Hold Bitcoin and Ether only while above the Ichimoku cloud | Same +54% a year as holding; Sharpe 1.23 against 0.76; worst drop -48% against -88% | The gain is two bear markets avoided; relative of the closed 200-day switch |
| 341 | Hold them only while above the 20-day average | Sharpe 1.13 against 0.78; worst drop -50% | Same idea, weaker since 2022 |

Finding A is stock exposure taken on weak days: its monthly correlation with CHIMERA is about +0.45, so it is not a diversifier.

## 2. Passed and real, but not usable now or nothing extra (9)
| # | Signal and why not |
|---|---|
| 39 | Crypto late-evening hours: only improves the timing of trades made anyway; tested without costs |
| 65 | Bitcoin funding carry with a switch: off since early 2025 |
| 1 | Overnight-persistence stock picker: the picks are tiny speculative stocks |
| 69 | Overnight persistence across 48 funds: fading; costs eat it |
| 112 | Financial-conditions size dial: unverified, the index is rewritten each week with later data |
| 334 | Range-forecast dial: no better than a plain volatility dial; hurts on CHIMERA's picker |
| 345 | Pattern table: learned the dip bounce (finding A); weaker than the plain rule |
| 346 | Logistic model on index funds: learned the dip bounce; weaker than the plain rule |
| 349 | Look-alike days: learned the dip bounce; nearly gone at double costs |

## 3. Passed the rule, not real on a second look (5)
| # | Signal and why not |
|---|---|
| 201 | Same-month seasonality in 49 industries: nothing in 1960-89 or since 2010 |
| 221 | Small caps in January: dead since the 1990s |
| 287 | Bitcoin bounce after a 3% hourly fall: nothing since 2022 |
| 251 | Last week's 20 worst large stocks: market exposure, +2.7% a year once removed |
| 309 | Overbought exit: fails bought at the next open; nothing in 2009-2018 |

## 4. Beat luck but failed one leg of the rule (4)
| # | Signal | Failed on |
|---|---|---|
| 38 | volatility cap on picks | first half negative |
| 110 | the week before earnings | negative at double costs |
| 139 | funding carry, best coins | second half negative |
| 202 | five-year losers | second half negative |

## 5. Every tested signal, with its numbers
Score: for most signals, the Sharpe of (signal minus the comparison); for size dials, Sharpe with the dial minus Sharpe at a fixed size.
Luck: the share of broken versions that scored at least as well (lower is better). Verdict: as recorded when the batch was run.

### Batch 1 (22 signals; `scripts/signal_bench.py`, log `logs/signal_bench.txt`, rules frozen at 5e28332)
| # | Signal | Kind | From | To | Score | 1st half | 2nd half | 2x costs | Own Sharpe | Luck | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | overnight-persistence picker | edge | 2017 | 2026 | +3.45 | +4.68 | +2.16 | +3.45 | +3.13 | 0.0020 | PASS: not usable now |
| 2 | VIX-curve dial | dial | 2009 | 2026 | +0.05 | +0.00 | +0.08 | +0.05 | +0.91 | 0.0359 | close |
| 3 | pension rebalancing | edge | 2002 | 2026 | +0.36 | +0.41 | +0.29 | +0.31 | +0.31 | 0.0100 | PASS: works today |
| 5 | buy at the close on rebalance day | edge | 2017 | 2026 | +0.01 | +0.85 | -0.57 | +0.01 | +0.01 | 0.4810 | no |
| 6 | dividend month | edge | 2017 | 2026 | -0.42 | -0.21 | -0.62 | -0.89 | +0.73 | 0.2076 | no |
| 8 | dealer-positioning dial | dial | 2012 | 2026 | -0.05 | -0.06 | -0.06 | -0.07 | +0.83 | 0.4631 | no |
| 15 | activist filings | edge | 2016 | 2026 | -1.22 | +0.29 | -2.40 | -1.36 | -0.10 | 0.8723 | no |
| 27 | turn of the month | edge | 1993 | 2026 | +0.18 | +0.27 | +0.08 | +0.15 | +0.45 | 0.0798 | no |
| 28 | option expiry week | edge | 1993 | 2026 | -0.06 | +0.18 | -0.36 | -0.09 | +0.26 | 0.5489 | no |
| 29 | Fed and jobs days | edge | 2003 | 2026 | +0.32 | +0.58 | +0.04 | +0.24 | +0.49 | 0.0359 | close |
| 31 | total insider buying | edge | 2008 | 2026 | -0.16 | -0.23 | -0.09 | -0.17 | +0.22 | 0.7665 | no |
| 32 | expected minus actual swings | edge | 1995 | 2026 | +0.15 | +0.15 | +0.15 | +0.14 | +0.53 | 0.1397 | no |
| 33 | off-exchange buying | edge | 2012 | 2026 | -0.01 | -0.04 | +0.01 | -0.03 | +0.60 | 0.5170 | no |
| 34 | bonds lead stocks | edge | 2002 | 2026 | -0.00 | +0.13 | -0.15 | -0.01 | +0.48 | 0.4970 | no |
| 36 | buyback blackout | edge | 1993 | 2026 | -0.02 | +0.24 | -0.33 | -0.03 | +0.47 | 0.4990 | no |
| 38 | volatility cap on picks | dial | 2017 | 2026 | +0.05 | -0.12 | +0.22 | +0.05 | +0.90 | 0.0040 | beat luck, failed a leg |
| 39 | late-evening crypto | edge | 2017 | 2021 | +1.87 | +1.37 | +2.68 | +1.87 | +2.20 | 0.0020 | PASS: not usable now |
| 42 | stablecoin supply | edge | 2018 | 2026 | +0.38 | +0.68 | -0.06 | +0.34 | +0.93 | 0.1238 | no |
| 43 | Coinbase price gap | edge | 2017 | 2026 | +0.61 | +0.77 | +0.40 | +0.56 | +0.95 | 0.0459 | close |
| 45 | weekend futures gap | edge | 2017 | 2026 | -0.30 | -0.21 | -0.51 | -0.37 | -0.35 | 0.7764 | no |
| 48 | weekly winners, big coins | edge | 2021 | 2026 | -0.28 | -0.17 | -0.42 | -0.46 | -0.08 | 0.5868 | no |
| 50 | Bitcoin protection price (substitute) | dial | 2021 | 2026 | -0.19 | -0.18 | -0.22 | -0.22 | +0.26 | 0.8762 | no |

### Batch 2 (28 signals; `scripts/signal_bench2.py`, log `logs/signal_bench2.txt`, rules frozen at ea91c5a)
| # | Signal | Kind | From | To | Score | 1st half | 2nd half | 2x costs | Own Sharpe | Luck | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 4 | winners around earnings (step aside after) | edge | 2017 | 2026 | +0.45 | +0.65 | +0.28 | +0.42 | +0.93 | 0.0539 | no |
| 12 | expected announcers | edge | 2017 | 2026 | +0.17 | -0.06 | +0.37 | -0.05 | +0.69 | 0.0310 | close |
| 19 | new-listing quiet period | edge | 2016 | 2026 | -0.83 | +0.62 | -1.79 | -0.90 | -0.66 | 0.9830 | no |
| 37 | Fed liquidity | edge | 2010 | 2026 | +0.28 | +0.40 | +0.19 | +0.26 | +0.80 | 0.1149 | no |
| 46 | funding clock | edge | 2020 | 2026 | -0.25 | -0.46 | +0.34 | -0.63 | -0.16 | 0.2228 | no |
| 51 | volatility-managed S&P | dial | 1994 | 2026 | -0.02 | -0.08 | +0.01 | -0.03 | +0.62 | 0.2997 | no |
| 52 | volatility-managed Bitcoin | dial | 2018 | 2026 | -0.16 | -0.26 | -0.06 | -0.18 | +0.65 | 0.7433 | no |
| 53 | Fed-cycle even weeks | edge | 2003 | 2026 | +0.22 | +0.57 | -0.17 | +0.17 | +0.63 | 0.1099 | no |
| 54 | day before a holiday | edge | 1993 | 2026 | +0.09 | +0.08 | +0.11 | +0.03 | +0.24 | 0.2218 | no |
| 55 | Treasury month-end, on a fund | edge | 2002 | 2026 | +0.55 | +0.57 | +0.53 | +0.50 | +0.65 | 0.0090 | PASS: works today |
| 56 | Bitcoin weekend -> Monday | edge | 2017 | 2026 | -0.84 | -0.54 | -1.22 | -1.06 | -0.00 | 0.9660 | no |
| 57 | oil leads stocks | edge | 2000 | 2026 | +0.12 | -0.00 | +0.26 | +0.11 | +0.39 | 0.2238 | no |
| 58 | copper / gold leads bonds | edge | 2002 | 2026 | +0.26 | +0.29 | +0.23 | +0.25 | +0.38 | 0.0889 | no |
| 59 | utilities-led defensive dial | dial | 1999 | 2026 | +0.03 | -0.01 | +0.09 | +0.02 | +0.56 | 0.1089 | no |
| 60 | gold / platinum | edge | 2006 | 2026 | -0.02 | -0.18 | +0.45 | -0.03 | +0.64 | 0.4845 | no |
| 61 | valuation dial (MVRV) | dial | 2017 | 2026 | -0.21 | -0.25 | -0.16 | -0.22 | +0.60 | 0.9580 | no |
| 62 | miner-stress dial | dial | 2017 | 2026 | +0.00 | +0.03 | -0.04 | -0.00 | +0.81 | 0.3556 | no |
| 63 | Korean premium dial | dial | 2018 | 2026 | -0.00 | +0.04 | -0.08 | -0.01 | +0.81 | 0.4246 | no |
| 64 | funding froth dial | dial | 2021 | 2026 | -0.07 | -0.09 | -0.05 | -0.08 | +0.44 | 0.7962 | no |
| 65 | funding carry with a switch | edge | 2020 | 2026 | +3.85 | +5.76 | +0.82 | +1.44 | +5.31 | 0.0010 | PASS: not usable now |
| 66 | hour-of-day persistence | edge | 2017 | 2026 | -0.37 | -0.56 | -0.09 | -0.37 | +0.07 | 0.8761 | no |
| 67 | new-listing sag | edge | 2021 | 2026 | +1.15 | +1.04 | +1.26 | +1.13 | +1.22 | 0.0020 | PASS: works today |
| 68 | weekly buying-pressure picker | edge | 2021 | 2026 | +0.09 | +0.36 | -0.22 | -0.06 | +0.10 | 0.2857 | no |
| 69 | overnight persistence, funds | edge | 2000 | 2026 | +1.13 | +2.03 | +0.42 | +1.13 | +0.99 | 0.0010 | PASS: not usable now |
| 70 | day-night tug of war | edge | 2016 | 2026 | +0.00 | +0.25 | -0.24 | -0.09 | +0.61 | 0.3107 | no |
| 71 | volume shock | edge | 2016 | 2026 | -0.36 | -0.44 | -0.29 | -0.45 | +0.35 | 0.7323 | no |
| 72 | earnings-day jump drift | edge | 2016 | 2026 | -0.45 | -0.12 | -0.71 | -0.54 | +0.65 | 0.3147 | no |
| 73 | Wikipedia fear spike | edge | 2016 | 2026 | -0.00 | -0.15 | +0.17 | -0.01 | +0.40 | 0.5165 | no |

### Batch 3 (50 signals; `scripts/signal_bench3.py`, log `logs/signal_bench3.txt`, rules frozen at 176a2cf)
| # | Signal | Kind | From | To | Score | 1st half | 2nd half | 2x costs | Own Sharpe | Luck | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 101 | mid-month Treasury coupons | edge | 2002 | 2026 | -0.02 | -0.06 | +0.02 | -0.08 | +0.08 | 0.4748 | no |
| 102 | corporate-bond month-end | edge | 2002 | 2026 | +0.47 | +0.42 | +0.56 | +0.40 | +0.64 | 0.0095 | PASS: works today |
| 103 | quarter-end window dressing | edge | 1926 | 2026 | +0.17 | +0.30 | +0.04 | +0.15 | +0.34 | 0.0300 | close |
| 104 | earnings-heavy days | edge | 2017 | 2026 | -0.29 | -0.38 | -0.19 | -0.33 | +0.25 | 0.7696 | no |
| 105 | earnings-reaction breadth | edge | 2016 | 2026 | -0.04 | +0.22 | -0.22 | -0.07 | +0.33 | 0.5352 | no |
| 106 | IPO heat dial | dial | 2018 | 2026 | -0.14 | -0.21 | +0.01 | -0.14 | +0.71 | 0.8966 | no |
| 107 | late-filer stress dial | dial | 2018 | 2026 | -0.03 | +0.03 | -0.11 | -0.03 | +0.81 | 0.4753 | no |
| 108 | stock-split drift | edge | 2016 | 2026 | +0.05 | +0.02 | +0.09 | +0.02 | +0.50 | 0.3858 | no |
| 109 | early announcers | edge | 2016 | 2026 | +0.03 | +0.33 | -0.24 | -0.06 | +0.67 | 0.1304 | no |
| 110 | the week before earnings | edge | 2016 | 2026 | +0.16 | +0.21 | +0.10 | -0.18 | +0.70 | 0.0015 | beat luck, failed a leg |
| 111 | policy-uncertainty spike | edge | 1993 | 2026 | -0.01 | -0.05 | +0.05 | -0.01 | +0.31 | 0.5312 | no |
| 112 | financial-conditions dial | dial | 1993 | 2026 | +0.24 | +0.16 | +0.34 | +0.23 | +0.88 | 0.0005 | PASS: not usable now |
| 113 | credit-spread dial | dial | 1993 | 2026 | +0.05 | +0.03 | +0.05 | +0.05 | +0.69 | 0.0165 | close |
| 114 | consumer gloom | edge | 1993 | 2026 | -0.10 | -0.40 | +0.26 | -0.10 | +0.33 | 0.7751 | no |
| 115 | dollar down -> emerging | edge | 2006 | 2026 | +0.11 | +0.03 | +0.26 | +0.11 | +0.38 | 0.2539 | no |
| 116 | mortgage rates -> builders | edge | 2006 | 2026 | +0.16 | +0.51 | -0.28 | +0.15 | +0.31 | 0.2094 | no |
| 117 | real yields -> gold | edge | 2004 | 2026 | +0.23 | +0.19 | +0.28 | +0.20 | +0.61 | 0.1144 | no |
| 118 | inflation pricing -> commodities | edge | 2006 | 2026 | +0.37 | +0.61 | +0.11 | +0.35 | +0.44 | 0.0350 | close |
| 119 | yen carry-unwind dial | dial | 2004 | 2026 | +0.00 | -0.06 | +0.06 | -0.00 | +0.64 | 0.3503 | no |
| 120 | money supply, lagged | edge | 2017 | 2026 | -0.14 | -0.33 | +0.17 | -0.14 | +0.53 | 0.6152 | no |
| 121 | dollar down -> Bitcoin | edge | 2017 | 2026 | -0.07 | +0.12 | -0.38 | -0.10 | +0.51 | 0.5312 | no |
| 122 | extreme fear | edge | 2018 | 2026 | -0.39 | -0.25 | -0.68 | -0.40 | +0.05 | 0.8971 | no |
| 123 | fear stretch | edge | 1993 | 2026 | +0.26 | +0.39 | +0.15 | +0.25 | +0.38 | 0.0390 | close |
| 124 | crowded volatility shorts | dial | 2010 | 2026 | -0.12 | -0.06 | -0.17 | -0.12 | +0.73 | 0.9895 | no |
| 125 | asset managers adding | edge | 2006 | 2026 | -0.06 | -0.29 | +0.20 | -0.08 | +0.47 | 0.5917 | no |
| 126 | strong close -> overnight | edge | 2016 | 2026 | -1.17 | -1.09 | -1.28 | -1.62 | -0.23 | 0.9925 | no |
| 127 | small caps the day after | edge | 2000 | 2026 | -0.58 | -0.60 | -0.57 | -0.66 | -0.39 | 0.9925 | no |
| 128 | short sellers stepping back | edge | 2018 | 2026 | -0.45 | -0.22 | -0.70 | -0.58 | +0.52 | 0.8121 | no |
| 129 | chip stocks lead | edge | 2001 | 2026 | +0.15 | +0.13 | +0.17 | +0.14 | +0.56 | 0.1814 | no |
| 130 | Monday Bitcoin | edge | 2017 | 2026 | +0.33 | +0.37 | +0.27 | +0.13 | +0.56 | 0.1069 | no |
| 131 | Bitcoin turn of the month | edge | 2017 | 2026 | +0.27 | +0.91 | -0.74 | +0.21 | +0.58 | 0.1949 | no |
| 132 | after monthly expiry | edge | 2017 | 2026 | +0.30 | +0.36 | +0.23 | +0.23 | +0.59 | 0.1284 | no |
| 133 | Nasdaq day -> Bitcoin night | edge | 2017 | 2026 | -0.64 | +0.05 | -1.92 | -1.23 | -0.05 | 0.5512 | no |
| 134 | rising trade size | edge | 2021 | 2026 | -0.10 | +0.44 | -0.75 | -0.26 | +0.06 | 0.4468 | no |
| 135 | calm coins | edge | 2021 | 2026 | +0.39 | +0.94 | -0.16 | +0.36 | +0.40 | 0.1464 | no |
| 136 | lottery coins | edge | 2021 | 2026 | -0.26 | -0.02 | -0.54 | -0.33 | -0.04 | 0.5537 | no |
| 137 | old coins | edge | 2021 | 2026 | +1.36 | +0.91 | +1.78 | +1.34 | +0.43 | 0.0010 | PASS: works today |
| 138 | second and third month | edge | 2021 | 2026 | -0.76 | -0.52 | -1.07 | -0.79 | -0.25 | 0.9585 | no |
| 139 | funding carry, best coins | edge | 2020 | 2026 | +1.66 | +3.46 | -1.51 | -1.15 | +5.73 | 0.0005 | beat luck, failed a leg |
| 140 | uncrowded coins | edge | 2021 | 2026 | +0.68 | +0.67 | +0.71 | +0.58 | +1.07 | 0.0125 | PASS: works today |
| 141 | crowd positioning | edge | 2021 | 2026 | +0.66 | +0.87 | +0.40 | +0.55 | +1.08 | 0.0585 | no |
| 142 | leverage build-up dial | dial | 2020 | 2026 | +0.05 | -0.02 | +0.13 | +0.02 | +0.91 | 0.0830 | no |
| 143 | coins leaving exchanges | edge | 2017 | 2026 | +0.54 | +0.51 | +0.63 | +0.47 | +1.08 | 0.0325 | close |
| 144 | network activity | edge | 2017 | 2026 | +0.33 | +0.44 | +0.18 | +0.31 | +0.75 | 0.1464 | no |
| 145 | fee-pressure dial | dial | 2017 | 2026 | -0.13 | -0.17 | -0.07 | -0.13 | +0.68 | 0.9520 | no |
| 146 | gold leads Bitcoin | edge | 2017 | 2026 | +0.07 | -0.23 | +0.59 | +0.06 | +0.71 | 0.4758 | no |
| 147 | weekend Bitcoin | edge | 2017 | 2026 | -0.38 | -0.48 | -0.25 | -0.58 | +0.21 | 0.7586 | no |
| 148 | Asian-hours persistence | edge | 2021 | 2026 | +0.77 | +0.84 | +0.69 | +0.77 | +0.41 | 0.0820 | no |
| 149 | out of the spotlight | edge | 2021 | 2026 | -0.21 | +0.76 | -1.36 | -0.36 | +0.00 | 0.5417 | no |
| 150 | listing-wave dial | dial | 2018 | 2026 | -0.08 | -0.04 | -0.12 | -0.09 | +0.73 | 0.7301 | no |

### Batch 4 (100 signals; `scripts/signal_bench4.py`, log `logs/signal_bench4.txt`, rules frozen at b36dc09)
| # | Signal | Kind | From | To | Score | 1st half | 2nd half | 2x costs | Own Sharpe | Luck | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 201 | same-month seasonality | edge | 1931 | 2026 | +0.34 | +0.40 | +0.27 | +0.23 | +0.78 | 0.0005 | PASS: not real |
| 202 | five-year losers | edge | 1931 | 2026 | +0.16 | +0.32 | -0.04 | +0.14 | +0.67 | 0.0005 | beat luck, failed a leg |
| 203 | calm industries | edge | 1927 | 2026 | -0.30 | -0.35 | -0.25 | -0.33 | +0.75 | 0.9760 | no |
| 204 | low-beta industries | edge | 1927 | 2026 | -0.01 | +0.14 | -0.20 | -0.02 | +0.76 | 0.1004 | no |
| 205 | boring industries | edge | 1927 | 2026 | -0.39 | -0.37 | -0.41 | -0.48 | +0.63 | 0.9995 | no |
| 206 | negative co-skewness | edge | 1927 | 2026 | +0.05 | +0.15 | -0.11 | +0.02 | +0.61 | 0.0250 | close |
| 207 | January bounce | edge | 1928 | 2026 | +0.47 | +0.96 | -0.07 | +0.41 | +1.41 | 0.0185 | close |
| 208 | fresh highs | edge | 1994 | 2026 | -0.27 | -0.17 | -0.38 | -0.29 | +0.29 | 0.9550 | no |
| 209 | overstretched dial | dial | 1993 | 2026 | -0.02 | -0.05 | +0.01 | -0.02 | +0.62 | 0.5002 | no |
| 210 | new-moon fortnight | edge | 1926 | 2026 | +0.03 | -0.00 | +0.07 | +0.01 | +0.47 | 0.2289 | no |
| 211 | after three down days | edge | 1993 | 2026 | +0.63 | +0.65 | +0.60 | +0.59 | +0.72 | 0.0005 | PASS: works today |
| 212 | winter half | edge | 1926 | 2026 | +0.20 | +0.11 | +0.29 | +0.20 | +0.61 | 0.0245 | close |
| 213 | pre-election year | edge | 1926 | 2026 | +0.19 | +0.14 | +0.24 | +0.19 | +0.51 | 0.0375 | close |
| 214 | January barometer | edge | 1927 | 2026 | +0.07 | +0.04 | +0.11 | +0.07 | +0.55 | 0.2409 | no |
| 215 | industries moving together | edge | 1931 | 2026 | +0.15 | +0.25 | +0.06 | +0.15 | +0.50 | 0.0650 | no |
| 216 | sunny New York | edge | 1945 | 2026 | +0.12 | +0.29 | +0.00 | -0.02 | +0.62 | 0.0110 | close |
| 217 | magnetic storms | edge | 1932 | 2026 | -0.02 | -0.08 | +0.03 | -0.05 | +0.55 | 0.5197 | no |
| 218 | industry-dispersion dial | dial | 1929 | 2026 | +0.00 | -0.03 | +0.04 | +0.00 | +0.61 | 0.2734 | no |
| 219 | breadth thrust | edge | 1929 | 2026 | +0.02 | -0.00 | +0.04 | +0.02 | +0.39 | 0.4213 | no |
| 220 | breadth washout | edge | 1926 | 2026 | -0.00 | -0.07 | +0.08 | -0.00 | +0.12 | 0.5007 | no |
| 221 | small caps in January | edge | 1926 | 2026 | +0.77 | +1.02 | +0.49 | +0.77 | +0.95 | 0.0005 | PASS: not real |
| 222 | yield-curve dial | dial | 1976 | 2026 | -0.01 | +0.07 | -0.04 | -0.01 | +0.75 | 0.3263 | no |
| 223 | rate-shock dial | dial | 1962 | 2026 | +0.03 | +0.14 | -0.02 | +0.03 | +0.74 | 0.0500 | close |
| 224 | jobless-claims dial | dial | 1968 | 2026 | +0.01 | -0.02 | +0.04 | +0.01 | +0.71 | 0.1899 | no |
| 225 | recession-alarm dial | dial | 1960 | 2026 | -0.00 | -0.10 | +0.07 | -0.00 | +0.71 | 0.3443 | no |
| 226 | overnight when feared | edge | 1993 | 2026 | -0.28 | -0.36 | -0.21 | -0.71 | +0.34 | 0.1514 | no |
| 227 | buy the gap down | edge | 1993 | 2026 | -0.04 | +0.05 | -0.17 | -0.13 | -0.01 | 0.3168 | no |
| 228 | narrow-breadth dial | dial | 2003 | 2026 | +0.03 | +0.02 | +0.04 | +0.03 | +0.69 | 0.1259 | no |
| 229 | bonds-stop-hedging dial | dial | 2002 | 2026 | -0.02 | -0.01 | -0.02 | -0.02 | +0.65 | 0.4448 | no |
| 230 | fear of fear | edge | 2008 | 2026 | -0.01 | -0.20 | +0.20 | -0.03 | +0.18 | 0.4873 | no |
| 231 | crash-insurance dial | dial | 1993 | 2026 | -0.02 | -0.05 | +0.01 | -0.03 | +0.63 | 0.4243 | no |
| 232 | small-cap fear premium | edge | 2010 | 2026 | -0.18 | -0.38 | -0.03 | -0.20 | +0.35 | 0.7566 | no |
| 233 | tech fear premium | edge | 2010 | 2026 | -0.59 | -0.17 | -0.90 | -0.62 | +0.32 | 0.9975 | no |
| 234 | bond fear premium | edge | 2005 | 2026 | +0.01 | +0.14 | -0.13 | -0.02 | +0.10 | 0.4388 | no |
| 235 | most-feared assets | edge | 2010 | 2026 | +0.04 | -0.15 | +0.21 | +0.03 | +0.45 | 0.3978 | no |
| 236 | insurance-dear assets | edge | 2009 | 2026 | -0.27 | -0.42 | -0.15 | -0.28 | +0.25 | 0.8616 | no |
| 237 | oil panic | edge | 2009 | 2026 | -0.16 | -0.28 | -0.13 | -0.16 | -0.13 | 0.7416 | no |
| 238 | heavy short selling | edge | 2019 | 2026 | +0.11 | +0.16 | +0.04 | +0.10 | +0.72 | 0.3978 | no |
| 239 | put/call panic | edge | 2007 | 2019 | +0.08 | -0.12 | +0.46 | +0.07 | +0.26 | 0.3843 | no |
| 240 | steep curve -> bonds | edge | 2002 | 2026 | +0.31 | +0.34 | +0.27 | +0.30 | +0.43 | 0.0165 | close |
| 241 | strong auction | edge | 2009 | 2026 | +0.07 | +0.46 | -0.29 | +0.05 | +0.13 | 0.4153 | no |
| 242 | month-end dollar | edge | 2005 | 2026 | -0.20 | -0.49 | +0.16 | -0.28 | -0.19 | 0.7396 | no |
| 243 | gold/silver stretched | edge | 2009 | 2026 | +0.30 | +0.01 | +0.56 | +0.30 | +0.60 | 0.1044 | no |
| 244 | miners cheap to gold | edge | 2009 | 2026 | +0.26 | -0.16 | +0.75 | +0.26 | +0.38 | 0.1119 | no |
| 245 | five-year loser countries | edge | 2001 | 2026 | -0.01 | -0.18 | +0.11 | -0.02 | +0.39 | 0.3518 | no |
| 246 | calm countries | edge | 1996 | 2026 | -0.21 | -0.20 | -0.23 | -0.23 | +0.45 | 0.8196 | no |
| 247 | last month's countries | edge | 1996 | 2026 | -0.04 | +0.07 | -0.16 | -0.09 | +0.39 | 0.4333 | no |
| 248 | high-beta on Fed days | edge | 2017 | 2026 | +1.05 | -0.52 | +2.00 | +0.76 | +0.47 | 0.0330 | close |
| 249 | cold snap -> gas | edge | 2007 | 2026 | +0.07 | +0.04 | +0.09 | +0.07 | -0.08 | 0.4068 | no |
| 250 | crowded bond shorts | edge | 2009 | 2026 | +0.36 | +0.25 | +0.46 | +0.36 | +0.53 | 0.1159 | no |
| 251 | last week's losers | edge | 2016 | 2026 | +0.41 | +0.37 | +0.45 | +0.24 | +0.63 | 0.0015 | PASS: not real |
| 252 | last month's losers | edge | 2016 | 2026 | +0.01 | +0.36 | -0.26 | -0.04 | +0.38 | 0.3108 | no |
| 253 | out of step | edge | 2016 | 2026 | -0.16 | -0.21 | -0.09 | -0.17 | +0.60 | 0.5152 | no |
| 254 | steady volume | edge | 2016 | 2026 | -0.15 | -0.41 | +0.09 | -0.23 | +0.63 | 0.4973 | no |
| 255 | down-day resilience | edge | 2016 | 2026 | -0.37 | +0.01 | -0.85 | -0.39 | +0.38 | 0.7706 | no |
| 256 | boring stocks | edge | 2016 | 2026 | -0.31 | -0.38 | -0.25 | -0.38 | +0.77 | 0.6967 | no |
| 257 | neglected large stocks | edge | 2016 | 2026 | -0.08 | -0.17 | +0.00 | -0.19 | +0.59 | 0.3968 | no |
| 258 | issuer tender offers | edge | 2016 | 2026 | +0.35 | -0.25 | +0.84 | +0.32 | +0.66 | 0.0985 | no |
| 259 | earnings streak | edge | 2016 | 2026 | -0.53 | -0.60 | -0.48 | -0.62 | +0.63 | 0.6277 | no |
| 260 | earnings-dip bounce | edge | 2016 | 2026 | -0.37 | +0.02 | -0.72 | -0.43 | +0.32 | 0.6112 | no |
| 261 | Friday announcers | edge | 2016 | 2026 | -0.78 | -0.56 | -0.96 | -0.83 | +0.36 | 0.9630 | no |
| 262 | loud earnings | edge | 2016 | 2026 | -0.34 | -0.24 | -0.41 | -0.41 | +0.61 | 0.2019 | no |
| 263 | after the lock-up | edge | 2016 | 2026 | -0.38 | -0.11 | -0.58 | -0.41 | -0.09 | 0.8376 | no |
| 264 | big-drop bounce | edge | 2016 | 2026 | -0.31 | -0.00 | -0.55 | -0.40 | -0.03 | 0.3863 | no |
| 265 | filing flurry | edge | 2016 | 2026 | -0.22 | -0.59 | +0.03 | -0.32 | +0.60 | 0.3313 | no |
| 266 | graduation | edge | 2016 | 2026 | +0.20 | +0.42 | -0.03 | +0.17 | +0.76 | 0.0220 | close |
| 267 | CHIMERA: jump pause | edge | 2017 | 2026 | -0.20 | -0.64 | +0.46 | -0.27 | +0.88 | 0.4288 | no |
| 268 | CHIMERA: no lottery picks | edge | 2017 | 2026 | +0.13 | -0.36 | +0.66 | +0.13 | +0.99 | 0.3378 | no |
| 269 | CHIMERA: no hottest picks | edge | 2017 | 2026 | +0.07 | -0.20 | +0.36 | +0.07 | +0.92 | 0.4078 | no |
| 270 | top traders vs crowd | edge | 2021 | 2026 | +0.47 | +0.82 | +0.01 | +0.36 | +0.75 | 0.1359 | no |
| 271 | shorts piling in | edge | 2020 | 2026 | -0.14 | -0.02 | -0.36 | -0.16 | +0.14 | 0.6422 | no |
| 272 | leverage flush | edge | 2020 | 2026 | -0.27 | -0.04 | -0.69 | -0.29 | +0.01 | 0.7296 | no |
| 273 | aggressive futures buyers | edge | 2021 | 2026 | +0.19 | +0.13 | +0.25 | +0.14 | +0.80 | 0.3258 | no |
| 274 | paid to be long | edge | 2020 | 2026 | +0.42 | +0.66 | +0.07 | +0.40 | +0.77 | 0.1209 | no |
| 275 | exchange-inflow dial | dial | 2017 | 2026 | +0.00 | +0.04 | -0.07 | -0.01 | +0.81 | 0.3443 | no |
| 276 | holder growth | edge | 2017 | 2026 | +0.57 | +0.87 | +0.12 | +0.55 | +0.95 | 0.0445 | close |
| 277 | Bitcoin's share | edge | 2021 | 2026 | -0.37 | -0.25 | -0.55 | -0.42 | +0.11 | 0.8206 | no |
| 278 | alt-season switch | edge | 2017 | 2026 | +0.73 | +0.94 | +0.44 | +0.65 | +0.99 | 0.0155 | close |
| 279 | busier network | edge | 2017 | 2026 | +0.50 | +0.73 | +0.16 | +0.45 | +0.90 | 0.1039 | no |
| 280 | CME asset managers | edge | 2018 | 2026 | -0.71 | -0.92 | -0.43 | -0.74 | +0.04 | 0.9840 | no |
| 281 | expected over actual | edge | 2022 | 2026 | +0.11 | +0.39 | -0.22 | +0.05 | +0.39 | 0.3573 | no |
| 282 | Korean volume dial | dial | 2017 | 2026 | -0.04 | -0.06 | -0.01 | -0.05 | +0.59 | 0.8321 | no |
| 283 | alt-froth dial | dial | 2020 | 2026 | -0.03 | -0.06 | +0.01 | -0.03 | +0.83 | 0.5917 | no |
| 284 | coin breadth | edge | 2021 | 2026 | -0.13 | -0.09 | -0.18 | -0.17 | +0.16 | 0.5452 | no |
| 285 | half-price Bitcoin | edge | 2017 | 2026 | -0.01 | -0.01 | -0.00 | -0.02 | +0.50 | 0.4533 | no |
| 286 | Asia leads the day | edge | 2017 | 2026 | -0.25 | -0.07 | -0.55 | -0.90 | +0.59 | 0.1244 | no |
| 287 | liquidation bounce | edge | 2017 | 2026 | +0.88 | +1.23 | +0.17 | +0.75 | +0.90 | 0.0005 | PASS: not real |
| 288 | extreme-greed dial | dial | 2018 | 2026 | -0.10 | -0.17 | -0.01 | -0.12 | +0.60 | 0.9355 | no |
| 289 | fourth quarter | edge | 2017 | 2026 | +0.38 | +0.52 | +0.18 | +0.38 | +0.75 | 0.2794 | no |
| 290 | low beta to Bitcoin | edge | 2021 | 2026 | +0.61 | +1.21 | +0.05 | +0.57 | +0.13 | 0.0470 | close |
| 291 | out of step with Bitcoin | edge | 2021 | 2026 | -0.74 | -0.55 | -0.98 | -0.80 | -0.26 | 0.9275 | no |
| 292 | high unit price | edge | 2021 | 2026 | +0.86 | +0.39 | +1.25 | +0.84 | -0.04 | 0.0135 | close |
| 293 | down-day resilience (coins) | edge | 2021 | 2026 | +0.53 | +1.15 | -0.06 | +0.49 | +0.08 | 0.0705 | no |
| 294 | weekday coins | edge | 2021 | 2026 | +0.10 | +0.45 | -0.25 | +0.04 | -0.24 | 0.3138 | no |
| 295 | beaten-down coins | edge | 2021 | 2026 | -0.94 | -1.08 | -0.81 | -0.98 | -0.17 | 0.9630 | no |
| 296 | US-hours coins | edge | 2021 | 2026 | +0.18 | -0.01 | +0.41 | +0.09 | +0.19 | 0.2669 | no |
| 297 | least speculative | edge | 2021 | 2026 | +0.86 | +1.19 | +0.50 | +0.83 | +1.18 | 0.0060 | PASS: works today |
| 298 | out of Korea's spotlight | edge | 2021 | 2026 | +0.35 | +0.29 | +0.41 | +0.33 | -0.02 | 0.1574 | no |
| 299 | stablecoins arriving | edge | 2022 | 2026 | +0.73 | +0.84 | +0.60 | +0.68 | +0.17 | 0.0495 | close |
| 300 | smaller coins | edge | 2021 | 2026 | -0.35 | -0.40 | -0.30 | -0.42 | -0.33 | 0.7196 | no |

### Batch 5 (50 signals; `scripts/signal_bench5.py`, log `logs/signal_bench5.txt`, rules frozen at 6b96b35)
| # | Signal | Kind | From | To | Score | 1st half | 2nd half | 2x costs | Own Sharpe | Luck | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 301 | RSI(2) under 10 | edge | 2000 | 2026 | +0.67 | +0.68 | +0.68 | +0.63 | +0.74 | 0.0005 | PASS: works today |
| 302 | weak close | edge | 2000 | 2026 | +0.78 | +1.03 | +0.46 | +0.68 | +0.87 | 0.0005 | PASS: works today |
| 303 | under the lower band | edge | 2000 | 2026 | +0.42 | +0.33 | +0.52 | +0.40 | +0.48 | 0.0065 | PASS: works today |
| 304 | 10-day closing low | edge | 2000 | 2026 | +0.23 | +0.30 | +0.16 | +0.21 | +0.42 | 0.0715 | no |
| 305 | down 3% in three days | edge | 2000 | 2026 | +0.34 | +0.49 | +0.15 | +0.32 | +0.39 | 0.0240 | close |
| 306 | washout day | edge | 2000 | 2026 | +0.17 | +0.29 | +0.10 | +0.16 | +0.25 | 0.1469 | no |
| 307 | stochastic turning up | edge | 2000 | 2026 | +0.14 | +0.12 | +0.16 | +0.13 | +0.27 | 0.1939 | no |
| 308 | first up day after 3 down | edge | 2000 | 2026 | -0.10 | -0.10 | -0.10 | -0.14 | +0.11 | 0.6132 | no |
| 309 | overbought exit | edge | 2000 | 2026 | +0.41 | +0.38 | +0.44 | +0.34 | +0.55 | 0.0070 | PASS: not real |
| 310 | RSI(14) swing | edge | 2000 | 2026 | +0.21 | +0.19 | +0.23 | +0.21 | +0.27 | 0.1179 | no |
| 311 | RSI(2) under 10, 24 funds | edge | 2007 | 2026 | +0.24 | +0.29 | +0.18 | +0.16 | +0.39 | 0.0720 | no |
| 312 | weak close, 24 funds | edge | 2007 | 2026 | +0.75 | +0.98 | +0.45 | +0.55 | +0.89 | 0.0005 | PASS: works today |
| 313 | band swing, 24 funds | edge | 2007 | 2026 | +0.18 | +0.12 | +0.25 | +0.17 | +0.35 | 0.2384 | no |
| 314 | three down days, 24 funds | edge | 2007 | 2026 | +0.19 | +0.19 | +0.21 | +0.10 | +0.37 | 0.0945 | no |
| 315 | MACD | edge | 2007 | 2026 | -0.05 | -0.21 | +0.15 | -0.09 | +0.52 | 0.5217 | no |
| 316 | parabolic SAR | edge | 2007 | 2026 | -0.05 | -0.27 | +0.22 | -0.09 | +0.60 | 0.4948 | no |
| 317 | supertrend | edge | 2007 | 2026 | -0.08 | -0.03 | -0.16 | -0.10 | +0.63 | 0.5752 | no |
| 318 | above the cloud | edge | 2007 | 2026 | -0.11 | -0.02 | -0.24 | -0.14 | +0.66 | 0.5977 | no |
| 319 | Aroon | edge | 2007 | 2026 | -0.09 | -0.00 | -0.19 | -0.11 | +0.58 | 0.5692 | no |
| 320 | CCI above 100 | edge | 2007 | 2026 | -0.31 | -0.39 | -0.21 | -0.39 | +0.27 | 0.8126 | no |
| 321 | Donchian 55 / 20 | edge | 2007 | 2026 | -0.11 | -0.05 | -0.18 | -0.12 | +0.58 | 0.6137 | no |
| 322 | Keltner breakout | edge | 2007 | 2026 | -0.21 | -0.25 | -0.16 | -0.23 | +0.38 | 0.7701 | no |
| 323 | golden cross | edge | 2008 | 2026 | -0.04 | +0.08 | -0.27 | -0.04 | +0.70 | 0.5527 | no |
| 324 | narrowest day of 7, uptrend | edge | 2000 | 2026 | -0.30 | -0.39 | -0.19 | -0.42 | +0.02 | 0.8481 | no |
| 325 | inside day, then breakout | edge | 2007 | 2026 | -0.45 | -0.71 | -0.08 | -0.53 | -0.06 | 0.9475 | no |
| 326 | squeeze, then breakout | edge | 2007 | 2026 | -0.24 | -0.30 | -0.16 | -0.26 | +0.28 | 0.8381 | no |
| 327 | outside day up | edge | 2000 | 2026 | -0.12 | -0.01 | -0.29 | -0.16 | +0.15 | 0.6572 | no |
| 328 | wide up day | edge | 2007 | 2026 | -0.34 | +0.10 | -0.70 | -0.39 | -0.09 | 0.8721 | no |
| 329 | top of the 20-day range | edge | 2007 | 2026 | -0.27 | -0.37 | -0.15 | -0.34 | +0.37 | 0.7776 | no |
| 330 | bottom of the 20-day range | edge | 2000 | 2026 | +0.48 | +0.54 | +0.41 | +0.45 | +0.56 | 0.0040 | PASS: works today |
| 331 | open above yesterday's high | edge | 2000 | 2026 | -0.42 | -0.46 | -0.38 | -0.62 | -0.34 | 0.8746 | no |
| 332 | monthly breakout | edge | 2007 | 2026 | -0.11 | -0.02 | -0.22 | -0.12 | +0.49 | 0.6292 | no |
| 333 | wide day expected | edge | 2005 | 2026 | +0.05 | +0.01 | +0.10 | +0.02 | +0.37 | 0.3423 | no |
| 334 | range-forecast dial | dial | 2005 | 2026 | +0.13 | +0.12 | +0.13 | +0.12 | +0.76 | 0.0015 | PASS: not usable now |
| 335 | wide day expected, coins | edge | 2020 | 2026 | +0.22 | +0.72 | -0.44 | +0.09 | +0.66 | 0.1884 | no |
| 336 | RSI(2) under 10, coins | edge | 2017 | 2026 | +0.53 | +0.73 | +0.30 | +0.44 | +0.70 | 0.0280 | close |
| 337 | weak close, coins | edge | 2017 | 2026 | -0.04 | -0.10 | +0.05 | -0.20 | +0.23 | 0.3103 | no |
| 338 | band swing, coins | edge | 2017 | 2026 | -0.32 | -0.44 | -0.16 | -0.34 | +0.11 | 0.8386 | no |
| 339 | MACD, coins | edge | 2017 | 2026 | +0.46 | +0.63 | +0.23 | +0.42 | +0.97 | 0.0430 | close |
| 340 | supertrend, coins | edge | 2017 | 2026 | +0.64 | +0.99 | +0.15 | +0.63 | +1.08 | 0.0195 | close |
| 341 | above the 20-day average, coins | edge | 2017 | 2026 | +0.69 | +1.00 | +0.25 | +0.63 | +1.13 | 0.0055 | PASS: works today |
| 342 | above the cloud, coins | edge | 2017 | 2026 | +0.92 | +1.15 | +0.61 | +0.90 | +1.23 | 0.0010 | PASS: works today |
| 343 | three down days, coins | edge | 2017 | 2026 | +0.39 | +0.82 | -0.07 | +0.29 | +0.60 | 0.0780 | no |
| 344 | narrowest day of 7, coins | edge | 2017 | 2026 | +0.18 | +0.29 | +0.01 | +0.03 | +0.42 | 0.1739 | no |
| 345 | pattern table | edge | 2004 | 2026 | +0.49 | +0.52 | +0.46 | +0.32 | +0.76 | 0.0010 | PASS: not usable now |
| 346 | logistic model, index funds | edge | 2002 | 2026 | +0.55 | +0.67 | +0.41 | +0.45 | +0.73 | 0.0010 | PASS: not usable now |
| 347 | logistic model, 24 funds | edge | 2008 | 2026 | +0.26 | +0.42 | +0.00 | +0.13 | +0.47 | 0.0345 | close |
| 348 | logistic model, coins | edge | 2021 | 2026 | +0.20 | +0.23 | +0.17 | -0.04 | +0.47 | 0.1339 | no |
| 349 | look-alike days | edge | 2005 | 2026 | +0.33 | +0.36 | +0.30 | +0.17 | +0.65 | 0.0045 | PASS: not usable now |
| 350 | three of five dip signs | edge | 2000 | 2026 | +0.70 | +0.82 | +0.56 | +0.67 | +0.75 | 0.0005 | PASS: works today |

## 6. Written down, not testable on free data (23)
| # | Signal | What it needs |
|---|---|---|
| 7 | token unlock calendar | needs a history of unlock dates (calendar sites; not pulled yet) |
| 9 | text-based peer catch-up | the free peer lists are keyed to a paid company identifier |
| 10 | merger premium | needs a list of announced deals built from SEC filings |
| 11 | earnings surprise, announcement day | needs earnings announcement dates (as #4) |
| 13 | unchanged annual reports | needs the text of several thousand annual reports (large SEC pull) |
| 14 | headlines scored by a language model | needs a news pull and a model to score each headline |
| 16 | index deletion rebound | needs prices of delisted companies (paid) |
| 17 | momentum-fund rebalance | needs the fund's past holdings |
| 18 | leveraged single-stock funds | needs minute bars for each stock and the funds' sizes |
| 20 | drug-decision run-up | needs a history of FDA decision dates |
| 21 | government contract awards | needs the federal award files matched to companies |
| 22 | congressional leaders' trades | needs the disclosure files matched to tickers |
| 23 | true short interest | needs the FINRA short-interest files (free, not pulled yet) |
| 24 | small-investor order flow | needs trade-by-trade data for every stock |
| 25 | call-versus-put price gap | needs option prices (QuantConnect) |
| 26 | pre-earnings option run-up | needs option prices (QuantConnect) |
| 30 | total short interest | needs the FINRA short-interest files (as #23) |
| 35 | survey gloom | needs the survey history file |
| 40 | bond-fund discount in stress | needs the funds' daily asset values |
| 41 | basis carry with a switch | needs each futures contract's price and expiry; also switched off today |
| 44 | Bitcoin fund flows | needs the daily flow tables |
| 47 | listing footprints | cannot be backtested: it is a forward monitor |
| 49 | copying large wallets | no usable history |

## 7. What the tests say
- The passes are few findings seen many ways: batch 5's 13 passes are 3 findings, one of them already known.
- What works is forced or paid flow (month-end bond buying), a crowd habit in stock funds (the bounce after weak days), avoiding
  whatever is new, hot or crowded in coins, and stepping out of coins in downtrends.
- Trend indicators on funds: 0 of 9. Bar patterns: 0 of 8. Size dials: 2 of 34. Macro and cross-market lead-lag: 0 of about 17.
  Sky, weather and calendar lore: 0 of 8. Fear gauges: 0 of 12. Company events from filings: 0 of 9.
- A fake-price run kept 1 signal of 100 from pure noise: expect about one false pass per large batch, so every pass is taken apart.

## 8. Open follow-ups (none started)
1. Finding A on QuantConnect: the weak close (#302) and three down days (#211), at-the-close and next-open orders, rules fixed in advance.
2. One "quiet coins" test (#137, #140, #297) on another exchange's coins; with and without the trend filter (#342) as a separate, pre-registered question.
3. Bond month-end (#55, #102) on 1990-2002 Treasury yields and other countries' bond funds.
4. #112 on as-published data (needs a free FRED API key).
