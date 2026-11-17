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
