# ALONE_TOUCH, stage 1 -- alteration A: buy a large stock at its floor only when the market is not falling with it (pre-registration)

Written 2026-11-16, before any of these rules was run on real stock prices.
Script: scripts/alone_touch.py. Blake, 18:03 ET: "test all of them".

## Where it comes from
FLOOR_TOUCH_X, after its verdict: fills on days when one asset hit its floor alone
averaged +33 bp; days when 8 or more did, -31 bp. That count is only known at the close
and is mostly look-ahead. The research (Chan, Tetlock, Da-Liu-Schaumburg, Miwa) says
moves with no market-wide cause reverse more. This tests the tradable form.

## Rule (frozen; full text in the script header)
Expected move = standard deviation of the stock's last 20 daily returns x 1.13.
floor = yesterday's close x (1 - expected move); the day must open above it; a resting
buy at the floor is filled AT the floor in the first hourly bar whose low is under it;
sold at that day's close. Market state z = SPY's move from yesterday's close to the
START of the fill hour, in units of SPY's own expected move (known before the fill).
ALONE z > -0.25 | MID -0.5 < z <= -0.25 | CROWD z <= -0.5. Sized 1% / expected move,
each stock one slot of the book. 2 bp a side. 99 of the S&P 100 as it stands today
(BK would not download) + SPY. Yahoo hourly bars, 2023-12-19 -> 2026-11-13.

## Stage 1 verdict for ALONE (frozen). Kill-only. PASS only if all five hold
1. At least 300 trades.
2. Average trade after the 4 bp round trip > 0 with t >= 2 (t on each day's total).
3. Average trade after costs > 0 in both halves of the sample.
4. Luck test: book Sharpe above 95% of 500 books keeping the same number of fills
   chosen at random from all fills.
5. Book Sharpe > 0 at double costs.
EFFECT (second, weaker verdict): the split is REAL if ALONE minus CROWD, before costs,
is positive with t >= 2 (standard error from resampling whole days 1,000 times).
- PASS -> owed: minute bars for the same stocks from 2016, membership as it was at
  the time, house pass bar (needs Alpaca keys). A stage-1 pass is not a strategy.
- FAIL -> closed. If the split is REAL but ALONE fails, that is recorded and not
  promoted.
Info rows, not judged: ALL, MID, CROWD, ALONE minus SPY's move from the end of the fill
hour to the close, ALONE in the first hour and later.
Not licensed after the look: other z cut-offs, other look-backs, hour filters, dropping
stocks, hedged versions, promoting an info row.

## Stated before the look
- Under three years of data, one market regime (mostly rising). The house windows
  cannot be applied; that is why this is stage 1 only.
- Today's S&P 100 members: stocks that fell out are missing, which flatters a
  dip-buyer. The bias is upward, so it cannot cause a wrong FAIL.
- The range is from actual movement, not option prices, so this is one step further
  from the original idea than FLOOR_TOUCH_X (where five stocks had real option indexes
  and averaged +0.8 bp).
- Three single-day dip-buy families are already dead on the S&P 400 / 500 / 600 with
  daily bars and next-day entries; this differs by the same-day fill and exit and by
  the market-state filter.
- 56% of fills come in the first hour, where the market state is just SPY's overnight
  gap.
- Long only, in stocks: likely to move with the market and with CHIMERA even if real.
- Prior odds: split REAL about 1 in 4; ALONE passes stage 1 about 1 in 8.

## From counts alone (no return seen)
13,654 floor fills, 2024-01-22 -> 2026-11-13: ALONE 8,215, MID 1,508, CROWD 3,931.
By hour: 7,600 in the first, then 1,920 / 1,047 / 864 / 753 / 828 / 642. ALONE fills on
590 days; median 138 fills per stock.

## Checked on fake data before the run (--smoke)
Noise (30 fake stocks sharing a market): ALONE FAILS, split not real; 12 further noise
histories: 0 false passes, 0 false "real". Bounce planted only when the market is
holding up (+25 bp a trade): ALONE PASSES, split real. Bug found and fixed on fake
data: the "ALONE minus SPY" info row measured SPY from the START of the fill hour,
which counts the market's fall before the fill and showed +22 bp on pure noise;
measured from the end of that hour it is -1.9 bp.

## Sign-off
NOT hand-signed. Blake asked for the test in chat on 2026-11-16 at 18:03 ET. The cut-offs
and legs were set by Claude without his review.

Code frozen before the run (sha256, first 16): alone_touch.py dce7f5b97cf5d485.

Signed: ______________________   Date: ____________
