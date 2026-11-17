# 50 signal ideas to run through the scorecard (compiled 2026-11-16)

Blake asked for a wide search (papers, practitioner blogs, forum and desk rumours) for signals with
the best chance of working. Batch 1 results are in the next section; the rest is untested. Each idea was checked against
`MECHANISM_MAP.md` so nothing already dead is repeated; where a relative was tested, it is named.

How to read the odds: my judgment of the chance the idea passes a fixed scorecard as usable after
costs. They are not computed, and they are better for ranking than as absolute numbers: added up
they imply about eight keepers in fifty, and our own history says to expect nearer five.

Screens applied: no shorting of stocks; prefers markets that can take $10M+; free data preferred;
price patterns on liquid markets are avoided (the record says they are competed away); preference
for cases where someone is forced or paid to be on the other side.

Sources marked (R) are rumour-mill or vendor claims with no independent test.

## RESULTS, batch 1 (run 2026-11-16, `scripts/signal_bench.py`, log `logs/signal_bench.txt`)
22 of the 50 were judged on one scorecard (rules frozen in commit 5e28332 before the run). 27 cannot
be tested from free data yet; one (#37) failed to download. Three passed, each with a caveat.

| # | Signal | Result |
|---|---|---|
| 1 | Overnight-persistence picker | KEEP by the rule, NOT usable as tested: the picks are tiny speculative stocks (see below) |
| 39 | Late-evening crypto (21:00-23:00 UTC) | KEEP: confirmed on 2017-2021 Bitcoin, years the earlier test never used. No costs in the test; weaker since 2021 |
| 3 | Pension rebalancing | KEEP: small but steady, both halves, 2002-2026. Sharpe 0.31 after costs alone |
| 38 | Volatility cap on picks | Beat luck, failed the two-halves check (first half negative) |
| 2 | VIX-curve dial | No (luck p 0.036; slightly negative on CHIMERA's picker) |
| 29 | Fed and jobs days | No (first half only) |
| 43 | Coinbase price gap | No (luck p 0.046) |
| 27, 42, 32 | Turn of month, stablecoin supply, expected-minus-actual swings | No |
| 6, 5, 8, 34, 36, 33, 28, 48, 31, 45, 15, 50 | Dividend month, buy at the close, dealer dial, bonds lead stocks, buyback blackout, off-exchange buying, expiry week, weekly coin winners, total insider buying, weekend gap, activist filings, Bitcoin protection dial | No |

Why #1 is not usable yet: the 20 stocks it picks each month swing about 100% a year and are mostly
micro-cap speculative names (most picked: FCEL, BNGO, WKHS, GNPX, SENS, NVAX), many trading under
$2M a day. The $5 price floor used split-adjusted prices, which lets former penny stocks through.
The pattern (up overnight, down in the day) is real in the data and published, but nothing shows it
can be traded in size. Next: a new registered run on stocks trading $50M+ a day with unadjusted
prices, plus a check of real auction prices.

## Tier 1: best odds (about 25-35%)

| # | Idea | What you do | Why it might work | Evidence | Data | Odds |
|---|---|---|---|---|---|---|
| 1 | Overnight-persistence picker | Rank stocks by their own overnight return over the past months; hold the top ones overnight only | Stocks that rise overnight keep rising overnight; the buyers who push them come at the open | Lou, Polk, Skouras 2019: momentum's profit is earned entirely overnight, "extremely robust across subsamples". Our NIGHT: +36% a year before costs on 2017-26 | Daily opens and closes (Alpaca, free) | 35% |
| 2 | Risk dial: VIX curve | Cut position size when near-term expected volatility is above three-month expected volatility | Rough markets stay rough; this is the option market saying so | Widely documented; our own record: every add-on that helped was a size rule | CBOE indexes (free, on disk) | 35% |
| 3 | Pension rebalancing pressure | When stocks have beaten bonds so far this month, expect stocks weak and bonds strong into month-end, and the reverse after | Big funds must sell what went up to get back to their targets | Harvey, Mazzoleni, Melone 2025: -17 bp next day; strategy Sharpe 1.08 before costs, 1997-2023, in-sample | Daily S&P and Treasury futures or funds (free) | 30% |
| 4 | Winners around earnings | Hold momentum picks into their earnings date; step aside for the five days after | Attention pulls buyers in before the news; they leave after | Aboody, Lehavy, Trueman 2010: top winners +1.58% in the 5 days before, -1.86% in the 5 days after (1971-2005). Same family as our gap step-out | Announcement dates from SEC 8-K filings (free) | 30% |
| 5 | Buy at the close on rebalance day | Do CHIMERA's monthly buys at the closing auction instead of the next open | The new pick's first night is earned instead of missed | Follows from NIGHT (about 14 bp a night before costs) | None new | 30% (small gain) |
| 6 | Dividend-month tilt | Favour stocks in the month they are due to pay a dividend | Dividend seekers buy ahead of the payment | Hartzmark and Solomon 2013: +53 bp a month, 1927-2009 | Dividend history (free) | 25% |
| 7 | Token unlock calendar | Before a large scheduled release of locked tokens to the team, be short that coin against Ether, or simply out | Known, forced selling on a known date | Keyrock: 16,000 unlocks, 40 tokens; 90% negative; decline starts about 30 days before; team unlocks worst (R: one vendor study) | Unlock calendars (free), Binance prices (on disk) | 25% |
| 8 | Risk dial: dealer positioning | Size down when option dealers are positioned to amplify moves | Their hedging adds to swings | Our GAMMA_GATE confirmed it predicts how often the range is hit, not direction | SqueezeMetrics file (free, on disk) | 25% |
| 9 | Text-based peer catch-up | Buy stocks whose less-obvious competitors rose last month and which have not moved yet | News spreads slowly between firms investors do not link | Hoberg and Phillips 2018; peer lists are a free download. Our blow-up scan used a cruder peer score and failed | Hoberg-Phillips peer data (free) | 20-25% |
| 10 | Merger premium | Buy the target after a cash takeover is announced; hold to completion | Funds that cannot hold deal risk sell to those who can | Mitchell and Pulvino 2001 and later: a real premium, about half a Sharpe, hit in crashes | Deal list from SEC filings (free, heavy work) | 35% it is there, modest size |

Real but switched off today: **crypto basis carry** (#41 below).

## Tier 2: stocks (about 10-20%)

| # | Idea | What you do | Evidence and caveat | Data | Odds |
|---|---|---|---|---|---|
| 11 | Earnings surprise, announcement day | Buy the biggest positive surprises the day after the announcement | We tested only the filing date weeks later (dead). Mostly alive in smaller stocks | 8-K dates + SEC numbers (free) | 20% |
| 12 | Expected announcers | Hold stocks in the month they are due to report, weighted to those with heavy past announcement volume | Frazzini and Lamont 2007. A later paper is titled "The Disappearing Earnings Announcement Premium" | 8-K dates (free) | 15% |
| 13 | Unchanged annual reports | Prefer companies whose annual report wording barely changed; avoid big rewrites | Cohen, Malloy, Nguyen 2020 ("Lazy Prices"). The buy side is the weaker half | SEC filings (free; pipeline exists) | 20% |
| 14 | Headlines scored by a language model | Score each company headline good / bad; hold good-news names overnight | Lopez-Lira and Tang 2023: works, strongest in small stocks, decaying. Our sentiment long/short failed on costs | Alpaca news feed (free) | 10-15% |
| 15 | Activist filings | Buy when an activist discloses a 5% stake; hold months | Brav and others: jump at filing, drift debated. 11,521 filings already on disk | On disk | 15-20% |
| 16 | Index deletion rebound | Buy stocks dropped from an index after the forced selling ends | Our test could not be scored (dead companies missing). Needs paid clean data | Norgate (paid) | 15% |
| 17 | Momentum-fund rebalance | Predict what a big momentum fund must buy at its semi-annual rebalance; hold ahead of it | Public rules make the buys predictable; no clean paper found (R) | Fund rules, prices (free) | 15% |
| 18 | Leveraged single-stock funds | On a big-move day, trade the last 20 minutes in the direction the leveraged funds must trade, in names where those funds are large | New since 2022; no dedicated study found (R). Our index version (LATE_TREND) failed | Minute bars (Alpaca), fund sizes | 10-15% |
| 19 | New-listing quiet period | Buy a recent IPO a week before analysts are first allowed to publish; sell at that date | Bradley, Jordan, Ritter 2003; likely faded | IPO dates (free) | 10% |
| 20 | Drug-decision run-up | Buy a biotech 30-60 days before its scheduled FDA decision; sell before the decision | Trader folklore with thin evidence (R); small stocks | FDA calendars (free) | 10-15% |
| 21 | Government contract awards | Buy small and mid contractors after an award that is large against their sales | Older studies show a reaction at announcement; drift unproven | USAspending.gov (free) | 10-15% |
| 22 | Congressional leaders' trades | Copy disclosed purchases by party leaders and committee chairs | "Captain Gains" (NBER 2025): leaders beat peers by 47 points a year after taking leadership. Few people; disclosure lag up to 45 days | House and Senate disclosures (free) | 10-15% |
| 23 | True short interest | Avoid the most heavily shorted stocks among candidates | A data bug stopped our test; never run. Avoid-filters have not helped us so far | FINRA (free) | 20% |
| 24 | Small-investor order flow | Buy what small investors bought on net last week | Boehmer, Jones, Zhang, Zhang 2021; method later criticised | Trade-by-trade data (Alpaca, heavy) | 15-20% |
| 25 | Call-versus-put price gap | Buy stocks whose call options are priced rich against their puts | Cremers and Weinbaum 2010: one-week predictor, faded | QuantConnect option data | 15% |
| 26 | Pre-earnings option run-up | Buy a call and a put three days before earnings; sell before the announcement | Gao, Xing, Zhang 2018: +2.3% to +3.0% (1996-2010), shrinks after costs, short-dated options only | QuantConnect option data | 15% |

## Tier 2: timing the whole market (about 5-20%)

| # | Idea | What you do | Evidence and caveat | Data | Odds |
|---|---|---|---|---|---|
| 27 | Turn of the month, stocks | Hold the S&P only for the last day and first three days of each month | Classic effect; we tested bonds and currencies, not stocks | Free | 20% |
| 28 | Option expiry week | Hold in the monthly expiry week; flat the week after | 28 large stocks 1996-2008: +0.45% in expiry week against +0.12% other weeks; -0.03% the week after. "Window of weakness" in desk commentary (R) | Free | 15% |
| 29 | Macro announcement days | Be full size on Fed, inflation and jobs days | Savor and Wilson 2013. Newer option-based estimate: still there, far smaller. Pre-Fed drift paper: "disappearing" | Calendars (free, partly on disk) | 15-20% |
| 30 | Total short interest | Cut stock exposure when market-wide short interest is high | Rapach, Ringgenberg, Zhou 2016: Sharpe 0.45-0.61 before costs, 1990-2012; value concentrated in two episodes | FINRA / exchange files (free) | 15-20% |
| 31 | Total insider buying | Add exposure when company insiders as a group are buying heavily | Seyhun. Single-company insider signals failed here three times; the market-wide version was never tried. 191,955 purchases on disk | On disk | 15% |
| 32 | Expected minus actual swings | Add exposure when options price in much more movement than has occurred | Bollerslev, Tauchen, Zhou 2009: predicts the next quarter | CBOE (on disk) | 15-20% |
| 33 | Off-exchange buying index | Add exposure when the dark-pool buying index is high | Vendor's own paper only (R) | SqueezeMetrics (free) | 10% |
| 34 | Bonds lead stocks | Last month's bond return predicts this month's stock return | Pitkajarvi and others 2020 | Free | 10-15% |
| 35 | Survey gloom | Add exposure when the small-investor survey is extremely bearish | Weak, popular (R) | AAII (free) | 10% |
| 36 | Buyback blackout | Expect a softer market when most large companies are barred from buying back shares before earnings | Bank desk notes (R); evidence mixed | Earnings calendar | 5-10% |
| 37 | Fed liquidity | Follow the Fed balance sheet minus Treasury cash minus reverse repo | Fit 2022-23 on social media, broke after (R) | FRED (free) | 5% |

## Tier 2: sizing and execution add-ons

| # | Idea | What you do | Note | Odds |
|---|---|---|---|---|
| 38 | Position volatility cap on stock picks | Shrink only the jumpiest picks (a cap, not full reweighting) | Full inverse-volatility weighting was mixed here (won 2021-26, lost 2017-21); the cap form cut the worst drop in both coin periods | 20% |
| 39 | Late-evening crypto execution | Do crypto buys you were making anyway at 21:00-23:00 UTC | Our own finding: 0.64 Sharpe before costs, unusable alone | 30% (tiny gain) |
| 40 | Bond-fund discount in stress | Buy a corporate bond fund when it trades well under the value of its bonds | Forced selling; rare events (March 2020) | 20%, rarely fires |

## Tier 2: crypto (about 5-25%)

| # | Idea | What you do | Evidence and caveat | Data | Odds |
|---|---|---|---|---|---|
| 41 | Basis carry with a switch | Hold Bitcoin through a fund, sell the futures against it, only when the futures premium is well above T-bill yield | Real: the premium ran above 20% a year at the 2021 peak. In 2026 the premium is about 5% against 4.5% risk-free and has sat below the 2-year Treasury yield since February, so it is OFF now | CME and fund prices (free) | 60% real when on; pays nothing extra today |
| 42 | Stablecoin supply growth | Hold Bitcoin when total stablecoin supply is growing fast | Popular on-chain measure (R); academic work on Tether issuance is mixed | DefiLlama (free) | 10-15% |
| 43 | Coinbase price gap | Hold Bitcoin when it trades higher on Coinbase than on Binance | On-chain vendors' favourite (R); no independent test found | On disk | 10% |
| 44 | Bitcoin fund flows | Follow yesterday's net buying of the spot funds | Flows mostly follow price; weak | Public daily tables | 10% |
| 45 | Weekend futures gap | When CME reopens away from Friday's close, bet the gap closes | "77% fill" from an anonymous post with no costs or definition (R). Testable now with data on disk | On disk | 10% |
| 46 | Funding-payment clock | Buy just after the eight-hourly payment when holders were paying heavily | Traders' lore (R); a few bp against real costs | Binance (on disk) | 10% |
| 47 | Listing footprints | Detect an exchange preparing to list a coin from public code and wallet activity | Our 2026-11-16 research: 10 cases, two winners carried the average. A speed game | Public repositories | 15% |
| 48 | Weekly winners among big coins | Hold last week's strongest large coins | Liu, Tsyvinski, Wu 2022. Close relative of the breakout ride (closed) | On disk | 15% |
| 49 | Copying large wallets | Mirror the biggest profitable accounts on a public exchange ledger | Heavily promoted (R); one 2026 exchange write-up calls it a myth | Public | 5-10% |
| 50 | Bitcoin crash-protection price | Size Bitcoin exposure down when crash protection gets expensive | Risk dial, same logic as #2 | Deribit (partly on disk) | 10-15% |

## Looked at and dropped
- **Overnight drift in S&P futures (2-3 am New York):** its own authors report it has averaged about
  zero since 2021.
- **Pre-Fed-meeting drift:** a 2021 paper is titled "The Disappearing Pre-FOMC Announcement Drift".
- Anything already dead in the ledger: price levels and ranges, opening breakouts, dip buying on
  surviving-company lists, hype fades, single-company insider buying, fund holdings, buybacks,
  same-month seasonality, currency rules, trend following on futures, selling option insurance.

## Suggested first batch (cheap, data free or on disk)
One pull of earnings announcement dates from SEC 8-K filings serves #4, #11 and #12.
Batch: #1, #2, #3, #4, #5, #6, #8, #27, #28, #29, #31, #32, #38, #45. Fourteen signals, one
scorecard, luck corrected across the batch.

## Sources
- Lou, Polk, Skouras, "A tug of war": https://researchonline.lse.ac.uk/id/eprint/119010
- Harvey, Mazzoleni, Melone, "The Unintended Consequences of Rebalancing": https://www.nber.org/papers/w33554 ; summary https://www.cxoadvisory.com/calendar-effects/exploiting-predictable-institutional-portfolio-rebalancing
- Aboody, Lehavy, Trueman (winners around earnings): https://link.springer.com/article/10.1007/s11142-009-9104-9 ; summary https://alphaarchitect.com/2013/04/go-long-make-money-go-short-make-money-all-good/
- Hartzmark and Solomon, dividend month premium: https://alphaarchitect.com/2011/10/dividends-can-pay-without-paying
- Keyrock, 16,000 token unlocks: https://keyrock.com/from-locked-to-liquidity-what-16000-token-unlocks-teach-us/
- Hoberg and Phillips, text-based industry momentum: https://econpapers.repec.org/RePEc:cup:jfinqa:v:53:y:2018:i:06:p:2355-2388_00
- Frazzini and Lamont, earnings announcement premium: https://www.nber.org/papers/w13090 ; "The Disappearing Earnings Announcement Premium": https://www.iimb.ac.in/ARC2020/Papers/The_Disappearing_Earnings_Announcement_Premium.pdf
- Cohen, Malloy, Nguyen, "Lazy Prices": https://econpapers.repec.org/RePEc:bla:jfinan:v:75:y:2020:i:3:p:1371-1415
- Lopez-Lira and Tang, headlines and language models: https://arxiv.org/abs/2304.07619
- "Captain Gains" on Capitol Hill: https://www.nber.org/papers/w34524
- Boehmer, Jones, Zhang, Zhang, retail order flow: https://zizouhe.github.io/reading-notes/notes/retail.html
- Gao, Xing, Zhang, straddles around earnings: https://alphaarchitect.com/2013/02/straddle-earnings-announcements-and-win/
- Option expiry week: https://cxoadvisory.com/calendar-effects/option-expiration-week-stock-return-drill-down
- Macro announcement premium (option-implied): https://foster.uw.edu/wp-content/uploads/2024/07/Samadi_eventpremia_UW.pdf
- "The Disappearing Pre-FOMC Announcement Drift": https://www.skidmore.edu/economics/documents/KurovWolfeGilbert-TheDisappearingPre-FOMC-Announce-Drift-200914.pdf
- Aggregate short interest: https://cxoadvisory.com/short-selling/aggregate-short-interest-and-future-stock-market-returns
- Overnight drift faded: https://feedbagel.com/post/the-disappearing-overnight-drift
- CME basis in 2026: https://www.theblock.co/post/396722/cme-bitcoin-futures-activity-slumps-to-14-month-low-as-basis-trade-unwind-drains-institutional-demand ; https://www.tftc.io/bitcoin-futures-basis-below-treasury-yields-2026
- CME gap claim: https://cryptoconcept.blogspot.com/2026/04/the-math-behind-cme-gaps-why-77-of.html
- Whale copying: https://www.kucoin.com/blog/will-crypto-whales-always-win-the-myth-of-following-smart-money-in-2026

## RESULTS, batch 2 (run 2026-11-17, `scripts/signal_bench2.py`, log `logs/signal_bench2.txt`)
All 28 judged (rules frozen in commit ea91c5a before the run). With batch 1 that makes 50 signals
judged on one scorecard. Four passed the rule; none is a strategy yet.

| # | Signal | Result | The catch |
|---|---|---|---|
| 55 | Treasury month-end on a fund | KEEP: +3.8% a year unlevered, Sharpe 0.65, 19 of 25 years positive, no link to CHIMERA (-0.03) | Seen before on futures (same years); negative in 10 of the last 13 month-ends |
| 65 | Funding carry with a switch | KEEP: earned 17% (2020), 30% (2021), 10% (2024) while on | Off since early 2025: funding is now below T-bills |
| 69 | Overnight persistence, funds | KEEP: picks +18.9% a year overnight, -9.9% in the daytime | Fading: score 2.85 -> 1.21 -> 0.40 -> 0.29 by period |
| 67 | New-listing sag | KEEP: new coins trail seasoned coins by 11% a month | Cannot be traded from the US; as a short book its worst drop is 90%. An avoid rule |
| 12, 4 | Expected announcers; stepping out after earnings | Close (luck p 0.03, 0.05), not kept | Earnings dates are approximate |
| 58, 59, 53, 37 | Copper/gold, utilities dial, Fed-cycle weeks, Fed liquidity | No (p about 0.1) | |
| 51, 52, 61, 62, 63, 64 | Volatility-managed S&P and Bitcoin; four Bitcoin dials | No | Every size dial in both batches failed |
| 54, 46, 57, 68, 70, 72, 60, 73, 71, 66, 56, 19 | Holiday, funding clock, oil, buying pressure, tug of war, earnings jump, gold/platinum, Wikipedia fear, volume shock, hour of day, Bitcoin weekend, IPO quiet period | No | |

Still not testable from free data (22 of the first 50): #7, 9, 10, 11, 13, 14, 16, 17, 18, 20, 21, 22,
23, 24, 25, 26, 30, 35, 40, 41, 44, 47, 49. Tried tonight and blocked: token-unlock history (now a paid
service), the small-investor survey file, FINRA short-interest files, Congress trade files, Bitcoin
fund-flow tables.

## BATCH 2 (added 2026-11-17, a second chat): 28 more, every one testable from free data
Blake's instruction was that the ideas "have to be testable with data that is accessible". Of the 50
above, 27 were not. This batch adds 23 new ideas (51-73) that run on data already on disk or free
downloads, and makes five of the untested ones above runnable (4, 12, 19, 37, 46), so that 50 signals
in all are judged. Script: `scripts/signal_bench2.py` (same scorecard; rules in its header, frozen
before the run). Results are in the section after this table once the run is logged.
Odds are my judgment before the run, for ranking only. (R) = rumour mill or vendor claim.

| # | Idea | What you do | Why it might work / source | Odds |
|---|---|---|---|---|
| 51 | Volatility-managed S&P | Hold less after a rough month, more after a calm one | Moreira and Muir 2017; later work (Cederburg and others 2020) finds it does not hold up out of sample | 15% |
| 52 | Volatility-managed Bitcoin | The same rule on Bitcoin | Rough stretches cluster even more in crypto; size rules are the only add-ons that helped here | 15% |
| 53 | Fed-cycle even weeks | Hold the S&P in weeks 0, 2, 4, 6 counted from each Fed meeting | Cieslak, Morse, Vissing-Jorgensen 2019: the whole stock premium since 1994 was earned in those weeks | 10% |
| 54 | Day before a holiday | Hold the S&P on the last trading day before a market holiday | Ariel 1990; Lakonishok and Smidt 1988 | 15% |
| 55 | Treasury month-end on a fund | Hold the long-bond fund the last 4 days of each month | Index funds must buy the new month's bonds. Our futures version scored 0.75 / 0.67 (a near miss, same years) | 25% |
| 56 | Bitcoin weekend -> Monday | Buy the S&P at Monday's open only if Bitcoin rose over the weekend | Bitcoin is the only risk market open on weekends (R) | 8% |
| 57 | Oil leads stocks | Hold the S&P this month only if oil fell last month | Driesprong, Jacobsen, Maat 2008 | 8% |
| 58 | Copper / gold leads bonds | Hold long bonds when copper has lagged gold for 3 months | Bond-desk rule of thumb (R) | 8% |
| 59 | Utilities-led dial | Half size after utilities beat the market for 4 weeks | Gayed 2014, a practitioner paper (R) | 8% |
| 60 | Gold / platinum | Hold the S&P when gold is dear against platinum | Huang and Kilic 2019: the ratio predicted market returns | 10% |
| 61 | Bitcoin valuation dial | Half size when price is far above what holders paid (MVRV) | On-chain favourite (R) | 8% |
| 62 | Miner-stress dial | Half size while the network's computing power is shrinking | "Hash ribbons" (R) | 5% |
| 63 | Korean premium dial | Half size when Bitcoin costs much more in Korea | Retail froth gauge; reported both as a top and as a buy signal (R) | 8% |
| 64 | Funding froth dial | Half size when futures holders are paying heavily to stay long | Crowded longs; our funding test covered only the cheap side | 10% |
| 65 | Funding carry with a switch | Hold Bitcoin, sell the perpetual future, only when the funding rate is over 10% a year | The payment is real income and persistent ("Fundamentals of Perpetual Futures"); market-neutral | 40% |
| 66 | Hour-of-day persistence | Trade Bitcoin in the hours that did best at the same hour over the last 20 days | Heston, Korajczyk, Sadka 2010 found this in stocks; batch 1's #39 is one case | 15% |
| 67 | New-listing sag | Short coins in their first month on Binance against Bitcoin (or simply avoid them) | Animoca: 2024 listings fell 49% on average; other counts 80-89% negative (R, vendor studies) | 25% |
| 68 | Weekly buying pressure | Among the 10 biggest coins hold the 3 with the most aggressive buying last week | Order flow persists; our break test found buying-backed breaks did better | 8% |
| 69 | Overnight persistence, funds | Batch 1's #1 on liquid funds: hold overnight the 5 funds that have risen most overnight | Lou, Polk, Skouras 2019; fixes #1's tiny-stock problem if it carries over | 15% |
| 70 | Day-night tug of war | Buy large stocks that kept rising overnight and falling in the day last month | Akbas, Boehmer, Jiang, Koch 2022 | 12% |
| 71 | Volume shock | Buy large stocks whose volume just jumped | Gervais, Kaniel, Mingelgrin 2001; our attention work points the other way in small stocks | 8% |
| 72 | Earnings-day jump drift | Buy large stocks that jumped 5%+ on earnings, hold 40 days | Brandt and others 2008; needs only prices and dates | 15% |
| 73 | Wikipedia fear spike | Hold the S&P for 5 days after views of pages like "Recession" spike | Da, Engelberg, Gao 2015 did this with search counts | 8% |
| 4 | Winners around earnings | (above) step out of momentum picks for days 2-6 after earnings | Dates approximated from SEC filings on disk | 15% |
| 12 | Expected announcers | (above) | Same dates | 10% |
| 19 | New-listing quiet period | (above) | IPO dates from SEC form 424B4 on disk | 8% |
| 37 | Fed liquidity | (above) | Download fixed | 5% |
| 46 | Funding clock | (above) | Funding history from Binance's public archive | 8% |

Sources for batch 2:
- Volatility-managed portfolios and the critique: https://alphaarchitect.com/does-portfolio-timing-based-on-volatility-signals-outperform-buy-and-hold/ ; https://econpapers.repec.org/RePEc:eee:jfinec:v:138:y:2020:i:1:p:95-117
- Stock returns over the Fed cycle: https://stern.nyu.edu/sites/default/files/assets/documents/cycle_paper_cieslak_morse_vissingjorgensen.pdf
- Gold / platinum: https://www.emerald.com/insight/content/doi/10.1108/IJMF-06-2020-0328/full/html
- Overnight returns, daytime reversals: https://econpapers.repec.org/RePEc:eee:jfinec:v:145:y:2022:i:3:p:850-875
- Earnings announcement drift: https://quantpedia.com/strategies/post-earnings-announcement-effect/
- Binance listings: https://cryptoslate.com/tokens-display-up-to-negative-70-median-returns-after-cex-listing-animoca-research/ ; https://beincrypto.com/binance-listed-tokens-negative-return
- Perpetual futures funding: https://arxiv.org/pdf/2212.06888 ; https://blog.bitmex.com/2025q2-derivatives-report
- Korean premium claims: https://cryptopotato.com/negative-kimchi-premium-suggests-upcoming-bitcoin-btc-rally/ ; https://www.financemagnates.com/cryptocurrency/news/bitcoin-price-looks-bullish-as-kimchi-premium-surges-to-11/
- Named without a link (not looked up tonight): Ariel 1990; Lakonishok and Smidt 1988; Driesprong, Jacobsen and Maat 2008; Gayed 2014; Heston, Korajczyk and Sadka 2010; Gervais, Kaniel and Mingelgrin 2001; Da, Engelberg and Gao 2015.

## RESULTS, batch 3 (run 2026-11-17, `scripts/signal_bench3.py`, log `logs/signal_bench3.txt`)
All 50 judged (rules frozen in commit 176a2cf). 100 signals have now been judged on one scorecard;
11 passed the rule. Four in this batch:

| # | Signal | Result | The catch |
|---|---|---|---|
| 140 | Uncrowded coins: the 3 of 13 large coins with the lowest futures funding | KEEP: Sharpe 1.07 against Bitcoin's 0.55 | Nearly all from 2021 and 2024; worst drop 87% |
| 137 | Old coins: the 10 longest-listed of the 30 most-traded | KEEP: +31% a year against -7% for the 30 | No better than Bitcoin alone; confirms "avoid young, hot coins" |
| 102 | Corporate-bond month-end | KEEP: +2.8% a year, Sharpe 0.70 | The same bet as #55 (correlation 0.70); weak over the last year |
| 112 | Financial-conditions dial | KEEP: Sharpe 0.88 against 0.64 | The index is rewritten every week with later data; not yet run on as-published figures |
| 110, 139 | Week before earnings; funding carry on the best coins | Beat luck, failed costs / second half | |
| 113, 103, 143, 118, 123, 141, 148, 142 | Credit dial, window dressing, exchange outflows, breakevens, fear stretch, crowd positioning, Asian hours, leverage dial | Luck p 0.02-0.08, not kept | |
| the other 34 | | No | |

Across all three batches: rumour-mill ideas 1 of about 35 (the new-listing sag); macro and cross-market
lead-lag 0 of about 17; size dials 1 of 20 (and that one unverified). What passes is forced or paid flow, and avoiding whatever is new, hot or
crowded.

## BATCH 3 (added 2026-11-17): 50 more (101-150), none a repeat, all testable from free data
Blake, 00:06 ET: "another 50 signal ideas completely different then write a script to test them".
Script: `scripts/signal_bench3.py` (rules in its header, frozen before the run). Odds are my judgment
before the run and are lower than in the first two batches: the best-supported ideas went first.
(R) = rumour mill, vendor or desk claim with no independent test found.

| # | Idea | Why it might work / source | Odds |
|---|---|---|---|
| 101 | Mid-month Treasury coupons: long bonds into the 15th | Coupons and new notes settle mid-month; cash is reinvested (same logic as month-end, #55) | 12% |
| 102 | Corporate-bond month-end | Index funds extend duration at month-end in credit too; a relative of #55 | 20% |
| 103 | Quarter-end window dressing in top-momentum stocks | Funds buy winners before reporting holdings (Lakonishok and others 1991); 100 years of daily data | 10% |
| 104 | Earnings-heavy days: hold the S&P when many large companies report | Savor and Wilson 2016: announcement days carry the premium | 8% |
| 105 | Earnings-reaction breadth: hold after most recent reporters beat the market | Good news spreads slowly from early reporters to the market | 8% |
| 106 | IPO heat dial | Baker and Wurgler 2006: heavy issuance marks high sentiment | 8% |
| 107 | Late-filer stress dial: count of companies saying they cannot file on time | My own; filings on disk. Stress shows in the paperwork first | 5% |
| 108 | Stock-split drift | Ikenberry and others 1996 (+8% in the first year); bank notes on 2020-24 splits (R) | 12% |
| 109 | Early announcers: companies reporting earlier than last year | Johnson and So 2018: moving the date forward signals good news | 10% |
| 110 | The week before earnings | Run-up into announcements (Aboody and others 2010; Frazzini and Lamont 2007) | 10% |
| 111 | Policy-uncertainty spike -> buy | Brogaard and Detzel 2015: uncertainty forecasts higher returns over the next months | 10% |
| 112 | Financial-conditions dial (Chicago Fed index tightening) | Adrian and others 2019; dials have failed here so far | 6% |
| 113 | Credit-spread dial | "Credit leads equity" (R); a monthly cousin failed in the crash-warning searches | 6% |
| 114 | Consumer gloom -> buy | Fisher and Statman 2003: low sentiment, higher later returns | 8% |
| 115 | Dollar down -> emerging markets | Capital flows follow the dollar (R) | 8% |
| 116 | Mortgage rates down -> homebuilders | Orders follow rates with a lag (R) | 8% |
| 117 | Real yields down -> gold | Gold's best-known driver; whether it leads is the question (R) | 8% |
| 118 | Inflation pricing up -> commodities | Breakevens as a lead for commodity funds (R) | 6% |
| 119 | Yen carry-unwind dial | August 2024-style unwinds hit stocks for days (R) | 6% |
| 120 | Money supply, lagged -> Bitcoin | The "M2 leads Bitcoin by 10-12 weeks" chart (R) | 5% |
| 121 | Dollar down -> Bitcoin | Bitcoin as the anti-dollar (R) | 8% |
| 122 | Extreme fear -> buy Bitcoin | The fear-and-greed index; backtests online disagree (R) | 8% |
| 123 | Fear stretch: VIX 20% above its 10-day average -> buy | Trader's rule (Connors) (R); a dip-buy on the index | 8% |
| 124 | Crowded volatility shorts dial | "Record VIX shorts" warnings; CFTC positions (R) | 6% |
| 125 | Asset managers adding to S&P futures | Flow follows through (R) | 6% |
| 126 | Strong close -> overnight | Late buying carries into the next open (R); ties to the overnight pattern seen 3 times | 10% |
| 127 | Small caps the day after a large-cap rally | Lo and MacKinlay 1990 lead-lag; long thought gone | 6% |
| 128 | Short sellers stepping back | Boehmer, Jones, Zhang 2008: shorts are informed; their retreat as a buy sign. Our level test failed | 8% |
| 129 | Chip stocks lead the market | "Semis lead" (R) | 6% |
| 130 | Monday Bitcoin | Caporale and Plastun 2019: Mondays were Bitcoin's best day | 6% |
| 131 | Bitcoin turn of the month | Salary-day and scheduled buying (R) | 6% |
| 132 | After monthly option and futures expiry | "Price is released after expiry" (R) | 5% |
| 133 | Nasdaq day -> Bitcoin night | Bitcoin follows US tech with a lag (R) | 8% |
| 134 | Rising trade size among big coins | Bigger trades = larger players arriving; my own, from Binance trade counts | 8% |
| 135 | Calm coins | Low-volatility effect; evidence in crypto is mixed | 8% |
| 136 | Lottery coins | Li and others 2021: in crypto the biggest one-day winners keep going, the opposite of stocks | 8% |
| 137 | Old coins: the longest-listed of the top 30 | Follows from #67 (new listings sag) and survival of the fittest | 12% |
| 138 | Second and third month after listing | Does the first-month sag reverse? A long-only use of #67 if it does | 8% |
| 139 | Funding carry on the best 3 of 13 coins | #65 across coins: funding is persistent, so the highest payers should stay high | 20% |
| 140 | Uncrowded coins: lowest funding | Crowded longs lag; the least-paid-for coins as the pick | 8% |
| 141 | Crowd positioning: buy when few accounts are long | "Fade the crowd" long/short ratio (R) | 8% |
| 142 | Leverage build-up dial | Fast rises in open interest precede liquidations (R) | 6% |
| 143 | Coins leaving exchanges | The best-known on-chain claim: withdrawals = holding (R) | 6% |
| 144 | Network activity | Liu and Tsyvinski 2021 tie returns to user growth | 6% |
| 145 | Fee-pressure dial | Congested network = froth (R) | 5% |
| 146 | Gold leads Bitcoin | The 2025 "Bitcoin follows gold" story (R) | 5% |
| 147 | Weekend Bitcoin | Thin weekend markets (R) | 5% |
| 148 | Asian-hours persistence in coins | The overnight pattern, tried on coins by session | 8% |
| 149 | Out of the spotlight: coins losing volume share | Attention marks tops everywhere we looked; buy what is no longer hot | 10% |
| 150 | Listing-wave dial | Many new listings = late-cycle froth; from listing dates on disk | 6% |

Sources for batch 3:
- Stock splits: https://www.cambridge.org/core/services/aop-cambridge-core/content/view/46D1B882F218BBED33C37FA9C4ED1709/S0022109000000600a.pdf/what_do_stock_splits_really_signal.pdf ; https://www.marketbeat.com/articles/stock-splits-the-strange-exception-where-a-lower-stock-price-can-be-better-for-investors-2024-05-30
- Day of the week in crypto: https://cesifo.org/DocDL/cesifo1_wp6716.pdf ; https://quantpedia.com/the-day-of-the-week-effect-in-the-crypto-currency-market/
- Policy uncertainty and returns: https://econpapers.repec.org/RePEc:inm:ormnsc:v:61:y:2015:i:1:p:3-18
- Timing of earnings news: https://dspace.mit.edu/handle/1721.1/122364
- Fear and greed backtests: https://www.kucoin.com/blog/what-happens-when-the-crypto-fear-greed-index-hits-extreme-fear ; https://cointelegraph.com/news/bitcoin-dca-strategy-extreme-greed-most-profitable
- Lottery (MAX) effect in crypto: https://ideas.repec.org/a/eee/finana/v77y2021ics1057521921001630.html ; https://centaur.reading.ac.uk/99101
- Named without a link (not looked up tonight): Lakonishok, Shleifer, Thaler, Vishny 1991; Savor and Wilson 2016; Baker and Wurgler 2006; Ikenberry, Rankine, Stice 1996; Adrian, Boyarchenko, Giannone 2019; Fisher and Statman 2003; Lo and MacKinlay 1990; Boehmer, Jones, Zhang 2008; Liu and Tsyvinski 2021.


## RESULTS, batch 4 (run 2026-11-17, `scripts/signal_bench4.py`, log `logs/signal_bench4.txt`)
All 100 judged (rules frozen in commit b36dc09). 200 signals have now been judged on one scorecard;
17 passed the rule. Six in this batch, but only the first two survive a second look:

| # | Signal | Result | The catch |
|---|---|---|---|
| 211 | After three down days: hold the S&P fund for one day | KEEP: +26 bp on those days against +3 bp; 32 of 34 years positive; same size in each third of 1993-2026; +5.3% a year for being invested 8% of days | Buys at the close of the third down day; a known trader's rule; did not exist before the 1990s; worst drop 18% |
| 297 | Least speculative coins: the 3 of 13 with the least futures against spot volume | KEEP: +83% a year against +52% for the 13 and +29% for Bitcoin; 5 of 6 years | Worst drop 69%; 13 coins, one exchange. Third confirmation of "avoid the coins speculators are in" |
| 201 | Same-month seasonality in industries | KEEP by the rule | Nothing in 1960-89 or since 2010; gone at 20 bp; no funds to trade it with |
| 221 | Small caps in January | KEEP by the rule | Dead since the 1990s; the small-cap fund's January is below its other months since 2001 |
| 287 | Liquidation bounce in Bitcoin | KEEP by the rule | All from 2017 and 2020-21; nothing since 2022; needs a fill at the bottom of a cascade |
| 251 | Last week's losers | KEEP by the rule | Not an edge: the picks are jumpy stocks (beta 1.6); +2.7% a year once that is removed |
| 202 | Five-year loser industries | Beat luck, failed the second half | |
| 216, 292, 278, 240, 207, 266, 212, 206, 248, 213, 276, 290, 299 | Sunny days, high-priced coins, alt-season switch, steep curve, January bounce, graduation, winter half, co-skewness, Fed-day beta, pre-election year, holder growth, low-beta coins, stablecoins arriving | Luck p 0.01-0.05, not kept | |
| the other 80 | | No | |

The fake-price run of this batch kept one signal of 100 from pure noise (checked: a false alarm of the
size the rule allows, not a leak). That is why each KEEP above was taken apart before being believed.
By family: sky, weather and calendar lore 0 of 8; fear gauges 0 of 12; company events 0 of 9; add-ons
inside CHIMERA's picks 0 of 3; Binance positioning 0 of 5; size dials 0 of 13 (1 of 33 in all).
Two weekday signals from batch 3 (#130, #147) were re-checked with the calendar luck test: still no.

## BATCH 4 (added 2026-11-17): 100 more (201-300), none a repeat, all testable from free data
Blake, about 01:30 ET: "research and create another 100 signal ideas completely different then write a
script to test them; after this we are done creating signals tonight and will document them".
Script: `scripts/signal_bench4.py` (rules in its header, frozen before the run). Odds are my judgment
before the run. They are low: the best-supported ideas went into batches 1-3, and 39 of these come from
the rumour mill, which is 1 for about 35 so far. (R) = rumour mill, trader's rule or desk claim with no
independent test found.

New families in this batch: 49 US industries over 100 years (201-207); calendar, weather and breadth
rules on the US market since 1926 (208-221); fear gauges of 13 funds (226-237); country funds (245-247);
company events from SEC filings (258-266); add-ons inside CHIMERA's picks (267-269); Binance futures
positioning (270-274); Korean trading (282, 298); stablecoins by network (299).

Checked against the ledger before listing and dropped as already tested: spin-offs, gold overnight,
futures positioning in gold and oil, oil inventories, Wikipedia attention, the listing-wave dial.

One change to the luck test, fixed before the run: a pure calendar rule moved in time can land back on
the same calendar days, so its luck p could not go low (batch 3's Monday and weekend Bitcoin signals,
#130 and #147, had a floor near 1 in 7). Calendar rules here are tested by rotating the rule inside each
lunar month, year or 4-year term instead. #130 and #147 are re-checked that way in the batch 4 notes.

| # | Idea | Why it might work / source | Odds |
|---|---|---|---|
| 201 | Same-month seasonality in industries | Keloharju, Linnainmaa, Nyberg 2016: what did well in a given calendar month tends to again; holds for industries | 10% |
| 202 | Five-year loser industries | De Bondt and Thaler 1985 long-term reversal, at industry level | 6% |
| 203 | Calm industries | Low-volatility effect (Ang and others 2006; Blitz, van Vliet 2007) | 8% |
| 204 | Low-beta industries | Frazzini and Pedersen 2014; Asness and others show it across industries | 8% |
| 205 | Boring industries (no big up days) | Bali, Cakici, Whitelaw 2011: lottery-like names lag | 6% |
| 206 | Negative co-skewness industries | Harvey and Siddique 2000: crash-prone assets should pay more | 4% |
| 207 | January bounce in last year's worst industries | Tax-loss selling rebound (Reinganum 1983) | 6% |
| 208 | Fresh highs: hold while the S&P is making 1-year highs | "New highs are bullish" (R) | 5% |
| 209 | Overstretched dial: 10%+ above the 200-day average | Trader's rule (R) | 4% |
| 210 | New-moon fortnight | Yuan, Zheng, Zhu 2006; Dichev and Janes 2003 | 4% |
| 211 | After three down days | Short-term bounce rule (Connors) (R) | 5% |
| 212 | Winter half (November-April) | Bouman and Jacobsen 2002 "Sell in May" | 6% |
| 213 | Pre-election year | Presidential-cycle lore (Stock Trader's Almanac) (R) | 4% |
| 214 | January barometer | "As goes January" (Almanac) (R); Cooper and others 2006 | 4% |
| 215 | Industries moving together -> hold | Pollet and Wilson 2010: high average correlation forecasts higher market returns | 6% |
| 216 | Sunny New York | Hirshleifer and Shumway 2003 | 3% |
| 217 | Magnetic storms -> out for 6 days | Krivelyova and Robotti 2003 | 3% |
| 218 | Industry-dispersion dial | High dispersion marks stress (my own; relatives failed as dials) | 4% |
| 219 | Breadth thrust | Zweig's thrust, restated for industries (R) | 5% |
| 220 | Breadth washout | "Buy when everything is at a low" (R) | 5% |
| 221 | Small caps in January | Keim 1983 | 6% |
| 222 | Yield-curve dial | Inversion as the recession signal (Estrella and Mishkin 1998) | 4% |
| 223 | Rate-shock dial | Fast rises in yields hit stocks (R) | 4% |
| 224 | Jobless-claims dial | Claims turn up before recessions (R) | 5% |
| 225 | Recession-alarm dial (as-published Sahm indicator) | Sahm 2019; the as-published series avoids look-ahead | 4% |
| 226 | Overnight S&P only when feared | The overnight return is a fear premium (my own; unconditional overnight failed in night_screen) | 6% |
| 227 | Buy the gap down at the open | "Gaps get bought" (R) | 4% |
| 228 | Narrow-breadth dial | "A few giants carry the index" warnings (R) | 4% |
| 229 | Bonds-stop-hedging dial | 2022: when bonds and stocks fall together, cut (my own) | 4% |
| 230 | Fear of fear (VVIX high) -> hold | Park 2015: volatility-of-volatility as tail-risk premium | 5% |
| 231 | Crash-insurance (SKEW) dial | "SKEW at a record" warnings (R) | 3% |
| 232 | Small-cap fear premium | Fear gauge of small caps dear against the VIX (my own) | 5% |
| 233 | Tech fear premium | Same for the Nasdaq (my own) | 5% |
| 234 | Bond fear premium | Same for long bonds (my own) | 5% |
| 235 | Most-feared assets | Variance premium across assets: buy what is feared most against its own past | 6% |
| 236 | Insurance-dear assets | Bollerslev, Tauchen, Zhou 2009 variance premium, across 13 funds | 6% |
| 237 | Oil panic -> buy | Fear-stretch rule on oil (R) | 4% |
| 238 | Heavy short selling -> buy | Contrarian read of daily short-sale volume (R) | 4% |
| 239 | Put/call panic -> buy | Classic contrarian gauge (R) | 5% |
| 240 | Steep curve -> long bonds | Fama and Bliss 1987; Campbell and Shiller 1991: a steep curve pays bondholders | 6% |
| 241 | Strong Treasury auction -> long bonds | Demand revealed at auction follows through (R); Lou, Yan, Zhang 2013 on auction cycles | 5% |
| 242 | Month-end dollar | Melvin and Prins 2015: foreign funds sell dollars at month-end after US stocks beat | 6% |
| 243 | Gold/silver stretched -> silver | "Ratio above 80" rule (R) | 4% |
| 244 | Miners cheap to gold -> miners | Mean reversion of miners against the metal (R) | 4% |
| 245 | Five-year loser countries | Richards 1997: country winner-loser reversal | 6% |
| 246 | Calm countries | Low-volatility effect across country funds | 5% |
| 247 | Last month's best countries | Country momentum at one month (Bhojraj and Swaminathan 2006) | 5% |
| 248 | High-beta stocks on Fed days | Savor and Wilson 2014: beta is paid on announcement days | 6% |
| 249 | Cold snap -> natural gas | Weather-driven demand (R) | 4% |
| 250 | Crowded bond shorts -> bonds | Fast-money positioning extremes reverse (R) | 4% |
| 251 | Last week's losers | Lehmann 1990 weekly reversal | 5% |
| 252 | Last month's losers | Jegadeesh 1990 | 5% |
| 253 | Out-of-step stocks | Low correlation as a diversifier premium (my own) | 4% |
| 254 | Steady volume | Chordia, Subrahmanyam, Anshuman 2001: erratic volume earns less | 4% |
| 255 | Down-day resilience | Stocks that hold up on bad days (my own; relative of low beta) | 5% |
| 256 | Boring stocks | Bali, Cakici, Whitelaw 2011 (MAX effect) | 6% |
| 257 | Neglected large stocks | Liquidity premium inside the liquid universe (Amihud 2002) | 5% |
| 258 | Issuer tender offers | Lakonishok and Vermaelen 1990; Peyer and Vermaelen 2009 | 10% |
| 259 | Earnings streak | Loh and Warachka 2012: streaks of surprises drift more | 6% |
| 260 | Earnings-dip bounce | "Buy the earnings dip" (R); the papers say the opposite (drift) | 3% |
| 261 | Friday announcers | DellaVigna and Pollet 2009: Friday news is under-noticed | 5% |
| 262 | Loud earnings | Garfinkel and Sokobin 2006: high announcement volume, higher later returns | 5% |
| 263 | After the lock-up | Field and Hanka 2001: price falls into the unlock; does it recover after? | 4% |
| 264 | Big-drop bounce | Bremer and Sweeney 1991 | 5% |
| 265 | Filing flurry | A burst of company announcements (my own) | 3% |
| 266 | Graduation to liquid | Newly eligible for big funds (my own) | 4% |
| 267 | CHIMERA: jump pause | Step out after an 8% day (add-on; my own) | 4% |
| 268 | CHIMERA: no lottery picks | Drop the picks that look like lottery tickets (add-on) | 6% |
| 269 | CHIMERA: no hottest picks | Skip-the-last-month logic applied inside the picks (add-on) | 5% |
| 270 | Top traders vs the crowd | Binance publishes both ratios; "follow the big accounts" (R) | 6% |
| 271 | Shorts piling in | Squeeze set-up: open interest up, price down (R) | 5% |
| 272 | Leverage flush | "A wipe-out of leverage marks the low" (R) | 6% |
| 273 | Aggressive futures buyers | Market-order imbalance in futures (R) | 4% |
| 274 | Paid to be long | Negative funding marks fear (R) | 6% |
| 275 | Exchange-inflow dial | Large deposits precede selling (R) | 4% |
| 276 | Holder growth | Liu and Tsyvinski 2021: network growth | 5% |
| 277 | Bitcoin's share of trading | "Dominance rising = flight to quality" (R) | 4% |
| 278 | Alt-season switch | Ether/Bitcoin trend as the risk-appetite switch (R) | 5% |
| 279 | Busier network: Ether or Bitcoin | Relative user growth (my own, after Liu and Tsyvinski) | 4% |
| 280 | CME asset managers adding | Institutional flow follows through (R) | 4% |
| 281 | Expected over actual swings | Variance premium on Bitcoin; relative of #32 | 4% |
| 282 | Korean volume dial | Korean retail frenzy marks tops (R); volume, not the price premium of #63 | 4% |
| 283 | Alt-froth dial | Funding on other coins far above Bitcoin's = froth (my own) | 4% |
| 284 | Coin breadth | Breadth confirms (R) | 4% |
| 285 | Half-price Bitcoin | "Buy when it is 50% off" (R) | 5% |
| 286 | Asia leads the day | Intraday momentum (Gao and others 2018), by session | 4% |
| 287 | Liquidation bounce | Forced selling overshoots (R) | 4% |
| 288 | Extreme-greed dial | Fear-and-greed index (R); mirror of #122 | 4% |
| 289 | Fourth quarter | "Uptober" seasonal (R) | 3% |
| 290 | Low beta to Bitcoin | Low-beta effect among large coins | 5% |
| 291 | Out of step with Bitcoin | Diversifier coins (my own) | 4% |
| 292 | High unit price | Retail prefers cheap-looking coins (R); buy the opposite | 4% |
| 293 | Down-day resilience (coins) | Coins that hold up when Bitcoin falls (my own) | 5% |
| 294 | Weekday coins | Weekend volume = retail; buy the institutional coins (my own) | 5% |
| 295 | Beaten-down coins | The mirror of "the hot coin sags" (#67, #137, #140) | 6% |
| 296 | US-hours coins | US-session volume = institutions (my own) | 4% |
| 297 | Least speculative | Low futures-to-spot volume; cousin of #140 on other data | 8% |
| 298 | Out of Korea's spotlight | Korean retail attention marks froth (R) | 6% |
| 299 | Stablecoins arriving on a network | Money arriving before prices move (R) | 5% |
| 300 | Smaller coins | Liu, Tsyvinski, Wu 2022: size effect in crypto | 5% |

Sources for batch 4 (looked up tonight):
- Return seasonalities: https://www.nber.org/papers/w20815.pdf
- Tender-offer buybacks: https://ideas.repec.org/a/oup/rfinst/v22y2009i4p1693-1745.html
- Average correlation and market returns: https://ideas.repec.org/a/eee/jfinec/v96y2010i3p364-380.html
- Month-end currency hedging: https://ideas.repec.org/a/eee/finmar/v22y2015icp50-72.html
- Crypto size and momentum factors: https://www.nber.org/papers/w25882.pdf
- Lunar phases: https://personal.lse.ac.uk/yuan/papers/lunar.pdf ; geomagnetic storms: https://ideas.repec.org/p/fip/fedawp/2003-5.html
- Treasury auction cycles: https://researchonline.lse.ac.uk/id/eprint/46329
- Binance top-trader ratio (what the series is): https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Top-Trader-Long-Short-Ratio
- Named without a link (from memory, not looked up tonight): every other paper named in the table.


## RESULTS, batch 5 (run 2026-11-17, `scripts/signal_bench5.py`, log `logs/signal_bench5.txt`)
All 50 judged (rules frozen in commit 6b96b35; fake-price run kept nothing; no signal uses later data).
250 signals have now been judged on one scorecard; 30 passed the rule. Thirteen in this batch, which are
three findings:

| # | Signal | Result | The catch |
|---|---|---|---|
| 302 | Weak close in US index funds: close in the bottom fifth of the day's range, hold the next day | KEEP: +0.19% next day against +0.01%; every third of 2000-2026; +0.67 bought at the next open | The same finding as #211, in its strongest form |
| 301, 350, 330, 303 | RSI(2) under 10; three of five dip signs; bottom of the 20-day range; under the lower band | KEEP | The same finding; the first two are mostly #211's own days |
| 312 | Weak close on 24 funds | KEEP | It is the stock funds (sectors, foreign, property). Nothing in bonds, commodities, currencies |
| 345, 346, 349 | Pattern table, logistic model, look-alike days | KEEP | They learned the dip bounce and are weaker than the plain rule; no extra |
| 309 | Overbought exit | KEEP by the rule | Does not hold up bought at the next open |
| 342, 341 | Bitcoin and Ether while above the cloud / above the 20-day average | KEEP: same return as holding, worst drop -48% against -88% | Two bear markets avoided is the whole gain; a relative of the closed 200-day switch |
| 334 | Range-forecast dial | KEEP: Sharpe 0.76 against 0.64 | No better than a plain volatility dial; hurts on CHIMERA's picker |
| 340, 305, 336, 347, 339 | Supertrend on coins, down 3% in three days, RSI(2) on coins, logistic model on 24 funds, MACD on coins | Luck p 0.02-0.05, not kept | |
| the other 32 | | No | |

Trend indicators on the 24 funds: 0 of 9. Bar patterns: 0 of 8. Dip rules on coins: 0 of 4.
Holding the four index funds only after any of the five dip signs (INFO, defined after the results): in
the market 32% of days for +9.4% a year, Sharpe 0.68, worst drop -23%, 25 of 27 years positive; but its
monthly correlation with CHIMERA is +0.45, so it is not a diversifier.

## BATCH 5 (added 2026-11-17): 50 chart signals (301-350): dips, trend indicators, ranges, direction models
Blake, 10:38 and 11:00 ET: "50 more signals: ranges, indicators, prediction, directional prediction; do
research, then test them". The list, groups and pass rule were fixed in a plan before any run (project
doc `claude/2026-11-17-signal-bench-batch5-plan.md`); the exact settings are in the header of
`scripts/signal_bench5.py`, frozen before the run. Groups: IDX = SPY, QQQ, IWM, DIA (2000-2026); X = 24
funds across stocks, bonds, gold, oil, commodities, property, sectors, currencies (2007-2026); COIN =
Bitcoin and Ether (2017-2026). Each signal runs on every member of its group and the results are averaged.
Known in advance: #211 passed in batch 4 and 301-310, 330 and 350 are its relatives, so higher odds there
do not mean a new finding; each prints its score with #211's days taken out. The trend indicators get low
odds: Bajgrowicz and Scaillet 2012 find technical rules vanish after costs and a false-discovery cut.
(R) = rumour mill or trader's rule.

| # | Idea (group) | Why it might work / source | Odds |
|---|---|---|---|
| 301 | RSI(2) under 10 (IDX) | Connors' RSI(2) rule (R); relative of #211 | 15% |
| 302 | Weak close (IDX) | Close position in the day's range (IBS) as a next-day signal (Kinlay; QuantConnect forum) (R) | 15% |
| 303 | Under the lower band (IDX) | Bollinger's lower band as oversold (R) | 15% |
| 304 | 10-day closing low (IDX) | New short-term low, then a bounce (R) | 8% |
| 305 | Down 3% in three days (IDX) | Fast fall, then a bounce (R) | 15% |
| 306 | Washout day (IDX) | Capitulation day (R) | 8% |
| 307 | Stochastic turning up (IDX) | Stochastic oversold cross (R) | 8% |
| 308 | First up day after 3 down (IDX) | Confirmation day after a run of falls (R) | 8% |
| 309 | Overbought exit (IDX) | Step aside when overbought (R) | 8% |
| 310 | RSI(14) swing (IDX) | Classic RSI(14) swing (R) | 8% |
| 311 | RSI(2) under 10, 24 funds (X) | The same dip rule outside US stock indexes | 4% |
| 312 | Weak close, 24 funds (X) | The same | 4% |
| 313 | Band swing, 24 funds (X) | Band mean reversion (R) | 4% |
| 314 | Three down days, 24 funds (X) | #211's rule on 24 other funds | 4% |
| 315 | MACD (X) | MACD (Appel); Neely and others 2014 find indicators forecast the stock premium | 4% |
| 316 | Parabolic SAR (X) | Wilder's parabolic SAR (R) | 4% |
| 317 | Supertrend (X) | Supertrend (R) | 4% |
| 318 | Above the cloud (X) | Ichimoku cloud (R) | 4% |
| 319 | Aroon (X) | Aroon (Chande) (R) | 4% |
| 320 | CCI above 100 (X) | CCI (Lambert) (R) | 4% |
| 321 | Donchian 55 / 20 (X) | Donchian / Turtle rules | 4% |
| 322 | Keltner breakout (X) | Keltner channel breakout (R) | 4% |
| 323 | Golden cross (X) | Golden cross (R); a relative of the closed 200-day switch | 4% |
| 324 | Narrowest day of 7, uptrend (IDX) | Crabel's narrowest range of 7 (R) | 4% |
| 325 | Inside day, then breakout (X) | Inside-day breakout (R) | 4% |
| 326 | Squeeze, then breakout (X) | Bollinger squeeze (R) | 4% |
| 327 | Outside day up (IDX) | Outside day (R) | 4% |
| 328 | Wide up day (X) | Wide-range up bar as demand (R) | 4% |
| 329 | Top of the 20-day range (X) | Strength inside the recent range | 4% |
| 330 | Bottom of the 20-day range (IDX) | Weakness inside the recent range; relative of #211 | 8% |
| 331 | Open above yesterday's high (IDX) | Gap above the prior high (R) | 4% |
| 332 | Monthly breakout (X) | Monthly range breakout (R) | 4% |
| 333 | Wide day expected (IDX) | Range forecast (Corsi 2009 style): are wide days paid? | 4% |
| 334 | Range-forecast dial (IDX) | The same forecast as a size dial | 4% |
| 335 | Wide day expected, coins (COIN) | The same on coins | 4% |
| 336 | RSI(2) under 10, coins (COIN) | Dip rule on coins | 4% |
| 337 | Weak close, coins (COIN) | The same | 4% |
| 338 | Band swing, coins (COIN) | The same | 4% |
| 339 | MACD, coins (COIN) | Detzel and others 2021: moving averages predict Bitcoin | 4% |
| 340 | Supertrend, coins (COIN) | Supertrend on coins (R) | 4% |
| 341 | Above the 20-day average, coins (COIN) | Detzel and others 2021 | 4% |
| 342 | Above the cloud, coins (COIN) | Cloud on coins (R) | 4% |
| 343 | Three down days, coins (COIN) | #211's rule on coins | 4% |
| 344 | Narrowest day of 7, coins (COIN) | Narrow day on coins (R) | 4% |
| 345 | Pattern table (IDX) | Simple conditional table of next-day direction (my own) | 8% |
| 346 | Logistic model, index funds (IDX) | Direction model from 8 chart inputs (my own) | 8% |
| 347 | Logistic model, 24 funds (X) | The same on 24 funds | 4% |
| 348 | Logistic model, coins (COIN) | The same on coins | 4% |
| 349 | Look-alike days (IDX) | Nearest-neighbour look-alike days (my own) | 8% |
| 350 | Three of five dip signs (IDX) | Agreement of several dip signs (R) | 15% |

Sources for batch 5 (looked up by the chat that wrote the plan):
- Close position in the day's range: https://jonathankinlay.com/?p=2199 ; https://www.quantconnect.com/forum/discussion/5675/mean-reversion-effect-in-etf-price-series/
- RSI(2) rule: https://www.cxoadvisory.com/?p=2679
- Technical rules after costs and a false-discovery cut: https://archive-ouverte.unige.ch/unige:79889
- Technical indicators forecasting the stock premium: https://files.stlouisfed.org/files/htdocs/wp/2010/2010-008.pdf
- Moving averages predicting Bitcoin: https://ideas.repec.org/a/bla/finmgt/v50y2021i1p107-137.html


## RESULTS, batch 6 (run 2026-11-17, `scripts/signal_bench6.py`, log `logs/signal_bench6.txt`)
All 150 judged (rules frozen in commit edf21e1; fake-price run kept nothing; no signal uses later data).
400 signals have now been judged; 76 passed the rule. Forty-six in this batch, and no new finding:

| Family | Passed | What they are |
|---|---|---|
| Dips | 32 of 56 | 31 are the known dip bounce in stocks, now also seen in sector funds, foreign stock funds and the 10 largest stocks. One coin dip (#401) is mostly 2021 and Dogecoin |
| Trends | 12 of 52 | All on coins: holding Bitcoin, Ether or 8 large coins only in an uptrend. Trend rules on every other group: 0 of 30 |
| Bar patterns | 2 of 42 | #496 is the coin trend on a short clock; #483 does not hold up. No candlestick or bar pattern works |

What batch 6 adds to what was known:
- The dip bounce is the market's, not the laggard's. A sector, stock or coin that falls while its market
  rises does not bounce (scores -0.08, -0.81, -0.96).
- In foreign stock funds the bounce is the biggest at the close (#385: +0.97; alone +9.6% a year, Sharpe
  1.01, worst drop 16%) and mostly gone bought at the next open (+0.32): it is the overnight gap.
- In US index funds, sectors and large stocks about two-thirds survives buying at the next open.
- The coin trend filter does not depend on the rule: 50-day average, 100-day, crossovers, 30-day
  momentum, cloud, on two coins or eight. Same return as holding, about half the worst drop. The 50-day
  average (#407) is the simplest that also holds on 2022-26 alone.
- Pullbacks in an uptrend, corrections, gap recoveries and every bar pattern: nothing.

## BATCH 6 (added 2026-11-17): 150 chart signals (351-500): 56 dips, 52 trends, 42 bar patterns
Blake, 11:59 ET: "lastly 150 signals that are focused towards dips, trends and bar patterns, and test
them". Exact rules: header of `scripts/signal_bench6.py`, frozen before the run. Groups: IDX (4 US index
funds), SECT (9 sector funds, 1999-), WORLD (11 foreign stock funds, 2004-), STK (10 very large US
stocks, 2004-), X (24 funds), COIN (Bitcoin, Ether), ALT (8 large coins, 2020-).
Known in advance from batch 5: US stock funds bounce after a weak day; coins held only in an uptrend have
half the worst drop; trend indicators and bar patterns did nothing on funds. So odds are not given one by
one: dips in US stock funds are expected to pass as relatives of #211 / #302 (each prints its score with
the known dip days taken out, which is the number that matters); coin trend rules about 15% each as
relatives of #342; everything else about 3%. Candlestick patterns have a poor record in the papers
(Marshall, Young, Rose 2006 found no value in US stocks).

| # | Signal | Group | Family |
|---|---|---|---|
| 351 | Two down days | IDX | dip |
| 352 | Four down days | IDX | dip |
| 353 | Close below yesterday's low | IDX | dip |
| 354 | Close below the 3-day low | IDX | dip |
| 355 | Gap down and fall | IDX | dip |
| 356 | Gap down and recover | IDX | dip |
| 357 | Fall of 1.5% | IDX | dip |
| 358 | Fall of 2.5% | IDX | dip |
| 359 | 5-day return in bottom tenth | IDX | dip |
| 360 | 3% under the 10-day average | IDX | dip |
| 361 | Pullback in an uptrend | IDX | dip |
| 362 | Dip in a downtrend | IDX | dip |
| 363 | RSI(3) under 20 | IDX | dip |
| 364 | RSI(5) under 25 | IDX | dip |
| 365 | Two-day RSI(2) under 35 | IDX | dip |
| 366 | Williams %R under -90 | IDX | dip |
| 367 | Very weak close | IDX | dip |
| 368 | Weak close two days running | IDX | dip |
| 369 | Weak close on a wide down day | IDX | dip |
| 370 | 20-day closing low | IDX | dip |
| 371 | Double seven | IDX | dip |
| 372 | RSI(2) dip, out above 5-day avg | IDX | dip |
| 373 | RSI(2) dip, out above prior high | IDX | dip |
| 374 | Weak close, out on first up close | IDX | dip |
| 375 | Correction (10% under 1-year high) | IDX | dip |
| 376 | 5% under the 10-day high | IDX | dip |
| 377 | Weak close, sectors | SECT | dip |
| 378 | Three down days, sectors | SECT | dip |
| 379 | RSI(2) under 10, sectors | SECT | dip |
| 380 | Under the lower band, sectors | SECT | dip |
| 381 | Yesterday's worst sector | SECT | dip |
| 382 | Two worst sectors of 5 days | SECT | dip |
| 383 | Sector fell, S&P rose | SECT | dip |
| 384 | Sector fell with the S&P | SECT | dip |
| 385 | Weak close, foreign funds | WORLD | dip |
| 386 | Three down days, foreign funds | WORLD | dip |
| 387 | RSI(2) under 10, foreign funds | WORLD | dip |
| 388 | Open under yesterday's low, foreign | WORLD | dip |
| 389 | Down 3% in three days, foreign | WORLD | dip |
| 390 | Under the lower band, foreign | WORLD | dip |
| 391 | Weak close, large stocks | STK | dip |
| 392 | Three down days, large stocks | STK | dip |
| 393 | RSI(2) under 10, large stocks | STK | dip |
| 394 | Fall of 3%, large stocks | STK | dip |
| 395 | Under the lower band, large stocks | STK | dip |
| 396 | Pullback in an uptrend, stocks | STK | dip |
| 397 | Down 5% in a week, stocks | STK | dip |
| 398 | Stock fell, S&P rose | STK | dip |
| 399 | Weak close, 8 coins | ALT | dip |
| 400 | Three down days, 8 coins | ALT | dip |
| 401 | Fall of 8%, 8 coins | ALT | dip |
| 402 | Down 15% in three days, coins | ALT | dip |
| 403 | RSI(2) dip in an uptrend, coins | ALT | dip |
| 404 | Weak close above the cloud, coins | ALT | dip |
| 405 | Coin fell, Bitcoin rose | ALT | dip |
| 406 | 20% under the 20-day high, coins | ALT | dip |
| 407 | Above the 50-day average, BTC ETH | COIN | trend |
| 408 | Above the 100-day average, BTC ETH | COIN | trend |
| 409 | 10-day above 30-day, BTC ETH | COIN | trend |
| 410 | 20-day above 50-day, BTC ETH | COIN | trend |
| 411 | Above 30 days ago, BTC ETH | COIN | trend |
| 412 | Above 90 days ago, BTC ETH | COIN | trend |
| 413 | 20-day average rising, BTC ETH | COIN | trend |
| 414 | Heikin-Ashi up, BTC ETH | COIN | trend |
| 415 | Kaufman average rising, BTC ETH | COIN | trend |
| 416 | Hull average rising, BTC ETH | COIN | trend |
| 417 | 20-day slope up, BTC ETH | COIN | trend |
| 418 | Above the cloud, not overheated | COIN | trend |
| 419 | Conversion above base line, BTC ETH | COIN | trend |
| 420 | Above the 10-week average, BTC ETH | COIN | trend |
| 421 | Above the cloud, 8 coins | ALT | trend |
| 422 | Above the 20-day average, 8 coins | ALT | trend |
| 423 | Supertrend, 8 coins | ALT | trend |
| 424 | MACD, 8 coins | ALT | trend |
| 425 | Above the 50-day average, 8 coins | ALT | trend |
| 426 | Above 30 days ago, 8 coins | ALT | trend |
| 427 | Coins while Bitcoin is above its cloud | ALT | trend |
| 428 | 3 strongest of 8 coins | ALT | trend |
| 429 | MACD, index funds | IDX | trend |
| 430 | Supertrend, index funds | IDX | trend |
| 431 | Above the cloud, index funds | IDX | trend |
| 432 | 10-day above 30-day, index funds | IDX | trend |
| 433 | Above 12 months ago, index funds | IDX | trend |
| 434 | Above 3 months ago, index funds | IDX | trend |
| 435 | Recent 50-day high, index funds | IDX | trend |
| 436 | Heikin-Ashi up, index funds | IDX | trend |
| 437 | 20-day average rising, index funds | IDX | trend |
| 438 | Calm uptrend, index funds | IDX | trend |
| 439 | Above 12 months ago, 24 funds | X | trend |
| 440 | Above 3 months ago, 24 funds | X | trend |
| 441 | 10-day above 30-day, 24 funds | X | trend |
| 442 | Above the 100-day average, 24 funds | X | trend |
| 443 | Heikin-Ashi up, 24 funds | X | trend |
| 444 | Kaufman average rising, 24 funds | X | trend |
| 445 | 60-day slope up, 24 funds | X | trend |
| 446 | Recent 6-month high, 24 funds | X | trend |
| 447 | Above the 50-day average, sectors | SECT | trend |
| 448 | MACD, sectors | SECT | trend |
| 449 | Sector beat the S&P over 20 days | SECT | trend |
| 450 | Sector / S&P at a 50-day high | SECT | trend |
| 451 | Above the cloud, foreign funds | WORLD | trend |
| 452 | Above the 50-day average, foreign | WORLD | trend |
| 453 | Above 12 months ago, foreign funds | WORLD | trend |
| 454 | MACD, foreign funds | WORLD | trend |
| 455 | Above the cloud, large stocks | STK | trend |
| 456 | Above the 50-day average, stocks | STK | trend |
| 457 | Above 12 months ago, large stocks | STK | trend |
| 458 | Recent 50-day high, large stocks | STK | trend |
| 459 | Hammer after a fall | IDX | pattern |
| 460 | Shooting star: out | IDX | pattern |
| 461 | Bullish engulfing | IDX | pattern |
| 462 | Bearish engulfing: out | IDX | pattern |
| 463 | Doji after three down days | IDX | pattern |
| 464 | Morning star | IDX | pattern |
| 465 | Piercing line | IDX | pattern |
| 466 | Three white soldiers | IDX | pattern |
| 467 | Three black crows, bought | IDX | pattern |
| 468 | Inside day | IDX | pattern |
| 469 | Inside day after a down day | IDX | pattern |
| 470 | Outside day down | IDX | pattern |
| 471 | Key reversal up | IDX | pattern |
| 472 | Swing low confirmed | IDX | pattern |
| 473 | Narrowest day of 4 | IDX | pattern |
| 474 | Two inside days | IDX | pattern |
| 475 | Gap up that holds | IDX | pattern |
| 476 | Gap down that fills | IDX | pattern |
| 477 | Close above yesterday's high | IDX | pattern |
| 478 | Close above the 3-day high | IDX | pattern |
| 479 | Three-bar reversal | IDX | pattern |
| 480 | Strong close | IDX | pattern |
| 481 | Hammer, 24 funds | X | pattern |
| 482 | Bullish engulfing, 24 funds | X | pattern |
| 483 | Inside day, 24 funds | X | pattern |
| 484 | Narrowest day of 4, 24 funds | X | pattern |
| 485 | Close above the 3-day high, 24 funds | X | pattern |
| 486 | Key reversal up, 24 funds | X | pattern |
| 487 | Gap down that fills, 24 funds | X | pattern |
| 488 | Strong close, 24 funds | X | pattern |
| 489 | Hammer, BTC ETH | COIN | pattern |
| 490 | Bullish engulfing, BTC ETH | COIN | pattern |
| 491 | Inside day, BTC ETH | COIN | pattern |
| 492 | Narrowest day of 4, BTC ETH | COIN | pattern |
| 493 | Close above the 3-day high, BTC ETH | COIN | pattern |
| 494 | Key reversal up, BTC ETH | COIN | pattern |
| 495 | Strong close, BTC ETH | COIN | pattern |
| 496 | Three up closes, BTC ETH | COIN | pattern |
| 497 | Weak weekly close, index funds | IDX | pattern |
| 498 | Three down weeks, index funds | IDX | pattern |
| 499 | Strong weekly close, BTC ETH | COIN | pattern |
| 500 | Inside week, index funds | IDX | pattern |

Sources for batch 6:
- Candlestick strategies tested: https://ideas.repec.org/a/eee/jbfina/v30y2006i8p2303-2323.html
- Time-series momentum (price above N months ago): https://econpapers.repec.org/RePEc:eee:jfinec:v:104:y:2012:i:2:p:228-250
- Connors' dip rules (double seven, cumulative RSI) tested by others: https://strategyquant.com/blog/larry-connors-double-7-strategy-tested-on-spy-and-8-other-markets/ ; https://cxoadvisory.com/technical-trading/a-few-notes-on-short-term-trading-strategies-that-work
- Named without a link: Crabel (narrow-range days), Bulkowski (bar patterns), Kaufman (adaptive average), Hull (Hull average).


## RESULTS, batch 7 (run 2026-11-17, `scripts/signal_bench7.py`, log `logs/signal_bench7.txt`)
All 100 judged (rules frozen in commit d8665f8; fake-price run kept nothing; no signal uses later data).
500 signals have now been judged; 80 passed the rule. Four in this batch:

| # | Signal | Result | The catch |
|---|---|---|---|
| 541 | Index fund held overnight after an up day that closed under its day's average price | KEEP: +0.088% a trade after costs, 57% gain, 10 of 11 years, 2.5 trades a week over 4 funds | Small: +2.8% a year alone |
| 539 | Index fund held overnight after the last half hour fell 0.3%+ | KEEP: +0.188% a trade, 59% gain, 1.8 trades a week | Much the same nights as the weak close |
| 596 | Any of 8 large coins for 6 hours after it falls 6%+ in 6 hours | KEEP: +0.74% a trade after costs, 61% gain, 5.3 trades a week, 7 of 8 coins | Most of it in 2021; needs fills in a falling market; two relatives failed before |
| 568 | Bitcoin and Ether while the 20-hour average is above the 100-hour | KEEP: Sharpe 1.19 against 0.79 holding | The known coin trend on a 4-day clock; losing in 2025 and 2026 |
| 502, 505, 507 | Weak close / three down days -> overnight | Luck p 0.04-0.10, not kept | Same idea as 541 and 539 |
| 504, 506, 529, 567, 570, 571, 575 | | Beat luck, failed a leg | |
| the other 86 | | No | |

What the intraday tests say:
- The dip bounce after a weak close is earned about 40% the night after and about half in the next
  session from 10:30 on; the first hour adds nothing.
- Weakness during the session continues into the close (down 1% at noon, 14:00 or 15:00 -> to the close
  all lose). The buying comes after the bell.
- Nothing that trades inside the session survives costs: intraday momentum, same-session dips,
  time-of-day windows, volume spikes, first-hour range, fund against fund, bonds against stocks.
- On coins, fast trend rules, hourly dip rules, sessions and lead-lag between sessions all fail.
- For about 10 trades a week the usable indicators are: late-day weakness in index funds -> buy the
  close and sell the next open (about 6 trades a week; put together after the results it made +6.3% a
  year with a 9% worst drop, half of it in 2020); and the coin crash bounce (about 5 a week).

## BATCH 7 (added 2026-11-17): 100 intraday signals (501-600) for a strategy trading about 10 times a week
Blake, 12:14 ET: "100 more signals for a total of 500 that can be used as indicators in a strategy that is
higher frequency, say 10 trades a week; test those". Exact rules: header of `scripts/signal_bench7.py`,
frozen before the run. Data: 30-minute bars of SPY, QQQ, IWM, DIA from Alpaca (2016-2026; each day is the
overnight gap plus 13 bars) and hourly bars of Bitcoin, Ether and 8 large coins from Binance.
The luck test compares each rule with the same hours on other days, so it measures the condition, not
the time of day; pure time-of-day rules are tested against other hours of the same day. Each result
prints trades a week and the net return per trade.
Known in advance: the dip bounce in stocks (501-508 ask when in the next day it arrives) and the coin
trend filter (566-575 ask whether it works on an hourly clock). Odds for the rest are low, about 3-5%
each: intraday edges are small against costs, and the ledger has already closed the S&P intraday trend,
the open-gap family and a 15-minute crypto family.

| # | Signal | On |
|---|---|---|
| 501 | Weak at 15:30 -> last half hour | index funds, 30-minute bars |
| 502 | Weak close -> overnight | index funds, 30-minute bars |
| 503 | Weak close -> next first hour | index funds, 30-minute bars |
| 504 | Weak close -> next day after 10:30 | index funds, 30-minute bars |
| 505 | Three down days -> overnight | index funds, 30-minute bars |
| 506 | Three down days -> next open to close | index funds, 30-minute bars |
| 507 | Weak close -> overnight + first hour | index funds, 30-minute bars |
| 508 | Down day -> overnight | index funds, 30-minute bars |
| 509 | Down 1% at noon -> to the close | index funds, 30-minute bars |
| 510 | Down 1% at 14:00 -> to the close | index funds, 30-minute bars |
| 511 | Down 1% at 15:00 -> last hour | index funds, 30-minute bars |
| 512 | First hour down 0.5% -> rest of day | index funds, 30-minute bars |
| 513 | Gap down, first bar down -> rest | index funds, 30-minute bars |
| 514 | Gap down, first bar up -> rest | index funds, 30-minute bars |
| 515 | A bar falls 0.4% -> next 2 bars | index funds, 30-minute bars |
| 516 | Three falling bars -> next bar | index funds, 30-minute bars |
| 517 | 30-minute RSI(6) under 15 -> next 2 bars | index funds, 30-minute bars |
| 518 | Under the 30-minute lower band -> next 2 | index funds, 30-minute bars |
| 519 | 0.5% under average price at 14:00 | index funds, 30-minute bars |
| 520 | Day's low in the 15:00 bar -> to next open | index funds, 30-minute bars |
| 521 | Morning reversal -> noon to close | index funds, 30-minute bars |
| 522 | Afternoon washout -> to the close | index funds, 30-minute bars |
| 523 | First hour up 0.5% -> rest of day | index funds, 30-minute bars |
| 524 | 0.3% above average price at 14:00 | index funds, 30-minute bars |
| 525 | Day's high in the 15:00 bar -> last half hour | index funds, 30-minute bars |
| 526 | Three rising bars -> next bar | index funds, 30-minute bars |
| 527 | Gap up 0.5% -> first hour | index funds, 30-minute bars |
| 528 | Up 1% at noon -> to the close | index funds, 30-minute bars |
| 529 | Afternoon thrust -> to the close | index funds, 30-minute bars |
| 530 | A bar rises 0.4% -> next 2 bars | index funds, 30-minute bars |
| 531 | First half hour | index funds, 30-minute bars |
| 532 | 12:00-13:00 | index funds, 30-minute bars |
| 533 | Last hour | index funds, 30-minute bars |
| 534 | Last half hour | index funds, 30-minute bars |
| 535 | 10:00-11:00 | index funds, 30-minute bars |
| 536 | Up day -> overnight | index funds, 30-minute bars |
| 537 | Strong close -> next first hour | index funds, 30-minute bars |
| 538 | Last bar up 0.3% -> overnight | index funds, 30-minute bars |
| 539 | Last bar down 0.3% -> overnight | index funds, 30-minute bars |
| 540 | Above average price, down day -> overnight | index funds, 30-minute bars |
| 541 | Under average price, up day -> overnight | index funds, 30-minute bars |
| 542 | Heavy first bar that falls -> rest | index funds, 30-minute bars |
| 543 | Heavy first bar that rises -> rest | index funds, 30-minute bars |
| 544 | Heavy last bar, down day -> overnight | index funds, 30-minute bars |
| 545 | 2x-volume bar that falls -> next 2 | index funds, 30-minute bars |
| 546 | 2x-volume bar that rises -> next 2 | index funds, 30-minute bars |
| 547 | Quiet morning -> noon to close | index funds, 30-minute bars |
| 548 | Quiet first hour -> rest of day | index funds, 30-minute bars |
| 549 | Wild first hour, upper half -> rest | index funds, 30-minute bars |
| 550 | Wild first hour, lower half -> rest | index funds, 30-minute bars |
| 551 | After the narrowest day of 7 -> open to close | index funds, 30-minute bars |
| 552 | Weakest fund at noon -> to the close | index funds, 30-minute bars |
| 553 | Strongest fund at noon -> to the close | index funds, 30-minute bars |
| 554 | Bonds up, fund down at noon -> to close | index funds, 30-minute bars |
| 555 | Bonds down, fund down at noon -> to close | index funds, 30-minute bars |
| 556 | Down 4% over 6 hours -> next 6 | Bitcoin and Ether, hourly |
| 557 | Hourly RSI(14) under 25, out above 50 | Bitcoin and Ether, hourly |
| 558 | Under the 20-hour lower band -> next 4 | Bitcoin and Ether, hourly |
| 559 | 24-hour return in bottom tenth -> next 12 | Bitcoin and Ether, hourly |
| 560 | 72-hour low -> next 6 | Bitcoin and Ether, hourly |
| 561 | 3% under the 24-hour average price -> next 6 | Bitcoin and Ether, hourly |
| 562 | Three falling hours -> next hour | Bitcoin and Ether, hourly |
| 563 | Capitulation hour -> next 4 | Bitcoin and Ether, hourly |
| 564 | Sellers in control -> next 6 | Bitcoin and Ether, hourly |
| 565 | 1.5% down hour in an uptrend -> next 4 | Bitcoin and Ether, hourly |
| 566 | Above the 50-hour average | Bitcoin and Ether, hourly |
| 567 | Above the 200-hour average | Bitcoin and Ether, hourly |
| 568 | 20-hour above 100-hour average | Bitcoin and Ether, hourly |
| 569 | Above 24 hours ago | Bitcoin and Ether, hourly |
| 570 | Above 72 hours ago | Bitcoin and Ether, hourly |
| 571 | Above 168 hours ago | Bitcoin and Ether, hourly |
| 572 | Hourly MACD | Bitcoin and Ether, hourly |
| 573 | Above the 24-hour average price | Bitcoin and Ether, hourly |
| 574 | Kaufman average rising, hourly | Bitcoin and Ether, hourly |
| 575 | Above the 50-day and 50-hour averages | Bitcoin and Ether, hourly |
| 576 | 2% up hour -> next 3 | Bitcoin and Ether, hourly |
| 577 | Up 3% over 6 hours -> next 6 | Bitcoin and Ether, hourly |
| 578 | Buyers in control -> next 6 | Bitcoin and Ether, hourly |
| 579 | 3x-volume up hour -> next 3 | Bitcoin and Ether, hourly |
| 580 | 24-hour return in top tenth -> next 12 | Bitcoin and Ether, hourly |
| 581 | US hours only | Bitcoin and Ether, hourly |
| 582 | Asian hours only | Bitcoin and Ether, hourly |
| 583 | European hours only | Bitcoin and Ether, hourly |
| 584 | US session up -> next Asian session | Bitcoin and Ether, hourly |
| 585 | Asian session down -> European session | Bitcoin and Ether, hourly |
| 586 | European session up -> US session | Bitcoin and Ether, hourly |
| 587 | Weekend up -> Monday | Bitcoin and Ether, hourly |
| 588 | Weekend down -> Monday | Bitcoin and Ether, hourly |
| 589 | Uptrend and hourly RSI under 30 -> next 24 | Bitcoin and Ether, hourly |
| 590 | Downtrend and hourly RSI under 30 -> next 24 | Bitcoin and Ether, hourly |
| 591 | Uptrend and down 3% in 24 hours -> next 24 | Bitcoin and Ether, hourly |
| 592 | Stronger of Bitcoin and Ether, daily | Bitcoin and Ether, hourly |
| 593 | Weakest of 8 coins, daily | 8 coins, hourly |
| 594 | Two strongest of 8 coins, daily | 8 coins, hourly |
| 595 | Above the 200-hour average, 8 coins | 8 coins, hourly |
| 596 | Down 6% over 6 hours -> next 6, 8 coins | 8 coins, hourly |
| 597 | Coins while Bitcoin is above its 200-hour | 8 coins, hourly |
| 598 | Buyers in control -> next 6, 8 coins | 8 coins, hourly |
| 599 | Above 168 hours ago, 8 coins | 8 coins, hourly |
| 600 | Hourly RSI swing, 8 coins | 8 coins, hourly |

Sources for batch 7: no new papers looked up; the rules are standard intraday constructions (session
average price, time-of-day windows, overnight against daytime, volume against the same half hour's
norm, taker-buy share). Earlier sources for the dip bounce and the coin trend are under batches 5 and 6.


## RESULTS, batch 8 (run 2026-11-17, `scripts/signal_bench8.py`, log `logs/signal_bench8.txt`)
All 50 judged (rules frozen in commit e4ed806; fake-price run kept nothing; no signal uses later data).
550 signals have now been judged; 101 passed the rule. Twenty-one in this batch, and no new finding:
16 are the dip bounce again, 3 are the coin findings, 1 is the bond month-end, 1 is the old bounce with a safety switch.

| # | Signal | Result | The catch |
|---|---|---|---|
| 622 | 3 lowest-funding coins, held only while Bitcoin is above its 50-day average | KEEP: +72% a year, Sharpe 1.29, worst drop -52% (no gate: +75%, 1.12, -87%) | The gain is one bear market (2022); costs return in strong years; 2021 is most of it |
| 623 | 3 coins with the least futures against spot volume, same gate | KEEP: +88% a year, Sharpe 1.51, worst drop -40% (no gate: +82%, 1.20, -69%) | Same |
| 621 | Long Treasuries on the last 4 days of a month, only when stocks beat bonds that month | KEEP: +0.43% a month-end against +0.20% without the trigger; 20 of 25 years | Skipping the other months lowers the total (+3.2% a year against +4.1%); lost 7.5% in the last year |
| 618, 619, 611, 627 | Weak close under the 200-day average / in a rough month / with the VIX jumping / in the last 4 days of a month | KEEP: +0.34%, +0.27%, +0.30%, +0.27% next day (any weak close: +0.20%) | Slices of the known bounce, read off the same history |
| 617, 620, 613, 614, 615, 636 | Weak close above the 200-day / in a calm month / bonds up / bonds down / broad / dip score | KEEP: +0.11% to +0.22% next day | The same bounce; none beats the plain weak close |
| 612, 628 | Weak close with the VIX not rising / in the first 4 days of a month | No: +0.04%, +0.02% next day | Where the bounce is absent |
| 601, 608, 609 | Dip rule that checks itself (per fund; best sign of the year; only in a choppy market) | KEEP | The plain rule scores higher on the same days: the check adds nothing |
| 607 | Three-down-days bounce since 1929, traded only while it paid over the past 3 years | KEEP: +0.18 | The check kept it off for 90% of 1960-92, when the rule lost; costs a little since |
| 643 | Foreign stock funds overnight after a weak US close | KEEP: +0.10% a night, +3.9% a year | It is #385: the foreign fund's own weak close carries it |
| 646 | On a weak S&P day, the 3 sectors that fell most | KEEP: +0.15% next day | The S&P fund itself made +0.16% on those days |
| 625, 648 | Coin crash bounce in a downtrend; broad coin dip (6+ of 8 coins down 5%+) | KEEP: +0.51% a trade; +1.66% next day | The crash bounce again; #648 is mostly 2021 |
| 624 | Coin crash bounce in an uptrend | Beat luck (+1.10% a trade, both halves), 96 active periods against the 100 required | Twice the size of the downtrend bounce |
| 645 | Leveraged-fund flow into the close | Beat luck, failed the second half and double costs | |
| the other 25 | | No | |

What batch 8 says:
- The dip bounce is paid for fear. It is about three times larger in a downtrend than in an uptrend, more
  than twice as large in rough months, larger into month-end, and absent when the VIX does not rise.
- The findings do add up in coins: the trend gate on the quiet-coin picks keeps the return and cuts the
  worst drop by about 40%. One bear market of evidence.
- A rule that checks itself is not improved by it. A rule that does not work is not rescued by it.
- New data showed nothing: implied correlation, dispersion, the yield-curve hump, 9-day fear, the Bitcoin
  order book, stocks and VIX moving together, coins against tech-stock trend.
- Both ways of pruning CHIMERA's picks (highest beta, most correlated) make it worse.

## BATCH 8 (added 2026-11-17): 50 signals that are not in a textbook (601-650)
Blake, 12:43 ET: "find 50 more and do research; be really creative, create something new, and test them".
Exact rules: header of `scripts/signal_bench8.py`, frozen before the run. After 500 signals more textbook
rules only re-find the same four findings, so this batch asks new questions: can a rule check itself;
what makes the dip bounce bigger; do the findings add up when combined; and five data sources not used
before (Cboe implied correlation and dispersion indexes, the hump in the yield curve, the Bitcoin order
book since 2023, daily fund volume). Odds: the conditional dips (611-640) will mostly pass as relatives of
the known bounce, so what matters is each pair against its other half; everything else about 5%.
Tried and not available: liquidation data (not in Binance's archive), exact ex-dividend days (the file on
disk has months only), GDELT news tone (the service refused repeated requests).

| # | Signal | Family | The idea / source |
|---|---|---|---|
| 601 | Self-checking dip, 24 funds | self-checking | Signal momentum (Ehsani and Linnainmaa 2022, for factors); here a rule polices itself fund by fund |
| 602 | Self-checking trend, 24 funds | self-checking | The same for the trend rule, which failed on these funds as a whole |
| 603 | Dip or trend, 24 funds | self-checking | Let each fund choose its own rule |
| 604 | Self-checking dip, 8 coins | self-checking | The dip rule failed on coins; does it pay where it has been paying? |
| 605 | Self-checking trend, 8 coins | self-checking | The trend rule worked on coins; does the self-check add? |
| 606 | Dip or trend, 8 coins | self-checking | Let each coin choose |
| 607 | Self-checking bounce, 100 years | self-checking | The bounce did not exist before the 1990s: would a self-check have known? |
| 608 | Best dip sign of the year | self-checking | Which dip sign to use: let the last year decide |
| 609 | Dip rule in a choppy market | self-checking | The dip bounce IS negative day-to-day correlation; trade it only while that holds (my own) |
| 610 | Trend rule in a trending market | self-checking | The mirror for trend (my own) |
| 611 | Weak close with panic | bigger bounce? | Is the bounce a fear premium? Batch 4: paid more when VIX was high |
| 612 | Weak close without fear | bigger bounce? | The other half |
| 613 | Weak close, bonds up | bigger bounce? | Flight to safety |
| 614 | Weak close, bonds down | bigger bounce? | Forced selling of everything |
| 615 | Broad weak day (6+ sectors) | bigger bounce? | Batch 6: the bounce belongs to the market, not the laggard |
| 616 | Narrow weak close (3 or fewer sectors) | bigger bounce? | The other half |
| 617 | Weak close above the 200-day average | bigger bounce? | Batch 6 hint: dips paid more in downtrends |
| 618 | Weak close under the 200-day average | bigger bounce? | The other half |
| 619 | Weak close in a rough month | bigger bounce? | Volatility as the driver |
| 620 | Weak close in a calm month | bigger bounce? | The other half |
| 621 | Bond month-end with the pension trigger | combined findings | #3 said when, #55 said where: put them together |
| 622 | Uncrowded coins with the trend gate | combined findings | Finding C with finding D's gate; listed as an open follow-up |
| 623 | Least speculative coins with the trend gate | combined findings | The same on #297's picks |
| 624 | Coin crash bounce in an uptrend | combined findings | Finding E split by finding D |
| 625 | Coin crash bounce in a downtrend | combined findings | The other half |
| 626 | Weak close -> overnight when fear is high | combined findings | Batch 7: the bounce is half overnight; batch 4: paid more when feared |
| 627 | Weak close in the last 4 days of a month | bigger bounce? | Month-end rebalancing sells what rose |
| 628 | Weak close in the first 4 days of a month | bigger bounce? | New-month inflows |
| 629 | Implied correlation high | new data, cross-market | Driessen, Maenhout, Vilkov 2009: correlation risk is priced; Cboe publishes the index |
| 630 | Dispersion priced high | new data, cross-market | Cboe dispersion index (2014-); my own use |
| 631 | Hump in the yield curve | new data, cross-market | Curvature of the yield curve forecasts bond returns (Cochrane and Piazzesi 2005, simplified) |
| 632 | CHIMERA: drop the 5 highest-beta picks | inside CHIMERA | Momentum picks crash together when they are the high-beta ones |
| 633 | Stocks up with VIX up: out | new data, cross-market | Trader's warning sign (R); Macroption has counted how rare it is |
| 634 | Stocks down with VIX down | new data, cross-market | The mirror (R) |
| 635 | 9-day fear above 1-month fear | new data, cross-market | Very near-term fear above one-month fear (R) |
| 636 | Dip score | bigger bounce? | One graded reading instead of three yes/no rules (my own) |
| 637 | Weak close on heavy volume | bigger bounce? | Capitulation volume (R) |
| 638 | CHIMERA: drop the 5 most correlated picks | inside CHIMERA | Crowded picks: drop the ones that all move together (my own) |
| 639 | Bids outweigh offers (1%) | new data, cross-market | Order-book imbalance moves prices at short horizons; does a day's average say anything about tomorrow? (my own) |
| 640 | Weak close on light volume | bigger bounce? | Quiet selling (my own) |
| 641 | Near-term correlation fear | new data, cross-market | Curve inversion, in correlation instead of volatility (my own) |
| 642 | Deep bids outweigh offers (5%) | new data, cross-market | The same deeper in the book |
| 643 | US weak close -> foreign funds overnight | new data, cross-market | Foreign markets are closed at the US close: the gap carries the US mood (my own, from batch 6's #385) |
| 644 | US strong close -> foreign funds overnight | new data, cross-market | The mirror |
| 645 | Leveraged-fund flow | new data, cross-market | Leveraged funds must buy at the close after a big up day (Cheng and Madhavan 2009) |
| 646 | Weak S&P day: sectors that fell most | new data, cross-market | Which sectors to hold for the bounce |
| 647 | Weak S&P day: sectors that fell least | new data, cross-market | The other half |
| 648 | Broad coin dip | new data, cross-market | A market-wide coin dip, since single-coin dips do not bounce |
| 649 | Coin dip on a weak stock day | new data, cross-market | Stocks and coins sold together |
| 650 | Coins while tech stocks trend | new data, cross-market | Risk appetite read from tech stocks (my own) |

Sources for batch 8 (looked up):
- Factor momentum: https://econpapers.repec.org/RePEc:bla:jfinan:v:77:y:2022:i:3:p:1877-1919 ; https://quantpedia.com/a-deeper-look-into-factor-momentum/
- Price of correlation risk: https://ideas.repec.org/a/bla/jfinan/v64y2009i3p1377-1406.html ; Cboe implied correlation paper: https://cdn.cboe.com/resources/indices/documents/Implied_Correlation-WhitePaper-v1.0.5.pdf
- VIX and S&P moving the same way: https://macroption.com/vix-spx-same-direction
- Order-book imbalance in crypto: https://towardsdatascience.com/price-impact-of-order-book-imbalance-in-cryptocurrency-markets-bf39695246f6 ; https://arxiv.org/pdf/2602.00776
- Dividend month premium (the ex-day idea that could not be tested): https://econpapers.repec.org/RePEc:eee:jfinec:v:109:y:2013:i:3:p:640-660
- Named without a link: Cochrane and Piazzesi 2005; Cheng and Madhavan 2009.

## RESULTS, batch 9 (run 2026-11-17, `scripts/signal_bench9.py`, log `logs/signal_bench9.txt`)
All 50 judged (rules frozen in commit 607dafd; fake-price run kept nothing; no signal uses later data).
600 signals have now been judged; 119 passed the rule. Eighteen in this batch; three things are new.

| # | Signal | Result | The catch |
|---|---|---|---|
| 667 | TLT the day after stocks outran bonds over 5 days by a top-tenth margin | KEEP, NEW: +0.12% that day against +0.01%; every third; not a month-end effect; +2.9% a year, worst drop -9% | Small |
| 671 | TLT always, but out on the 3 days ending on a 10- or 30-year auction | KEEP, NEW: TLT made -0.18% over those 3 days (486 auctions); every third | An avoid rule; the rebound after auctions is gone since 2020 |
| 665 | S&P fund on the last 4 days of a month in which stocks trailed bonds | KEEP, NEW (mixed): +1.02% over the 4 days against -0.05% when stocks led; 21 of 25 years; +4.6% a year, worst drop -10% | Half of it is the weak-close bounce; the same rule mid-month shows half the gap; it is stocks having fallen, not bonds |
| 666, 687 | Out of the S&P fund on those 4 days when stocks led; in on the first 3 days after | KEEP: first 3 days +0.43% against +0.12% | The mirror and the rebound of #665 |
| 668 | Out of the S&P fund the day after stocks outran bonds | KEEP: -0.04% that day against +0.06% | Weak since 2010 |
| 658, 659 | Month-end (last 4 days): IEF and AGG; HYG and EMB | KEEP: +0.19% to +0.29% a month in each | Finding B again, wider; EMB fading; Treasuries lost over the last 13 month-ends |
| 664 | TLT always, but out on the first 3 days of a month | KEEP: first 3 days -0.21% a month | Gone: 0.00% since 2018 |
| 677 | Weak close on 12 industry funds | KEEP: +0.19% next day against +0.01% | The same bounce as the S&P fund (+0.18%), not a better one |
| 679, 680, 683, 685 | Weak close on a Monday; Tuesday to Thursday; in a cluster; the week after option expiry | KEEP | Slices of the known bounce |
| 678, 682, 684 | Weak close on a Friday; a lone weak close; in option-expiry week | No: +0.03%, +0.06%, +0.05% next day | Where the bounce is small; only the expiry-week gap is clearly more than chance |
| 695 | 8 coins while more than 30% above the 50-day average | KEEP: +1.15% next day against +0.14% | 2021 is nearly all of it; buys blow-offs |
| 688 | Old coins (#137) with the trend gate | KEEP: +29% a year against +6% without the gate | Worst drop still -63% |
| 689, 690 | Coin crash bounce when Bitcoin crashed too; when the coin fell alone | KEEP: +0.82%, +0.83% a trade | The crash bounce again; it does not need the market to fall |
| 655, 656, 697 | Night only, sectors; night only, gold and silver; both quiet measures gated | Beat luck, failed a leg | Costs; a negative second half |
| 651-654, 657 | Night only: foreign, Asian, European, US index, bond funds | No | Two trades a day cost 5% a year |
| 686 | Bitcoin fell over the weekend -> index funds' Monday session | No (p 0.0575): +0.16% against +0.05% | Close; 107 Mondays |
| the other 21 | | No | |

What batch 9 says:
- Flows with a reason keep working: month-end buying is in every bond fund tested; bonds rise the day
  after stocks outrun them; bonds fall into auctions; stocks are strong into month-end after a bad month.
- The night earns more than the day in US funds, gold and bonds, but not by enough to pay for two trades a
  day. Foreign funds do not earn more at night.
- The fear premium is not collected in a short-volatility fund or in junk bonds. It is in industry funds,
  as large as in the index and no larger.
- In coins the crash bounce does not need Bitcoin to have crashed, and the pay in an uptrend is in its
  steepest part.
- CORRECTION to batch 8: the gated coin picks' worst drop (-52% and -40%) was helped by reading the gate on
  Mondays. Read every day it is about -59% and -48%.

## BATCH 9 (added 2026-11-17): 50 price and structural patterns (651-700)
Blake, 13:08 ET: "do some research and come up with 50 more price or structural pattern ideas that have a
high probability of working; be very creative, come up with new ideas, and test them".
Exact rules: header of `scripts/signal_bench9.py`, frozen before the run. After 550 signals everything that
survived is a flow or a premium with a mechanical reason, and nothing that was only a shape on a chart did.
So all 50 have a mechanism: who trades when (night against day), forced and scheduled flows, the fear
premium of batch 8 in new places, and the structure of coin markets. Stated odds before the run: night
against day in foreign funds about 60%; month-end in the other bond funds about 50%; the slices of the
weak close mostly pass as relatives of the known bounce, so what matters there is each pair; the gated
coin picks about 50%; everything else 5-20%.
Looked up and left out because they were already tested: the day before a holiday (#54), option-expiry week
(#28), the Bitcoin weekend futures gap (#45), the month-end dollar (#242), turn of the month (#27).
New luck tests: for night against day, a coin toss each day for which half is held; for rules that pick
months, the same number of months picked at random.

| # | Signal | Family | The idea / source |
|---|---|---|---|
| 651 | Night only, 11 foreign stock funds | night against day | Foreign funds trade in New York while their home markets are shut: the home session arrives in the night. Overnight drift: Knuteson; Lachance |
| 652 | Night only, 5 Asian funds | night against day | Asian markets have no overlap with New York: all of their session is in the night |
| 653 | Night only, 4 European and American funds | night against day | European and American markets overlap New York for part of the day: prediction, less than Asia |
| 654 | Night only, 4 US index funds | night against day | The overnight drift in US stocks (well documented; batch 7 saw it in 2016-26) |
| 655 | Night only, 9 US sector funds | night against day | The same across sectors |
| 656 | Night only, gold and silver | night against day | Gold is bought in Asian and London hours and sold in New York hours (R) |
| 657 | Night only, 5 bond funds | night against day | Foreign official buyers of Treasuries work outside US hours (my own; low odds) |
| 658 | Month-end, Treasury and aggregate bond funds | forced and scheduled flows | Finding B in funds not yet tested: index extension buying at month-end |
| 659 | Month-end, junk and emerging-market bonds | forced and scheduled flows | The same in credit: corporate and emerging-market indexes also rebalance at month-end |
| 660 | Municipal coupons | forced and scheduled flows | Municipal coupons and principal are paid on the 1st: the cash is reinvested in the first days (LPL, Western Asset on muni seasonals) |
| 661 | Bond month-end in refunding months | forced and scheduled flows | New 10- and 30-year bonds from the quarterly refunding enter the indexes at the end of those months: the largest extensions (ITC Markets) |
| 662 | Bond month-end in the other months | forced and scheduled flows | The other half |
| 663 | Bond quarter-end | forced and scheduled flows | Quarterly pension and balanced-fund rebalancing on top of the monthly |
| 664 | Bond give-back | forced and scheduled flows | Is the month-end gain handed back in the first days? (my own) |
| 665 | Stocks into month-end when they lagged | forced and scheduled flows | The stock side of #3: pensions buy stocks at month-end after stocks lagged |
| 666 | Stocks into month-end when they led: out | forced and scheduled flows | The mirror: pensions sell stocks at month-end after stocks led |
| 667 | Threshold rebalancing, bonds | forced and scheduled flows | Harvey, Mazzoleni, Melone 2025: funds that rebalance on a threshold buy bonds after stocks outrun them |
| 668 | Threshold rebalancing, stocks: out | forced and scheduled flows | The same paper: stocks are lower the next day |
| 669 | Dash for cash: out | forced and scheduled flows | Etula, Rinne, Suominen, Vaittinen 2020: institutions sell before month-end to raise cash for payments |
| 670 | After the auction | forced and scheduled flows | Lou, Yan, Zhang 2013: yields rise into Treasury auctions and fall after |
| 671 | Before the auction: out | forced and scheduled flows | The same paper: the days into the auction are weak |
| 672 | Volatility falling fast | forced and scheduled flows | Funds that target a volatility level buy as realised volatility falls (my own; dials on the level failed, this is the change) |
| 673 | Commodity index roll: out | forced and scheduled flows | Mou 2011: commodity index funds roll on business days 5-9 and are front-run |
| 674 | Short-volatility fund after a weak close | the fear premium in new places | Batch 8: the bounce is a fear premium. A short-volatility fund is paid the fear premium directly (my own) |
| 675 | Short-volatility fund after a VIX jump | the fear premium in new places | The same, with the fear measured by the VIX itself |
| 676 | Junk bonds after a weak stock close | the fear premium in new places | Junk bonds trade like stocks in a panic: does credit collect the same premium? (my own) |
| 677 | Weak close, 12 industry funds | the fear premium in new places | Does the bounce live in narrow industry funds (chips, biotech, banks, builders, miners)? |
| 678 | Weak close on a Friday | the fear premium in new places | A weekend is two more days of risk: is fear before a weekend paid more? (my own) |
| 679 | Weak close on a Monday | the fear premium in new places | Traders' 'turnaround Tuesday' (R) |
| 680 | Weak close, Tuesday to Thursday | the fear premium in new places | The other half |
| 681 | Weak close around a Fed decision | the fear premium in new places | Fear of a scheduled event (my own) |
| 682 | Lone weak close | the fear premium in new places | Is a first scare paid, or only repeated ones? (my own) |
| 683 | Weak closes in a cluster | the fear premium in new places | The other half |
| 684 | Weak close in option-expiry week | the fear premium in new places | Option dealers' hedging damps moves into expiry and releases them after (R) |
| 685 | Weak close the week after expiry | the fear premium in new places | The other half |
| 686 | Bitcoin fell over the weekend | the fear premium in new places | Bitcoin trades through the weekend: a weekend fall is Monday's fear, known before the open (my own) |
| 687 | Stocks after pensions sold | forced and scheduled flows | Harvey and others: rebalancing pressure reverses within days |
| 688 | Old coins with the trend gate | coin structure | Batch 8 gated two of the three quiet-coin picks; this is the third |
| 689 | Crash bounce, Bitcoin crashed too | coin structure | In stocks the bounce belongs to the market's fall. Is that true in coins? |
| 690 | Crash bounce, the coin fell alone | coin structure | The other half: a coin that crashed alone |
| 691 | Uptrend, uncrowded | coin structure | Findings C and D through time instead of across coins: an uptrend nobody is paying up for (my own) |
| 692 | Uptrend, crowded | coin structure | The other half: an uptrend with crowded futures |
| 693 | The stronger of Bitcoin and Ether | coin structure | Relative strength between the two largest coins (dual momentum) |
| 694 | Uptrend, not stretched | coin structure | Do blow-offs pay? An uptrend that is not yet stretched (my own) |
| 695 | Uptrend, stretched | coin structure | The other half |
| 696 | Funding falling | coin structure | Crowding measured against a coin's own past instead of against other coins (my own) |
| 697 | Both quiet measures with the trend gate | coin structure | Both quiet measures at once, with the gate that worked in batch 8 |
| 698 | Bitcoin near its high | coin structure | A trend gate that is not a moving average: distance from the high |
| 699 | Rising floor | coin structure | A trend gate from price structure: higher weekly lows (my own) |
| 700 | The day everything was sold | the fear premium in new places | A day when stocks and bonds both fall is forced selling by funds that hold both (my own; bonds side of #614) |

Sources for batch 9 (looked up):
- Cash raised before month-end: https://academic.oup.com/rfs/article/33/1/75/5494694
- Rebalancing pressure, calendar and threshold: https://www.nber.org/papers/w33554
- Treasury auction cycle: https://econpapers.repec.org/RePEc:oup:rfinst:v:26:y:2013:i:8:p:1891-1912
- Commodity index roll: https://papers.ssrn.com/abstract=1716841
- Overnight against intraday returns: https://arxiv.org/pdf/2010.01727 ; https://www.advisorperspectives.com/articles/2022/06/24/night-moves-is-the-overnight-drift-the-grandmother-of-all-market-anomalies
- Month-end index extensions: https://www.itcmarkets.com/itc-egb-gilt-and-ust-month-end-extensions/
- Municipal reinvestment seasonals: https://www.lpl.com/research/blog/summer-seasonal-technicals-in-municipal-bonds-a-reliable-tailwind.html
- Already tested, looked up again: option-expiry week https://quantpedia.com/strategies/option-expiration-week-effect ; pre-holiday https://quantpedia.com/strategies/pre-holiday-effect

## RESULTS, batch 10 (run 2026-11-17, `scripts/signal_bench10.py`, log `logs/signal_bench10.txt`)
All 50 judged (rules frozen in commit b5ee233; fake-price run kept nothing; no signal uses later data).
650 signals have now been judged. Four passed in this batch, and none is a new finding.

| # | Signal | Result | The catch |
|---|---|---|---|
| 705 | S&P fund the day after it is cheap to its own sectors | KEEP: +0.19% that day against +0.02%; both halves | It marks days the market is being sold: the dip bounce again |
| 748 | Country twins (EWA/EWC, EWY/EWT, EWG/EWU): hold the cheap leg | KEEP: +5.5% a year against +2.9% | Nearly all of it is the foreign-fund weak-close bounce (#385); fading |
| 726 | A coin for 5 days after a close above a round price level not closed above in 30 days | KEEP: +9.8% over 5 days against +3.8% for a plain new high | 88 events; 2021 and 2024 are all of it; Dogecoin |
| 731 | A coin while little of the past 180 days' volume traded above its price | KEEP: +0.51% next day | The coin uptrend with a volume twist; 2021 and 2024 |
| 709, 721, 725 | Bond fund cheap to its parts; slow bond funds after their own up day; coins an hour behind Bitcoin | Beat luck, failed a leg | Second halves negative; costs |
| 701, 729, 733, 734, 723 | Share-class twins; back above holders' cost; above last year's close (coins); USDT in demand; crypto stocks after Bitcoin rose overnight | Close (p 0.03 to 0.08), not kept | |
| the other 38 | Carry (9), the rest of twins, stale prices, anchors, coin market structure, capital structure | No | |

What batch 10 says: structure that is not a scheduled flow mostly fails. Carry 0 of 9, stale prices 0 of 8,
coin market structure 0 of 7, capital structure 0 of 6. What passed is the dip bounce measured as a spread
and the coin uptrend measured from round numbers and volume.

AUDIT of all 650 signals the same day: `logs/signal_audit.txt`, ledger entry "SIGNAL AUDIT". No signal uses
later data. With the pass rule applied once over all 650, 131 pass (10 verdicts change).

## BATCH 10 (added 2026-11-17): 50 structural signals with no scheduled fund flows (701-750)
Blake, 13:41 ET: "create 50 new signals that are structural, completely new and creative, and are not based
on any scheduled fund selling, and test them".
Exact rules: header of `scripts/signal_bench10.py`, frozen before the run. "Structural" here means a relation
that holds because of how things are built: two wrappers of one asset, a fund and its parts, who is paid
to hold, prices that cannot update at the same time, where orders and holders' cost sit, and how the coin
market is plumbed. No month-ends, auctions, rebalancing or expiry dates. Stated odds before the run:
share-class twins about 40% (and if it passes, suspect the thin class's closing prints); stale bond funds
about 40%; "above volume-weighted cost" about 50% as a relative of the coin trend; carry about 25%;
everything else 5-15%. Expect 3 to 8 passes.
Changed before the freeze, from the data on hand and not from any result: the Carnival pair was dropped
(Yahoo has no CUK history); the high-yield spread was replaced by the Baa spread (FRED now serves only
3 years of the former); three thresholds were widened so that the rules trade on 100+ days (#727 5% under
a round number, #735 0.1% off the peg, #740/#741 the top and bottom 40%).

| # | Signal | Family | The idea / source |
|---|---|---|---|
| 701 | Share-class twins | twins and baskets | Two share classes of one company are the same cash flows; a gap between them should close (studies of GOOG/GOOGL pairs) |
| 702 | Junk-fund twins | twins and baskets | Two funds on nearly the same junk-bond index |
| 703 | Gold-fund twins | twins and baskets | Two funds holding the same gold |
| 704 | Treasury-fund twins | twins and baskets | Two funds on the same long Treasuries |
| 705 | S&P fund cheap to its sectors | twins and baskets | A fund is the sum of its parts: a gap is noise that should close (my own) |
| 706 | EFA cheap to its countries | twins and baskets | The same for the developed-markets fund and four of its countries |
| 707 | EEM cheap to its countries | twins and baskets | The same for the emerging-markets fund |
| 708 | Dollar fund cheap to currency funds | twins and baskets | The dollar index fund is a fixed basket of currencies |
| 709 | Aggregate bond fund cheap to its parts | twins and baskets | The aggregate bond fund against Treasuries and corporates |
| 710 | Sector cheap to its biggest stocks | twins and baskets | A sector fund against the large stocks that dominate it (my own) |
| 711 | Oil fund in backwardation | carry | Carry (Koijen, Moskowitz, Pedersen, Vrugt 2018): an oil fund gains from the roll when near futures are dearer than far ones |
| 712 | Oil fund in contango | carry | The other half |
| 713 | Gas fund in backwardation | carry | The same for natural gas |
| 714 | Currency carry, best two | carry | Currency carry: high-interest currencies have paid more |
| 715 | Currency carry, each fund | carry | The same, each currency against the dollar |
| 716 | Short volatility in contango | carry | A short-volatility fund earns the slope of the VIX curve |
| 717 | Short volatility in backwardation | carry | The other half |
| 718 | Junk bonds when paid more | carry | Credit carry: more yield over Treasuries, more pay for holding |
| 719 | Slow bond funds after their cousin rose | stale prices and venues | Bonds that rarely trade are priced late; their funds follow liquid markets with a lag (MSCI, BIS on stale bond-fund prices) |
| 720 | Slow bond funds after their cousin fell: out | stale prices and venues | The mirror |
| 721 | Slow bond funds after their own up day | stale prices and venues | A stale price gives a fund's own returns a day-to-day link |
| 722 | Fast funds after their own up day (control) | stale prices and venues | Control: liquid funds should show none |
| 723 | Crypto stocks after Bitcoin rose overnight | stale prices and venues | Stocks tied to Bitcoin are shut while it trades (my own; cousin of #686) |
| 724 | Crypto stocks after Bitcoin fell overnight | stale prices and venues | The other half |
| 725 | Coins an hour behind Bitcoin | stale prices and venues | A coin slow to follow Bitcoin's move within the hour (my own) |
| 726 | Fresh close above a round number | anchors | Osler 2003: stop orders sit just past round numbers, so a break runs |
| 727 | Just under a round number: out | anchors | Osler 2003: take-profit orders sit at round numbers, so price stalls under them |
| 728 | Above the holders' cost | anchors | Holders in profit do not need to sell (cost basis; the idea behind 'realised price') |
| 729 | Back above the holders' cost | anchors | Getting back to break-even ends the selling by trapped holders (my own) |
| 730 | Far under the holders' cost | anchors | Most holders deep under water: the selling is done? (my own; against the trend finding) |
| 731 | Little supply overhead | anchors | Few coins bought higher up means few sellers waiting to get out even (volume profile; my own) |
| 732 | Above last year's close, index funds | anchors | Mental accounting by calendar year (my own; trend rules failed outside coins) |
| 733 | Above last year's close, 8 coins | anchors | The same for coins |
| 734 | Dollar coins: USDT in demand | coin market structure | Dollars moving into the coin used to buy other coins (my own) |
| 735 | Dollar coins off their peg: out | coin market structure | A dollar coin off its peg is stress in the plumbing (my own) |
| 736 | Funding evenly spread | coin market structure | Speculation spread evenly rather than piled into a few coins (my own) |
| 737 | Futures share low | coin market structure | #297 at the level of the whole market |
| 738 | Coins moving on their own | coin market structure | Coins moving on their own stories against one crowded trade (my own) |
| 739 | Coins moving as one | coin market structure | The other half |
| 740 | Credit calm, stocks weak | capital structure and parity | Debt and equity of the same companies: if credit is calm, the stock fall is noise (Merton's idea; my own rule) |
| 741 | Credit weak, stocks calm: out | capital structure and parity | The mirror |
| 742 | Oil stocks cheap to oil | capital structure and parity | Oil companies' earnings are oil: a gap should close (my own) |
| 743 | Property cheap to bonds | capital structure and parity | Property trusts are priced off long rates (my own) |
| 744 | Utilities cheap to bonds | capital structure and parity | Utilities are priced off long rates (my own) |
| 745 | Short volatility, near end calm | carry | The same slope at the very short end |
| 746 | Coins while liquid | coin market structure | A coin that takes little money to move is fragile (Amihud's measure; my own use) |
| 747 | Inflation bonds cheap to Treasuries | capital structure and parity | Inflation bonds and Treasuries share the real rate (my own) |
| 748 | Country twins | twins and baskets | Countries with the same economic driver (commodities; chips; core Europe) |
| 749 | Industry twins | twins and baskets | Pairs trading on close industry twins (Gatev, Goetzmann, Rouwenhorst 2006) |
| 750 | Index funds after Bitcoin fell on a weeknight | stale prices and venues | #686 missed the cut on weekends (p 0.0575): the same idea on weeknights, a separate test |

Sources for batch 10 (looked up):
- Orders at round numbers: https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr125.pdf ; https://econpapers.repec.org/RePEc:bla:jfinan:v:58:y:2003:i:5:p:1791-1819
- Carry across asset classes: https://econpapers.repec.org/RePEc:eee:jfinec:v:127:y:2018:i:2:p:197-225 ; https://www.chicagobooth.edu/review/carry-trading-not-just-for-currencies
- Stale prices in bond funds: https://www.msci.com/research-and-insights/blog-post/bond-etfs-and-underlying-price-uncertainty ; https://www.bis.org/publ/work975.pdf
- Share-class twins: https://arxiv.org/pdf/2310.16845 ; https://library.aosis.co.za/index.php/record/view/51221
- Named without a link: Gatev, Goetzmann, Rouwenhorst 2006 (pairs trading); Amihud 2002 (illiquidity).
