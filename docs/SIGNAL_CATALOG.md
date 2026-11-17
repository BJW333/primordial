# Signal catalog: every signal created in Primordial

Written by `scripts/signal_catalog.py` from the result files in `out/signal_bench*/`. Re-run it after any new batch.
Ideas, sources and the reasoning behind each signal: `docs/SIGNAL_IDEAS.md`. Full write-up of each batch: `MECHANISM_MAP.md`.

## Count
| | Signals |
|---|---|
| Ideas written down | 673 |
| Tested on the scorecard | 650 |
| Passed the test rule | 131 |
| Work today after a second look | 105 (6 separate findings) |
| Passed and real, but not usable now or nothing extra | 20 |
| Passed the rule, not real | 6 |
| Beat luck but failed one leg of the rule | 24 |
| Written down, not testable on free data | 23 |

The scorecard: each signal's return is compared with holding the same thing at a fixed size. To pass it must beat 2,000 broken
versions of itself (same positions moved in time, or random picks) at a 10% false-discovery cut across every signal tested so far,
be positive in both halves of its history and at double trading costs, earn a positive return of its own, and have 100+ active
periods. Rules are frozen in a commit before the real run. A pass is a candidate, not a strategy: none has had its own
pre-registered strategy test yet, and nothing reaches 17% a year with a 10% worst drop on its own.

## 1. Work today (105 signals, 6 findings)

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
| 374 | Index funds from a weak close until the first up close | Score +0.87, every third; +0.62 bought at the next open | The best-scoring form in batch 6 |
| 377 | Weak close on 9 US sector funds, 1999-2026 | +0.14% next day against +0.02%; +0.65 bought at the next open | Second half weaker |
| 385 | Weak close on 11 foreign stock funds, 2004-2026 | +0.22% next day against 0.00%; alone +9.6% a year, Sharpe 1.01, worst drop 16%, 20 of 23 years | Only +0.32 bought at the next open: most of it is the overnight gap, so it must be bought at the close |
| 541 | INTRADAY: index funds held overnight after an up day that closed under its average price | +0.088% a trade after costs; 57% of trades gain; Sharpe 1.18 alone; 10 of 11 years; 2.5 trades a week over 4 funds | Small: +2.8% a year alone |
| 539 | INTRADAY: index funds held overnight after the last half hour fell 0.3%+ | +0.188% a trade after costs; 59% gain; 9 of 11 years; 1.8 trades a week | Much the same nights as the weak close |
| 392 | The 10 largest US stocks the day after three down days | +0.22% against +0.06%; +0.47 bought at the next open | 5 bp a side assumed; the weak close itself does not survive costs in single stocks |
| 618 | Index funds the day after a weak close while under the 200-day average | +0.34% next day against +0.11% for a weak close above the average; score +0.68 against +0.32 | Shows where the bounce is biggest (also rough months, VIX jumps, month-end); read off the same history, so not a filter to trade on yet |

The same finding seen another way (47 more passes; score in brackets; * = holds only when bought at the close, not at the next open): #351 two down days (+0.58), #352 four down days (+0.48), #354 close below the 3-day low (+0.55), #357 fall of 1.5% (+0.40), #363 RSI(3) under 20 (+0.73), #364 RSI(5) under 25 (+0.71), #365 two-day RSI(2) under 35 (+0.60), #366 Williams %R under -90 (+0.74), #367 very weak close (+0.68), #368 weak close two days running (+0.64), #369 weak close on a wide down day (+0.62), #370 20-day closing low (+0.50), #372 RSI(2) dip, out above 5-day avg (+0.48), #373 RSI(2) dip, out above prior high (+0.56), #378 three down days, sectors (+0.43), #379 RSI(2) under 10, sectors (+0.43), #384 sector fell with the S&P (+0.26), #393 RSI(2) under 10, large stocks (+0.29), #394 fall of 3%, large stocks (+0.27), #395 under the lower band, large stocks (+0.43), #353 close below yesterday's low (+0.52)*, #355 gap down and fall (+0.38)*, #380 under the lower band, sectors (+0.38)*, #386 three down days, foreign funds (+0.44)*, #387 RSI(2) under 10, foreign funds (+0.60)*, #389 down 3% in three days, foreign (+0.39)*, #390 under the lower band, foreign (+0.41)*, #611 weak close with panic (+0.53), #613 weak close, bonds up (+0.64), #614 weak close, bonds down (+0.39), #615 broad weak day (6+ sectors) (+0.46), #617 weak close above the 200-day average (+0.32), #619 weak close in a rough month (+0.70), #620 weak close in a calm month (+0.36), #627 weak close in the last 4 days of a month (+0.61), #636 dip score (+0.73), #643 US weak close -> foreign funds overnight (+0.39), #677 weak close, 12 industry funds (+0.86), #679 weak close on a Monday (+0.67), #680 weak close, Tuesday to Thursday (+0.51), #683 weak closes in a cluster (+0.63), #685 weak close the week after expiry (+0.54), #705 S&P fund cheap to its sectors (+0.46), #748 country twins (+0.63), #305 down 3% in three days (+0.34), #358 fall of 2.5% (+0.32), #362 dip in a downtrend (+0.34).

