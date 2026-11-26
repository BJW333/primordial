> Process note: written in the 2026-11-24/25 chat session before each run printed, NOT signed or committed before running (violation, recorded). Results: docs/PORTFOLIO_SPY_GOLD.md

# PREREG — cut drawdown of 94.5% SPY + 49.5% gold (45 SPY / 55 GDE) — 2026-11-25 ~01:25 ET, before results
Daily sim, signal at close t applied to t+1. Borrowing T-bill + 0.5% on gross > 100%. 2 bps per unit exposure change.
Train 2005-01..2020-12, holdout 2021-01..2026-11 (one look).
B0 base: constant 0.945 SPY / 0.495 GLD.
V1 vol-target monthly: k = 17% / realized vol of base over prior 21d, set at month-end, cap [0, 1.5].
V2 vol-target weekly: same with 20d vol, reset every Friday.
V3 vol-target slow: 63d vol, weekly reset.
V4 trend both legs: each leg held only if its price > 200d SMA (checked Fridays), else cash.
V5 trend stock leg only (gold always held).
Pass (train): CAGR >= B0 train CAGR - 0.5 pts AND MaxDD at least 5 pts shallower than B0. Holdout reported once for all.

## Round 2 (2026-11-25 ~01:35 ET, before results) — rules carried from CHIMERA research
R1 REGIME (both legs): month-end. SPY 21d vol percentile vs its trailing 60 month-end readings; calm = <=20th pct AND SPY 12m > 0 -> 1.43x;
   stressed = >=80th pct OR SPY 12m < 0 -> 0.50x; else 1.0x. (CHIMERA's 100/70/35 rescaled so normal = 1.0.)
R2 REGIME stock leg only (gold constant).
L1 LOCK: once calendar-year gain >= +30%, de-lever to 1.0x gross (0.63 SPY / 0.33 GLD) until Dec 31.
Judge (project judge.py logic): candidate must beat a FIXED-size base scaled to the same TRAIN CAGR on Sharpe-above-T-bills
AND on MaxDD (train). V1 re-judged the same way (post-hoc for V1, flagged). Holdout once.
