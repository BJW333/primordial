# BREAKOUT_5Y -- the breakout ride on the past five years, opening the held-back year

Written 2026-11-16, before the held-back year was looked at.
Script: scripts/breakout_report.py (trading logic imported unchanged from
scripts/majors_screen.py; the report checks that it reproduces the registered
row exactly before printing anything).

## Why
Blake, 16:51 ET: "we need to test the breakout more comprehensively i want it
tested on the past 5 years of data". The past five years of data on disk are
2021-11-01 .. 2026-10-31. Four of them (to 2025-10-31) were already seen in
MAJORS. The fifth, 2025-11-01 .. 2026-10-31, is the year held back since the
first screen this morning; no return from it has been computed by any script.
Blake was told twice that opening it is a one-time look and chose the
five-year test. This file fixes how that year is judged before it is opened.

## What is run (frozen)
The breakout row exactly as in MAJORS (10 most-traded USDT coins each day by
prior-30-day median dollar volume; buy a 20-day closing high, sell a 10-day
closing low; 10 equal slots; long only; 0.10% a side; decisions at closes,
traded one hour later; a hole > 24h ends a coin).

## Verdict on the held-back year (one look)
The bar written in MAJORS_PREREG.md before any run:
  PASS = Sharpe >= 0.7 over 2025-11-01 .. 2026-10-31
     AND total profit > HOLD's total profit x (breakout's average invested
         share / HOLD's).
No luck test is part of this verdict: the registered one was shown to be faulty
(MECHANISM_MAP, MAJORS_CONFIRM), and one year is too short for the time-shift
test to say much; its number is printed in --detail for information only.
Whatever prints is the result. A FAIL is a fail even though one year is noisy.

## Everything else in the report is description, not a test
Five-year headline, year-by-year, trade statistics, worst drops, months, cost
levels, neighbouring settings (10/5 .. 55/20), a full-day execution delay, the
time-shift luck number. None of it can turn a FAIL into a PASS or the reverse,
and no setting other than 20 / 10 becomes "the strategy" because it looks
better here.

## Stated before the look
- A real rule of this quality (Sharpe about 1) clears 0.7 in a single year only
  somewhat more than half the time, and a long-only trend rule usually does
  little in a year when crypto falls. Prior odds of PASS: about 40%.
- Known about the period from the news, not from any strategy result: Bitcoin
  made a record high in October 2025 and was lower through much of 2026.
- After this look there is no untouched Binance data left for this rule; any
  further evidence has to come from other venues' data or from forward time.

## Sign-off
NOT hand-signed. Blake directed the five-year test in chat on 2026-11-16 at
16:51 ET. The bar is the one already written in MAJORS_PREREG.md.

Code frozen before the look (sha256, first 16): breakout_report.py
0502ef9ae77ba73a, majors_screen.py 6b4bd3b212976da5, shuffle_null_check.py
2bf513bea825ae1f.

Signed: ______________________   Date: ____________
