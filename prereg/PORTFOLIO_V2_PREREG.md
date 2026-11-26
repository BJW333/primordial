> Process note: written in the 2026-11-24/25 chat session before each run printed, NOT signed or committed before running (violation, recorded). Results: docs/PORTFOLIO_SPY_GOLD.md

# PREREG — Portfolio v2 (momentum sleeves + ETF overlays)
Committed 2026-11-24 ~21:50 ET, BEFORE any v2 result printed.

## Data
- Universe: point-in-time S&P 500 membership (fja05680/sp500 historical components), Yahoo adjusted closes.
- Departed-name coverage 16-56% (<50% most years) -> absolute stock-sleeve returns are survivorship-biased.
  PRIMARY metric is therefore EXCESS vs an equal-weight basket of the same available PIT members (bias largely common to both).
  Absolute sleeve returns used in portfolios are bias-ADJUSTED: sleeve - (availEW - RSP), RSP = real equal-weight S&P 500 ETF.
- Delisted mid-month: return to last available price, rest of month in cash (optimistic for bankruptcies; noted).
- Costs: 10 bps per side on stock turnover, 2 bps on ETF switches.

## Windows
- Train 2000-01 .. 2020-12 (halves 2000-2010, 2011-2020). Holdout 2021-01 .. 2026-10, ONE look.
- Portfolio stage 2005-01 .. 2026-10 (GLD inception), same 2021 split.

## Sleeves (monthly rebalance at month-end, equal weight, 50 names)
- S1 MOM: 12-1 month return.
- S2 FIP: top 20% by 12-1 return, then 50 lowest information discreteness ID = sign(R) * (%neg days - %pos days) over the same window.
- S3 HI52: price / 52-week high.
- S4 COMPOSITE: mean of percentile ranks of S1, S3 and -ID.
## Overlays (4 cells per sleeve)
- none; VOL = scale to 15% annual vol from trailing 126d sleeve vol, capped at 100% (rest cash);
  TREND = cash when SPY < 10-month SMA at month-end; VOL+TREND.
## Pass rule (train)
- Sleeve-cell passes if monthly excess vs availEW has t > 2 over train AND mean excess > 0 in BOTH halves.
- 16 cells -> report deflated Sharpe (Bailey & Lopez de Prado) with N=16.
- Holdout: report once; "confirmed" if holdout excess > 0.
- Selection of the sleeve that goes into portfolios: highest TRAIN t among passing cells. No holdout-based choice.

## Portfolios (fixed weights, no optimization), monthly rebalance
- P1 CORE: 1/3 chosen sleeve(adj) / 1/3 SPY / 1/3 GLD.
- P2 GEM (Antonacci): hold SPY or EFA, whichever has higher 12m return; if winner 12m < T-bill 12m -> IEF.
- P3 BLEND: 50% chosen sleeve(adj) with its overlay / 50% GEM.
- Benchmarks: SPY, RSP, 60/40 SPY/AGG.
- Reported: CAGR, vol, Sharpe, Sortino, MaxDD, Calmar, worst year, years beating SPY, every calendar year.
- If no sleeve passes train, P1/P3 use plain SPY in place of the sleeve (stock picking dropped).
