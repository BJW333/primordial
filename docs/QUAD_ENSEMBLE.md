# QuadEnsemble / TETRAD: four leveraged-fund strategies at 25% each (2026-11-25, in progress)

Blake brought a second QuantConnect file on 2026-11-25: four published leveraged-ETF strategies (T11 FeaverFrontrunner, T10 SimonsKMLM,
S3 DailyRegimeRotation, S2 HolyGrail) at 25% each, daily bars, decided after the close, filled at the next open. Same two questions as
STRUCTFLIP: is it real, and what cuts the drawdown. Proposed name for the repaired version: TETRAD.
Ledger entry: `MECHANISM_MAP.md` -> "QUADENSEMBLE / TETRAD".
Source: the chat write-ups in the Claude project, `claude/2026-11-25-quad-ensemble.md` and `claude/2026-11-25-quad-ensemble-v2-audit.md`
(full tables, the test plan `PREREG_QUAD.md`, and the audit). Compiled here 2026-11-25 19:35 ET; numbers not re-run for this doc.
STATUS: work was still going on in that chat when this was written. `quad_ensemble_v2.py` had not been run on QuantConnect.
NOT in the repo: the QuantConnect files (v1 and `quad_ensemble_v2.py`) and the test scripts; they are in that chat.
Method: Python replication (not LEAN), Yahoo daily prices adjusted for splits and dividends, 2020-01 to 2026-11-24, 5 bp a side.

## Verdict
- The timing is real on this history. The drawdown is the problem; it cannot be engineered away, only sized down.
- As intended: 221% a year, worst drop -70% (March 2020), worst day -40%. Down 31-37% as of 2026-11-24 (from 2026-10-06).
- Luck test (same positions moved in time, 2,000 times): Sharpe 2.31 against an average 0.43 and a best of 1.23 (p < 0.0005).
  Holds on 2024-26 (p < 0.001), weakly on 2025-26 alone (p 0.046).
- 2013-2019, before any of the four were written: 94% a year, -52%, Sharpe 1.62 (holding TQQQ: 52%, -58%, 1.12).
- Returns are fading: 406, 230, 319, 232, 366, 102, 42 (% by year, 2020-26). Turnover 39x a year; at 30 bp a side 164% a year.
- The four sleeves are not four bets: all four are long 3x tech on 43% of days. Each of the 12 worst days is the book at about 100% in 3x long funds.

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

## v2 file (`quad_ensemble_v2.py`, in the chat; proposed name TETRAD)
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

## Limits
Not LEAN; v2 not yet run on QuantConnect. The four strategies were built by people looking at this same history (2022 especially); only
2025-26 is plausibly unseen and it is the weakest stretch. Every fund is 3x or a volatility product: a one-day index fall of 33% takes a
3x fund to zero. Size 0.35 and the combination were chosen after seeing the results. Not tested: correlation with CHIMERA (expected high).

## Next (from the audit)
1. On QuantConnect: size 1.0 with both dials off should show about 226% / -70% and 2020 near +398%; as shipped about 27.7% / -9.3%.
2. The original, unchanged, should show 2020 near +146% (the zero-share fault), not +400%.
