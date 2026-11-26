> Process note: written in the 2026-11-24/25 chat session before each run printed, NOT signed or committed before running (violation, recorded). Results: docs/PORTFOLIO_SPY_GOLD.md

# PREREG — Predicting big winners (2-year doublers) — committed 2026-11-24 ~21:55 ET before any result

Universe: point-in-time S&P 500 members (fja05680), Yahoo prices, SEC EDGAR XBRL frames for fundamentals.
Fundamentals assumed public 90 days after quarter end (no filing-date leakage).
Formation dates: every Jun 30 / Dec 31. Train formations 2010-12 .. 2018-12 (forward windows end <= 2020-12).
Purge 2019-06 .. 2020-12 (windows overlap holdout). Holdout formations 2021-06 .. 2024-06 (end <= 2026-06). ONE look.

Target (primary): forward 24-month total return >= +100% ("doubler").
Secondary: forward 24m return rank (top decile).

Features: mom 12-1, 12m vol, price/52w-high, log market cap, revenue growth YoY (TTM), gross margin, gross profit/assets,
net margin, ROE, R&D/revenue, price/sales, 1y change in gross margin. Cross-sectional percentile ranks per formation.

Models (fixed, no tuning on holdout): (a) momentum alone, (b) logistic regression on all features,
(c) HistGradientBoosting (max_depth 3, 200 iters, lr 0.05). Train on all train formations.

Primary success: model (b) or (c) holdout top-decile hit rate of doublers >= 1.5x base rate AND top-decile equal-weight
24m return beats universe equal-weight on average across holdout formations. AUC reported.
Survivorship: departed-name coverage partial; base rates inflated; judge relative to same-universe baseline only.
