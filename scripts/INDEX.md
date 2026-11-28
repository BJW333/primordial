# scripts/ index

`scripts/` = what's still in use. `scripts/archive/` = closed experiments, still runnable from the
repo root (e.g. `python3.10 scripts/archive/gapstep.py`). Their logs are in `logs/archive/`.

## Passed research

| script | what it does |
|---|---|
| `flows_screen.py` | futures/commodity flow screen -- source of TSY_CAL (passed this screen; corrected QuantConnect run failed; shelved 2026-11-16) |

## CHIMERA core (momentum, regime, exposure judge)

| script | what it does |
|---|---|
| `momentum_v2.py` | momentum on ALL liquid US stocks, fixed three ways after |
| `regime_sizer.py` | REGIME SIZER alone (TEST A) and with the DD2 dimmer on |
| `dd2_lab.py` | DD2: the drawdown dimmer, rebuilt. Pass test: judge.py. |
| `judge.py` | the shared, pre-stated pass test for exposure rules on CHIMERA |
| `crash_warning_search.py` | can an EARLY WARNING spot momentum crashes before |
| `blowup_scan.py` | three lesser-known "before it blows up" signals on the |
| `blowup_us.py` | the blow-up scan (blowup_scan.py, same signals, same |
| `turbo_portfolio.py` | momentum, turbocharged two ways, on the same |
| `factor_portfolio.py` | monthly stock-picking portfolio on the S&P 500, |

## Primordial tools (genomes, gauntlet, survivors)

| script | what it does |
|---|---|
| `make_genome.py` | no JSON by hand. |
| `test_genome.py` | Score a HAND-WRITTEN rule with primordial's judge. |
| `validate_genome.py` | Run ANY hand-built genome through the FULL gauntlet on a real manifest -- |
| `run_controls.py` | Full-pipeline controls. Run BOTH after any change to the judge, backtest, or |
| `list_survivors.py` | Scan every runs/*/run.json and build the survivor registry the project never |
| `compare_series.py` | are two rotation strategies the same edge twice? |
| `last5.py` | re-score every saved portfolio on the LAST FIVE YEARS only |

## Universe builders

| script | what it does |
|---|---|
| `build_universe.py` | Build a symbols file for an index's CURRENT constituents (S&P 600 / 400 / 500) |
| `build_us_universe.py` | every US-listed common stock Alpaca has ever |
| `build_foreign.py` | Build foreign mid-cap universes for the deep-state geography test. |
| `build_fresh_universes.py` | writes symbol lists for markets the dip work has |
| `rank_universe.py` | Rank a symbols file by TRADABILITY and keep the top N. |

## Data fetchers

| script | what it does |
|---|---|
| `fetch_13f.py` | hedge-fund "best ideas" from SEC Form 13F holdings, 2015+. |
| `fetch_attention_all.py` | extend Wikipedia page views from the S&P 500 to |
| `fetch_attention_short.py` | two non-price datasets for the S&P 500 stocks |
| `fetch_commod_rth.py` | builds REGULAR-HOURS 1h bars for the commodities_1h |
| `fetch_data.py` | Prefetch (warm the cache for) every symbol a manifest needs, BEFORE a search. |
| `fetch_diversifiers.py` | download daily prices (dividend- and split-adjusted) |
| `fetch_earnings.py` | every US company's quarterly net income, stamped with |
| `fetch_insider_buys.py` | build a clean list of insider OPEN-MARKET PURCHASES |
| `fetch_insider_sales.py` | insider OPEN-MARKET SALES (Form 4, code S, |
| `fetch_intraday.py` | Fetch Alpaca minute bars for a small pilot universe and cache to parquet. |
| `fetch_rebound_data.py` | data for rebound2.py (both free, resumable): |
| `fetch_sec_fundamentals.py` | annual quality metrics for every SEC filer, |
| `fetch_shares.py` | every company's shares outstanding as reported on the |
| `fetch_spinoffs.py` | list US spinoffs since 2006 from SEC EDGAR, free. |

# archive/

## Night-only momentum / GAPSTEP and structural screens (2026-11-15, shelved -- see docs/NIGHT_GAPSTEP.md)

| script | what it does |
|---|---|
| `archive/gapstep.py` | GAPSTEP: a stand-alone momentum strategy (its own picks, its own account; nothing to do |
| `archive/mine_seismic.py` | Blake's idea (2026-11-15): use seismograph data around coal and gravel mines to |
| `archive/night_gap.py` | "trade less often": skip the DAY only when it is most likely to lose. |
| `archive/night_screen.py` | the NIGHT idea on cheap, liquid funds: a STOCK version and a COMMODITY version. |
| `archive/structural_screen.py` | four STRUCTURAL ideas from the 2026-11-15 list that can be tested on data |

## Second-strategy search, round 3 (2026-11-16, all four FAIL -- see MECHANISM_MAP.md)

| script | what it does |
|---|---|
| `archive/insure_screen.py` | INSURE stage 1: selling option insurance on oil / gold / long bonds / silver (CBOE volatility indexes vs the moves that followed); FAIL (BOOK 0.14 / 0.65, blend 1.03) |
| `archive/late_trend.py` | S&P last-half-hour trend, only when VIX is above its 1-year median; FAIL (+0.5 bp per trade before costs) |
| `archive/play_orb.py` | opening-range breakout on the day's 20 busiest stocks (Zarattini-Barbon-Aziz), long-only judged; FAIL (0.93 / 0.71 but blend 1.39, negative at 6 bp slippage and under the strict entry-bar rule); data in `data/play_orb` (640 MB) |
| `archive/futures_mr_orb.py --daily` | FLY (2s5s10s Treasury curve snap-back) finally run: FAIL (0.15 / 0.43) |
| `archive/insider_micro.py` | insider buys in stocks too small for funds ($200k-$5M traded a day), 30-day hold; FAIL (0.31 / -0.20; +0.3% vs IWM before a 3% cost); insider buying now closed in every size |
| `archive/fade_puts.py` | hype-fade with 6-month puts at model prices (stage 1); FAIL (puts lose even priced at the stock's own volatility; break-even multiple 0.78) |
| `archive/play_orb_tick.py` | the opening breakout, long+short, re-judged on tick data (4,424 trade-by-trade minutes in `data/play_orb/ticks`); FAIL (78% of doubtful entries survive, but measured stop-order slippage is 3-11 bp in and 2-8 bp out against 7 bp of profit) |
| `archive/pivot_screen.py` | classic pivot points (P, S1/S2, R1/R2) on 20 assets in 7 classes, daily + weekly levels, plus the textbook S1 -> P trade on minute bars; FAIL (S1 bounce -1.0 bp before costs on 20,325 trades) |
| `archive/pivot2.py` | two pivot follow-ups: `weekly` = the weekly R1 break on unseen data (same funds before 2012-07; 40 other funds since), FAIL on both (0.71 but below holding; 0.21); `wall` = buy where the option-implied range floor and pivot S1 agree, FAIL (-7.4 bp before costs, worse than either level alone) |

## FX (closed 2026-11-15, 0 of 14 pass)

| script | what it does |
|---|---|
| `archive/fx_active.py` | ACTIVE FX (5+ trades a week). PRE-REGISTERED 2026-11-15, before any real-data run. |
| `archive/fx_calendar.py` | the last FX screen: three CALENDAR-FLOW ideas (the TSY_CAL family). |
| `archive/fx_grid.py` | the TikTok grid bot, rebuilt on the AUD/NZD gap instead of gold. |
| `archive/fx_rotation.py` | Blake's "trade currency to currency, harvest small gains, almost every country". |
| `archive/fx_screen.py` | FX ideas on hourly data. PRE-REGISTERED 2026-11-10, before any real-data run. |
| `archive/fxmh_screen.py` | multi-horizon sign vote (mh_vote) on G10 FX, daily. |

## Futures / commodities / patterns (closed)

| script | what it does |
|---|---|
| `archive/commodities_test.py` | five commodity strategies across 20 futures markets, |
| `archive/commodity_adx.py` | ADX trend-strength and volume signals on commodity |
| `archive/commodity_attention.py` | does the FADE carry over to futures-type markets? |
| `archive/futures_mr_orb.py` | Primordial screen: futures MEAN REVERSION (daily spreads) |
| `archive/gold_choch.py` | Primordial screen of the "premium zone + CHoCH" setup on GOLD, |
| `archive/nq_mr_ga.py` | a genetic algorithm that EVOLVES the entry and exit rules of an |
| `archive/season_check.py` | is commodity SEASON (commodities_test.py, commit |
| `archive/shape_edge.py` | do chart SHAPES (alone or combined with an indicator) |
| `archive/shape_scan.py` | counts the most common chart SHAPES in the commodity ETFs. |
| `archive/spy_noise_band.py` | intraday MOMENTUM on the S&P 500 (the "noise band"), |

## Attention fade / rebound (closed)

| script | what it does |
|---|---|
| `archive/attention2_test.py` | three follow-ups to attention_short_test.py (where |
| `archive/attention_bottom.py` | Blake's bottom-catcher: after a good-news attention |
| `archive/attention_fade_book.py` | turn the confirmed attention FADE into a real |
| `archive/attention_rebound.py` | after a good-news attention spike, small/mid caps |
| `archive/attention_short_test.py` | two NON-PRICE signals on S&P 500 stocks |
| `archive/export_fade_spikes.py` | write the fade's hype-spike events to a small CSV |
| `archive/export_fade_trades.py` | the EXACT trades Primordial's validated fade book |
| `archive/fade_book2.py` | REALITY CHECK on the fade_predict.py PASS. The rule is |
| `archive/fade_predict.py` | after a good-news attention spike, can we tell WHICH |
| `archive/fade_stop.py` | fade_book2.py showed the liquid-MID WEAK_TREND short wins |
| `archive/fade_stop_check.py` | PROVE OR BREAK the fade's 50% stop-loss, which so far |
| `archive/portfolio_combo.py` | SIZING STUDY (no pass/fail, nothing new is being |
| `archive/rebound2.py` | second round of "will this faded stock come back?" signals, |
| `archive/rebound_signals.py` | the INVERSE of the fade. After a good-news attention |
| `archive/sector_tailwind.py` | rebound idea: faded stocks come back when their WHOLE |

## Momentum add-ons, crash warnings, drawdown rules (closed)

| script | what it does |
|---|---|
| `archive/buyback_lab.py` | creative BUY-BACK switches for a momentum stop, each built |
| `archive/combo_search.py` | every combination of the momentum gap rule and Blake's |
| `archive/crash_warning.py` | MOMENTUM CRASH WARNING from the fade work (long-only). |
| `archive/crowd_combo_search.py` | CROWD and WBETA combined with every warning sign |
| `archive/crowding_signal.py` | TWO research-based crash signals for a winners-only |
| `archive/dd_check.py` | two checks on DDCTRL (drawdown control) before trusting it. |
| `archive/exit_rules.py` | fix the sell rule. Same machine as momentum_v2.py (all |
| `archive/macro_combo_search.py` | can an early warning predict momentum's drops if we |
| `archive/momentum_avoid.py` | does the confirmed attention fade make the all-US |
| `archive/momentum_cap.py` | ONE pre-stated test: does capping how many of the top 20 |
| `archive/momentum_gap.py` | Huang (2022, Review of Financial Studies) "The Momentum |
| `archive/momentum_hype.py` | DIAGNOSTIC (post-hoc, no pass/fail). momentum_avoid.py |
| `archive/momentum_more.py` | a second batch of add-ons on steady momentum (all |
| `archive/momentum_overlay.py` | test CHIMERA's on/off rules on Primordial's own daily |
| `archive/momentum_plus.py` | add-ons stacked on steady momentum (momentum_v2 |
| `archive/momentum_rebound.py` | Blake's EXACT stop-and-buy-back idea on top of the |
| `archive/momentum_rebound10.py` | Blake's stop-and-buy-back idea, ADX swapped for a NEW 10-DAY HIGH on top of the |
| `archive/momentum_tranche.py` | fix the HOLDINGS, not the timing. |
| `archive/momentum_variants.py` | change WHICH stocks the book picks instead of timing |
| `archive/profit_guard.py` | Blake's "protect the year" idea, two parts tested separately. |
| `archive/quality_portfolio.py` | the survivorship-free S&P 500 top-20 portfolio |
| `archive/regime_fast.py` | can REGIME react faster than once a month? |
| `archive/residual_momentum.py` | momentum with the market exposure stripped out |
| `archive/stack3.py` | SIZING STUDY (no pass/fail): momentum + two-way futures trend + |
| `archive/trend_ls.py` | TWO-WAY trend following across stocks, bonds, commodities, |
| `archive/trend_sleeve.py` | a LONG-ONLY multi-asset trend-following sleeve to STACK on |
| `archive/turbo_oos.py` | out-of-sample test of the two momentum candidates on |
| `archive/value_momentum.py` | does a VALUE book (cheap stocks) cancel momentum's bad |
| `archive/vol_reduce.py` | LOWER THE VOLATILITY of the stack (momentum + trend + |

## Dip-buy family (closed)

| script | what it does |
|---|---|
| `archive/check_c2_cohorts.py` | the pre-registered gate between "passed both |
| `archive/dip5_screen.py` | quick SCREEN of Blake's idea: an S&P 500 name closes down |
| `archive/dip_combo_classic.py` | SECOND combo search (recorded as such): the same |
| `archive/dip_combo_search.py` | explicit combo search: which COMBINATIONS of up to 3 |
| `archive/dip_count_hazard.py` | test the DIP-COUNT hypothesis across timeframes. |
| `archive/dip_features.py` | can ANY of ~17 price/volume measurements tell a dip |
| `archive/dip_hazard.py` | measure the thing Blake described, directly: |
| `archive/dipband_screen.py` | Blake's dip-buy with a DYNAMIC drop band. |
| `archive/dipbase_screen.py` | is the SIZE of a one-day drop a real indicator, or |
| `archive/dipgap_screen.py` | does HOW a stock dropped decide whether it bounces? |
| `archive/dipz_screen.py` | vol-scaled dip-buy screen (successor to dip5_screen.py). |
| `archive/insider_dip_test.py` | does an INSIDER PURCHASE tell a dip that rebounds |
| `archive/market_trend_dips.py` | ONE indicator, fresh markets: do dips bought while |
| `archive/market_trend_fresh.py` | the out-of-sample test for "buy dips while the |
| `archive/validate_taxloss.py` | the two quick gates owed by the C2 tax-loss cell |

## Stock pickers: earnings, insiders, buybacks, spinoffs (closed)

| script | what it does |
|---|---|
| `archive/earnings_test.py` | earnings surprise: stocks that just reported profits |
| `archive/funds_buybacks.py` | two more non-momentum stock pickers, each tested on |
| `archive/insider_season.py` | two non-momentum stock pickers, each tested on its |
| `archive/pit_distress_sp500.py` | THE one test that |
| `archive/seed_ledger_distress.py` | Seed a manifest's ledger with the DISTRESS family's cross-universe debt. |
| `archive/spinoff_test.py` | the spinoff dip: forced selling of newly spun-off |

## Zero-trial explorers (screens)

| script | what it does |
|---|---|
| `archive/explore_crypto_funding.py` | ZERO-TRIAL screen: crypto FORCED-DELEVERAGING absorption, daily hold. |
| `archive/explore_edgar_secondaries.py` | ZERO-TRIAL event study: SECONDARY OFFERINGS from EDGAR (free, timestamped). |
| `archive/explore_gap.py` | ZERO-TRIAL screen: do overnight gaps revert intraday? TRAIN names x TRAIN |
| `archive/explore_index_deletion.py` | ZERO-TRIAL event study: index DELETION flow. |
| `archive/explore_intraday_dip.py` | ZERO-TRIAL screen: do intraday dips get bought back? Buckets bars by how far |
| `archive/explore_open_gap.py` | ZERO-TRIAL screen on MINUTE bars: does the opening gap reverse intraday, and |
| `archive/explore_premium_conditioning.py` | ZERO-TRIAL conditioning screen: WHEN is the dip-absorption premium fat? |
| `archive/explore_vol.py` | ZERO-TRIAL screen: does volatility CONTRACTION predict expansion + direction? |
| `archive/explore_vwap_mechanisms.py` | ZERO-TRIAL screen, three VWAP-mechanism hypotheses, ONE pass over the |
| `archive/explore_vwap_program.py` | ZERO-TRIAL screen on MINUTE bars: unfinished VWAP programs. |
| `archive/explore_xs.py` | ZERO-TRIAL explorer: does cross-sectional divergence mean-revert on this |

## Crypto (closed)

| script | what it does |
|---|---|
| `archive/crypto_attention.py` | the FADE idea on crypto, long-only. |
| `archive/crypto_sleeve.py` | ADD RETURN to momentum, long-only, with a second engine: |
| `archive/pump_study.py` | crypto pump-and-dump event study: after a coin suddenly |
| `archive/pump_study2.py` | the honest version of pump_study.py's two verdicts. |

## Indicators / breadth (closed)

| script | what it does |
|---|---|
| `archive/adline_obv.py` | Advance-Decline line (breadth) + ADX (trend strength) + |
| `archive/adx_fundamentals.py` | ADX (trend strength, from price) paired with |
| `archive/adx_obv_variants.py` | DIAGNOSTIC (no pass/fail): is the ADX+OBV filter |
| `archive/adx_psar.py` | Wilder's own pairing: ADX (is there a strong trend?) + |

## Deep-state (closed)

| script | what it does |
|---|---|
| `archive/control_deepstate.py` | Equity-side machinery control: a planted DEEP-STATE-shaped edge must survive |
| `archive/kill_test_options_expression.py` | can deep-state's moves pay for calls? |
| `archive/seed_ledger_deepstate.py` | Seed the ledger with the deep-state research session's manual trials. |
| `archive/validate_deepstate_real.py` | hand-built, not evolved -- through the FULL |

## QC algorithm replays

| script | what it does |
|---|---|
| `archive/test_crypto_rotation.py` | Test the CryptoTrifecta rotation as written. |
| `archive/test_etf_rotation.py` | Test the EtfRotationAlgorithm end to end. |
| `archive/test_lev_rotation.py` | Test TheOmniscientParadox: single-asset daily momentum rotation. |
| `archive/test_volume_rotation.py` | Industry rotation on BUYING VOLUME vs on PRICE momentum. |
| `archive/test_weekly_rotation.py` | Weekly (or monthly) cross-sectional rotation on S&P 400 / 500 / 600 names. |

## Recovered from the chat workspace 2026-11-16 (were never copied into the repo; not re-run)

| script | what it does |
|---|---|
| `archive/attention_short_trade.py` | the attention fade as an actual short trade on fresh mid caps, hedged with the equal-weight average (the hedge later shown to be the source of the profit) |
| `archive/commodity_spikes.py` | after a commodity spikes on news, does it snap back or keep going? |
| `archive/momentum_stop_math.py` | how much room a stop-and-buy-back on momentum has, before refining any signal |
| `../qc/` | QuantConnect algorithm files (CHIMERA versions, TSY_CAL v1 / v2, the three-engine stack, Brain sentiment, futures lab); see `qc/README.md` |

## Other

| script | what it does |
|---|---|
| `archive/coverage_probe.py` | does Alpaca have the dead stocks Yahoo dropped? |

## Memecoin / small-coin pre-jump combo screen

| script | what it does |
|---|---|
| `combo_binance.py` | 298 condition combos on Binance hourly history (data fetched 2026-11-16); rules in `prereg/COMBO_BINANCE_PREREG.md` |
| `volride_binance.py` | Volume-spike ride (buy spiked coins, sell at +10%/+15%), 126 trend-rule combos on the same Binance hourly data; EXPLORE FAIL 2026-11-16; rules in `prereg/VOLRIDE_PREREG.md` |
| `volride2_binance.py` | Round 2 of the volume-spike ride: 8 altered entries (trend, extreme, washout, second_leg, young, hot_market, top3, base_break) x 2 exits (capped +10%, uncapped trailing stop) = 15 tests; EXPLORE FAIL 2026-11-16; rules in `prereg/VOLRIDE2_PREREG.md` |
| `majors_screen.py` | The 10 biggest coins: TikTok-video grid (3 forms) vs trend ride (20-day breakout, above 50-day average); shuffle test keeps drift, removes order; EXPLORE FAIL 2026-11-16 (breakout Sharpe 1.05, luck p 0.18); rules in `prereg/MAJORS_PREREG.md` |
| `clockshock_screen.py` | The 10 biggest coins: time-of-day rows (21:00-23:00 UTC; US stock hours) and crash-rebound rows (buy a 4x down hour, hold 6h/24h); EXPLORE FAIL 2026-11-16; rules in `prereg/CLOCKSHOCK_PREREG.md` |
| `majors_confirm.py` | The frozen breakout row from `majors_screen.py` on 2018-2020 (data in `data/binance_1h_early`); NOT CONFIRMED 2026-11-16 on the luck leg only; rules in `prereg/MAJORS_CONFIRM_PREREG.md` |
| `shuffle_null_check.py` | Post-hoc diagnostic: shows the price-shuffle luck test changes what HOLD earns; adds a time-shift luck test (breakout p 0.065 / 0.025). Changes no verdict |
| `breakout_report.py` | Five-year report on the breakout row (2021-11 .. 2026-10), opens the held-back year: FAIL (Sharpe 0.45 < 0.7); five years +18%/yr, Sharpe 0.69, -36%; trades, drops, costs, neighbouring settings; rules in `prereg/BREAKOUT_5Y_PREREG.md` |
| `breakout_improve.py` | Six changes to make the breakout steadier (volatility sizing, Bitcoin trend filter, book volatility target, six-setting ensemble, top-5 list, all four together) on 2021-26 and 2018-20; none passes, none meets the 17% / 10% goal; rules in `prereg/BREAKOUT_IMPROVE_PREREG.md` |
| `btc_insure_stage1.py` | Bitcoin option-insurance screen: Deribit volatility index vs what Bitcoin then did, monthly 2021-04 .. 2026-10; premium real (+6.7 points, sellers won 73% of months) but shrinking every year and crash-exposed; FAIL 2026-11-16; rules in `prereg/BTC_INSURE_PREREG.md` |

## Expected-range idea (closed 2026-11-16, Blake's decision -- see MECHANISM_MAP.md close-out)

| script | what it does |
|---|---|
| `floor_touch.py` | Blake's expected-range idea, stage 1: buy SPY at the bottom of the day's VIX-implied range, hold to the close; quiet-volume and dip-count rows; all four rows FAIL 2026-11-16 (-3 to -5 bp per trade before costs); rules in `prereg/FLOOR_TOUCH_PREREG.md` |
| `floor_touch_x.py` | the same expected-range idea on 19 assets in 7 classes (stock indexes, foreign stocks, big stocks, metals, oil, bonds, crypto), each with its own option volatility index, daily bars, limit order at the floor; both judged rows FAIL 2026-11-16 (+0.8 bp per trade before costs on 10,056 trades); rules in `prereg/FLOOR_TOUCH_X_PREREG.md` |
| `range_break_crypto.py` | alteration C of the expected-range idea: buy BTC / ETH on a break of the TOP of the day's expected range, sell at the UTC close; PASSES the house bar 2026-11-16 (unseen 2017-2021 Sharpe 2.05, seen 0.75, blend 1.79) but fails goal fit (Bitcoin correlation 0.41, ratio 1.16) and is flat at 20 bp a side since 2021; rules in `prereg/RANGE_BREAK_PREREG.md` |
| `gamma_gate.py` | alteration B: the SPY floor buy only when market makers are long gamma (free SqueezeMetrics GEX series); FAIL 2026-11-16, the gate does not sort trades (+0.6 bp, t 0.1); rules in `prereg/GAMMA_GATE_PREREG.md` |
| `alone_touch.py` | alteration A, stage 1: buy a large stock at its floor only when the market is holding up at the start of the fill hour (99 stocks, Yahoo hourly bars, 2024-2026); FAIL 2026-11-16 (-0.3 bp before costs on 8,215 trades; split wrong way round); rules in `prereg/ALONE_TOUCH_PREREG.md` |
| `break_coins.py` | the break-of-the-top rule on the 10 largest coins after BTC / ETH, with three combinations (no aggressive buying, quiet stretch, Bitcoin sold against it); all four FAIL 2026-11-16 (plain +24 bp before a 20 bp round trip; +7 bp with Bitcoin hedged out); rules in `prereg/BREAK_COINS_PREREG.md` |
| `range_break_futures.py` | RANGE_BREAK at CME futures fees and hours, buying the breaking hour's close; FAIL 2026-11-16 (Sharpe 0.99 to 2021-10, 0.40 since; 0.61 even at 2 bp a side); rules in `prereg/RANGE_BREAK_FUT_PREREG.md` |
| `break_x.py` | buy the break of the top in 18 stock, bond, metal and oil funds and stocks, 2000-2026; both rows FAIL 2026-11-16; effect confirmed before 2012 (+12.5 bp, Sharpe 0.97) and gone since (+1.3 bp over the last five years); rules in `prereg/BREAK_X_PREREG.md` |
| `combo_screen.py` | the shared rule engine + the pump.fun version (parked) |
| `pumpfun_recorder.py` | saves trending pump.fun coins every 5 minutes; parked until the Binance run finds something |

## Signal bench (2026-11-16)
- `signal_bench.py` -- one scorecard for the 50 ideas in `docs/SIGNAL_IDEAS.md`: 23 run on free or on-disk data, 27 listed with the reason they cannot run yet. Rules in its docstring. `--smoke`, `--fetch`, `--status`, `--run [--noise]`, `--report`.
- `signal_bench2.py` -- batch 2 of the scorecard: 28 more signals (23 new, 5 of batch 1's made testable), all on free data; rules in its docstring. `--smoke`, `--fetch`, `--status`, `--run [--noise]`, `--report`. Result 2026-11-17: 4 KEEP by the rule, each with a caveat (`logs/signal_bench2.txt`).
- `signal_bench2_notes.py` -- after-the-verdict descriptions of batch 2's four KEEPs (which funds, which years); info only.
- `signal_bench3.py` -- batch 3 of the scorecard: 50 new signals (101-150) on free data; rules in its docstring. Result 2026-11-17: 4 KEEP by the rule, each with a caveat (`logs/signal_bench3.txt`).
- `signal_bench3_notes.py` -- after-the-verdict descriptions of batch 3's four KEEPs; info only.
- `signal_bench4.py` -- batch 4 of the scorecard: 100 new signals (201-300) on free data; rules in its docstring; adds a luck test for calendar rules (`timing_unit`) and a fast picker (`fpicker`). Result 2026-11-17: 6 KEEP by the rule; one worth a follow-up (#211 S&P after three down days), one joins the quiet-coin family (#297), four do not hold up (`logs/signal_bench4.txt`).
- `signal_bench4_notes.py` -- after-the-verdict look at batch 4's six KEEPs (by era, a day late, beta removed, other funds) and a re-check of batch 3's weekday signals; info only.
- `signal_bench5.py` -- batch 5 of the scorecard: 50 chart signals (301-350: dips, trend indicators, ranges, range forecasts, direction models) on index funds, 24 funds, Bitcoin and Ether; rules in its docstring; `--check` proves no signal uses later data. Result 2026-11-17: 13 KEEP by the rule = three findings (dip bounce in stock funds, coin trend filter, volatility dial) (`logs/signal_bench5.txt`).
- `signal_bench5_notes.py` -- after-the-verdict look at batch 5's KEEPs (bought at the next open, by third, by fund class, against #211, coins against holding); info only.
- `signal_bench6.py` -- batch 6 of the scorecard: 150 chart signals (351-500: 56 dips, 52 trends, 42 bar patterns) on index funds, sectors, foreign funds, large stocks, 24 funds, Bitcoin and Ether, 8 coins; built on `signal_bench5.py`. Result 2026-11-17: 46 KEEP by the rule and no new finding (31 widen the dip bounce, 13 the coin trend filter, 2 do not hold up) (`logs/signal_bench6.txt`).
- `signal_bench6_notes.py` -- after-the-verdict look at batch 6's KEEPs (bought at the next open, by third, by member, coin trends against holding); info only.
- `signal_bench7.py` -- batch 7 of the scorecard: 100 intraday signals (501-600) on 30-minute bars of SPY, QQQ, IWM, DIA (Alpaca; `--fetch` needs the keys on the command line) and hourly bars of coins; luck test keeps a rule's hours and moves its days; `--check` scrambles later data. Result 2026-11-17: 4 KEEP (late-day weakness -> overnight #541 #539, coin crash bounce #596, slow hourly coin trend #568); nothing inside the session survives costs (`logs/signal_bench7.txt`).
- `signal_bench7_notes.py` -- after-the-verdict look at batch 7's KEEPs (per trade, by year, by fund or coin, late entry) and the split of the dip bounce into night and session; info only.
- `signal_bench8.py` -- batch 8 of the scorecard: 50 signals (601-650) that are not in a textbook: rules that check themselves, conditions on the dip bounce (each against its other half), combinations of the findings, and new data (Cboe implied correlation and dispersion, yield-curve hump, Bitcoin order book, fund volume). Result 2026-11-17: 21 KEEP, no new finding; the bounce is paid for fear; the coin trend gate stacks on the quiet-coin picks (#622, #623) (`logs/signal_bench8.txt`).
- `signal_bench8_notes.py` -- after-the-verdict look at batch 8's KEEPs (each condition against its other half, self-check against the plain rule, combinations against their parts, #643 against #385); info only.
- `signal_bench9.py` -- batch 9 of the scorecard: 50 price and structural patterns (651-700): night against day in 7 groups of funds, forced and scheduled flows (month-end in other bond funds, the stock side of pension rebalancing, rebalancing on a threshold, Treasury auctions, coupons, the commodity roll), the fear premium in new places (short-volatility fund, junk bonds, industry funds, weekday, clusters, expiry week), coin structure. New luck tests: a daily coin toss for night or day; random months for rules that pick months. `--fetch` downloads 15 funds from Yahoo. Result 2026-11-17: 18 KEEP; new: bonds the day after stocks outrun them (#667), bonds weak into auctions (#671), stocks into month-end after a bad month (#665) (`logs/signal_bench9.txt`).
- `signal_bench9_notes.py` -- after-the-verdict look at batch 9's KEEPs (a mid-month placebo for #665, month-end fund by fund, the threshold and auction rules by third, chance tests on the slices of the weak close, coin rules by year, and how much the coin trend gate depends on the day it is read); info only.
- `signal_bench10.py` -- batch 10 of the scorecard: 50 structural signals with no scheduled fund flows (701-750): twins and baskets, carry, stale prices and venues, anchors (round numbers, holders' cost, supply overhead), coin market structure, capital structure. `--fetch` gets 20 tickers from Yahoo, USDC/USDT from Binance and FRED series. Result 2026-11-17: 4 KEEP (#705, #726, #731, #748), no new finding (`logs/signal_bench10.txt`).
- `signal_bench10_notes.py` -- after-the-verdict look at batch 10's KEEPs; info only.
- `signal_audit.py` -- the audit of all 650 signals: result files, price files, look-ahead by rebuilding every signal with the data cut at 2024-06-28 (`--build full`, `--build cut`, `--compare`), main passes worked out again from raw files (`--recompute`, `--extra`), batches 1-2 re-judged with 2,000 broken versions (`--rejudge`), the pass rule applied once over everything (`--final`). Output `logs/signal_audit.txt`; re-judged results in `out/signal_audit/`.
- `signal_catalog.py` -- writes `docs/SIGNAL_CATALOG.md`: every signal of batches 1-10 with its numbers and verdict (the audit's list), from `out/signal_bench*/`. Re-run after a new batch.

## Long-term portfolio (2026-11-24 / 25)

`scripts/portfolio/` -- basket backtester (`tranche_bt.py`) and every test behind the SPY + gold + REGIME portfolio;
own README. Write-up `docs/PORTFOLIO_SPY_GOLD.md`.

## STRUCTFLIP / SMC fib engine (2026-11-25)

`scripts/structflip/` -- Python replication of Blake's QuantConnect SMC fib engine and every test behind the final file
(code faults, about 80 changes, asset groups, commodities, QuantConnect result reader); own README. They are the chat-workspace
scripts as run (paths point at the chat sandbox). Write-up `docs/STRUCTFLIP.md`. QuantConnect file `qc/structflip_v4.py`.

## Kalshi perps forward paper test (2026-11-24 / 25)

`scripts/kperp/forward.py` -- frozen forward paper test of three bots on Kalshi perps (crash bounce, S&P bounce, crowd fade);
replays recorded quotes, standalone. Own README. Write-up `docs/KALSHI_PERP_BOTS.md`. The backtests behind it (rounds 1-5) are
not in the repo (four zips sent in chat).

## QuadEnsemble / TETRAD (2026-11-25)

`scripts/quad/` -- Python replication of the four-sleeve QuantConnect file and every test behind TETRAD (baseline, worst days, sleeves
and benchmarks, 2013-19, the 17 changes against the fixed-size yardstick, the 15:30 check), a stand-in for the QuantConnect API that
executes the v2 file itself, the audit checks, and the comparison with the QuantConnect result; own README. They are the chat-workspace
scripts as run (paths point at the chat sandbox). Write-up `docs/QUAD_ENSEMBLE.md`. QuantConnect files `qc/quad_ensemble_v3.py` (live), `qc/quad_ensemble_v2.py`, `qc/quad_ensemble_v1.py`.
Added 2026-11-28: `harness3/` (stand-in with scheduled events, v3 runs, v2-against-v3 and live-fault audit), `qc_compare_v3.py`, and
`multi_compare.py` / `pair_compare.py` (how several QuantConnect result files move together; write-up `docs/STRATEGY_SET.md`).
