# QuadEnsemble / TETRAD -- test plan (written in chat 2026-11-25 about 16:25 ET, before the improvement runs)

Copied into the repo 2026-11-25 after the runs: it was NOT committed first (deviation, recorded in MECHANISM_MAP.md).
Text below is unchanged from the chat file PREREG_QUAD.md. Outcome: docs/QUAD_ENSEMBLE.md.

### QuadEnsemble — test plan written before the improvement runs (2026-11-25, about 16:25 ET)

Already seen before this was written (stage 1, "is it real"): replication 2020-2026 as QC runs it and as intended, next-open and
same-close fills, each sleeve alone, benchmarks, worst days and drawdown episodes, fund attribution, 2013-2019 window,
cost and threshold sensitivity, shifted-timing luck test. Stage 2 changes are informed by those (so they are post-hoc ideas).

#### Stage 2 rules (fixed now)
Base B = ensemble as intended (fractional shares, signals at the close, fill next open, trade only on a signal change), 5 bp a side.
Windows: full 2020-01..2026-11; H1 2020-2022; H2 2023-2026; outside O = 2013-2019 (code's own fallbacks: no KMLM, SVXY, no UVIX).
Yardstick = the base at a fixed smaller size: B x k with the rest in T-bills (BIL), k = 0.05..1.0. Any change that just holds less
gets no credit: it must beat the fixed-size base that makes the SAME yearly return in that window.
KEEP a change only if, against that same-return fixed-size base:
 (a) full window: smaller worst drop AND lower ulcer index (root-mean-square drawdown);
 (b) H1 and H2 each: smaller worst drop;
 (c) outside window 2013-2019: smaller worst drop.
If a change makes more return than B itself, it is compared with B at full size.
One value per change, chosen now, no sweeps. Kept changes are combined once; no tuning after.

#### Changes
1 re-set weights every day (2% band) instead of only on a signal change
2 net opposite funds against each other (TQQQ/SQQQ, SOXL/SOXS, TECL/TECS, QQQ/PSQ, UVXY+UVIX against SVIX/SVXY), freed weight to T-bills
3 cap total weight in 3x long funds at 60% of equity, pro rata, rest T-bills
4 cap SOXL at 15% of equity, excess to TQQQ
5 SOXL and TECL replaced by TQQQ everywhere
6 dip buys at half size (a sleeve's RSI-oversold single-fund pick held at 50%, rest T-bills)
7 long-volatility leg off (UVXY/UVIX -> T-bills)
8 long-volatility leg at half size
9 short-volatility leg off (SVIX/SVXY -> T-bills)
10 volatility target: size = min(1, 40% / trailing 21-day realised volatility of the unscaled ensemble), steps of 0.1, read at each close
11 VIX gate: VIX close above 30 -> all weights halved
12 REGIME dial (drawdown-cut doc, rescaled so the top is 1.0): month-end SPY 21-day volatility percentile over the last 60 month-ends;
   calm (<=20th and SPY 12-month > 0) x1.0, stressed (>=80th or SPY 12-month < 0) x0.35, else x0.7
13 drawdown throttle on the unscaled ensemble's own equity: below -15% from its high -> half size, below -30% -> quarter
14 sleeves weighted by inverse 63-day volatility (lagged one day) instead of 25% each
15 20% gold (GLD) carved out, ensemble on the other 80%
16 QQQ under its 200-day average -> 3x long funds at half weight
17 EXECUTION: decide and trade at the same close. Reported separately: reading the close and filling at it is not achievable,
   so it is checked with hourly bars (decide on the 15:30 price, fill at the 16:00 close), last ~2 years only.
Information only (no keep/drop: choosing sleeves on this window is fitting): leave one sleeve out, four runs.
