# FLOOR_TOUCH_X -- the expected-range idea on every asset class with a free option volatility index (pre-registration)

Written 2026-11-16, before this rule was run on real prices of any of these assets.
Script: scripts/floor_touch_x.py. Blake, 17:46 ET: "test the idea why are we just
testing it on SPY why not a bunch of asset classes".
Second ground for FLOOR_TOUCH stage 1 (S&P 500, SPY minutes), which failed today
(prereg/FLOOR_TOUCH_PREREG.md, commit 015c619).

## What is tested, and what is not
- Tested: the expected-range half of Blake's idea. Each asset's own option
  volatility index gives the day's expected move; buy at the bottom of that range,
  sell at the close. 19 assets in 7 classes.
- NOT tested: the market-maker ceiling / floor. That needs option-chain history.

## Rule LIMIT (frozen; full text in the script header)
floor = yesterday's close x (1 - yesterday's volatility index / 100 / sqrt(252));
sqrt(365) for crypto. The day must open above the floor. A resting buy order at the
floor is filled AT the floor on any day whose low is under it; sold at that day's
close. One trade per asset per day, long only, flat overnight. Each trade sized to
1% / the day's expected move. Costs per side: 1 bp (QQQ IWM DIA EEM EFA AAPL AMZN
GOOG GLD TLT), 2 bp (FXI EWZ GS IBM SLV GDX USO), 10 bp (BTC ETH).
This is a different entry from stage 1 (which bought one minute after the touch):
the fill price is the level itself, so daily bars are enough. The two are compared
on SPY / QQQ / GLD minutes in an info section.

## Assets (asset / volatility index)
US_INDEX QQQ/VXN, IWM/RVX, DIA/VXD | INTL EEM/VXEEM, EFA/VXEFA, FXI/VXFXI, EWZ/VXEWZ
| STOCKS AAPL/VXAPL, AMZN/VXAZN, GOOG/VXGOG, GS/VXGS, IBM/VXIBM | METALS GLD/GVZ,
SLV/VXSLV, GDX/VXGDX (gold miners) | OIL USO/OVX | BONDS TLT/VXTLT | CRYPTO BTC, ETH /
Deribit volatility index (Binance daily bars, UTC days, 2021-03-25 on).
SPY/VIX is shown but not judged and not in any judged row (already seen).
Not included: currencies (CBOE's euro volatility index is not downloadable; FX is a
closed family here anyway).

## Judged rows (two)
- BOOK: all seven classes, equal weight per class; a class = the average of its assets.
- NONSTOCK: METALS + OIL + BONDS + CRYPTO only.
Info rows, not judged: each class alone; SPY; BOOK at 0.5x and 1.5x the expected
move; the ceiling short for BOOK and NONSTOCK; the per-asset table; the stage-1
rules on QQQ and GLD minutes.
Control, must fail: RANDOM (per asset, as many trades as LIMIT, random days, bought
at the open, sold at the close).

## Verdict (frozen), per judged row: PASS only if all hold
1. At least 100 trades.
2. Sharpe >= 0.5 in 2012-07 -> 2021-10.
3. Sharpe >= 0.7 in 2021-11 -> end.
4. 50/50 equal-risk monthly blend with CHIMERA > 1.42.
5. Whole-period Sharpe > 0 at double costs.
- A judged row passes -> owed: the option-chain stage (market-maker levels) and a
  check on data not used here. A pass here is not a strategy.
- Neither passes -> the expected-range half of the idea is closed on this ground too.
- A class info row is NOT promoted, whatever it shows: seven classes give roughly a
  1-in-3 chance that one looks good by luck. If a class row alone clears all five
  legs, the one follow-up licensed is the same rule, unchanged, on that class's
  futures (the 1-hour bars in data/intraday: gold, silver, crude, Treasury futures),
  as a new pre-registered test.
Not licensed after the look: other range widths, other exits, stops, time filters,
dropping assets, re-weighting classes, promoting an info row, flipping a rule.

## Stated before the look
- I know the S&P result: -2.8 bp a trade before costs on 368 touches, both sides of
  the range negative. QQQ / IWM / DIA and the five stocks move with the S&P, so the
  stock classes are close to a repeat. The new information is METALS, OIL, BONDS and
  CRYPTO, which is why NONSTOCK is its own judged row.
- Also known: the option-insurance screens on GVZ / OVX / VXTLT / VXSLV and Bitcoin
  (monthly priced-in vs realised movement), and the Bitcoin / big-coin daily bars from
  the breakout tests. None of them looked at an intraday range touch.
- Two judged rows on one history: about a 1-in-10 chance one passes by luck if each
  had a 5% chance alone. Measured on pure-noise fake histories: 0 of 24.
- Daily bars can flatter this rule: a stray print in the day's low counts as a fill
  at the floor with the real price above it. In the SPY minutes 6 of 368 touches were
  such prints. The bias is upward, so it cannot cause a wrong FAIL. Touch days from
  daily bars and from minutes agree on 380 of 388 (SPY), 445 of 448 (QQQ), 323 of 331
  (GLD) -- counts only.
- The long side buys on down days: the blend leg is where it is most likely to fail
  even with an edge.
- Prior odds: BOOK passes about 1 in 20; NONSTOCK about 1 in 14.

## From counts alone (no return seen)
3,614 days per fund from 2012-07-02; crypto 2,047 days from 2021-03-25. Floor fills
per asset 316 to 717 (9% to 20% of days; crypto 21% and 25%), about 10,000 in all.
FXI, SLV and GDX have few fills after 2021 (41, 55, 60): their volatility indexes
have gaps in recent years; a day without yesterday's index value is skipped.

## Checked on fake data before the run (--smoke)
Pure noise (8 fake assets, 4 classes): both rows FAIL, control fails; 12 further
noise histories: 0 false passes of 24. A planted bounce of about 10 bp a trade after
the floor is crossed: both rows PASS, control fails. Two things found and fixed on
fake data before any real return: (1) fake intraday paths in coarse steps jump over
the floor, which makes a fill at the floor lose on pure noise; the fake crossing now
lands exactly on the floor (about +0.5 bp a trade before costs on noise). (2) With a
very large planted bounce (30% of the day's range) the RANDOM control also passes,
because the bounce is then in a fifth of all open-to-close days; the smoke uses a
small bounce.

## Sign-off
NOT hand-signed. Blake asked for the test in chat on 2026-11-16 at 17:46 ET. The
asset list, the two judged rows and the five legs were set by Claude without his
review.

Code frozen before the run (sha256, first 16): floor_touch_x.py 9a849a57243456ec.

Signed: ______________________   Date: ____________
