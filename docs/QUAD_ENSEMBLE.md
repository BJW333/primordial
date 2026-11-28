# QuadEnsemble / TETRAD: four leveraged-fund strategies at 25% each (2026-11-25; v3 paper trading on QuantConnect since 2026-11-28)

Blake brought a second QuantConnect file on 2026-11-25: four published leveraged-ETF strategies (T11 FeaverFrontrunner, T10 SimonsKMLM,
S3 DailyRegimeRotation, S2 HolyGrail) at 25% each, daily bars, decided after the close, filled at the next open. Same two questions as
STRUCTFLIP: is it real, and what cuts the drawdown. Proposed name for the repaired version: TETRAD.
Ledger entry: `MECHANISM_MAP.md` -> "QUADENSEMBLE / TETRAD".
Source: the chat write-ups in the Claude project, `claude/2026-11-25-quad-ensemble.md` and `claude/2026-11-25-quad-ensemble-v2-audit.md`
(full tables and the audit). Compiled here 2026-11-25 19:35 ET; updated the same evening from the chat that did the work, after
Blake's QuantConnect backtest: result added, files added. Every script was re-run to write `logs/quad/`.
STATUS: `qc/quad_ensemble_v3.py` paper trading on QuantConnect since 2026-11-28 (project TETRAD, $10,000). v2 (`qc/quad_ensemble_v2.py`) is right in a backtest and was replaced for live trading (section "v3 file"). How it sits beside the other strategies: `docs/STRATEGY_SET.md`.
In the repo: `qc/quad_ensemble_v1.py` (as Blake brought it), `qc/quad_ensemble_v2.py` (TETRAD), `scripts/quad/` (replication, every
test, the stand-in for the QuantConnect API, the audit checks, the QuantConnect comparison), `prereg/QUAD_PREREG.md`, `logs/quad/`.
Method: Python replication (not LEAN), Yahoo daily prices adjusted for splits and dividends, 2020-01 to 2026-11-24, 5 bp a side.

## Verdict
- The timing is real on this history. The drawdown is the problem; it cannot be engineered away, only sized down.
- As intended: 221% a year, worst drop -70% (March 2020), worst day -40%. Down 31-37% as of 2026-11-24 (from 2026-10-06).
- Luck test (same positions moved in time, 2,000 times): Sharpe 2.31 against an average 0.43 and a best of 1.23 (p < 0.0005).
  Holds on 2024-26 (p < 0.001), weakly on 2025-26 alone (p 0.046).
- 2013-2019, before any of the four were written: 94% a year, -52%, Sharpe 1.62 (holding TQQQ: 52%, -58%, 1.12).
- Returns are fading: 406, 230, 319, 232, 366, 102, 42 (% by year, 2020-26). Turnover 39x a year; at 30 bp a side 164% a year.
- The four sleeves are not four bets: all four are long 3x tech on 43% of days. Each of the 12 worst days is the book at about 100% in 3x long funds.

