# BTC_INSURE stage 1 -- do Bitcoin options price in more movement than happens? (pre-registration)

Written 2026-11-16, before the index history was compared with anything.
Script: scripts/btc_insure_stage1.py. Idea 1 in the project doc
claude/2026-11-16-ideas-for-goal.md. Blake, 17:31 ET: "try it".

## Why
The breakout family was closed today (not independent of Bitcoin, cannot reach
~17% a year at a ~10% worst drop). Research pointed to selling Bitcoin option
insurance with the price risk hedged out: it depends on how MUCH Bitcoin moves,
not which way; the market is deep; the worst drop is set by size. Evidence is
mixed (premium documented 2017-2022 and in 2025; one independent check says the
tradeable edge is about half the index edge and fragile). Stage 1 is the free
screen; stage 2 would be real option quotes.

## What is measured (frozen)
- PRICED IN: Deribit's Bitcoin volatility index (30-day, % a year), daily close,
  from Deribit's public API; the value at 00:00 UTC on the 1st of each month.
- HAPPENED: Bitcoin's realized movement over that calendar month from hourly
  closes in data/binance_1h/BTCUSDT.npz: sqrt(sum of squared hourly log returns
  x 8760 / hours), in %.
- INSURER'S RESULT for the month, in volatility points:
  (priced_in^2 - happened^2) / (2 x priced_in)  (a one-month variance sale).
- Every full calendar month from the index's start to 2026-10. One number a
  month, no overlap, no parameters to choose.

## Verdict (frozen): PASS to stage 2 only if all five hold
1. Sharpe of the monthly results, yearly scale, >= 1.0.
2. Results sum to a profit in the first half of the months and in the second.
3. Yearly average result / worst running loss >= 1.7 (the goal's own ratio:
   17% a year for a 10% worst drop), before any costs.
4. Correlation of the monthly results with Bitcoin's monthly return and with
   CHIMERA's monthly return (table in scripts/flows_screen.py, to 2026-05) both
   within +/-0.30.
5. Average result in CHIMERA's six worst months is not a loss.
Anything else: FAIL at stage 1; no stage 2.

## Stated before the look
- This is the kindest possible version: an index, no bid/ask, no hedging slips,
  month-end marks only (drops inside a month are not seen). A pass here is
  necessary, not sufficient; the goal net of costs would need roughly double
  the ratio in leg 3.
- One measurement, no search, so no luck test; the risk is the short sample
  (about 67 months, one or two crash episodes).
- Prior odds: a positive premium is likely (4 in 5); all five legs, about 1 in 4.

## Checked on fake data before the run (--smoke)
A fake price built to move 50% a year measures as 50%; insurance priced at 60%
on it pays the seller the expected 9.2 points a month; priced at 40% the seller
loses every month; dropping later index data leaves earlier months unchanged.

## Sign-off
NOT hand-signed. Blake asked for this check in chat on 2026-11-16 at 17:31 ET
after it was explained. The five legs were set by Claude without his review.

Code frozen before the run (sha256, first 16): btc_insure_stage1.py e8d88e94aedb12d3.

Signed: ______________________   Date: ____________
