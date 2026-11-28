# QuantConnect algorithm files

These run only on QuantConnect (paste into a project's main.py). They were written in chat and
lived only there and on QuantConnect until 2026-11-16, when they were copied here from the chat
workspace. CHECK the live file against the QuantConnect project before relying on it: this copy
is the last version written in chat, not a download of what is deployed.

| File | What it is |
|---|---|
| `chimera_guard_paper_v2.py` | CHIMERA-REGIME-GUARD, paper-trading version 2 (2026-11-03). Believed to be the deployed file |
| `chimera_guard_paper.py` | paper-trading version 1 |
| `chimera_regime_guard.py` | CHIMERA-REGIME-GUARD, backtest version |
| `chimera_regime.py`, `chimera70_regime.py`, `live_main.py` | CHIMERA with REGIME sizing, earlier versions |
| `chimera_weekly_test.py` | test copy: weekly regime check (failed) |
| `chimera_lab.py` | test copy: two stock-selection switches and the 2007-2016 years |
| `lock_lab.py` | what to hold after the +30% yearly lock (234 windows; nothing beat the 11 sectors) |
| `qc_momentum*.py`, `qc_chimera_dd.py`, `qc_chimera_rot.py` | earlier CHIMERA steps: plain momentum, lock, ride, drawdown control, industry-rotation combos |
| `qc_stack.py` | the three-engine stack (momentum + two-way trend + attention fade); trend and fade were dropped |
| `qc_dbmf_alone.py`, `qc_diversifier_probe.py`, `diversifier_analysis.py` | managed-futures fund alone; diversifier scan (the last one runs offline on a QuantConnect results file) |
| `tsy_cal_qc.py` | TSY_CAL v1 -- BUGGED (no slippage on traded contracts, broken roll). Kept as the record |
| `tsy_cal_qc_v2.py` | TSY_CAL v2, corrected. Result: not confirmed; shelved 2026-11-16 |
| `brain_sentiment_ls.py` | Brain sentiment long / short (failed) |
| `futures_lab.py`, `futures_lab_data.py` | eight futures strategies on QuantConnect (all failed) and its data builder |
| `structflip_v4.py` | STRUCTFLIP (2026-11-25): Blake's SMC fib engine with the order faults fixed, no profit targets, risk dial, coin rules, dip sleeve in IVV / QQQM, miners option off. QuantConnect project STRUCTFLIP; backtest 2015-2026: 30.0% a year, worst drop 17.4%. `docs/STRUCTFLIP.md` |
| `smc_fib_original.py` | the engine as Blake brought it (comments translated). Stops and targets are mostly never placed in a backtest. Kept as the record; do not run |
| `quad_ensemble_v3.py` | TETRAD v3 (2026-11-28): v2 with the decision moved to 30 minutes before the open (second try at 10 minutes), so a live daily bar that is late or not final at the close cannot change or block a decision. DEPLOYED to QuantConnect paper trading 2026-11-28 (project TETRAD, $10,000). Backtest "Alert Red Baboon": 27.42% a year, worst drop 9.3%. `docs/QUAD_ENSEMBLE.md` |
| `quad_ensemble_v2.py` | TETRAD v2 (2026-11-25), superseded by v3 for live trading: Blake's four-sleeve leveraged-fund ensemble, signals unchanged, raw prices for orders with indicators from adjusted history, 35% of the account x REGIME dial x drawdown throttle, rest in BIL. QuantConnect backtest 2020-2026 ("Logical Sky Blue Alligator"): 27.64% a year, worst drop 9.3%; matches the test run day by day. `docs/QUAD_ENSEMBLE.md` |
| `quad_ensemble_v1.py` | the ensemble as Blake brought it. At $10k on adjusted prices the share count of UVXY, SOXS, TECS and SQQQ rounds to zero in the early years. Kept as the record; do not run |