## QuantConnect backtest: CONFIRMED (2026-11-25, Blake's run "Logical Sky Blue Alligator", v2 as shipped, $10k)
| | QuantConnect | The stand-in run on Yahoo data |
|---|---|---|
| Yearly return | 27.64% | 27.66% |
| Worst drop | -9.3% (low on 2026-11-05) | -9.25% (same day) |
| Value at the 2026-11-23 close | $53,906 | $54,217 |
| By year 2020-26 | 24, 32, 16, 30, 61, 19, 13 | 24, 32, 16, 31, 62, 19, 13 |
| Worst day | -5.49% | -5.47% |
| Days with orders | 719 | 718 |
| Orders ; fees | 4,251 ; $4,134 | 4,239 ; $4,355 |
- Daily returns: correlation 0.9999 over 1,733 days, mean gap 0.005% a day; the two equity curves were never more than 0.66% apart.
- Days with orders: 717 in common. QuantConnect only: 2022-12-20, 2022-12-23. Stand-in only: 2026-11-24 (QuantConnect's data ended 11-23).
- 4,243 orders filled, 8 still open at the end (the last evening's), 0 invalid, 0 cancelled. Every fill is on the next trading day;
  fill price against Yahoo's raw open: median gap 0.00 bp, 98.8% within 0.5%.
- The share-rounding fault is gone: UVXY filled at $10.72-39.91 a share in 2020. No running position ever went negative. No runtime error.
- Sharpe: QuantConnect reports 1.60 (it deducts the T-bill rate and samples weekends). On trading days above T-bills the same curve is
  1.89. The 2.1 figures in this doc use a zero rate.
- QuantConnect also reports beta 0.19 and capacity $26M (limited by SVIX).
- To compare day by day: QuantConnect's equity-chart points at midnight carry the previous close (`scripts/quad/qc_compare.py`).
So the file does on QuantConnect what it did in the tests, and the Python replication behind every number here behaves like QuantConnect.
This confirms the code, not the edge.

## Is the edge real (read on 2026-11-25)
For: the luck test, 2013-19, the threshold shifts, and the dip-buying part agreeing with the signal catalog's finding A.
Against: the four strategies were built on this same history; only 2025-26 is plausibly unseen (p 0.046); returns are fading; since 2024
the 20 best days are 231 of the 306 points of summed daily return; much of the gain is 3x tech in years tech rose.
Read: a real timing edge, mostly the dip-buying, smaller than the backtest. Plan on about 16% a year with a 10-13% worst drop at size 0.35
(the 2013-19 and 2025-26 figures), not 28%. A drop past 15% at that size is outside anything in the tests: stop and re-examine.
Paper trading is the only unseen data.

## Code fault in the original (v2 fixes it)
QuantConnect's default prices are adjusted for later reverse splits, so in 2020 one UVXY share "costs" $30,325 (really $12) and SOXS $4.0M.
With $10k the share count rounds to zero and the sleeve sits in cash (57 UVXY days, 112 SOXS, 49 TECS). Live, it would buy.
As QuantConnect runs it: 194% / -65% (2020: +146%). As intended: 221% / -70% (2020: +406%).

## Size is the dial
| Share of the account in the ensemble (rest T-bills) | 2020-26 | Worst day | 2013-19 |
|---|---|---|---|
| 100% | 221% / -70% | -40% | 94% / -52% |
| 50% | 90% / -42% | -21% | 44% / -30% |
| 25% | 41% / -23% | -10% | 21% / -16% |
| 10% | 17% / -9% | -4% | 8% / -6% |
Sharpe is about 2.2 at every size. So a change counts only if it beats the plain fixed size that makes the same return.

## 17 changes tested against that yardstick
Passed: the REGIME size dial from the long-term portfolio work (113% / -38% against -49% for the same-return fixed size) and a drawdown
throttle (half size under -15%, quarter under -30%: 180% / -40% against -64%).
Failed: 40% volatility target (worse on 2013-19), caps on 3x-long funds or on SOXL, all-TQQQ, half-size dip buys, VIX gate, QQQ 200-day gate,
20% gold, long-volatility leg off or halved (it is paid for), short-volatility leg off, daily re-weighting, netting opposite funds, inverse-vol sleeves.
Trading at the same close looks best on paper (381% / -41%) and fails a realistic check: deciding on the 15:30 price and filling at the close
made 119% / -56% on 2024-26 against 149% / -37% for next-open fills; one day (2026-11-04) put 83% of the book into SOXL ahead of a -39% day.
REGIME x throttle together: 97% / -24% against -44% for the same-return fixed size, but a tie in 2023-26 and in 2013-19, and a worse ulcer
index: the whole edge over plain smaller size is March 2020.

## v2 file (`qc/quad_ensemble_v2.py`; proposed name TETRAD)
Signals unchanged. Raw prices for orders, indicators from adjusted history (fixes the zero-share fault). Size 0.35 x REGIME x throttle, rest in BIL.
| v2 setting | 2020-26 | Sharpe | Worst day | Years 2020-26 |
|---|---|---|---|---|
| As shipped (size 0.35 + both dials) | 27.7% / -9.3% | 2.12 | -5.5% | 24, 32, 16, 31, 62, 19, 12 |
| Size 1.0 + both dials | 98% / -26% | 2.16 | -14% | 94, 135, 64, 104, 256, 57, 31 |
| Size 1.0, dials off (= the original as intended) | 226% / -70% | 2.19 | -39% | 398, 235, 334, 236, 373, 107, 46 |
As shipped on 2013-19: 15.8% / -12.7%. At $10k the $1 minimum commission costs about 4 points a year ($100k: 31.5% / -9.1%).
Audit before the first QuantConnect run: executed end to end against a stand-in for the QuantConnect API; sleeve decisions identical to the
test engine on 1,734 of 1,734 days (2020-26) and 1,762 of 1,762 (2013-19). Five faults fixed in the audit (history normalisation mode,
once-per-bar guard, stale-history stop, sells before buys, missing-bar handling).

## v3 file (`qc/quad_ensemble_v3.py`): the live version (2026-11-28)
Why. v2 decides at the close on that day's bar. In a backtest the bar is there and final. Live, minutes after the close, it can be
missing (v2 would log SKIPPED and lose the day: it marked the day done before doing the work) or present but not final (a QuantConnect
forum report: a live 16:30 read of the day's bar showed less volume than the next-session read). The rules flip on small differences
(SOXL RSI(10) 29.6 against 30.2 on 2026-11-04). Not observed live; removed instead of tested.
What changed (signals, dials, settings, ticker list and history loader are unchanged; the order code differs only in the price lookup):
1. Decision 30 minutes before the open, on the bars that closed the day before (scheduled event); a second try 10 minutes before the open.
   Orders are still market-on-open, so the fill is the same open.
2. The day is marked done only after the decision succeeds.
3. The newest history bar must be the session before today's open. A missed session makes the throttle's drawdown record rebuild from prices.
4. Each fund's last price is seeded when it is added (as CHIMERA's live file does), with the last raw daily close as fallback, so the first
   morning after a deployment can size its orders.
| | v2 | v3 |
|---|---|---|
| Stand-in, 2020-26, $10k | 27.66% / -9.25%, 718 changes | 27.52% / -9.26%, 718 changes |
| Stand-in, 2013-19 | 15.8% / -12.7% | 15.8% / -12.8% |
| Stand-in, size 1.0, dials off | 226.3% / -69.6% | 224.6% / -69.6% |
| QuantConnect, to 2026-11-27 | 27.49% / 9.3% ("Adaptable Fluorescent Pink Dolphin") | 27.42% / 9.3% ("Alert Red Baboon") |
v3 starts one session earlier (it trades on the first morning; v2 waited for the first close).
- v2 against v3 on the stand-in: the same size, dials and book on 717 of 717 shared closes; order direction the same on 100%, size within
  one share on 99.0%; daily-return correlation 0.99996.
- v3 on QuantConnect against the stand-in: correlation 0.9998, never more than 0.7% apart, same low (2026-11-05). All 4,261 orders placed
  at 09:00 and filled the same day at the open (median gap to Yahoo's raw open 0.00 bp); 0 invalid, 0 cancelled, 0 left open.
  The five mornings a fund had split overnight were sized identically (2, -25, 5, 7, 2 shares): prices are already in post-split terms.
- v3 against v2 on QuantConnect after the first week: correlation 0.99995, largest daily gap 0.18%.
- Faults injected on the stand-in in live mode (`scripts/quad/harness3/audit_v3.py`, `logs/quad/audit_v3.txt`): history a day short at
  09:00 on ten mornings -> the 09:20 try gives the identical result; short all morning on three days -> those days sat out, record rebuilt
  exactly; four sessions down -> record matches an uninterrupted run; no prices on the first morning -> same orders; stale history in a
  backtest -> the run stops with an error.
Deployed 2026-11-28 15:19 ET: QuantConnect project TETRAD, Paper Trading, $10,000 (the file's `set_cash` was honoured), node L-MICRO
(RAM 281 of 512 MB at start), automatic restart on. First decision due 2026-11-30 09:00 on the bars to 2026-11-27.
Noted, not changed: (a) with the ensemble at the -30% line the throttle flips between half and quarter size day to day (2026-11-25 and
11-27 sold and re-bought the same small positions; about $6 a flip in minimum commissions at $10k); (b) when S3 is in cash, that quarter
of the book is uninvested cash, not BIL (as tested); (c) at $10k the $1 minimum commission costs about 4 points a year.

## Limits
The research numbers are from a Python replication, not LEAN (the v2 file itself has now been run on QuantConnect and matches). The four strategies were built by people looking at this same history (2022 especially); only
2025-26 is plausibly unseen and it is the weakest stretch. Every fund is 3x or a volatility product: a one-day index fall of 33% takes a
3x fund to zero. Size 0.35 and the combination were chosen after seeing the results. Not tested: correlation with CHIMERA (expected high).

## Next
1. Paper trading on QuantConnect. A log line appears each time the book changes; a line starting `SKIPPED` means that evening's history
   was a day behind and the file sat the day out (one is harmless, repeated ones are not).
2. Before real money on an Interactive Brokers data feed: check that history requests come back adjusted the same way as in the backtest.
3. Correlation with CHIMERA: tested 2026-11-28, low (0.25 daily; the "expected high" guess was wrong), `docs/STRATEGY_SET.md`. The size 1.0 / dials-off QuantConnect run is no longer needed.
5. First paper checks (2026-11-30): a `[CHECK] deciding 2026-11-30 on bars to 2026-11-27` line about 09:00, the book line, fills at the open, RAM under 512 MB.
4. Optional: the original, unchanged, should show 2020 near +146% on QuantConnect (the zero-share fault), not +400%.
