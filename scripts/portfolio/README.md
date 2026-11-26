# scripts/portfolio -- long-term SPY + gold portfolio research (2026-11-24 / 25)

Write-up: `docs/PORTFOLIO_SPY_GOLD.md`. Ledger: `MECHANISM_MAP.md` -> LONG-TERM PORTFOLIO.
Run from a scratch folder, not the repo root: scripts read and write pickles in the current directory
(`etf_long.pkl`, `pit_px_raw.pkl`, `frames/`, ...). Data: Yahoo (yfinance), Wikipedia S&P 500 list,
github.com/fja05680/sp500 cloned to `ext/sp500`, SEC EDGAR XBRL frames. None of it is committed.

| script | what it does |
|---|---|
| `tranche_bt.py` | the basket backtester (presets, weights, rebalancing, contributions, fees, stats, chart) |
| `scan.py`, `rank.py`, `combo.py` | smooth-climber scan of the S&P 500, hindsight vs honest picks |
| `dl15.py`, `sleeves.py` | 15y data, yearly re-picked sleeves (smooth / momentum / low-vol), predictability test |
| `perm.py`, `pick.py` | 672k weight permutations, in-sample pick, out-of-sample test |
| `wf.py`, `holes.py` | fixed-rule portfolios; sensitivity checks (N, pick month, gold swap, bootstrap) |
| `pit_dl.py`, `cov.py` | point-in-time S&P 500 prices and departed-name coverage |
| `v2_sleeves.py`, `v2_eval.py`, `v2_ports.py` | prereg PORTFOLIO_V2: PIT sleeves, train/holdout judge, ETF portfolios |
| `improve.py`, `final.py` | leverage / tilt variants; final candidates incl. PIT momentum slice |
| `sec_frames.py`, `bigwin.py`, `bigwin_model.py` | prereg BIGWINNERS: EDGAR frames, features, models (`--holdout` = the one look) |
| `ddcut.py`, `ddcut2.py`, `luck.py` | prereg DDCUT: vol target, trend, REGIME, lock; same-return judge; luck test |