**B. Scheduled and forced flows in bonds**
| # | Signal | Numbers | Catch |
|---|---|---|---|
| 3 | Pension rebalancing: bonds do better into month-end when stocks beat bonds during the month | Small, steady in both halves of 2002-2026 | Small |
| 55 | Long Treasury fund (TLT) on the last 4 trading days of the month | +3.8% a year, Sharpe 0.65, 19 of 25 years | Negative in 10 of the 13 month-ends to October 2026 |
| 102 | Corporate-bond fund (LQD) on the last 4 trading days | +2.8% a year, Sharpe 0.70 | Same bet as #55 (correlation 0.70) |
| 621 | TLT on the last 4 trading days, only in months when stocks beat bonds (#55 with #3's trigger) | +0.43% a month-end against +0.20% without the trigger; 20 of 25 years | Skipping the other months lowers the total: +3.2% a year against +4.1%; lost 7.5% over the last 8 such month-ends |
| 658 | Treasury and aggregate bond funds (IEF, AGG) on the last 4 trading days | +0.23% and +0.19% a month; 61% and 67% of months positive; every third | The same flow as #55; lost about 1% over the last 13 month-ends |
| 659 | Junk and emerging-market bond funds (HYG, EMB) on the last 4 trading days | +0.24% and +0.29% a month | EMB has faded: +0.63% / +0.17% / +0.06% by third |
| 667 | TLT the day after stocks outran bonds over 5 days by a top-tenth margin (rebalancing on a threshold) | +0.12% that day against +0.01%; +0.10% / +0.20% / +0.07% by third; same with month-end days left out; +2.9% a year, Sharpe 0.61, worst drop -9% | Small; in the market 10% of days |
| 671 | TLT always, but out on the 3 days ending on a 10- or 30-year auction | TLT -0.18% over those 3 days (486 auctions) against +0.05% for an average 3 days; -0.14% / -0.09% / -0.30% by third | An avoid rule; the rebound after auctions is gone since 2020 |

**C. Avoid the coins speculators are crowded into**
| # | Signal | Numbers | Catch |
|---|---|---|---|
| 67 | Coins in their first month on Binance lag | New coins trail seasoned ones by about 11% a month | An avoid rule, not a trade |
| 137 | The 10 longest-listed of the 30 most-traded coins | +31% a year against -7% for the 30 | No better than Bitcoin alone; worst drop 83% |
| 140 | The 3 of 13 large coins with the lowest futures funding | Sharpe 1.07 against Bitcoin's 0.55 | Mostly 2021 and 2024; worst drop 87% |
| 297 | The 3 of 13 large coins with the least futures against spot volume | +83% a year against +52% for the 13; 5 of 6 years | Worst drop 69%; one exchange |
| 622 | #140's picks held only while Bitcoin is above its 50-day average (findings C and D together) | +72% a year, Sharpe 1.29, worst drop -52%; without the gate +75%, 1.12, -87% | The gain is one bear market (2022); the gate costs return in strong years; 2021 is most of it |
| 623 | #297's picks with the same gate | +88% a year, Sharpe 1.51, worst drop -40%; without the gate +82%, 1.20, -69% | Same. CORRECTED in batch 9: these worst drops had the gate read on Mondays; read every day they are about -59% (#622) and -48% (#623), and 2022 is -46% and -35%, not -23% and -12% |
| 688 | #137's picks (old coins) held week by week only while Bitcoin is above its 50-day average | +29% a year, Sharpe 0.77; without the gate +6%, 0.44; Bitcoin with the gate +19% | Worst drop still -63% (-83% without the gate); 2022 -47% |

**D. A trend filter on Bitcoin and Ether**
| # | Signal | Numbers | Catch |
|---|---|---|---|
| 342 | Hold Bitcoin and Ether only while above the Ichimoku cloud | Same +54% a year as holding; Sharpe 1.23 against 0.76; worst drop -48% against -88% | The gain is two bear markets avoided; relative of the closed 200-day switch |
| 341 | Hold them only while above the 20-day average | Sharpe 1.13 against 0.78; worst drop -50% | Same idea, weaker since 2022 |
| 407 | Hold Bitcoin and Ether only while above the 50-day average | +62% a year against +56% holding; Sharpe 1.33 against 0.79; worst drop -55% against -88%; still passes a day late and on 2022-26 alone | The simplest form; trails holding in strong years |
| 427 | Hold 8 large coins only while Bitcoin is above its cloud | +82% a year against +78%; Sharpe 1.58 against 1.03; worst drop -49% against -78% | 2020-2026 only: one bear market |
| 695 | 8 coins while more than 30% above the 50-day average (the steepest part of an uptrend) | +1.15% next day against +0.14%; a day late +1.09%; alone +35% a year, Sharpe 1.40, worst drop -20% | 2021 is 772 of 1,434 coin-days and nearly all the return; the 10 best days are 44%; buys blow-offs; +0.57% a day since 2022 |
| 278 | Ether while Ether/Bitcoin is above its 50-day average, else Bitcoin | +75% a year against +56% for the two held; score +1.04 / +0.49 / +0.61 by third; +0.47 since 2022 | Passed only when the cut was taken over all 650 (audit); always in the market, so the worst drop is a coin's |
| 726 | 8 coins for 5 days after a close above a round price level (1, 2, 5, 10, 20, 50...) not closed above in 30 days | +9.8% over the 5 days (88 events) against +3.8% after a new 30-day high that crossed no level | 2021 (+70%) and 2024 (+20%) are all of it; Dogecoin +29.7% a time, Bitcoin and Litecoin about zero; in the market 2% of coin-days |
| 731 | 8 coins while under 10% of the past 180 days' volume traded above today's close (little supply overhead) | +0.51% next day; near the high but with supply overhead -0.02% | 96% of its days are within 10% of the 180-day high: the coin trend again; 2021 +75%, 2024 +56%, 2025 -13% |

The same finding seen another way (13 more passes; score in brackets): #408 above the 100-day average, BTC ETH (+0.70), #409 10-day above 30-day, BTC ETH (+0.82), #410 20-day above 50-day, BTC ETH (+0.68), #411 above 30 days ago, BTC ETH (+0.88), #413 20-day average rising, BTC ETH (+0.67), #418 above the cloud, not overheated (+0.73), #419 conversion above base line, BTC ETH (+0.79), #421 above the cloud, 8 coins (+1.08), #425 above the 50-day average, 8 coins (+1.01), #426 above 30 days ago, 8 coins (+1.03), #496 three up closes, BTC ETH (+0.63), #568 20-hour above 100-hour average (+0.70), #340 supertrend, coins (+0.64).

**E. Large coins bounce in the hours after a fast fall**
| # | Signal | Numbers | Catch |
|---|---|---|---|
| 596 | INTRADAY: any of 8 large coins for 6 hours after it falls 6%+ in 6 hours | +0.74% a trade after 10 bp a side; 61% gain; 5.3 trades a week; positive on 7 of 8 coins; 71% of it left entered an hour late | Thin: one pass, with two failed relatives (#287, #401); +86% of its summed return in 2021 against +14, +17, +28, -1, +6 since; needs fills in a falling market (46% left at 30 bp a side) |

The same finding seen another way (4 more passes; score in brackets): #625 coin crash bounce in a downtrend (+0.41), #648 broad coin dip (+0.66), #689 crash bounce, Bitcoin crashed too (+0.70), #690 crash bounce, the coin fell alone (+0.78).

**F. The stock side of month-end (mixed: part dip bounce, part month-end flow)**
| # | Signal | Numbers | Catch |
|---|---|---|---|
| 665 | S&P fund on the last 4 trading days of a month in which stocks trailed bonds | +1.02% over the 4 days (70% positive) against -0.05% when stocks led; 21 of 25 years; +4.6% a year, Sharpe 0.73, worst drop -10% | It is stocks having fallen, not bonds (+1.47% after down months, +0.08% otherwise); half of it comes on days after a weak close; the same rule mid-month shows half the gap |
| 666 | S&P fund always, but out on the last 4 days of a month in which stocks led | Those 4 days made -0.05% against +1.02% | The mirror of #665 |
| 687 | S&P fund on the first 3 days after a month in which stocks led | +0.43% (66% positive) against +0.12% after months when stocks trailed | The weakest pass of the batch (luck p 0.023) |

Finding A is stock exposure taken on weak days: its monthly correlation with CHIMERA is about +0.45, so it is not a diversifier.
Finding F is stock exposure after falls and should be expected to move with A.

## 2. Passed and real, but not usable now or nothing extra (20)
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
| 401 | A coin the day after it falls 8%+: mostly 2021 and Dogecoin; weak acted on a day late |
| 601 | Dip rule on 24 funds that trades a fund only while it paid there: the plain weak close scores higher on the same days |
| 608 | Best of six dip signs over the past year: weaker than the plain weak close |
| 609 | Dip rule only while the market is choppy: weaker than the plain weak close; the days it skipped bounced as much |
| 607 | Three-down-days bounce since 1929 with a self-check: the check kept it off through 1960-92, when the rule lost, and costs a little since 1993 |
| 646 | On a weak S&P day, the 3 sectors that fell most: no better than the S&P fund itself on those days |
| 664 | TLT out on the first 3 days of a month (the month-end gain handed back): -0.32% a month until 2018, 0.00% since |
| 29 | S&P fund on Fed decision days and jobs-report Fridays: passes by a hair (luck p 0.025 against a cut of 0.0255); second half +0.04 |
| 113 | Credit-spread size dial: the dial lowers the return (+11.2% a year against +11.6%); nothing since 2022 |
| 212 | Stocks in the winter half of the year (since 1926): nothing before 1960, +0.18 since 1993, negative since 2022 |
| 240 | Long bonds when the yield curve is steep: +0.44 / +0.53 / -0.06 by third; gone since about 2018 |

## 3. Passed the rule, not real on a second look (6)
| # | Signal and why not |
|---|---|
| 201 | Same-month seasonality in 49 industries: nothing in 1960-89 or since 2010 |
| 221 | Small caps in January: dead since the 1990s |
| 287 | Bitcoin bounce after a 3% hourly fall: nothing since 2022 |
| 251 | Last week's 20 worst large stocks: market exposure, +2.7% a year once removed |
| 309 | Overbought exit: fails bought at the next open; nothing in 2009-2018 |
| 483 | Inside day on 24 funds: nothing in the middle third; gone bought at the next open |

## 4. Beat luck but failed one leg of the rule (24)
| # | Signal | Failed on |
|---|---|---|
| 38 | volatility cap on picks | first half negative |
| 110 | the week before earnings | negative at double costs |
| 139 | funding carry, best coins | second half negative |
| 202 | five-year losers | second half negative |
| 391 | weak close, large stocks | second half negative; negative at double costs |
| 382 | two worst sectors of 5 days | second half negative |
| 403 | RSI(2) dip in an uptrend, coins | second half negative |
| 417 | 20-day slope up, BTC ETH | second half negative |
| 420 | above the 10-week average, BTC ETH | second half negative |
| 504 | weak close -> next day after 10:30 | negative at double costs |
| 506 | three down days -> next open to close | first half negative |
| 529 | afternoon thrust -> to the close | too few trades |
| 567 | above the 200-hour average | second half negative; negative at double costs |
| 570 | above 72 hours ago | second half negative; negative at double costs |
| 571 | above 168 hours ago | second half negative |
| 575 | above the 50-day and 50-hour averages | second half negative; negative at double costs |
| 624 | coin crash bounce in an uptrend | 96 active periods against the 100 required |
| 645 | leveraged-fund flow | second half negative; negative at double costs |
| 655 | night only, 9 US sector funds | second half negative; negative at double costs |
| 656 | night only, gold and silver | negative at double costs |
| 697 | both quiet measures with the trend gate | second half negative |
| 709 | aggregate bond fund cheap to its parts | second half negative |
| 721 | slow bond funds after their own up day | second half negative; negative at double costs |
| 725 | coins an hour behind Bitcoin | second half negative; negative at double costs |

## 5. Every tested signal, with its numbers
Score: for most signals, the Sharpe of (signal minus the comparison); for size dials, Sharpe with the dial minus Sharpe at a fixed size.
Luck: the share of broken versions that scored at least as well (lower is better). Verdict: as recorded when the batch was run.

### Batch 1 (22 signals; `scripts/signal_bench.py`, log `logs/signal_bench.txt`, rules frozen at 5e28332)
| # | Signal | Kind | From | To | Score | 1st half | 2nd half | 2x costs | Own Sharpe | Luck | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | overnight-persistence picker | edge | 2017 | 2026 | +3.45 | +4.68 | +2.16 | +3.45 | +3.13 | 0.0005 | PASS: not usable now |
| 2 | VIX-curve dial | dial | 2009 | 2026 | +0.05 | +0.00 | +0.08 | +0.05 | +0.91 | 0.0355 | close |
| 3 | pension rebalancing | edge | 2002 | 2026 | +0.36 | +0.41 | +0.29 | +0.31 | +0.31 | 0.0105 | PASS: works today |
| 5 | buy at the close on rebalance day | edge | 2017 | 2026 | +0.01 | +0.85 | -0.57 | +0.01 | +0.01 | 0.4810 | no |
| 6 | dividend month | edge | 2017 | 2026 | -0.42 | -0.21 | -0.62 | -0.89 | +0.73 | 0.2076 | no |
| 8 | dealer-positioning dial | dial | 2012 | 2026 | -0.05 | -0.06 | -0.06 | -0.07 | +0.83 | 0.4631 | no |
| 15 | activist filings | edge | 2016 | 2026 | -1.22 | +0.29 | -2.40 | -1.36 | -0.10 | 0.8723 | no |
| 27 | turn of the month | edge | 1993 | 2026 | +0.18 | +0.27 | +0.08 | +0.15 | +0.45 | 0.0798 | no |
| 28 | option expiry week | edge | 1993 | 2026 | -0.06 | +0.18 | -0.36 | -0.09 | +0.26 | 0.5489 | no |
| 29 | Fed and jobs days | edge | 2003 | 2026 | +0.32 | +0.58 | +0.04 | +0.24 | +0.49 | 0.0250 | PASS: not usable now |
| 31 | total insider buying | edge | 2008 | 2026 | -0.16 | -0.23 | -0.09 | -0.17 | +0.22 | 0.7665 | no |
| 32 | expected minus actual swings | edge | 1995 | 2026 | +0.15 | +0.15 | +0.15 | +0.14 | +0.53 | 0.1397 | no |
| 33 | off-exchange buying | edge | 2012 | 2026 | -0.01 | -0.04 | +0.01 | -0.03 | +0.60 | 0.5170 | no |
| 34 | bonds lead stocks | edge | 2002 | 2026 | -0.00 | +0.13 | -0.15 | -0.01 | +0.48 | 0.4970 | no |
| 36 | buyback blackout | edge | 1993 | 2026 | -0.02 | +0.24 | -0.33 | -0.03 | +0.47 | 0.4990 | no |
| 38 | volatility cap on picks | dial | 2017 | 2026 | +0.05 | -0.12 | +0.22 | +0.05 | +0.90 | 0.0010 | beat luck, failed a leg |
| 39 | late-evening crypto | edge | 2017 | 2021 | +1.87 | +1.37 | +2.68 | +1.87 | +2.20 | 0.0005 | PASS: not usable now |
| 42 | stablecoin supply | edge | 2018 | 2026 | +0.38 | +0.68 | -0.06 | +0.34 | +0.93 | 0.1238 | no |
| 43 | Coinbase price gap | edge | 2017 | 2026 | +0.61 | +0.77 | +0.40 | +0.56 | +0.95 | 0.0385 | close |
| 45 | weekend futures gap | edge | 2017 | 2026 | -0.30 | -0.21 | -0.51 | -0.37 | -0.35 | 0.7764 | no |
| 48 | weekly winners, big coins | edge | 2021 | 2026 | -0.28 | -0.17 | -0.42 | -0.46 | -0.08 | 0.5868 | no |
| 50 | Bitcoin protection price (substitute) | dial | 2021 | 2026 | -0.19 | -0.18 | -0.22 | -0.22 | +0.26 | 0.8762 | no |

### Batch 2 (28 signals; `scripts/signal_bench2.py`, log `logs/signal_bench2.txt`, rules frozen at ea91c5a)
| # | Signal | Kind | From | To | Score | 1st half | 2nd half | 2x costs | Own Sharpe | Luck | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 4 | winners around earnings (step aside after) | edge | 2017 | 2026 | +0.45 | +0.65 | +0.28 | +0.42 | +0.93 | 0.0545 | no |
| 12 | expected announcers | edge | 2017 | 2026 | +0.17 | -0.06 | +0.37 | -0.05 | +0.69 | 0.0285 | close |
| 19 | new-listing quiet period | edge | 2016 | 2026 | -0.83 | +0.62 | -1.79 | -0.90 | -0.66 | 0.9830 | no |
| 37 | Fed liquidity | edge | 2010 | 2026 | +0.28 | +0.40 | +0.19 | +0.26 | +0.80 | 0.1149 | no |
| 46 | funding clock | edge | 2020 | 2026 | -0.25 | -0.46 | +0.34 | -0.63 | -0.16 | 0.2228 | no |
| 51 | volatility-managed S&P | dial | 1994 | 2026 | -0.02 | -0.08 | +0.01 | -0.03 | +0.62 | 0.2997 | no |
| 52 | volatility-managed Bitcoin | dial | 2018 | 2026 | -0.16 | -0.26 | -0.06 | -0.18 | +0.65 | 0.7433 | no |
| 53 | Fed-cycle even weeks | edge | 2003 | 2026 | +0.22 | +0.57 | -0.17 | +0.17 | +0.63 | 0.1099 | no |
| 54 | day before a holiday | edge | 1993 | 2026 | +0.09 | +0.08 | +0.11 | +0.03 | +0.24 | 0.2218 | no |
| 55 | Treasury month-end, on a fund | edge | 2002 | 2026 | +0.55 | +0.57 | +0.53 | +0.50 | +0.65 | 0.0065 | PASS: works today |
| 56 | Bitcoin weekend -> Monday | edge | 2017 | 2026 | -0.84 | -0.54 | -1.22 | -1.06 | -0.00 | 0.9660 | no |
| 57 | oil leads stocks | edge | 2000 | 2026 | +0.12 | -0.00 | +0.26 | +0.11 | +0.39 | 0.2238 | no |
| 58 | copper / gold leads bonds | edge | 2002 | 2026 | +0.26 | +0.29 | +0.23 | +0.25 | +0.38 | 0.0889 | no |
| 59 | utilities-led defensive dial | dial | 1999 | 2026 | +0.03 | -0.01 | +0.09 | +0.02 | +0.56 | 0.1089 | no |
| 60 | gold / platinum | edge | 2006 | 2026 | -0.02 | -0.18 | +0.45 | -0.03 | +0.64 | 0.4845 | no |
| 61 | valuation dial (MVRV) | dial | 2017 | 2026 | -0.21 | -0.25 | -0.16 | -0.22 | +0.60 | 0.9580 | no |
| 62 | miner-stress dial | dial | 2017 | 2026 | +0.00 | +0.03 | -0.04 | -0.00 | +0.81 | 0.3556 | no |
| 63 | Korean premium dial | dial | 2018 | 2026 | -0.00 | +0.04 | -0.08 | -0.01 | +0.81 | 0.4246 | no |
| 64 | funding froth dial | dial | 2021 | 2026 | -0.07 | -0.09 | -0.05 | -0.08 | +0.44 | 0.7962 | no |
| 65 | funding carry with a switch | edge | 2020 | 2026 | +3.85 | +5.76 | +0.82 | +1.44 | +5.31 | 0.0005 | PASS: not usable now |
| 66 | hour-of-day persistence | edge | 2017 | 2026 | -0.37 | -0.56 | -0.09 | -0.37 | +0.07 | 0.8761 | no |
| 67 | new-listing sag | edge | 2021 | 2026 | +1.15 | +1.04 | +1.26 | +1.13 | +1.22 | 0.0020 | PASS: works today |
| 68 | weekly buying-pressure picker | edge | 2021 | 2026 | +0.09 | +0.36 | -0.22 | -0.06 | +0.10 | 0.2857 | no |
| 69 | overnight persistence, funds | edge | 2000 | 2026 | +1.13 | +2.03 | +0.42 | +1.13 | +0.99 | 0.0005 | PASS: not usable now |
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
| 113 | credit-spread dial | dial | 1993 | 2026 | +0.05 | +0.03 | +0.05 | +0.05 | +0.69 | 0.0165 | PASS: not usable now |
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
| 212 | winter half | edge | 1926 | 2026 | +0.20 | +0.11 | +0.29 | +0.20 | +0.61 | 0.0245 | PASS: not usable now |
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
| 240 | steep curve -> bonds | edge | 2002 | 2026 | +0.31 | +0.34 | +0.27 | +0.30 | +0.43 | 0.0165 | PASS: not usable now |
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
| 278 | alt-season switch | edge | 2017 | 2026 | +0.73 | +0.94 | +0.44 | +0.65 | +0.99 | 0.0155 | PASS: works today |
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
| 305 | down 3% in three days | edge | 2000 | 2026 | +0.34 | +0.49 | +0.15 | +0.32 | +0.39 | 0.0240 | PASS: works today |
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
| 340 | supertrend, coins | edge | 2017 | 2026 | +0.64 | +0.99 | +0.15 | +0.63 | +1.08 | 0.0195 | PASS: works today |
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

### Batch 6 (150 signals; `scripts/signal_bench6.py`, log `logs/signal_bench6.txt`, rules frozen at edf21e1)
| # | Signal | Kind | From | To | Score | 1st half | 2nd half | 2x costs | Own Sharpe | Luck | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 351 | two down days | edge | 2000 | 2026 | +0.58 | +0.59 | +0.58 | +0.51 | +0.69 | 0.0005 | PASS: works today |
| 352 | four down days | edge | 2000 | 2026 | +0.48 | +0.56 | +0.40 | +0.46 | +0.54 | 0.0020 | PASS: works today |
| 353 | close below yesterday's low | edge | 2000 | 2026 | +0.52 | +0.62 | +0.39 | +0.42 | +0.66 | 0.0015 | PASS: works today |
| 354 | close below the 3-day low | edge | 2000 | 2026 | +0.55 | +0.69 | +0.38 | +0.48 | +0.66 | 0.0015 | PASS: works today |
| 355 | gap down and fall | edge | 2000 | 2026 | +0.38 | +0.49 | +0.28 | +0.33 | +0.49 | 0.0125 | PASS: works today |
| 356 | gap down and recover | edge | 2000 | 2026 | -0.10 | -0.08 | -0.14 | -0.17 | +0.03 | 0.5647 | no |
| 357 | fall of 1.5% | edge | 2000 | 2026 | +0.40 | +0.48 | +0.30 | +0.35 | +0.47 | 0.0110 | PASS: works today |
| 358 | fall of 2.5% | edge | 2000 | 2026 | +0.32 | +0.41 | +0.21 | +0.30 | +0.36 | 0.0255 | PASS: works today |
| 359 | 5-day return in bottom tenth | edge | 2001 | 2026 | +0.32 | +0.37 | +0.27 | +0.30 | +0.40 | 0.0270 | close |
| 360 | 3% under the 10-day average | edge | 2000 | 2026 | +0.28 | +0.36 | +0.17 | +0.26 | +0.32 | 0.0450 | close |
| 361 | pullback in an uptrend | edge | 2001 | 2026 | +0.07 | +0.12 | +0.02 | +0.00 | +0.49 | 0.2269 | no |
| 362 | dip in a downtrend | edge | 2001 | 2026 | +0.34 | +0.44 | +0.21 | +0.32 | +0.43 | 0.0255 | PASS: works today |
| 363 | RSI(3) under 20 | edge | 2000 | 2026 | +0.73 | +0.68 | +0.79 | +0.69 | +0.79 | 0.0005 | PASS: works today |
| 364 | RSI(5) under 25 | edge | 2000 | 2026 | +0.71 | +0.74 | +0.68 | +0.68 | +0.76 | 0.0005 | PASS: works today |
| 365 | two-day RSI(2) under 35 | edge | 2000 | 2026 | +0.60 | +0.54 | +0.72 | +0.57 | +0.68 | 0.0005 | PASS: works today |
| 366 | Williams %R under -90 | edge | 2000 | 2026 | +0.74 | +0.95 | +0.49 | +0.70 | +0.80 | 0.0005 | PASS: works today |
| 367 | very weak close | edge | 2000 | 2026 | +0.68 | +0.81 | +0.52 | +0.61 | +0.77 | 0.0005 | PASS: works today |
| 368 | weak close two days running | edge | 2000 | 2026 | +0.64 | +0.84 | +0.40 | +0.60 | +0.72 | 0.0005 | PASS: works today |
| 369 | weak close on a wide down day | edge | 2000 | 2026 | +0.62 | +0.81 | +0.42 | +0.56 | +0.71 | 0.0005 | PASS: works today |
| 370 | 20-day closing low | edge | 2000 | 2026 | +0.50 | +0.47 | +0.54 | +0.46 | +0.56 | 0.0025 | PASS: works today |
| 371 | double seven | edge | 2001 | 2026 | +0.30 | +0.41 | +0.19 | +0.28 | +0.62 | 0.0385 | close |
| 372 | RSI(2) dip, out above 5-day avg | edge | 2000 | 2026 | +0.48 | +0.59 | +0.35 | +0.45 | +0.57 | 0.0020 | PASS: works today |
| 373 | RSI(2) dip, out above prior high | edge | 2000 | 2026 | +0.56 | +0.61 | +0.52 | +0.54 | +0.65 | 0.0005 | PASS: works today |
| 374 | weak close, out on first up close | edge | 2000 | 2026 | +0.87 | +0.93 | +0.80 | +0.78 | +0.91 | 0.0005 | PASS: works today |
| 375 | correction (10% under 1-year high) | edge | 2001 | 2026 | +0.18 | +0.09 | +0.31 | +0.17 | +0.32 | 0.1429 | no |
| 376 | 5% under the 10-day high | edge | 2000 | 2026 | +0.08 | +0.02 | +0.15 | +0.07 | +0.20 | 0.3223 | no |
| 377 | weak close, sectors | edge | 1999 | 2026 | +0.68 | +0.97 | +0.33 | +0.55 | +0.83 | 0.0005 | PASS: works today |
| 378 | three down days, sectors | edge | 1999 | 2026 | +0.43 | +0.55 | +0.28 | +0.37 | +0.57 | 0.0045 | PASS: works today |
| 379 | RSI(2) under 10, sectors | edge | 1999 | 2026 | +0.43 | +0.46 | +0.39 | +0.38 | +0.55 | 0.0050 | PASS: works today |
| 380 | under the lower band, sectors | edge | 1999 | 2026 | +0.38 | +0.27 | +0.49 | +0.35 | +0.45 | 0.0075 | PASS: works today |
| 381 | yesterday's worst sector | edge | 1999 | 2026 | +0.00 | +0.40 | -0.50 | -0.24 | +0.40 | 0.0740 | no |
| 382 | two worst sectors of 5 days | edge | 1999 | 2026 | +0.22 | +0.74 | -0.46 | +0.06 | +0.57 | 0.0185 | beat luck, failed a leg |
| 383 | sector fell, S&P rose | edge | 1999 | 2026 | -0.08 | -0.15 | -0.00 | -0.24 | +0.26 | 0.3568 | no |
| 384 | sector fell with the S&P | edge | 1999 | 2026 | +0.26 | +0.31 | +0.21 | +0.12 | +0.50 | 0.0125 | PASS: works today |
| 385 | weak close, foreign funds | edge | 2004 | 2026 | +0.97 | +1.14 | +0.76 | +0.87 | +1.01 | 0.0005 | PASS: works today |
| 386 | three down days, foreign funds | edge | 2004 | 2026 | +0.44 | +0.53 | +0.32 | +0.39 | +0.54 | 0.0120 | PASS: works today |
| 387 | RSI(2) under 10, foreign funds | edge | 2004 | 2026 | +0.60 | +0.68 | +0.53 | +0.56 | +0.67 | 0.0035 | PASS: works today |
| 388 | open under yesterday's low, foreign | edge | 2004 | 2026 | -0.26 | -0.39 | -0.07 | -0.50 | -0.01 | 0.4108 | no |
| 389 | down 3% in three days, foreign | edge | 2004 | 2026 | +0.39 | +0.57 | +0.11 | +0.37 | +0.44 | 0.0175 | PASS: works today |
| 390 | under the lower band, foreign | edge | 2004 | 2026 | +0.41 | +0.36 | +0.47 | +0.38 | +0.46 | 0.0170 | PASS: works today |
| 391 | weak close, large stocks | edge | 2004 | 2026 | +0.28 | +0.59 | -0.08 | -0.34 | +0.70 | 0.0005 | beat luck, failed a leg |
| 392 | three down days, large stocks | edge | 2004 | 2026 | +0.46 | +0.39 | +0.55 | +0.16 | +0.75 | 0.0005 | PASS: works today |
| 393 | RSI(2) under 10, large stocks | edge | 2004 | 2026 | +0.29 | +0.29 | +0.30 | +0.02 | +0.59 | 0.0005 | PASS: works today |
| 394 | fall of 3%, large stocks | edge | 2004 | 2026 | +0.27 | +0.40 | +0.12 | +0.14 | +0.37 | 0.0025 | PASS: works today |
| 395 | under the lower band, large stocks | edge | 2004 | 2026 | +0.43 | +0.43 | +0.44 | +0.31 | +0.57 | 0.0005 | PASS: works today |
| 396 | pullback in an uptrend, stocks | edge | 2005 | 2026 | -0.39 | -0.30 | -0.49 | -0.80 | +0.49 | 0.4098 | no |
| 397 | down 5% in a week, stocks | edge | 2004 | 2026 | +0.27 | +0.38 | +0.14 | +0.21 | +0.51 | 0.0285 | close |
| 398 | stock fell, S&P rose | edge | 2004 | 2026 | -0.81 | -0.92 | -0.69 | -1.52 | -0.14 | 0.6487 | no |
| 399 | weak close, 8 coins | edge | 2020 | 2026 | -0.20 | +0.07 | -0.73 | -0.56 | +0.21 | 0.3063 | no |
| 400 | three down days, 8 coins | edge | 2020 | 2026 | +0.40 | +0.40 | +0.47 | +0.24 | +0.63 | 0.0565 | no |
| 401 | fall of 8%, 8 coins | edge | 2020 | 2026 | +0.75 | +1.03 | +0.28 | +0.68 | +0.81 | 0.0085 | PASS: not usable now |
| 402 | down 15% in three days, coins | edge | 2020 | 2026 | +0.48 | +0.47 | +0.69 | +0.44 | +0.60 | 0.1029 | no |
| 403 | RSI(2) dip in an uptrend, coins | edge | 2020 | 2026 | +0.55 | +0.83 | -0.16 | +0.50 | +0.63 | 0.0205 | beat luck, failed a leg |
| 404 | weak close above the cloud, coins | edge | 2020 | 2026 | +0.31 | +0.53 | -0.18 | +0.16 | +0.46 | 0.0555 | no |
| 405 | coin fell, Bitcoin rose | edge | 2020 | 2026 | -0.96 | -0.90 | -1.05 | -1.35 | -0.41 | 0.9035 | no |
| 406 | 20% under the 20-day high, coins | edge | 2020 | 2026 | +0.34 | +0.51 | +0.07 | +0.31 | +0.69 | 0.2619 | no |
| 407 | above the 50-day average, BTC ETH | edge | 2017 | 2026 | +0.97 | +1.04 | +0.91 | +0.94 | +1.33 | 0.0005 | PASS: works today |
| 408 | above the 100-day average, BTC ETH | edge | 2017 | 2026 | +0.70 | +0.96 | +0.36 | +0.68 | +1.03 | 0.0140 | PASS: works today |
| 409 | 10-day above 30-day, BTC ETH | edge | 2017 | 2026 | +0.82 | +1.17 | +0.33 | +0.80 | +1.20 | 0.0005 | PASS: works today |
| 410 | 20-day above 50-day, BTC ETH | edge | 2017 | 2026 | +0.68 | +1.01 | +0.25 | +0.67 | +1.04 | 0.0055 | PASS: works today |
| 411 | above 30 days ago, BTC ETH | edge | 2017 | 2026 | +0.88 | +0.99 | +0.75 | +0.83 | +1.24 | 0.0005 | PASS: works today |
| 412 | above 90 days ago, BTC ETH | edge | 2017 | 2026 | +0.45 | +0.57 | +0.31 | +0.43 | +0.86 | 0.0450 | close |
| 413 | 20-day average rising, BTC ETH | edge | 2017 | 2026 | +0.67 | +1.14 | +0.01 | +0.65 | +1.09 | 0.0065 | PASS: works today |
| 414 | Heikin-Ashi up, BTC ETH | edge | 2017 | 2026 | +0.29 | +0.33 | +0.23 | +0.16 | +0.85 | 0.0875 | no |
| 415 | Kaufman average rising, BTC ETH | edge | 2017 | 2026 | +0.42 | +0.69 | +0.03 | +0.34 | +0.96 | 0.0580 | no |
| 416 | Hull average rising, BTC ETH | edge | 2017 | 2026 | +0.45 | +0.74 | +0.04 | +0.39 | +0.97 | 0.0595 | no |
| 417 | 20-day slope up, BTC ETH | edge | 2017 | 2026 | +0.75 | +1.37 | -0.14 | +0.72 | +1.15 | 0.0060 | beat luck, failed a leg |
| 418 | above the cloud, not overheated | edge | 2017 | 2026 | +0.73 | +0.99 | +0.37 | +0.70 | +1.10 | 0.0035 | PASS: works today |
| 419 | conversion above base line, BTC ETH | edge | 2017 | 2026 | +0.79 | +1.18 | +0.25 | +0.77 | +1.17 | 0.0055 | PASS: works today |
| 420 | above the 10-week average, BTC ETH | edge | 2017 | 2026 | +0.54 | +0.95 | -0.02 | +0.53 | +0.94 | 0.0185 | beat luck, failed a leg |
| 421 | above the cloud, 8 coins | edge | 2020 | 2026 | +1.08 | +1.28 | +0.85 | +1.04 | +1.40 | 0.0010 | PASS: works today |
| 422 | above the 20-day average, 8 coins | edge | 2020 | 2026 | +0.63 | +0.81 | +0.38 | +0.49 | +1.31 | 0.0335 | close |
| 423 | supertrend, 8 coins | edge | 2020 | 2026 | +0.75 | +1.14 | +0.17 | +0.73 | +1.21 | 0.0355 | close |
| 424 | MACD, 8 coins | edge | 2020 | 2026 | +0.28 | +0.52 | -0.06 | +0.20 | +1.17 | 0.1749 | no |
| 425 | above the 50-day average, 8 coins | edge | 2020 | 2026 | +1.01 | +1.30 | +0.63 | +0.94 | +1.42 | 0.0030 | PASS: works today |
| 426 | above 30 days ago, 8 coins | edge | 2020 | 2026 | +1.03 | +1.59 | +0.27 | +0.93 | +1.41 | 0.0015 | PASS: works today |
| 427 | coins while Bitcoin is above its cloud | edge | 2020 | 2026 | +1.21 | +1.56 | +0.76 | +1.17 | +1.58 | 0.0020 | PASS: works today |
| 428 | 3 strongest of 8 coins | edge | 2020 | 2026 | +0.13 | +0.28 | -0.13 | -0.09 | +1.04 | 0.1404 | no |
| 429 | MACD, index funds | edge | 2000 | 2026 | -0.01 | -0.01 | -0.01 | -0.04 | +0.43 | 0.4908 | no |
| 430 | supertrend, index funds | edge | 2000 | 2026 | -0.06 | +0.16 | -0.33 | -0.06 | +0.53 | 0.6017 | no |
| 431 | above the cloud, index funds | edge | 2000 | 2026 | -0.18 | -0.00 | -0.42 | -0.19 | +0.45 | 0.8106 | no |
| 432 | 10-day above 30-day, index funds | edge | 2000 | 2026 | -0.08 | +0.03 | -0.22 | -0.09 | +0.49 | 0.6432 | no |
| 433 | above 12 months ago, index funds | edge | 2001 | 2026 | -0.02 | +0.14 | -0.29 | -0.03 | +0.66 | 0.4918 | no |
| 434 | above 3 months ago, index funds | edge | 2000 | 2026 | -0.20 | -0.10 | -0.34 | -0.21 | +0.42 | 0.8591 | no |
| 435 | recent 50-day high, index funds | edge | 2000 | 2026 | -0.02 | +0.07 | -0.14 | -0.03 | +0.53 | 0.5207 | no |
| 436 | Heikin-Ashi up, index funds | edge | 2000 | 2026 | -0.46 | -0.66 | -0.22 | -0.53 | +0.12 | 0.9795 | no |
| 437 | 20-day average rising, index funds | edge | 2000 | 2026 | -0.03 | +0.09 | -0.19 | -0.04 | +0.55 | 0.5232 | no |
| 438 | calm uptrend, index funds | edge | 2001 | 2026 | -0.23 | +0.02 | -0.54 | -0.25 | +0.38 | 0.9035 | no |
| 439 | above 12 months ago, 24 funds | edge | 2008 | 2026 | -0.13 | -0.07 | -0.23 | -0.14 | +0.69 | 0.5877 | no |
| 440 | above 3 months ago, 24 funds | edge | 2007 | 2026 | -0.13 | +0.05 | -0.38 | -0.15 | +0.64 | 0.6007 | no |
| 441 | 10-day above 30-day, 24 funds | edge | 2007 | 2026 | -0.03 | +0.03 | -0.12 | -0.05 | +0.66 | 0.4923 | no |
| 442 | above the 100-day average, 24 funds | edge | 2007 | 2026 | -0.08 | +0.05 | -0.27 | -0.10 | +0.73 | 0.5362 | no |
| 443 | Heikin-Ashi up, 24 funds | edge | 2007 | 2026 | -0.33 | -0.59 | -0.01 | -0.47 | +0.36 | 0.7471 | no |
| 444 | Kaufman average rising, 24 funds | edge | 2007 | 2026 | -0.37 | -0.64 | -0.03 | -0.44 | +0.38 | 0.8716 | no |
| 445 | 60-day slope up, 24 funds | edge | 2007 | 2026 | -0.16 | -0.05 | -0.33 | -0.17 | +0.58 | 0.6982 | no |
| 446 | recent 6-month high, 24 funds | edge | 2007 | 2026 | -0.11 | +0.05 | -0.35 | -0.12 | +0.54 | 0.6202 | no |
| 447 | above the 50-day average, sectors | edge | 1999 | 2026 | -0.34 | -0.32 | -0.37 | -0.36 | +0.41 | 0.9645 | no |
| 448 | MACD, sectors | edge | 1999 | 2026 | -0.15 | -0.38 | +0.13 | -0.17 | +0.43 | 0.7606 | no |
| 449 | sector beat the S&P over 20 days | edge | 1999 | 2026 | -0.20 | -0.42 | +0.06 | -0.28 | +0.49 | 0.7411 | no |
| 450 | sector / S&P at a 50-day high | edge | 1999 | 2026 | -0.33 | -0.39 | -0.27 | -0.36 | +0.20 | 0.9550 | no |
| 451 | above the cloud, foreign funds | edge | 2005 | 2026 | -0.12 | +0.01 | -0.34 | -0.14 | +0.40 | 0.6517 | no |
| 452 | above the 50-day average, foreign | edge | 2004 | 2026 | -0.11 | -0.03 | -0.25 | -0.13 | +0.41 | 0.6427 | no |
| 453 | above 12 months ago, foreign funds | edge | 2005 | 2026 | -0.10 | -0.08 | -0.15 | -0.11 | +0.40 | 0.5227 | no |
| 454 | MACD, foreign funds | edge | 2004 | 2026 | -0.18 | -0.29 | -0.04 | -0.21 | +0.26 | 0.7996 | no |
| 455 | above the cloud, large stocks | edge | 2004 | 2026 | -0.43 | -0.36 | -0.50 | -0.51 | +0.80 | 0.9420 | no |
| 456 | above the 50-day average, stocks | edge | 2004 | 2026 | -0.31 | -0.30 | -0.31 | -0.41 | +0.92 | 0.7486 | no |
| 457 | above 12 months ago, large stocks | edge | 2005 | 2026 | -0.44 | -0.38 | -0.59 | -0.47 | +0.87 | 0.9735 | no |
| 458 | recent 50-day high, large stocks | edge | 2004 | 2026 | -0.19 | -0.00 | -0.40 | -0.26 | +0.84 | 0.6927 | no |
| 459 | hammer after a fall | edge | 2000 | 2026 | -0.30 | -0.33 | -0.26 | -0.33 | -0.21 | 0.8911 | no |
| 460 | shooting star: out | edge | 2000 | 2026 | -0.39 | -0.95 | +0.24 | -0.45 | +0.48 | 0.9660 | no |
| 461 | bullish engulfing | edge | 2000 | 2026 | -0.09 | +0.21 | -0.52 | -0.15 | +0.03 | 0.5397 | no |
| 462 | bearish engulfing: out | edge | 2000 | 2026 | -0.43 | -0.47 | -0.40 | -0.47 | +0.38 | 0.9910 | no |
| 463 | doji after three down days | edge | 2000 | 2026 | -0.00 | -0.02 | +0.02 | -0.03 | +0.06 | 0.4293 | no |
| 464 | morning star | edge | 2000 | 2026 | -0.27 | -0.27 | -0.27 | -0.30 | -0.21 | 0.8946 | no |
| 465 | piercing line | edge | 2000 | 2026 | -0.07 | -0.11 | -0.01 | -0.11 | +0.03 | 0.5332 | no |
| 466 | three white soldiers | edge | 2000 | 2026 | -0.14 | -0.10 | -0.18 | -0.17 | +0.13 | 0.7251 | no |
| 467 | three black crows, bought | edge | 2000 | 2026 | +0.25 | +0.34 | +0.13 | +0.23 | +0.34 | 0.0755 | no |
| 468 | inside day | edge | 2000 | 2026 | -0.02 | -0.11 | +0.09 | -0.14 | +0.20 | 0.3258 | no |
| 469 | inside day after a down day | edge | 2000 | 2026 | +0.13 | +0.21 | +0.03 | +0.05 | +0.28 | 0.1514 | no |
| 470 | outside day down | edge | 2000 | 2026 | +0.26 | +0.42 | +0.07 | +0.17 | +0.43 | 0.0400 | close |
| 471 | key reversal up | edge | 2000 | 2026 | -0.25 | -0.25 | -0.25 | -0.28 | -0.16 | 0.8321 | no |
| 472 | swing low confirmed | edge | 2000 | 2026 | -0.39 | -0.74 | +0.09 | -0.46 | +0.17 | 0.9530 | no |
| 473 | narrowest day of 4 | edge | 2000 | 2026 | -0.02 | -0.10 | +0.08 | -0.16 | +0.30 | 0.2429 | no |
| 474 | two inside days | edge | 2000 | 2026 | -0.23 | -0.43 | +0.10 | -0.26 | -0.17 | 0.8446 | no |
| 475 | gap up that holds | edge | 2000 | 2026 | -0.64 | -0.60 | -0.68 | -0.75 | -0.34 | 0.9980 | no |
| 476 | gap down that fills | edge | 2000 | 2026 | -0.18 | -0.17 | -0.21 | -0.25 | -0.04 | 0.7171 | no |
| 477 | close above yesterday's high | edge | 2000 | 2026 | -0.64 | -0.69 | -0.58 | -0.76 | -0.17 | 0.9950 | no |
| 478 | close above the 3-day high | edge | 2000 | 2026 | -0.40 | -0.49 | -0.30 | -0.51 | -0.01 | 0.9485 | no |
| 479 | three-bar reversal | edge | 2000 | 2026 | -0.41 | -0.37 | -0.49 | -0.48 | -0.22 | 0.9570 | no |
| 480 | strong close | edge | 2000 | 2026 | -0.67 | -0.88 | -0.43 | -0.80 | -0.22 | 0.9980 | no |
| 481 | hammer, 24 funds | edge | 2007 | 2026 | -0.48 | -0.47 | -0.49 | -0.55 | -0.35 | 0.9365 | no |
| 482 | bullish engulfing, 24 funds | edge | 2007 | 2026 | -0.41 | -0.06 | -0.85 | -0.54 | -0.20 | 0.8921 | no |
| 483 | inside day, 24 funds | edge | 2007 | 2026 | +0.28 | +0.40 | +0.11 | +0.03 | +0.56 | 0.0100 | PASS: not real |
| 484 | narrowest day of 4, 24 funds | edge | 2007 | 2026 | -0.34 | -0.38 | -0.29 | -0.63 | +0.19 | 0.4823 | no |
| 485 | close above the 3-day high, 24 funds | edge | 2007 | 2026 | -0.78 | -0.95 | -0.58 | -1.00 | -0.24 | 0.9935 | no |
| 486 | key reversal up, 24 funds | edge | 2007 | 2026 | -0.34 | -0.32 | -0.44 | -0.41 | -0.21 | 0.8401 | no |
| 487 | gap down that fills, 24 funds | edge | 2007 | 2026 | -0.26 | -0.22 | -0.34 | -0.42 | -0.03 | 0.6437 | no |
| 488 | strong close, 24 funds | edge | 2007 | 2026 | -0.98 | -1.08 | -0.88 | -1.23 | -0.37 | 0.9985 | no |
| 489 | hammer, BTC ETH | edge | 2017 | 2026 | -0.00 | +0.30 | -0.53 | -0.07 | +0.10 | 0.3818 | no |
| 490 | bullish engulfing, BTC ETH | edge | 2017 | 2026 | -0.18 | +0.35 | -0.97 | -0.38 | +0.12 | 0.4943 | no |
| 491 | inside day, BTC ETH | edge | 2017 | 2026 | -0.10 | -0.23 | +0.11 | -0.35 | +0.30 | 0.3173 | no |
| 492 | narrowest day of 4, BTC ETH | edge | 2017 | 2026 | -0.22 | -0.36 | -0.01 | -0.47 | +0.26 | 0.4673 | no |
| 493 | close above the 3-day high, BTC ETH | edge | 2017 | 2026 | +0.07 | +0.21 | -0.13 | -0.10 | +0.43 | 0.2219 | no |
| 494 | key reversal up, BTC ETH | edge | 2017 | 2026 | -1.13 | -1.12 | -1.24 | -1.20 | -0.98 | 1.0000 | no |
| 495 | strong close, BTC ETH | edge | 2017 | 2026 | -0.33 | -0.09 | -0.73 | -0.57 | +0.11 | 0.6127 | no |
| 496 | three up closes, BTC ETH | edge | 2017 | 2026 | +0.63 | +0.74 | +0.51 | +0.52 | +0.93 | 0.0085 | PASS: works today |
| 497 | weak weekly close, index funds | edge | 2000 | 2026 | +0.18 | +0.06 | +0.31 | +0.16 | +0.37 | 0.1319 | no |
| 498 | three down weeks, index funds | edge | 2000 | 2026 | +0.06 | -0.04 | +0.23 | +0.05 | +0.17 | 0.3883 | no |
| 499 | strong weekly close, BTC ETH | edge | 2017 | 2026 | +0.23 | +0.30 | +0.13 | +0.19 | +0.66 | 0.1974 | no |
| 500 | inside week, index funds | edge | 2000 | 2026 | -0.03 | -0.21 | +0.17 | -0.05 | +0.13 | 0.5212 | no |

### Batch 7 (100 signals; `scripts/signal_bench7.py`, log `logs/signal_bench7.txt`, rules frozen at d8665f8)
| # | Signal | Kind | From | To | Score | 1st half | 2nd half | 2x costs | Own Sharpe | Luck | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 501 | weak at 15:30 -> last half hour | edge | 2016 | 2026 | -0.77 | -0.63 | -1.00 | -1.15 | -0.68 | 0.5142 | no |
| 502 | weak close -> overnight | edge | 2016 | 2026 | +0.77 | +0.89 | +0.64 | +0.59 | +0.80 | 0.0365 | close |
| 503 | weak close -> next first hour | edge | 2016 | 2026 | -0.44 | -0.46 | -0.43 | -0.72 | -0.31 | 0.5672 | no |
| 504 | weak close -> next day after 10:30 | edge | 2016 | 2026 | +0.14 | +0.10 | +0.19 | -0.03 | +0.52 | 0.0010 | beat luck, failed a leg |
| 505 | three down days -> overnight | edge | 2016 | 2026 | +0.71 | +0.58 | +0.82 | +0.58 | +0.73 | 0.0355 | close |
| 506 | three down days -> next open to close | edge | 2016 | 2026 | +0.22 | -0.13 | +0.52 | +0.12 | +0.48 | 0.0100 | beat luck, failed a leg |
| 507 | weak close -> overnight + first hour | edge | 2016 | 2026 | +0.57 | +0.66 | +0.47 | +0.42 | +0.65 | 0.0985 | no |
| 508 | down day -> overnight | edge | 2016 | 2026 | +0.47 | +0.53 | +0.41 | +0.19 | +0.52 | 0.3278 | no |
| 509 | down 1% at noon -> to the close | edge | 2016 | 2026 | -0.62 | -1.02 | -0.08 | -0.73 | -0.39 | 0.6177 | no |
| 510 | down 1% at 14:00 -> to the close | edge | 2016 | 2026 | -0.56 | -0.72 | -0.35 | -0.72 | -0.41 | 0.5432 | no |
| 511 | down 1% at 15:00 -> last hour | edge | 2016 | 2026 | -0.64 | -0.84 | -0.36 | -0.83 | -0.55 | 0.4948 | no |
| 512 | first hour down 0.5% -> rest of day | edge | 2016 | 2026 | -0.51 | -0.49 | -0.53 | -0.64 | -0.16 | 0.3883 | no |
| 513 | gap down, first bar down -> rest | edge | 2016 | 2026 | -0.50 | -0.82 | -0.22 | -0.60 | -0.23 | 0.5892 | no |
| 514 | gap down, first bar up -> rest | edge | 2016 | 2026 | -0.01 | -0.37 | +0.39 | -0.09 | +0.21 | 0.0760 | no |
| 515 | a bar falls 0.4% -> next 2 bars | edge | 2016 | 2026 | -0.93 | -0.91 | -0.98 | -1.31 | -0.67 | 0.3023 | no |
| 516 | three falling bars -> next bar | edge | 2016 | 2026 | -1.13 | -0.82 | -1.47 | -2.01 | -0.76 | 0.2534 | no |
| 517 | 30-minute RSI(6) under 15 -> next 2 bars | edge | 2016 | 2026 | -0.30 | -0.08 | -0.54 | -0.56 | -0.09 | 0.1884 | no |
| 518 | under the 30-minute lower band -> next 2 | edge | 2016 | 2026 | -0.83 | -1.10 | -0.53 | -1.24 | -0.52 | 0.5517 | no |
| 519 | 0.5% under average price at 14:00 | edge | 2016 | 2026 | -0.08 | +0.17 | -0.45 | -0.20 | +0.02 | 0.1414 | no |
| 520 | day's low in the 15:00 bar -> to next open | edge | 2016 | 2026 | -0.39 | -0.71 | +0.03 | -0.51 | -0.33 | 0.9745 | no |
| 521 | morning reversal -> noon to close | edge | 2016 | 2026 | -0.98 | -1.31 | -0.62 | -1.36 | -0.28 | 0.3768 | no |
| 522 | afternoon washout -> to the close | edge | 2016 | 2026 | -0.13 | +0.14 | -0.64 | -0.22 | -0.05 | 0.3253 | no |
| 523 | first hour up 0.5% -> rest of day | edge | 2016 | 2026 | -0.13 | -0.42 | +0.19 | -0.26 | +0.18 | 0.0410 | no |
| 524 | 0.3% above average price at 14:00 | edge | 2016 | 2026 | -0.06 | -0.16 | +0.06 | -0.31 | +0.16 | 0.0135 | no |
| 525 | day's high in the 15:00 bar -> last half hour | edge | 2016 | 2026 | -0.51 | -0.37 | -0.68 | -1.03 | -0.39 | 0.2234 | no |
| 526 | three rising bars -> next bar | edge | 2016 | 2026 | -1.49 | -1.85 | -1.15 | -2.58 | -1.04 | 0.6027 | no |
| 527 | gap up 0.5% -> first hour | edge | 2016 | 2026 | -0.15 | -0.08 | -0.23 | -0.43 | -0.02 | 0.1659 | no |
| 528 | up 1% at noon -> to the close | edge | 2016 | 2026 | -0.10 | +0.10 | -0.35 | -0.27 | +0.21 | 0.0385 | no |
| 529 | afternoon thrust -> to the close | edge | 2016 | 2026 | +0.42 | +0.68 | +0.22 | +0.35 | +0.48 | 0.0105 | beat luck, failed a leg |
| 530 | a bar rises 0.4% -> next 2 bars | edge | 2016 | 2026 | -0.23 | -0.35 | -0.09 | -0.58 | -0.04 | 0.0005 | no |
| 531 | first half hour | edge | 2016 | 2026 | -0.78 | -0.87 | -0.68 | -1.77 | -0.53 | 0.1839 | no |
| 532 | 12:00-13:00 | edge | 2016 | 2026 | -1.48 | -1.15 | -1.83 | -2.55 | -1.01 | 0.9870 | no |
| 533 | last hour | edge | 2016 | 2026 | -1.57 | -1.59 | -1.55 | -2.44 | -1.11 | 0.9925 | no |
| 534 | last half hour | edge | 2016 | 2026 | -1.56 | -1.48 | -1.72 | -2.61 | -1.27 | 0.9530 | no |
| 535 | 10:00-11:00 | edge | 2016 | 2026 | -1.55 | -1.55 | -1.55 | -2.40 | -1.10 | 0.9940 | no |
| 536 | up day -> overnight | edge | 2016 | 2026 | +0.30 | +0.61 | -0.11 | -0.07 | +0.36 | 0.7226 | no |
| 537 | strong close -> next first hour | edge | 2016 | 2026 | -0.66 | -0.70 | -0.62 | -1.09 | -0.45 | 0.7751 | no |
| 538 | last bar up 0.3% -> overnight | edge | 2016 | 2026 | -0.38 | -0.66 | +0.18 | -0.44 | -0.37 | 0.9735 | no |
| 539 | last bar down 0.3% -> overnight | edge | 2016 | 2026 | +0.88 | +1.13 | +0.60 | +0.79 | +0.90 | 0.0140 | PASS: works today |
| 540 | above average price, down day -> overnight | edge | 2016 | 2026 | -0.09 | +0.06 | -0.26 | -0.26 | -0.05 | 0.8701 | no |
| 541 | under average price, up day -> overnight | edge | 2016 | 2026 | +1.13 | +1.54 | +0.68 | +0.86 | +1.17 | 0.0005 | PASS: works today |
| 542 | heavy first bar that falls -> rest | edge | 2016 | 2026 | -0.31 | -0.25 | -0.40 | -0.38 | -0.10 | 0.3393 | no |
| 543 | heavy first bar that rises -> rest | edge | 2016 | 2026 | -0.16 | -0.76 | +0.30 | -0.23 | +0.04 | 0.2164 | no |
| 544 | heavy last bar, down day -> overnight | edge | 2016 | 2026 | -0.00 | -0.00 | +0.00 | -0.08 | +0.02 | 0.7356 | no |
| 545 | 2x-volume bar that falls -> next 2 | edge | 2016 | 2026 | -0.82 | -0.91 | -0.73 | -1.17 | -0.60 | 0.4658 | no |
| 546 | 2x-volume bar that rises -> next 2 | edge | 2016 | 2026 | -0.66 | -0.95 | -0.40 | -0.99 | -0.47 | 0.2519 | no |
| 547 | quiet morning -> noon to close | edge | 2016 | 2026 | -0.80 | -1.25 | -0.38 | -1.11 | -0.26 | 0.5342 | no |
| 548 | quiet first hour -> rest of day | edge | 2016 | 2026 | -0.21 | -0.36 | -0.07 | -0.39 | +0.25 | 0.1819 | no |
| 549 | wild first hour, upper half -> rest | edge | 2016 | 2026 | -0.18 | -0.45 | +0.28 | -0.25 | +0.00 | 0.2499 | no |
| 550 | wild first hour, lower half -> rest | edge | 2016 | 2026 | -0.16 | +0.11 | -0.50 | -0.25 | +0.07 | 0.1979 | no |
| 551 | after the narrowest day of 7 -> open to close | edge | 2016 | 2026 | -0.48 | -0.27 | -0.68 | -0.68 | +0.12 | 0.3188 | no |
| 552 | weakest fund at noon -> to the close | edge | 2016 | 2026 | -1.33 | -1.66 | -0.98 | -1.79 | -0.47 | 0.6087 | no |
| 553 | strongest fund at noon -> to the close | edge | 2016 | 2026 | -1.26 | -1.51 | -1.00 | -1.73 | -0.39 | 0.2894 | no |
| 554 | bonds up, fund down at noon -> to close | edge | 2016 | 2026 | -0.52 | -0.98 | +0.04 | -0.75 | -0.08 | 0.2049 | no |
| 555 | bonds down, fund down at noon -> to close | edge | 2016 | 2026 | -0.89 | -0.90 | -0.89 | -1.12 | -0.46 | 0.7296 | no |
| 556 | down 4% over 6 hours -> next 6 | edge | 2017 | 2026 | +0.09 | +0.25 | -0.32 | -0.08 | +0.18 | 0.0860 | no |
| 557 | hourly RSI(14) under 25, out above 50 | edge | 2017 | 2026 | -0.55 | -0.41 | -0.86 | -0.67 | -0.32 | 0.8996 | no |
| 558 | under the 20-hour lower band -> next 4 | edge | 2017 | 2026 | -0.90 | -0.69 | -1.32 | -1.62 | -0.55 | 0.6112 | no |
| 559 | 24-hour return in bottom tenth -> next 12 | edge | 2017 | 2026 | +0.11 | +0.31 | -0.20 | -0.08 | +0.37 | 0.1189 | no |
| 560 | 72-hour low -> next 6 | edge | 2017 | 2026 | -0.87 | -0.69 | -1.27 | -1.22 | -0.56 | 0.9005 | no |
| 561 | 3% under the 24-hour average price -> next 6 | edge | 2017 | 2026 | -0.21 | -0.34 | +0.03 | -0.38 | -0.07 | 0.3673 | no |
| 562 | three falling hours -> next hour | edge | 2017 | 2026 | -0.72 | +0.26 | -2.58 | -2.80 | -0.45 | 0.0005 | no |
| 563 | capitulation hour -> next 4 | edge | 2017 | 2026 | +0.04 | +0.38 | -0.56 | -0.24 | +0.12 | 0.0510 | no |
| 564 | sellers in control -> next 6 | edge | 2017 | 2026 | -1.20 | -0.83 | -1.81 | -1.98 | -0.52 | 0.8851 | no |
| 565 | 1.5% down hour in an uptrend -> next 4 | edge | 2017 | 2026 | +0.06 | +0.44 | -1.10 | -0.30 | +0.16 | 0.0355 | close |
| 566 | above the 50-hour average | edge | 2017 | 2026 | -0.45 | -0.14 | -0.99 | -1.37 | +0.30 | 0.0445 | no |
| 567 | above the 200-hour average | edge | 2017 | 2026 | +0.25 | +0.69 | -0.44 | -0.16 | +0.84 | 0.0155 | beat luck, failed a leg |
| 568 | 20-hour above 100-hour average | edge | 2017 | 2026 | +0.70 | +1.11 | +0.07 | +0.53 | +1.16 | 0.0015 | PASS: works today |
| 569 | above 24 hours ago | edge | 2017 | 2026 | -0.88 | -0.21 | -2.04 | -2.12 | -0.03 | 0.1084 | no |
| 570 | above 72 hours ago | edge | 2017 | 2026 | +0.29 | +0.63 | -0.25 | -0.37 | +0.86 | 0.0005 | beat luck, failed a leg |
| 571 | above 168 hours ago | edge | 2017 | 2026 | +0.54 | +1.04 | -0.22 | +0.13 | +1.05 | 0.0060 | beat luck, failed a leg |
| 572 | hourly MACD | edge | 2017 | 2026 | -0.18 | +0.18 | -0.78 | -1.13 | +0.46 | 0.0090 | no |
| 573 | above the 24-hour average price | edge | 2017 | 2026 | -0.78 | -0.67 | -1.01 | -2.21 | +0.04 | 0.0185 | no |
| 574 | Kaufman average rising, hourly | edge | 2017 | 2026 | -2.52 | -2.91 | -2.08 | -4.36 | -1.26 | 0.9630 | no |
| 575 | above the 50-day and 50-hour averages | edge | 2017 | 2026 | +0.34 | +0.61 | -0.07 | -0.31 | +0.81 | 0.0065 | beat luck, failed a leg |
| 576 | 2% up hour -> next 3 | edge | 2017 | 2026 | -0.25 | -0.25 | -0.33 | -0.68 | -0.15 | 0.0375 | no |
| 577 | up 3% over 6 hours -> next 6 | edge | 2017 | 2026 | +0.03 | +0.02 | +0.04 | -0.33 | +0.22 | 0.0535 | no |
| 578 | buyers in control -> next 6 | edge | 2017 | 2026 | -0.46 | -0.21 | -0.98 | -1.19 | +0.05 | 0.1634 | no |
| 579 | 3x-volume up hour -> next 3 | edge | 2017 | 2026 | -0.07 | -0.09 | -0.05 | -0.59 | +0.05 | 0.0240 | no |
| 580 | 24-hour return in top tenth -> next 12 | edge | 2017 | 2026 | -0.04 | +0.21 | -0.45 | -0.29 | +0.32 | 0.2374 | no |
| 581 | US hours only | edge | 2017 | 2026 | -1.04 | -0.52 | -1.87 | -2.03 | -0.41 | 0.2704 | no |
| 582 | Asian hours only | edge | 2017 | 2026 | -1.62 | -1.69 | -1.65 | -2.69 | -0.90 | 0.8976 | no |
| 583 | European hours only | edge | 2017 | 2026 | -1.29 | -1.32 | -1.38 | -2.53 | -0.79 | 0.4068 | no |
| 584 | US session up -> next Asian session | edge | 2017 | 2026 | -0.63 | -0.38 | -1.14 | -1.41 | -0.21 | 0.0145 | no |
| 585 | Asian session down -> European session | edge | 2017 | 2026 | -1.08 | -1.33 | -0.74 | -1.87 | -0.77 | 0.7851 | no |
| 586 | European session up -> US session | edge | 2017 | 2026 | -0.52 | -0.43 | -0.67 | -1.20 | -0.15 | 0.2269 | no |
| 587 | weekend up -> Monday | edge | 2017 | 2026 | +0.33 | +0.02 | +0.85 | +0.18 | +0.55 | 0.1954 | no |
| 588 | weekend down -> Monday | edge | 2017 | 2026 | -0.06 | +0.16 | -0.35 | -0.18 | +0.12 | 0.7751 | no |
| 589 | uptrend and hourly RSI under 30 -> next 24 | edge | 2017 | 2026 | -0.22 | -0.24 | -0.21 | -0.33 | +0.01 | 0.6092 | no |
| 590 | downtrend and hourly RSI under 30 -> next 24 | edge | 2017 | 2026 | -0.41 | -0.28 | -0.65 | -0.53 | -0.11 | 0.8096 | no |
| 591 | uptrend and down 3% in 24 hours -> next 24 | edge | 2017 | 2026 | +0.27 | +0.44 | -0.04 | +0.16 | +0.50 | 0.0855 | no |
| 592 | stronger of Bitcoin and Ether, daily | edge | 2017 | 2026 | -0.02 | +0.63 | -1.13 | -0.74 | +0.72 | 0.0180 | no |
| 593 | weakest of 8 coins, daily | edge | 2020 | 2026 | -1.62 | -0.98 | -3.35 | -2.51 | -0.22 | 0.9160 | no |
| 594 | two strongest of 8 coins, daily | edge | 2020 | 2026 | -0.30 | -0.24 | -0.44 | -1.40 | +0.70 | 0.0065 | no |
| 595 | above the 200-hour average, 8 coins | edge | 2020 | 2026 | -0.18 | +0.34 | -0.87 | -1.15 | +0.75 | 0.0215 | no |
| 596 | down 6% over 6 hours -> next 6, 8 coins | edge | 2020 | 2026 | +0.82 | +0.95 | +0.71 | +0.57 | +0.89 | 0.0005 | PASS: works today |
| 597 | coins while Bitcoin is above its 200-hour | edge | 2020 | 2026 | -0.26 | -0.29 | -0.23 | -1.04 | +0.66 | 0.0880 | no |
| 598 | buyers in control -> next 6, 8 coins | edge | 2020 | 2026 | -2.66 | -1.90 | -3.68 | -4.99 | -1.44 | 0.8396 | no |
| 599 | above 168 hours ago, 8 coins | edge | 2020 | 2026 | -0.10 | +0.28 | -0.61 | -1.08 | +0.81 | 0.0090 | no |
| 600 | hourly RSI swing, 8 coins | edge | 2020 | 2026 | +0.10 | +0.47 | -0.39 | -0.16 | +0.36 | 0.1319 | no |

### Batch 8 (50 signals; `scripts/signal_bench8.py`, log `logs/signal_bench8.txt`, rules frozen at e4ed806)
| # | Signal | Kind | From | To | Score | 1st half | 2nd half | 2x costs | Own Sharpe | Luck | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 601 | self-checking dip, 24 funds | edge | 2008 | 2026 | +0.61 | +0.79 | +0.36 | +0.44 | +0.78 | 0.0005 | PASS: not usable now |
| 602 | self-checking trend, 24 funds | edge | 2008 | 2026 | -0.25 | -0.22 | -0.28 | -0.28 | +0.52 | 0.7311 | no |
| 603 | dip or trend, 24 funds | edge | 2008 | 2026 | +0.16 | +0.35 | -0.08 | +0.05 | +0.77 | 0.1059 | no |
| 604 | self-checking dip, 8 coins | edge | 2021 | 2026 | -0.62 | -0.32 | -0.98 | -1.05 | -0.37 | 0.6452 | no |
| 605 | self-checking trend, 8 coins | edge | 2021 | 2026 | +0.26 | +0.19 | +0.34 | +0.18 | +0.52 | 0.2069 | no |
| 606 | dip or trend, 8 coins | edge | 2021 | 2026 | +0.24 | +0.54 | -0.11 | +0.04 | +0.49 | 0.1039 | no |
| 607 | self-checking bounce, 100 years | edge | 1929 | 2026 | +0.18 | +0.11 | +0.24 | +0.15 | +0.27 | 0.0180 | PASS: not usable now |
| 608 | best dip sign of the year | edge | 2001 | 2026 | +0.58 | +0.84 | +0.26 | +0.51 | +0.71 | 0.0010 | PASS: not usable now |
| 609 | dip rule in a choppy market | edge | 2000 | 2026 | +0.56 | +0.71 | +0.35 | +0.48 | +0.66 | 0.0005 | PASS: not usable now |
| 610 | trend rule in a trending market | edge | 2000 | 2026 | -0.14 | +0.12 | -0.46 | -0.16 | +0.29 | 0.7561 | no |
| 611 | weak close with panic | edge | 2000 | 2026 | +0.53 | +0.83 | +0.25 | +0.49 | +0.60 | 0.0010 | PASS: works today |
| 612 | weak close without fear | edge | 2000 | 2026 | -0.05 | -0.02 | -0.09 | -0.10 | +0.06 | 0.4568 | no |
| 613 | weak close, bonds up | edge | 2002 | 2026 | +0.64 | +0.82 | +0.43 | +0.56 | +0.78 | 0.0005 | PASS: works today |
| 614 | weak close, bonds down | edge | 2002 | 2026 | +0.39 | +0.57 | +0.19 | +0.32 | +0.55 | 0.0130 | PASS: works today |
| 615 | broad weak day (6+ sectors) | edge | 2000 | 2026 | +0.46 | +0.63 | +0.27 | +0.40 | +0.57 | 0.0020 | PASS: works today |
| 616 | narrow weak close (3 or fewer sectors) | edge | 2000 | 2026 | +0.26 | +0.33 | +0.16 | +0.20 | +0.38 | 0.0475 | close |
| 617 | weak close above the 200-day average | edge | 2001 | 2026 | +0.32 | +0.36 | +0.29 | +0.21 | +0.63 | 0.0140 | PASS: works today |
| 618 | weak close under the 200-day average | edge | 2001 | 2026 | +0.68 | +0.90 | +0.38 | +0.64 | +0.73 | 0.0005 | PASS: works today |
| 619 | weak close in a rough month | edge | 2001 | 2026 | +0.70 | +0.94 | +0.42 | +0.65 | +0.77 | 0.0005 | PASS: works today |
| 620 | weak close in a calm month | edge | 2001 | 2026 | +0.36 | +0.50 | +0.19 | +0.26 | +0.64 | 0.0140 | PASS: works today |
| 621 | bond month-end with the pension trigger | edge | 2002 | 2026 | +0.58 | +0.62 | +0.54 | +0.55 | +0.67 | 0.0015 | PASS: works today |
| 622 | uncrowded coins with the trend gate | edge | 2021 | 2026 | +0.87 | +1.25 | +0.37 | +0.81 | +1.29 | 0.0070 | PASS: works today |
| 623 | least speculative coins with the trend gate | edge | 2021 | 2026 | +1.14 | +1.64 | +0.44 | +1.10 | +1.51 | 0.0015 | PASS: works today |
| 624 | coin crash bounce in an uptrend | edge | 2020 | 2026 | +0.93 | +1.02 | +1.14 | +0.75 | +0.99 | 0.0005 | beat luck, failed a leg |
| 625 | coin crash bounce in a downtrend | edge | 2020 | 2026 | +0.41 | +0.55 | +0.20 | +0.22 | +0.48 | 0.0155 | PASS: works today |
| 626 | weak close -> overnight when fear is high | edge | 2000 | 2026 | +0.14 | +0.02 | +0.27 | +0.01 | +0.35 | 0.0500 | close |
| 627 | weak close in the last 4 days of a month | edge | 2000 | 2026 | +0.61 | +0.76 | +0.42 | +0.56 | +0.70 | 0.0010 | PASS: works today |
| 628 | weak close in the first 4 days of a month | edge | 2000 | 2026 | -0.08 | +0.02 | -0.22 | -0.12 | +0.01 | 0.5932 | no |
| 629 | implied correlation high | edge | 2007 | 2026 | +0.09 | +0.12 | +0.05 | +0.08 | +0.24 | 0.3513 | no |
| 630 | dispersion priced high | edge | 2015 | 2026 | -0.03 | -0.15 | +0.12 | -0.05 | +0.28 | 0.5432 | no |
| 631 | hump in the yield curve | edge | 2002 | 2026 | -0.04 | +0.14 | -0.21 | -0.05 | +0.18 | 0.5822 | no |
| 632 | CHIMERA: drop the 5 highest-beta picks | edge | 2017 | 2026 | -0.44 | -0.86 | +0.00 | -0.44 | +0.82 | 0.9230 | no |
| 633 | stocks up with VIX up: out | edge | 2000 | 2026 | +0.16 | +0.41 | -0.16 | +0.06 | +0.53 | 0.1019 | no |
| 634 | stocks down with VIX down | edge | 2000 | 2026 | -0.12 | -0.41 | +0.20 | -0.21 | +0.08 | 0.5557 | no |
| 635 | 9-day fear above 1-month fear | edge | 2011 | 2026 | +0.14 | +0.34 | -0.00 | +0.11 | +0.40 | 0.2309 | no |
| 636 | dip score | edge | 2001 | 2026 | +0.73 | +0.91 | +0.54 | +0.67 | +0.82 | 0.0005 | PASS: works today |
| 637 | weak close on heavy volume | edge | 2016 | 2026 | +0.28 | +0.33 | +0.22 | +0.26 | +0.37 | 0.1349 | no |
| 638 | CHIMERA: drop the 5 most correlated picks | edge | 2017 | 2026 | -0.41 | -0.47 | -0.36 | -0.41 | +0.80 | 0.9115 | no |
| 639 | bids outweigh offers (1%) | edge | 2023 | 2026 | +0.03 | -0.01 | +0.07 | -0.33 | +0.63 | 0.2319 | no |
| 640 | weak close on light volume | edge | 2016 | 2026 | +0.25 | +0.39 | +0.07 | +0.17 | +0.49 | 0.1539 | no |
| 641 | near-term correlation fear | edge | 2006 | 2026 | +0.16 | -0.02 | +0.40 | +0.14 | +0.33 | 0.2114 | no |
| 642 | deep bids outweigh offers (5%) | edge | 2023 | 2026 | +0.29 | +0.18 | +0.41 | +0.09 | +0.80 | 0.1999 | no |
| 643 | US weak close -> foreign funds overnight | edge | 2004 | 2026 | +0.39 | +0.42 | +0.35 | +0.26 | +0.47 | 0.0055 | PASS: works today |
| 644 | US strong close -> foreign funds overnight | edge | 2004 | 2026 | -0.80 | -0.80 | -0.80 | -1.00 | -0.49 | 0.9990 | no |
| 645 | leveraged-fund flow | edge | 2016 | 2026 | +0.03 | +0.18 | -0.39 | -0.15 | +0.07 | 0.0245 | beat luck, failed a leg |
| 646 | weak S&P day: sectors that fell most | edge | 1999 | 2026 | +0.44 | +0.56 | +0.29 | +0.35 | +0.58 | 0.0025 | PASS: not usable now |
| 647 | weak S&P day: sectors that fell least | edge | 1999 | 2026 | +0.00 | -0.17 | +0.21 | -0.11 | +0.22 | 0.2859 | no |
| 648 | broad coin dip | edge | 2020 | 2026 | +0.66 | +0.93 | +0.19 | +0.57 | +0.74 | 0.0140 | PASS: works today |
| 649 | coin dip on a weak stock day | edge | 2017 | 2026 | -0.07 | -0.19 | +0.11 | -0.19 | +0.15 | 0.4238 | no |
| 650 | coins while tech stocks trend | edge | 2017 | 2026 | +0.23 | +0.25 | +0.20 | +0.21 | +0.85 | 0.1979 | no |

### Batch 9 (50 signals; `scripts/signal_bench9.py`, log `logs/signal_bench9.txt`, rules frozen at 607dafd)
| # | Signal | Kind | From | To | Score | 1st half | 2nd half | 2x costs | Own Sharpe | Luck | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 651 | night only, 11 foreign stock funds | edge | 2004 | 2026 | -0.43 | -0.30 | -0.61 | -0.90 | +0.04 | 0.4058 | no |
| 652 | night only, 5 Asian funds | edge | 2004 | 2026 | -0.50 | -0.35 | -0.69 | -0.95 | +0.01 | 0.5742 | no |
| 653 | night only, 4 European and American funds | edge | 2004 | 2026 | -0.30 | -0.20 | -0.42 | -0.74 | +0.11 | 0.2454 | no |
| 654 | night only, 4 US index funds | edge | 2000 | 2026 | -0.08 | -0.05 | -0.12 | -0.58 | +0.39 | 0.0155 | no |
| 655 | night only, 9 US sector funds | edge | 1999 | 2026 | +0.08 | +0.47 | -0.43 | -0.48 | +0.56 | 0.0005 | beat luck, failed a leg |
| 656 | night only, gold and silver | edge | 2006 | 2026 | +0.31 | +0.17 | +0.47 | -0.12 | +0.49 | 0.0005 | beat luck, failed a leg |
| 657 | night only, 5 bond funds | edge | 2007 | 2026 | -0.85 | -0.42 | -1.27 | -2.36 | -0.19 | 0.0030 | no |
| 658 | month-end, Treasury and aggregate bond funds | edge | 2003 | 2026 | +0.77 | +0.71 | +0.83 | +0.66 | +0.98 | 0.0005 | PASS: works today |
| 659 | month-end, junk and emerging-market bonds | edge | 2008 | 2026 | +0.58 | +0.80 | +0.29 | +0.51 | +0.78 | 0.0040 | PASS: works today |
| 660 | municipal coupons | edge | 2007 | 2026 | +0.04 | -0.27 | +0.40 | -0.11 | +0.30 | 0.2599 | no |
| 661 | bond month-end in refunding months | edge | 2002 | 2026 | +0.56 | +0.40 | +0.72 | +0.54 | +0.62 | 0.0500 | close |
| 662 | bond month-end in the other months | edge | 2002 | 2026 | +0.27 | +0.38 | +0.15 | +0.23 | +0.36 | 0.9515 | no |
| 663 | bond quarter-end | edge | 2002 | 2026 | +0.21 | +0.45 | -0.01 | +0.19 | +0.29 | 0.7396 | no |
| 664 | bond give-back | edge | 2002 | 2026 | +0.55 | +1.13 | +0.04 | +0.51 | +0.52 | 0.0015 | PASS: not usable now |
| 665 | stocks into month-end when they lagged | edge | 2002 | 2026 | +0.62 | +0.78 | +0.44 | +0.61 | +0.73 | 0.0005 | PASS: works today |
| 666 | stocks into month-end when they led: out | edge | 2002 | 2026 | +0.35 | +0.43 | +0.27 | +0.32 | +0.68 | 0.0005 | PASS: works today |
| 667 | threshold rebalancing, bonds | edge | 2003 | 2026 | +0.55 | +0.44 | +0.68 | +0.50 | +0.61 | 0.0035 | PASS: works today |
| 668 | threshold rebalancing, stocks: out | edge | 2003 | 2026 | +0.34 | +0.38 | +0.31 | +0.30 | +0.76 | 0.0280 | close |
| 669 | dash for cash: out | edge | 1993 | 2026 | +0.25 | +0.24 | +0.27 | +0.22 | +0.68 | 0.0390 | close |
| 670 | after the auction | edge | 2002 | 2026 | +0.19 | +0.58 | -0.16 | +0.16 | +0.31 | 0.1309 | no |
| 671 | before the auction: out | edge | 2002 | 2026 | +0.52 | +0.27 | +0.75 | +0.48 | +0.50 | 0.0010 | PASS: works today |
| 672 | volatility falling fast | edge | 2000 | 2026 | -0.21 | -0.45 | +0.06 | -0.24 | +0.10 | 0.8516 | no |
| 673 | commodity index roll: out | edge | 2006 | 2026 | -0.31 | -0.11 | -0.53 | -0.34 | +0.06 | 0.8881 | no |
| 674 | short-volatility fund after a weak close | edge | 2011 | 2026 | -0.04 | -0.25 | +0.44 | -0.17 | +0.12 | 0.3188 | no |
| 675 | short-volatility fund after a VIX jump | edge | 2011 | 2026 | -0.22 | -0.39 | +0.11 | -0.29 | -0.11 | 0.6537 | no |
| 676 | junk bonds after a weak stock close | edge | 2008 | 2026 | -0.09 | -0.42 | +0.47 | -0.25 | +0.09 | 0.3538 | no |
| 677 | weak close, 12 industry funds | edge | 2006 | 2026 | +0.86 | +0.79 | +0.98 | +0.76 | +0.96 | 0.0005 | PASS: works today |
| 678 | weak close on a Friday | edge | 2000 | 2026 | -0.08 | -0.08 | -0.07 | -0.13 | +0.03 | 0.5322 | no |
| 679 | weak close on a Monday | edge | 2000 | 2026 | +0.67 | +0.82 | +0.47 | +0.63 | +0.73 | 0.0010 | PASS: works today |
| 680 | weak close, Tuesday to Thursday | edge | 2000 | 2026 | +0.51 | +0.69 | +0.29 | +0.43 | +0.63 | 0.0015 | PASS: works today |
| 681 | weak close around a Fed decision | edge | 2003 | 2026 | +0.03 | +0.22 | -0.17 | +0.01 | +0.09 | 0.3983 | no |
| 682 | lone weak close | edge | 2000 | 2026 | +0.04 | -0.07 | +0.14 | -0.03 | +0.17 | 0.3163 | no |
| 683 | weak closes in a cluster | edge | 2000 | 2026 | +0.63 | +0.78 | +0.44 | +0.59 | +0.70 | 0.0005 | PASS: works today |
| 684 | weak close in option-expiry week | edge | 2000 | 2026 | -0.03 | +0.09 | -0.23 | -0.07 | +0.08 | 0.4573 | no |
| 685 | weak close the week after expiry | edge | 2000 | 2026 | +0.54 | +0.63 | +0.44 | +0.50 | +0.64 | 0.0005 | PASS: works today |
| 686 | Bitcoin fell over the weekend | edge | 2017 | 2026 | +0.43 | +0.33 | +0.57 | +0.37 | +0.45 | 0.0575 | no |
| 687 | stocks after pensions sold | edge | 2002 | 2026 | +0.45 | +0.51 | +0.39 | +0.42 | +0.68 | 0.0230 | PASS: works today |
| 688 | old coins with the trend gate | edge | 2021 | 2026 | +1.01 | +1.19 | +0.80 | +0.99 | +0.77 | 0.0035 | PASS: works today |
| 689 | crash bounce, Bitcoin crashed too | edge | 2020 | 2026 | +0.70 | +0.80 | +0.63 | +0.51 | +0.76 | 0.0035 | PASS: works today |
| 690 | crash bounce, the coin fell alone | edge | 2020 | 2026 | +0.78 | +0.78 | +0.95 | +0.57 | +0.84 | 0.0010 | PASS: works today |
| 691 | uptrend, uncrowded | edge | 2021 | 2026 | +0.38 | +0.31 | +0.48 | +0.33 | +0.64 | 0.1374 | no |
| 692 | uptrend, crowded | edge | 2021 | 2026 | +0.51 | +0.35 | +0.74 | +0.48 | +0.77 | 0.0745 | no |
| 693 | the stronger of Bitcoin and Ether | edge | 2017 | 2026 | +0.51 | +0.63 | +0.36 | +0.46 | +0.93 | 0.0375 | close |
| 694 | uptrend, not stretched | edge | 2020 | 2026 | +0.19 | +0.17 | +0.24 | +0.08 | +0.95 | 0.2389 | no |
| 695 | uptrend, stretched | edge | 2020 | 2026 | +1.20 | +1.54 | +0.73 | +1.17 | +1.40 | 0.0005 | PASS: works today |
| 696 | funding falling | edge | 2021 | 2026 | +0.23 | +0.41 | -0.05 | +0.05 | +0.82 | 0.1324 | no |
| 697 | both quiet measures with the trend gate | edge | 2021 | 2026 | +1.01 | +1.77 | -0.11 | +0.96 | +1.38 | 0.0005 | beat luck, failed a leg |
| 698 | Bitcoin near its high | edge | 2020 | 2026 | +0.56 | +0.56 | +0.59 | +0.54 | +1.25 | 0.2554 | no |
| 699 | rising floor | edge | 2020 | 2026 | -0.20 | -0.35 | -0.00 | -0.29 | +0.73 | 0.5692 | no |
| 700 | the day everything was sold | edge | 2002 | 2026 | +0.01 | -0.04 | +0.05 | -0.08 | +0.09 | 0.3163 | no |

### Batch 10 (50 signals; `scripts/signal_bench10.py`, log `logs/signal_bench10.txt`, rules frozen at b5ee233)
| # | Signal | Kind | From | To | Score | 1st half | 2nd half | 2x costs | Own Sharpe | Luck | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 701 | share-class twins | edge | 2016 | 2026 | +0.46 | +0.14 | +0.78 | +0.39 | +0.56 | 0.0335 | close |
| 702 | junk-fund twins | edge | 2008 | 2026 | +0.33 | +0.64 | -0.18 | +0.32 | +0.55 | 0.0610 | no |
| 703 | gold-fund twins | edge | 2005 | 2026 | -0.04 | -0.16 | +0.10 | -0.07 | +0.15 | 0.4963 | no |
| 704 | Treasury-fund twins | edge | 2010 | 2026 | +0.05 | -0.10 | +0.18 | +0.04 | +0.20 | 0.3733 | no |
| 705 | S&P fund cheap to its sectors | edge | 2000 | 2026 | +0.46 | +0.45 | +0.47 | +0.41 | +0.56 | 0.0060 | PASS: works today |
| 706 | EFA cheap to its countries | edge | 2003 | 2026 | +0.08 | +0.11 | +0.05 | +0.04 | +0.20 | 0.2589 | no |
| 707 | EEM cheap to its countries | edge | 2006 | 2026 | +0.12 | +0.40 | -0.18 | +0.09 | +0.20 | 0.2219 | no |
| 708 | dollar fund cheap to currency funds | edge | 2009 | 2026 | +0.00 | +0.51 | -0.53 | -0.13 | +0.08 | 0.2614 | no |
| 709 | aggregate bond fund cheap to its parts | edge | 2005 | 2026 | +0.27 | +0.61 | -0.16 | +0.14 | +0.35 | 0.0110 | beat luck, failed a leg |
| 710 | sector cheap to its biggest stocks | edge | 2001 | 2026 | -0.09 | -0.05 | -0.12 | -0.13 | +0.09 | 0.5312 | no |
| 711 | oil fund in backwardation | edge | 2006 | 2026 | -0.28 | -0.32 | -0.26 | -0.29 | -0.20 | 0.8711 | no |
| 712 | oil fund in contango | edge | 2006 | 2026 | +0.26 | +0.30 | +0.24 | +0.25 | +0.20 | 0.1389 | no |
| 713 | gas fund in backwardation | edge | 2007 | 2026 | +0.05 | +0.30 | -0.11 | +0.03 | -0.16 | 0.3723 | no |
| 714 | currency carry, best two | edge | 2007 | 2026 | -0.06 | -0.11 | +0.12 | -0.06 | +0.05 | 0.5137 | no |
| 715 | currency carry, each fund | edge | 2007 | 2026 | -0.12 | -0.24 | +0.05 | -0.12 | -0.06 | 0.5667 | no |
| 716 | short volatility in contango | edge | 2011 | 2026 | +0.19 | +0.25 | +0.10 | +0.17 | +0.80 | 0.1359 | no |
| 717 | short volatility in backwardation | edge | 2011 | 2026 | -0.23 | -0.29 | -0.15 | -0.25 | -0.15 | 0.8091 | no |
| 718 | junk bonds when paid more | edge | 2008 | 2026 | +0.11 | +0.12 | +0.11 | +0.10 | +0.47 | 0.3558 | no |
| 719 | slow bond funds after their cousin rose | edge | 2012 | 2026 | -0.36 | -0.40 | -0.38 | -0.70 | -0.03 | 0.4453 | no |
| 720 | slow bond funds after their cousin fell: out | edge | 2012 | 2026 | -0.18 | -0.33 | -0.13 | -0.47 | +0.56 | 0.2204 | no |
| 721 | slow bond funds after their own up day | edge | 2011 | 2026 | +0.17 | +0.74 | -0.12 | -0.29 | +0.64 | 0.0040 | beat luck, failed a leg |
| 722 | fast funds after their own up day (control) | edge | 2004 | 2026 | -1.01 | -1.01 | -1.02 | -1.31 | -0.08 | 0.9985 | no |
| 723 | crypto stocks after Bitcoin rose overnight | edge | 2017 | 2026 | +0.34 | +0.42 | +0.24 | +0.23 | +0.22 | 0.0805 | no |
| 724 | crypto stocks after Bitcoin fell overnight | edge | 2017 | 2026 | -0.02 | -0.26 | +0.31 | -0.11 | -0.10 | 0.3793 | no |
| 725 | coins an hour behind Bitcoin | edge | 2020 | 2026 | +0.10 | +0.20 | -0.10 | -0.67 | +0.19 | 0.0040 | beat luck, failed a leg |
| 726 | fresh close above a round number | edge | 2020 | 2026 | +1.06 | +1.22 | +0.95 | +1.04 | +1.19 | 0.0005 | PASS: works today |
| 727 | just under a round number: out | edge | 2020 | 2026 | -0.88 | -0.53 | -1.49 | -0.95 | +1.00 | 0.9865 | no |
| 728 | above the holders' cost | edge | 2021 | 2026 | +0.41 | +0.56 | +0.24 | +0.37 | +0.74 | 0.0765 | no |
| 729 | back above the holders' cost | edge | 2021 | 2026 | +0.73 | +0.78 | +0.67 | +0.69 | +0.90 | 0.0485 | close |
| 730 | far under the holders' cost | edge | 2021 | 2026 | +0.09 | -0.13 | +0.39 | +0.06 | +0.24 | 0.5137 | no |
| 731 | little supply overhead | edge | 2021 | 2026 | +0.93 | +1.11 | +0.71 | +0.84 | +1.12 | 0.0070 | PASS: works today |
| 732 | above last year's close, index funds | edge | 2001 | 2026 | -0.13 | -0.11 | -0.17 | -0.14 | +0.56 | 0.7436 | no |
| 733 | above last year's close, 8 coins | edge | 2021 | 2026 | +1.05 | +1.69 | +0.02 | +1.03 | +1.30 | 0.0520 | no |
| 734 | dollar coins: USDT in demand | edge | 2020 | 2026 | +0.58 | +0.58 | +0.61 | +0.53 | +1.22 | 0.0775 | no |
| 735 | dollar coins off their peg: out | edge | 2020 | 2026 | -0.98 | -1.50 | +0.00 | -1.07 | +0.60 | 0.9770 | no |
| 736 | funding evenly spread | edge | 2021 | 2026 | -0.94 | -1.41 | -0.31 | -1.00 | +0.08 | 0.9765 | no |
| 737 | futures share low | edge | 2022 | 2026 | -0.23 | +0.50 | -1.05 | -0.25 | +0.05 | 0.6602 | no |
| 738 | coins moving on their own | edge | 2021 | 2026 | +0.04 | +0.63 | -0.61 | -0.03 | +0.22 | 0.3663 | no |
| 739 | coins moving as one | edge | 2021 | 2026 | -0.18 | -0.71 | +0.41 | -0.24 | +0.09 | 0.6312 | no |
| 740 | credit calm, stocks weak | edge | 2008 | 2026 | +0.09 | -0.14 | +0.34 | +0.05 | +0.22 | 0.2884 | no |
| 741 | credit weak, stocks calm: out | edge | 2008 | 2026 | +0.13 | +0.12 | +0.15 | +0.08 | +0.66 | 0.2134 | no |
| 742 | oil stocks cheap to oil | edge | 2007 | 2026 | +0.05 | +0.23 | -0.14 | +0.03 | +0.16 | 0.4048 | no |
| 743 | property cheap to bonds | edge | 2005 | 2026 | +0.23 | +0.32 | +0.09 | +0.22 | +0.28 | 0.1039 | no |
| 744 | utilities cheap to bonds | edge | 2003 | 2026 | +0.13 | +0.38 | -0.11 | +0.12 | +0.24 | 0.2229 | no |
| 745 | short volatility, near end calm | edge | 2011 | 2026 | -0.05 | +0.11 | -0.37 | -0.10 | +0.59 | 0.4248 | no |
| 746 | coins while liquid | edge | 2021 | 2026 | +0.05 | +0.54 | -0.42 | +0.02 | +0.28 | 0.3408 | no |
| 747 | inflation bonds cheap to Treasuries | edge | 2005 | 2026 | -0.16 | -0.54 | +0.28 | -0.20 | -0.01 | 0.6837 | no |
| 748 | country twins | edge | 2000 | 2026 | +0.63 | +0.88 | +0.28 | +0.62 | +0.72 | 0.0005 | PASS: works today |
| 749 | industry twins | edge | 1999 | 2026 | +0.00 | -0.01 | +0.02 | -0.03 | +0.56 | 0.4353 | no |
| 750 | index funds after Bitcoin fell on a weeknight | edge | 2017 | 2026 | -0.07 | +0.01 | -0.16 | -0.17 | -0.01 | 0.4413 | no |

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
- The passes are few findings seen many ways. Batches 5 to 8 added 84 passes and no new finding: they widened and explained the known ones.
- Batch 9 (patterns with a mechanical reason): month-end buying is in every bond fund tested (TLT, IEF, AGG, LQD, HYG, EMB, TIP, MUB); bonds rise the
  day after stocks outrun them (#667) and fall into 10- and 30-year auctions (#671); the S&P fund is strong into month-end after a month in which
  stocks trailed bonds (#665), about half of it the known dip bounce. The night earns more than the day in US funds, gold and bonds, but night-only
  holding does not survive two trades a day (0 of 7). The bounce after a weak close is small after a Friday, after a first weak close and in
  option-expiry week; it is not collected in a short-volatility fund or junk bonds. In coins the crash bounce does not need Bitcoin to have fallen.
- CORRECTION (batch 9) to batch 8: the gated coin picks' worst drops of -52% and -40% had the gate read on Mondays. Read every day: about -59% and -48%.
- Batch 10 (structure without scheduled flows: twins and baskets, carry, stale prices, anchors, coin market structure, capital structure): 4 of 50 pass and
  none is a new finding. The S&P fund cheap to its sectors (#705) and country twins (#748) are the dip bounce seen through a spread; a coin's close above
  a round number (#726) and little supply overhead (#731) are the coin uptrend. Carry: 0 of 9. Stale bond funds, share-class twins, holders' cost: close, no.
- AUDIT (2026-11-17, scripts/signal_audit.py, logs/signal_audit.txt). Every signal rebuilt with all data cut at 2024-06-28: 612 give the same results before the
  cut, 32 could not be cut by the test (none of them works today), 6 could not be rebuilt (none passed); no signal uses later data. The main passes worked
  out again from the raw files with separate code match. Applying the pass rule once over all 650 (instead of batch by batch) changes 10 verdicts: #668 no
  longer passes; #29, #113, #212, #240, #278, #305, #340, #358, #362 now do. Caveats that stand: daily rules assume a trade at the same close the signal is
  read from (#667 keeps +0.07% of its +0.12% bought at the next open); the 8 and 13 large coins and the 10 largest stocks were chosen knowing which grew large.
- Batch 8: the dip bounce is paid for fear. After a weak close the next day made +0.34% under the 200-day average against +0.11% above it,
  +0.27% in rough months against +0.12% in calm ones, +0.30% when the VIX jumped 10%+ against +0.04% when it did not rise, +0.27% in the last
  4 days of a month against +0.02% in the first 4.
- Batch 8: the coin findings stack. The quiet-coin picks held only while Bitcoin is above its 50-day average keep their return with the worst
  drop cut from -87% and -69% to -52% and -40%. A rule that checks itself is not improved by it. New data (implied correlation, dispersion,
  yield-curve hump, Bitcoin order book) showed nothing. Pruning CHIMERA's picks by beta or by correlation makes it worse.
- The dip bounce is in US index funds, sector funds, foreign stock funds (at the close) and the largest single stocks. It belongs to
  the market's fall, not to the laggard: a sector, stock or coin that falls while its market rises does not bounce.
- Holding coins only in an uptrend passes with a dozen different trend rules and on 8 coins: about the same return as holding with
  roughly half the worst drop. The same rules do nothing on stock, bond or commodity funds or on large stocks (0 of 39).
- What works is forced or paid flow (month-end bond buying), a crowd habit in stock funds (the bounce after weak days), avoiding
  whatever is new, hot or crowded in coins, and stepping out of coins in downtrends.
- Intraday (batch 7): the dip bounce is earned the night after and in the next session from 10:30 on; weakness late in the day is
  bought back overnight. Nothing else intraday survives costs: momentum, same-session dips, time-of-day windows, volume, range,
  session lead-lag and fast trend rules are all negative. Intraday weakness tends to continue into the close.
- Trend rules outside coins: 0 of 39. Bar patterns: 0 real of 50. Size dials: 2 of 34. Macro and cross-market lead-lag: 0 of about 17.
  Sky, weather and calendar lore: 0 of 8. Fear gauges: 0 of 12. Company events from filings: 0 of 9.
- A fake-price run kept 1 signal of 100 from pure noise: expect about one false pass per large batch, so every pass is taken apart.

## 8. Open follow-ups (none started)
1. Finding A on QuantConnect: the weak close (#302, #374) and three down days (#211) on index, sector and foreign stock funds, at-the-close
   and next-open orders, rules fixed in advance. For a strategy trading about 10 times a week: buy index funds at the close after late-day
   weakness (#502, #539, #541) and sell at the next open, tested with real closing- and opening-auction fills.
2. One "quiet coins" test (#137, #140, #297) on another exchange's coins, with and without the trend gate (#622, #623 passed here on one bear market).
3. One "bond flows" test: month-end across TLT, IEF, AGG, LQD, the day after stocks outrun bonds (#667), stepping aside into auctions (#671); on bond
   futures as well as funds, and on 1990-2002 Treasury yields.
4. #112 on as-published data (needs a free FRED API key).
