# scripts/quad -- QuadEnsemble / TETRAD tests, 2026-11-25

Write-up: `docs/QUAD_ENSEMBLE.md`. Ledger: `MECHANISM_MAP.md` -> QUADENSEMBLE / TETRAD. Plan: `prereg/QUAD_PREREG.md`. Output: `logs/quad/`.
QuantConnect files: `qc/quad_ensemble_v1.py` (as Blake brought it) and `qc/quad_ensemble_v2.py` (TETRAD, the file that was backtested on QuantConnect).
These are the chat-workspace scripts, copied as they ran. They are the record, not a turnkey tool: every path points at the chat sandbox
(`/home/claude/quad/`, data in `/home/claude/quad/data/`, results in `/home/claude/quad/out/`). To rerun, put the files in one folder and change that prefix.
No data is committed. Data: Yahoo daily bars from 2009 (`fetch.py`, 39 tickers, splits and dividends) and Yahoo hourly bars from 2023-12-29 (`fetch_h.py`).
`engine.py` is a Python replication of the QuantConnect file (signals at the close, fill at the next open, full re-set only when a signal changes), not LEAN.

| script | what it does | log |
|---|---|---|
| `fetch.py`, `fetch_h.py` | download the daily and hourly bars into `data/` | |
| `engine.py` | the four sleeves (T10, T11, S2, S3), Wilder RSI as LEAN computes it, the simulator (whole or fractional shares, IB fees or bp, next-open or same-close fills), stats | |
| `s1.py` | baseline: as QuantConnect runs v1 ($10k, whole shares at adjusted prices), as intended, same-close fills; the zero-share count | `stage1_baseline.txt` |
| `s2.py` | the 12 worst days and what was held, drawdown episodes, return by fund and by year | `stage1_worst_days.txt` |
| `s3.py` | engine check against an independent calculation; each sleeve alone; benchmarks; sleeve correlations; how often all four agree | `stage1_sleeves_benchmarks.txt` |
| `s4.py` | 2013-2019 window; costs 0-30 bp; thresholds and averages shifted | `stage1_2013_costs_fragility.txt` |
| `s5.py` | the fixed-size yardstick and the 17 pre-stated changes against it, plus leave-one-sleeve-out | `stage2_changes.txt` |
| `s6.py`, `s6_lib.py` | REGIME x throttle run once, at several sizes; the 15:30-decision check on hourly bars | `stage2_combo_and_1530.txt` |
| `harness/AlgorithmImports.py` | stand-in for the QuantConnect API (history, raw prices, splits, dividends, market-on-open fills, IB fees) so `qc/quad_ensemble_v2.py` itself can be executed on the Yahoo data | |
| `harness/run_v2.py` | runs the v2 file end to end: `plain` (size 1.0, dials off), `default` (as shipped), `big` ($100k), `old` (2013-19), `midnight` | `v2_runs.txt` |
| `harness/audit_checks.py` | the 11 audit checks made before the first QuantConnect run | `audit_checks.txt` |
| `harness/dump_default.py`, `qc_compare.py` | as-shipped run with its order list saved; day-by-day and order-by-order comparison with the QuantConnect result file | `qc_compare.txt` |

Not in a script (run inline in chat; numbers in the write-up): the shifted-timing luck test and the best days since 2024.
The luck test: weights from `s1.py`, returns = overnight gap on the book from two closes back plus open-to-close on yesterday's book,
2,000 circular shifts of the weights by 60+ days, Sharpe of the real path against the shifted ones (seed 7).
The QuantConnect result file itself (5.7 MB json, backtest "Logical Sky Blue Alligator") is not committed; `logs/quad/qc_compare.txt` holds what was read from it.

## Added 2026-11-28: v3 and the strategy-set comparison
| script | what it does | log |
|---|---|---|
| `harness3/AlgorithmImports.py` | stand-in for the QuantConnect API with scheduled events: midnight dividends and splits, events before the open (history ends the day before), market-on-open fills. Fault switches: late history, no prices, outage | |
| `harness3/run_v3.py` | runs `qc/quad_ensemble_v3.py` end to end: `default`, `old` (2013-19), `plain` (size 1.0, dials off), `big` | `v3_runs.txt` |
| `harness3/audit_v3.py` | v2 against v3 (sessions, order lines, daily returns) and the live-fault tests | `audit_v3.txt` |
| `qc_compare_v3.py` | QuantConnect result of v3 against the stand-in and against QuantConnect's v2: same-day fills, split mornings, order lines | `qc_compare_v3.txt` |
| `multi_compare.py`, `pair_compare.py` | how several QuantConnect result files move together: correlations, each one's worst days, mixes | `four_strategies.txt`, `three_strategies.txt` |
The result files read (not committed): "Alert Red Baboon" (v3), "Adaptable Fluorescent Pink Dolphin" (v2 to 11-27), "Square Red Bat" (STRUCTFLIP),
"Square Brown Alpaca" (CHIMERA), "Alert Fluorescent Orange Alligator" (industry_rotation). Write-up of the comparison: `docs/STRATEGY_SET.md`.
