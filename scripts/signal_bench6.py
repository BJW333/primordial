"""
signal_bench6.py -- BATCH 6 of the signal scorecard: 150 chart signals (351-500): 56 dip rules, 52 trend
rules, 42 bar patterns. Built on scripts/signal_bench5.py (same groups idea, same judge).

PRE-REGISTERED 2026-11-17 (Blake, 11:59 ET: "lastly 150 signals that are focused towards dips, trends
and bar patterns, and test them"). Every rule, group, cost and the pass rule below was fixed before any
real-data run. Settings are the textbook ones. No tuning.

KNOWN IN ADVANCE (batch 5): US stock funds bounce the day after a weak day (#211, #302 and relatives);
Bitcoin and Ether held only in an uptrend have half the worst drop (#342); trend indicators did nothing
on 24 funds; bar patterns did nothing. So a pass here is news only if it adds to those. Every dip signal
prints its score with the already-known dip days taken out (days after a weak close or after three down
days in that fund).
NOT REPEATED (closed in the ledger): coin breakouts, opening gaps on single stocks, the 200-day average
as a switch (it appears only as a condition inside dip rules), breaks of last week's range, ADX,
on-balance volume, pivot points.

GROUPS (a signal runs on every member; members' results are averaged day by day)
  IDX    SPY QQQ IWM DIA, 2000-2026, 1 bp a side
  SECT   9 US sector funds (XLB XLE XLF XLI XLK XLP XLU XLV XLY), 1999-2026, 1 bp
  WORLD  11 foreign stock funds (EWA EWC EWG EWJ EWT EWU EWY EWZ FXI EFA EEM), 2004-2026, 1 bp
  STK    10 very large US stocks (AAPL AMZN GOOG GS IBM JNJ JPM MSFT WMT XOM), 2004-2026, 5 bp
  X      batch 5's 24 funds (stocks, bonds, gold, oil, commodities, property, sectors, currencies), 2007-2026, 1 bp
  COIN   Bitcoin and Ether, 2017-2026, 5 bp
  ALT    8 large coins (BTC ETH BNB XRP ADA LTC SOL DOGE), 2020-2026, 10 bp

SCORECARD (as batches 1-5): edge score T = Sharpe of (signal - the same things held at the signal's
average size). Luck p = share of 2,000 broken versions (all positions moved in time by one random
amount) scoring at least as well. KEEP = p passes a 10% false-discovery cut across EVERY signal judged
in batches 1-6 (400); T > 0 in both halves and at double costs; own return positive at double costs;
100+ active days. A rule seen at today's close is traded at that close; every pass is re-run bought at
the next open in scripts/signal_bench6_notes.py. --check proves no signal uses later data.

SIGNALS ("close position" = (close - low) / (high - low); "weak close" = close position under 0.2;
"next day" = held from today's close to tomorrow's close; averages are simple unless stated)
 DIPS
 US index funds (IDX), next day unless stated
  351 two down days in a row          352 four down days in a row
  353 close below yesterday's low     354 close below the low of the last 3 days
  355 gap down and fall (open under yesterday's low, close under the open)
  356 gap down and recover (open under yesterday's low, close above the open)
  357 one-day fall of 1.5%+           358 one-day fall of 2.5%+
  359 5-day return in the bottom tenth of the past year
  360 close 3%+ under the 10-day average
  361 pullback in an uptrend (close under the 5-day average, above the 200-day)
  362 dip in a downtrend (close under the 5-day and the 200-day average)
  363 RSI(3) under 20                 364 RSI(5) under 25
  365 two-day sum of RSI(2) under 35  366 Williams %R(10) under -90
  367 very weak close (close position under 0.1)
  368 weak close two days running     369 weak close on a wide down day (range 1.25x its 20-day average)
  370 20-day closing low
  371 double seven: in at a 7-day closing low above the 200-day average, out at a 7-day closing high
  372 RSI(2) under 10, out above the 5-day average
  373 RSI(2) under 10, out on a close above the prior day's high
  374 weak close, out on the first up close
  375 correction: held while the close is 10%+ under its 1-year high
  376 5%+ under the 10-day high; next 5 days
 Sector funds (SECT), next day
  377 weak close    378 three down days    379 RSI(2) under 10    380 under the lower band
  381 yesterday's worst sector (the one sector with the lowest return today)
  382 the two worst sectors of the past 5 days
  383 sector fell while the S&P fund rose    384 sector fell while the S&P fund fell
 Foreign stock funds (WORLD)
  385 weak close    386 three down days    387 RSI(2) under 10
  388 open under yesterday's low; held from that open to the close
  389 down 3%+ in three days    390 under the lower band
 Large stocks (STK)
  391 weak close    392 three down days    393 RSI(2) under 10    394 one-day fall of 3%+
  395 under the lower band    396 pullback in an uptrend (as 361)
  397 down 5%+ in 5 days; next 5 days    398 stock fell while the S&P fund rose
 Coins (ALT)
  399 weak close    400 three down days    401 one-day fall of 8%+
  402 down 15%+ in three days; next 3 days
  403 RSI(2) under 10 while above the 50-day average
  404 weak close while above the Ichimoku cloud
  405 coin fell while Bitcoin rose    406 20%+ under the 20-day high; next 5 days
 TRENDS (held while the condition is true, from the close it is seen at)
 Bitcoin and Ether (COIN)
  407 above the 50-day average        408 above the 100-day average
  409 10-day average above the 30-day 410 20-day average above the 50-day
  411 price above 30 days ago         412 price above 90 days ago
  413 20-day average higher than 5 days ago
  414 Heikin-Ashi bar up              415 Kaufman adaptive average (10, 2, 30) rising
  416 Hull average (20) rising        417 20-day regression slope positive
  418 above the cloud and RSI(14) under 80
  419 conversion line (9) above base line (26)
  420 weekly close above the 10-week average; next week
 Eight coins (ALT)
  421 above the cloud    422 above the 20-day average    423 supertrend (10, 3) up    424 MACD above signal
  425 above the 50-day average    426 price above 30 days ago
  427 hold each coin only while Bitcoin is above its own cloud
  428 the 3 of 8 coins with the highest 30-day return
 US index funds (IDX)
  429 MACD above signal    430 supertrend up    431 above the cloud    432 10-day average above the 30-day
  433 price above 12 months ago       434 price above 3 months ago
  435 a 50-day closing high within the last 10 days
  436 Heikin-Ashi bar up    437 20-day average higher than 5 days ago
  438 calm uptrend (above the 50-day average, 20-day volatility under its 1-year median)
 24 funds (X)
  439 price above 12 months ago    440 price above 3 months ago    441 10-day above 30-day
  442 above the 100-day average    443 Heikin-Ashi bar up    444 Kaufman average rising
  445 60-day regression slope positive    446 a 6-month closing high within the last 20 days
 Sector funds (SECT)
  447 above the 50-day average    448 MACD above signal
  449 sector beat the S&P fund over the past 20 days
  450 sector / S&P ratio at a 50-day high; next 5 days
 Foreign stock funds (WORLD)
  451 above the cloud    452 above the 50-day average    453 price above 12 months ago    454 MACD above signal
 Large stocks (STK)
  455 above the cloud    456 above the 50-day average    457 price above 12 months ago
  458 a 50-day closing high within the last 10 days
 BAR PATTERNS (body = |close - open|; shadows = the wicks above and below the body)
 US index funds (IDX), next day unless stated
  459 hammer (lower shadow 2x the body, upper shadow no bigger than the body) after a 5-day fall
  460 shooting star (the mirror) after a 5-day rise: always in, but out the next day
  461 bullish engulfing (up bar whose body covers the prior down bar's body)
  462 bearish engulfing: always in, but out the next 3 days
  463 doji (body under a tenth of the range) after three down days
  464 morning star (big down bar, small bar closing lower, up bar closing above the first bar's middle)
  465 piercing line (opens under the prior down bar's close, closes above its middle)
  466 three white soldiers (three up bars, rising closes, each close position above 0.66); next 3 days
  467 three black crows (the mirror) bought; next 3 days
  468 inside day    469 inside day after a down day    470 outside day down
  471 key reversal up (a 10-day low during the day, close above yesterday's close)
  472 swing low confirmed (yesterday's low under both neighbours' lows, today closes up); next 3 days
  473 narrowest day of 4    474 two inside days in a row
  475 gap up that holds (open above yesterday's high, close above the open)
  476 gap down that fills (open under yesterday's low, close back above it)
  477 close above yesterday's high    478 close above the high of the last 3 days
  479 three-bar reversal (low under the two prior lows, close above yesterday's close)
  480 strong close (close position above 0.8)
 24 funds (X), next day
  481 hammer    482 bullish engulfing    483 inside day    484 narrowest day of 4
  485 close above the 3-day high    486 key reversal up    487 gap down that fills    488 strong close
 Bitcoin and Ether (COIN), next day
  489 hammer    490 bullish engulfing    491 inside day    492 narrowest day of 4
  493 close above the 3-day high    494 key reversal up    495 strong close    496 three up closes in a row
 Weekly bars, held the next week
  497 IDX: week closes in the bottom quarter of its range    498 IDX: three down weeks in a row
  499 COIN: week closes in the top quarter of its range      500 IDX: inside week

USAGE
  python3.10 scripts/signal_bench6.py --smoke | --fetch | --status | --check | --run [--noise] | --report [--noise]
"""
import argparse
import json
import os
import sys
import time
import zipfile

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "archive"))
import signal_bench as sb  # noqa: E402
import signal_bench3 as b3  # noqa: E402
import signal_bench5 as b5  # noqa: E402
from signal_bench5 import (atr, bands, cloud_up, cpos, down3, each, fl, held, latch, rsi, supertrend,  # noqa: E402,F401
                           r_bandswing, r_cloud, r_down3, r_down3pct, r_lowband, r_macd, r_rsi2, r_sma20, r_super, r_weak)

ROOT, DATA, Missing = sb.ROOT, sb.DATA, sb.Missing
K_NULL = 2000
ALT = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "XRPUSDT", "ADAUSDT", "LTCUSDT", "SOLUSDT", "DOGEUSDT"]
b5.GROUPS.update({
    "SECT": (["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"], 0.0001, "1999-01-04"),
    "WORLD": (["EWA", "EWC", "EWG", "EWJ", "EWT", "EWU", "EWY", "EWZ", "FXI", "EFA", "EEM"], 0.0001, "2004-11-01"),
    "STK": (["AAPL", "AMZN", "GOOG", "GS", "IBM", "JNJ", "JPM", "MSFT", "WMT", "XOM"], 0.0005, "2004-09-01"),
    "ALT": (ALT, 0.001, "2020-09-01")})
group, bars = b5.group, b5.bars


def out_dir():
    d = os.path.join(ROOT, "out", "signal_bench6_noise" if sb.NOISE else "signal_bench6")
    os.makedirs(d, exist_ok=True)
    return d


def fetch(budget):
    t0 = time.time()
    left = lambda: budget - (time.time() - t0)  # noqa: E731
    todo = 0
    months = [str(m) for m in pd.period_range("2019-07", "2026-10", freq="M")]
    for s in ALT[2:]:
        p = os.path.join(b5.D5, f"daily_{s}.csv")
        if not os.path.exists(p) and left() > 30:
            jobs = [(f"https://data.binance.vision/data/spot/monthly/klines/{s}/1d/{s}-1d-{m}.zip", os.path.join("/tmp/sb6", "kl", f"{s}-{m}.zip")) for m in months]
            n, got = b3.pool_get(jobs, left)
            if all(os.path.exists(f) or os.path.exists(f + ".none") for _, f in jobs):
                rows = []
                for _, f in jobs:
                    if os.path.exists(f):
                        with zipfile.ZipFile(f) as zf:
                            x = pd.read_csv(zf.open(zf.namelist()[0]), header=None)
                        x = x[pd.to_numeric(x[0], errors="coerce").notna()]
                        for ts, o, h, l, c in zip(x[0], x[1], x[2], x[3], x[4]):
                            ts = float(ts)
                            rows.append((str(pd.to_datetime(int(ts / 1000 if ts > 1e14 else ts), unit="ms"))[:10], float(o), float(h), float(l), float(c)))
                pd.DataFrame(rows, columns=["date", "open", "high", "low", "close"]).drop_duplicates("date").sort_values("date").to_csv(p, index=False)
            print(f"  {s} daily bars: {got}/{n} files this pass {'-> ok' if os.path.exists(p) else '(rerun)'}", flush=True)
        todo += not os.path.exists(p)
    print("  fetch complete" if not todo else f"  {todo} item(s) still missing: rerun --fetch")


# ------------------------------------------------------------------ building blocks (data up to and including the day)
def sma(c, n):
    return c.rolling(n).mean()


def dn(d):
    return fl(d.c < d.c.shift(1), d.c.shift(1))


def body(d):
    return (d.c - d.o).abs()


def upsh(d):
    return d.h - np.maximum(d.o, d.c)


def losh(d):
    return np.minimum(d.o, d.c) - d.l


def rng(d):
    return d.h - d.l


def nxt(f, n=1):
    """A flag seen at the close -> held the next n days."""
    return (held(f, n) if n > 1 else f).shift(1)


def out_after(f, n=1):
    """Always in, but out for the n days after the flag."""
    return 1 - nxt(f, n)


def weekly(d, f, rule="W-FRI"):
    """A rule on weekly bars; the position is held for the whole of the following week."""
    wk = d.index.to_period(rule)
    w = pd.DataFrame({"o": d.o.groupby(wk).first(), "h": d.h.groupby(wk).max(), "l": d.l.groupby(wk).min(), "c": d.c.groupby(wk).last()})
    return pd.Series(f(w).shift(1).reindex(wk).values, d.index)


def ha_up(d):
    hc = ((d.o + d.h + d.l + d.c) / 4).values
    ho = np.empty(len(hc))
    ho[0] = d.o.values[0]
    for i in range(1, len(hc)):
        ho[i] = (ho[i - 1] + hc[i - 1]) / 2
    out = pd.Series((hc > ho).astype(float), d.index)
    out.iloc[:10] = np.nan
    return out


def kama_up(d, n=10, fast=2, slow=30):
    c = d.c.values
    out, k = np.full(len(c), np.nan), np.nan
    fs, ss = 2.0 / (fast + 1), 2.0 / (slow + 1)
    for i in range(n, len(c)):
        vol = np.abs(np.diff(c[i - n:i + 1])).sum()
        er = abs(c[i] - c[i - n]) / vol if vol > 0 else 0.0
        sc = (er * (fs - ss) + ss) ** 2
        prev = c[i - 1] if np.isnan(k) else k
        k = prev + sc * (c[i] - prev)
        if i >= n + 30:
            out[i] = float(k > prev)
    return pd.Series(out, d.index)


def wma(s, n):
    w = np.arange(1, n + 1, dtype=float)
    return s.rolling(n).apply(lambda x: np.dot(x, w) / w.sum(), raw=True)


def hull_up(d, n=20):
    h = wma(2 * wma(d.c, n // 2) - wma(d.c, n), int(n ** 0.5))
    return fl(h > h.shift(1), h.shift(1))


def slope_up(d, n):
    w = np.arange(n, dtype=float) - (n - 1) / 2.0
    s = d.c.rolling(n).apply(lambda x: np.dot(x, w), raw=True)
    return fl(s > 0, s)


def willr(d, n=10):
    hh, ll = d.h.rolling(n).max(), d.l.rolling(n).min()
    return -100 * (hh - d.c) / (hh - ll).replace(0, np.nan)


# dips
def d_two(d):
    return nxt(dn(d) * dn(d).shift(1))


def d_four(d):
    x = dn(d)
    return nxt(x * x.shift(1) * x.shift(2) * x.shift(3))


def d_below_low(d):
    return nxt(fl(d.c < d.l.shift(1), d.l.shift(1)))


def d_below_low3(d):
    lo = d.l.rolling(3).min().shift(1)
    return nxt(fl(d.c < lo, lo))


def d_gap_fall(d):
    return nxt(fl((d.o < d.l.shift(1)) & (d.c < d.o), d.l.shift(1)))


def d_gap_recover(d):
    return nxt(fl((d.o < d.l.shift(1)) & (d.c > d.o), d.l.shift(1)))


def d_fall(x):
    def f(d):
        r = d.c.pct_change()
        return nxt(fl(r <= -x, r))
    return f


def d_r5_tenth(d):
    r5 = d.c / d.c.shift(5) - 1
    thr = r5.rolling(252).quantile(0.1).shift(1)
    return nxt(fl(r5 < thr, thr))


def d_under10(d):
    m = sma(d.c, 10)
    return nxt(fl(d.c < 0.97 * m, m))


def d_pull_up(d):
    return nxt(fl((d.c < sma(d.c, 5)) & (d.c > sma(d.c, 200)), sma(d.c, 200)))


def d_pull_dn(d):
    return nxt(fl((d.c < sma(d.c, 5)) & (d.c < sma(d.c, 200)), sma(d.c, 200)))


def d_rsi(n, x):
    def f(d):
        r = rsi(d.c, n)
        return nxt(fl(r < x, r))
    return f


def d_cumrsi(d):
    r = rsi(d.c, 2)
    return nxt(fl(r + r.shift(1) < 35, r.shift(1)))


def d_willr(d):
    w = willr(d)
    return nxt(fl(w < -90, w))


def d_vweak(d):
    return nxt(fl(cpos(d) < 0.1, d.c))


def d_weak2(d):
    w = fl(cpos(d) < 0.2, d.c)
    return nxt(w * w.shift(1))


def d_weak_wide(d):
    rr = rng(d) / d.c
    av = rr.rolling(20).mean().shift(1)
    return nxt(fl((cpos(d) < 0.2) & (d.c < d.c.shift(1)) & (rr >= 1.25 * av), av))


def d_low20(d):
    m = d.c.rolling(20).min()
    return nxt(fl(d.c <= m, m))


def d_double7(d):
    lo, hi, m = d.c.rolling(7).min(), d.c.rolling(7).max(), sma(d.c, 200)
    return latch(fl((d.c <= lo) & (d.c > m), m), fl(d.c >= hi, m)).shift(1)


def d_rsi_sma5(d):
    r, m = rsi(d.c, 2), sma(d.c, 5)
    return latch(fl(r < 10, r, m), fl(d.c > m, r, m)).shift(1)


def d_rsi_high(d):
    r = rsi(d.c, 2)
    return latch(fl(r < 10, r, d.h.shift(1)), fl(d.c > d.h.shift(1), r, d.h.shift(1))).shift(1)


def d_weak_up(d):
    return latch(fl(cpos(d) < 0.2, d.c.shift(1)), fl(d.c > d.c.shift(1), d.c.shift(1))).shift(1)


def d_correction(d):
    hi = d.c.rolling(252).max()
    return nxt(fl(d.c < 0.9 * hi, hi))


def d_off_high(x, n, hold):
    def f(d):
        hi = d.c.rolling(n).max()
        return nxt(fl(d.c <= (1 - x) * hi, hi), hold)
    return f


def d_drop_n(x, n, hold):
    def f(d):
        ch = d.c / d.c.shift(n) - 1
        return nxt(fl(ch <= -x, ch), hold)
    return f


def d_rsi_up50(d):
    r, m = rsi(d.c, 2), sma(d.c, 50)
    return nxt(fl((r < 10) & (d.c > m), r, m))


def d_weak_cloud(d):
    cu = cloud_up(d)
    return nxt(fl((cpos(d) < 0.2) & (cu > 0), cu))


def x_worst(k, n):
    def f(G):
        R = each(G, lambda d: d.c / d.c.shift(n) - 1)
        rk = R.rank(axis=1, method="first")
        return (rk <= k).astype(float).where(R.notna().all(1)).shift(1)
    return f


def x_vs(ref, own_down, ref_up):
    def f(G):
        rr = bars(ref).c.pct_change()
        def g(d):
            r, m = d.c.pct_change(), rr.reindex(d.index)
            return nxt(fl(((r < 0) if own_down else (r > 0)) & ((m > 0) if ref_up else (m < 0)), r, m))
        P = each(G, g)
        if ref in P:
            P[ref] = P[ref].where(P[ref].isna(), 0.0)
        return P
    return f


# trends
def t_above(n):
    return lambda d: nxt(fl(d.c > sma(d.c, n), sma(d.c, n)))


def t_cross(a, b):
    return lambda d: nxt(fl(sma(d.c, a) > sma(d.c, b), sma(d.c, b)))


def t_mom(n):
    return lambda d: nxt(fl(d.c > d.c.shift(n), d.c.shift(n)))


def t_rising(n, k):
    return lambda d: nxt(fl(sma(d.c, n) > sma(d.c, n).shift(k), sma(d.c, n).shift(k)))


def t_cloud_cool(d):
    cu, r = cloud_up(d), rsi(d.c, 14)
    return nxt(fl((cu > 0) & (r < 80), cu, r))


def t_tenkan(d):
    ten = (d.h.rolling(9).max() + d.l.rolling(9).min()) / 2
    kij = (d.h.rolling(26).max() + d.l.rolling(26).min()) / 2
    return nxt(fl(ten > kij, kij))


def t_high(n, k):
    def f(d):
        hi = d.c.rolling(n).max()
        return nxt(fl(d.c >= hi, hi), k)
    return f


def t_calm(d):
    m, v = sma(d.c, 50), d.c.pct_change().rolling(20).std()
    med = v.rolling(252).median()
    return nxt(fl((d.c > m) & (v < med), med))


def x_btc_cloud(G):
    b = cloud_up(bars("BTCUSDT"))
    return each(G, lambda d: nxt(b.reindex(d.index)))


def x_top(k, n):
    def f(G):
        R = each(G, lambda d: d.c / d.c.shift(n) - 1)
        return (R.rank(axis=1, ascending=False, method="first") <= k).astype(float).where(R.notna().all(1)).shift(1)
    return f


def x_beat(ref, n):
    def f(G):
        rc = bars(ref).c
        def g(d):
            a, b = d.c / d.c.shift(n) - 1, (rc / rc.shift(n) - 1).reindex(d.index)
            return nxt(fl(a > b, a, b))
        return each(G, g)
    return f


def x_relhigh(ref, n, hold):
    def f(G):
        rc = bars(ref).c
        def g(d):
            q = d.c / rc.reindex(d.index)
            hi = q.rolling(n).max()
            return nxt(fl(q >= hi, hi), hold)
        return each(G, g)
    return f


# bar patterns
def p_hammer(d):
    b = body(d)
    return nxt(fl((losh(d) >= 2 * b) & (upsh(d) <= b) & (rng(d) > 0) & (d.c < d.c.shift(5)), d.c.shift(5)))


def p_star_out(d):
    b = body(d)
    return out_after(fl((upsh(d) >= 2 * b) & (losh(d) <= b) & (rng(d) > 0) & (d.c > d.c.shift(5)), d.c.shift(5)))


def _bull_engulf(d):
    return fl((d.c.shift(1) < d.o.shift(1)) & (d.c > d.o) & (d.o <= d.c.shift(1)) & (d.c >= d.o.shift(1)), d.o.shift(1))


def p_bull_engulf(d):
    return nxt(_bull_engulf(d))


def p_bear_engulf_out(d):
    return out_after(fl((d.c.shift(1) > d.o.shift(1)) & (d.c < d.o) & (d.o >= d.c.shift(1)) & (d.c <= d.o.shift(1)), d.o.shift(1)), 3)


def p_doji3(d):
    return nxt(fl((body(d) <= 0.1 * rng(d)) & (rng(d) > 0) & (down3(d).shift(1) > 0), down3(d).shift(1)))


def p_morning(d):
    o2, c2, r2 = d.o.shift(2), d.c.shift(2), rng(d).shift(2)
    big = (c2 < o2) & ((o2 - c2) >= 0.5 * r2)
    small = (body(d).shift(1) <= 0.3 * rng(d).shift(1)) & (d.c.shift(1) < c2)
    return nxt(fl(big & small & (d.c > d.o) & (d.c > (o2 + c2) / 2), o2))


def p_piercing(d):
    o1, c1 = d.o.shift(1), d.c.shift(1)
    return nxt(fl((c1 < o1) & (d.o < c1) & (d.c > (o1 + c1) / 2) & (d.c < o1), o1))


def p_soldiers(d):
    u = fl((d.c > d.o) & (d.c > d.c.shift(1)) & (cpos(d) > 0.66), d.c.shift(1))
    return nxt(u * u.shift(1) * u.shift(2), 3)


def p_crows(d):
    u = fl((d.c < d.o) & (d.c < d.c.shift(1)) & (cpos(d) < 0.34), d.c.shift(1))
    return nxt(u * u.shift(1) * u.shift(2), 3)


def _inside(d):
    return fl((d.h <= d.h.shift(1)) & (d.l >= d.l.shift(1)), d.h.shift(1))


def p_inside(d):
    return nxt(_inside(d))


def p_inside_down(d):
    return nxt(_inside(d) * dn(d).shift(1))


def p_outside_down(d):
    return nxt(fl((d.h > d.h.shift(1)) & (d.l < d.l.shift(1)) & (d.c < d.c.shift(1)), d.c.shift(1)))


def p_keyrev(d):
    lo = d.l.rolling(10).min().shift(1)
    return nxt(fl((d.l < lo) & (d.c > d.c.shift(1)), lo))


def p_swinglow(d):
    return nxt(fl((d.l.shift(1) < d.l.shift(2)) & (d.l.shift(1) < d.l) & (d.c > d.c.shift(1)), d.l.shift(2)), 3)


def p_nr4(d):
    r = rng(d)
    return nxt(fl(r <= r.rolling(4).min(), r.rolling(4).min()))


def p_inside2(d):
    return nxt(_inside(d) * _inside(d).shift(1))


def p_gap_hold(d):
    return nxt(fl((d.o > d.h.shift(1)) & (d.c > d.o), d.h.shift(1)))


def p_gap_fill(d):
    return nxt(fl((d.o < d.l.shift(1)) & (d.c > d.l.shift(1)), d.l.shift(1)))


def p_above_high(d):
    return nxt(fl(d.c > d.h.shift(1), d.h.shift(1)))


def p_above_high3(d):
    hi = d.h.rolling(3).max().shift(1)
    return nxt(fl(d.c > hi, hi))


def p_3bar(d):
    lo = d.l.rolling(2).min().shift(1)
    return nxt(fl((d.l < lo) & (d.c > d.c.shift(1)), lo))


def p_strong(d):
    return nxt(fl(cpos(d) > 0.8, d.c))


def p_up3(d):
    u = fl(d.c > d.c.shift(1), d.c.shift(1))
    return nxt(u * u.shift(1) * u.shift(2))


def w_cp(lo, hi):
    def f(w):
        cp = ((w.c - w.l) / (w.h - w.l).replace(0, np.nan)).fillna(0.5)
        return fl((cp > lo) & (cp < hi), w.c)
    return f


def w_down3(w):
    x = fl(w.c < w.c.shift(1), w.c.shift(1))
    return x * x.shift(1) * x.shift(2)


def w_inside(w):
    return fl((w.h <= w.h.shift(1)) & (w.l >= w.l.shift(1)), w.h.shift(1))


def w_above10(w):
    return fl(w.c > w.c.rolling(10).mean(), w.c.rolling(10).mean())


E = lambda f: (lambda G: each(G, f))  # noqa: E731
W = lambda f, rule="W-FRI": (lambda G: each(G, lambda d: weekly(d, f, rule)))  # noqa: E731
DIP = {"dip": True}
SPECS = {
    351: ("two down days", "IDX", E(d_two), DIP), 352: ("four down days", "IDX", E(d_four), DIP),
    353: ("close below yesterday's low", "IDX", E(d_below_low), DIP), 354: ("close below the 3-day low", "IDX", E(d_below_low3), DIP),
    355: ("gap down and fall", "IDX", E(d_gap_fall), DIP), 356: ("gap down and recover", "IDX", E(d_gap_recover), DIP),
    357: ("fall of 1.5%", "IDX", E(d_fall(0.015)), DIP), 358: ("fall of 2.5%", "IDX", E(d_fall(0.025)), DIP),
    359: ("5-day return in bottom tenth", "IDX", E(d_r5_tenth), DIP), 360: ("3% under the 10-day average", "IDX", E(d_under10), DIP),
    361: ("pullback in an uptrend", "IDX", E(d_pull_up), DIP), 362: ("dip in a downtrend", "IDX", E(d_pull_dn), DIP),
    363: ("RSI(3) under 20", "IDX", E(d_rsi(3, 20)), DIP), 364: ("RSI(5) under 25", "IDX", E(d_rsi(5, 25)), DIP),
    365: ("two-day RSI(2) under 35", "IDX", E(d_cumrsi), DIP), 366: ("Williams %R under -90", "IDX", E(d_willr), DIP),
    367: ("very weak close", "IDX", E(d_vweak), DIP), 368: ("weak close two days running", "IDX", E(d_weak2), DIP),
    369: ("weak close on a wide down day", "IDX", E(d_weak_wide), DIP), 370: ("20-day closing low", "IDX", E(d_low20), DIP),
    371: ("double seven", "IDX", E(d_double7), DIP), 372: ("RSI(2) dip, out above 5-day avg", "IDX", E(d_rsi_sma5), DIP),
    373: ("RSI(2) dip, out above prior high", "IDX", E(d_rsi_high), DIP), 374: ("weak close, out on first up close", "IDX", E(d_weak_up), DIP),
    375: ("correction (10% under 1-year high)", "IDX", E(d_correction), DIP), 376: ("5% under the 10-day high", "IDX", E(d_off_high(0.05, 10, 5)), DIP),
    377: ("weak close, sectors", "SECT", E(r_weak), DIP), 378: ("three down days, sectors", "SECT", E(r_down3), DIP),
    379: ("RSI(2) under 10, sectors", "SECT", E(r_rsi2), DIP), 380: ("under the lower band, sectors", "SECT", E(r_lowband), DIP),
    381: ("yesterday's worst sector", "SECT", x_worst(1, 1), DIP), 382: ("two worst sectors of 5 days", "SECT", x_worst(2, 5), DIP),
    383: ("sector fell, S&P rose", "SECT", x_vs("SPY", True, True), DIP), 384: ("sector fell with the S&P", "SECT", x_vs("SPY", True, False), DIP),
    385: ("weak close, foreign funds", "WORLD", E(r_weak), DIP), 386: ("three down days, foreign funds", "WORLD", E(r_down3), DIP),
    387: ("RSI(2) under 10, foreign funds", "WORLD", E(r_rsi2), DIP),
    388: ("open under yesterday's low, foreign", "WORLD", E(lambda d: fl(d.o < d.l.shift(1), d.l.shift(1))), {"oc": True, "dip": True}),
    389: ("down 3% in three days, foreign", "WORLD", E(r_down3pct), DIP), 390: ("under the lower band, foreign", "WORLD", E(r_lowband), DIP),
    391: ("weak close, large stocks", "STK", E(r_weak), DIP), 392: ("three down days, large stocks", "STK", E(r_down3), DIP),
    393: ("RSI(2) under 10, large stocks", "STK", E(r_rsi2), DIP), 394: ("fall of 3%, large stocks", "STK", E(d_fall(0.03)), DIP),
    395: ("under the lower band, large stocks", "STK", E(r_lowband), DIP), 396: ("pullback in an uptrend, stocks", "STK", E(d_pull_up), DIP),
    397: ("down 5% in a week, stocks", "STK", E(d_drop_n(0.05, 5, 5)), DIP), 398: ("stock fell, S&P rose", "STK", x_vs("SPY", True, True), DIP),
    399: ("weak close, 8 coins", "ALT", E(r_weak), DIP), 400: ("three down days, 8 coins", "ALT", E(r_down3), DIP),
    401: ("fall of 8%, 8 coins", "ALT", E(d_fall(0.08)), DIP), 402: ("down 15% in three days, coins", "ALT", E(d_drop_n(0.15, 3, 3)), DIP),
    403: ("RSI(2) dip in an uptrend, coins", "ALT", E(d_rsi_up50), DIP), 404: ("weak close above the cloud, coins", "ALT", E(d_weak_cloud), DIP),
    405: ("coin fell, Bitcoin rose", "ALT", x_vs("BTCUSDT", True, True), DIP), 406: ("20% under the 20-day high, coins", "ALT", E(d_off_high(0.20, 20, 5)), DIP),
    407: ("above the 50-day average, BTC ETH", "COIN", E(t_above(50)), {}), 408: ("above the 100-day average, BTC ETH", "COIN", E(t_above(100)), {}),
    409: ("10-day above 30-day, BTC ETH", "COIN", E(t_cross(10, 30)), {}), 410: ("20-day above 50-day, BTC ETH", "COIN", E(t_cross(20, 50)), {}),
    411: ("above 30 days ago, BTC ETH", "COIN", E(t_mom(30)), {}), 412: ("above 90 days ago, BTC ETH", "COIN", E(t_mom(90)), {}),
    413: ("20-day average rising, BTC ETH", "COIN", E(t_rising(20, 5)), {}), 414: ("Heikin-Ashi up, BTC ETH", "COIN", E(lambda d: nxt(ha_up(d))), {}),
    415: ("Kaufman average rising, BTC ETH", "COIN", E(lambda d: nxt(kama_up(d))), {}), 416: ("Hull average rising, BTC ETH", "COIN", E(lambda d: nxt(hull_up(d))), {}),
    417: ("20-day slope up, BTC ETH", "COIN", E(lambda d: nxt(slope_up(d, 20))), {}), 418: ("above the cloud, not overheated", "COIN", E(t_cloud_cool), {}),
    419: ("conversion above base line, BTC ETH", "COIN", E(t_tenkan), {}), 420: ("above the 10-week average, BTC ETH", "COIN", W(w_above10, "W-SUN"), {}),
    421: ("above the cloud, 8 coins", "ALT", E(r_cloud), {}), 422: ("above the 20-day average, 8 coins", "ALT", E(r_sma20), {}),
    423: ("supertrend, 8 coins", "ALT", E(r_super), {}), 424: ("MACD, 8 coins", "ALT", E(r_macd), {}),
    425: ("above the 50-day average, 8 coins", "ALT", E(t_above(50)), {}), 426: ("above 30 days ago, 8 coins", "ALT", E(t_mom(30)), {}),
    427: ("coins while Bitcoin is above its cloud", "ALT", x_btc_cloud, {}), 428: ("3 strongest of 8 coins", "ALT", x_top(3, 30), {}),
    429: ("MACD, index funds", "IDX", E(r_macd), {}), 430: ("supertrend, index funds", "IDX", E(r_super), {}),
    431: ("above the cloud, index funds", "IDX", E(r_cloud), {}), 432: ("10-day above 30-day, index funds", "IDX", E(t_cross(10, 30)), {}),
    433: ("above 12 months ago, index funds", "IDX", E(t_mom(252)), {}), 434: ("above 3 months ago, index funds", "IDX", E(t_mom(63)), {}),
    435: ("recent 50-day high, index funds", "IDX", E(t_high(50, 10)), {}), 436: ("Heikin-Ashi up, index funds", "IDX", E(lambda d: nxt(ha_up(d))), {}),
    437: ("20-day average rising, index funds", "IDX", E(t_rising(20, 5)), {}), 438: ("calm uptrend, index funds", "IDX", E(t_calm), {}),
    439: ("above 12 months ago, 24 funds", "X", E(t_mom(252)), {}), 440: ("above 3 months ago, 24 funds", "X", E(t_mom(63)), {}),
    441: ("10-day above 30-day, 24 funds", "X", E(t_cross(10, 30)), {}), 442: ("above the 100-day average, 24 funds", "X", E(t_above(100)), {}),
    443: ("Heikin-Ashi up, 24 funds", "X", E(lambda d: nxt(ha_up(d))), {}), 444: ("Kaufman average rising, 24 funds", "X", E(lambda d: nxt(kama_up(d))), {}),
    445: ("60-day slope up, 24 funds", "X", E(lambda d: nxt(slope_up(d, 60))), {}), 446: ("recent 6-month high, 24 funds", "X", E(t_high(126, 20)), {}),
    447: ("above the 50-day average, sectors", "SECT", E(t_above(50)), {}), 448: ("MACD, sectors", "SECT", E(r_macd), {}),
    449: ("sector beat the S&P over 20 days", "SECT", x_beat("SPY", 20), {}), 450: ("sector / S&P at a 50-day high", "SECT", x_relhigh("SPY", 50, 5), {}),
    451: ("above the cloud, foreign funds", "WORLD", E(r_cloud), {}), 452: ("above the 50-day average, foreign", "WORLD", E(t_above(50)), {}),
    453: ("above 12 months ago, foreign funds", "WORLD", E(t_mom(252)), {}), 454: ("MACD, foreign funds", "WORLD", E(r_macd), {}),
    455: ("above the cloud, large stocks", "STK", E(r_cloud), {}), 456: ("above the 50-day average, stocks", "STK", E(t_above(50)), {}),
    457: ("above 12 months ago, large stocks", "STK", E(t_mom(252)), {}), 458: ("recent 50-day high, large stocks", "STK", E(t_high(50, 10)), {}),
    459: ("hammer after a fall", "IDX", E(p_hammer), {}), 460: ("shooting star: out", "IDX", E(p_star_out), {}),
    461: ("bullish engulfing", "IDX", E(p_bull_engulf), {}), 462: ("bearish engulfing: out", "IDX", E(p_bear_engulf_out), {}),
    463: ("doji after three down days", "IDX", E(p_doji3), {}), 464: ("morning star", "IDX", E(p_morning), {}),
    465: ("piercing line", "IDX", E(p_piercing), {}), 466: ("three white soldiers", "IDX", E(p_soldiers), {}),
    467: ("three black crows, bought", "IDX", E(p_crows), {}), 468: ("inside day", "IDX", E(p_inside), {}),
    469: ("inside day after a down day", "IDX", E(p_inside_down), {}), 470: ("outside day down", "IDX", E(p_outside_down), {}),
    471: ("key reversal up", "IDX", E(p_keyrev), {}), 472: ("swing low confirmed", "IDX", E(p_swinglow), {}),
    473: ("narrowest day of 4", "IDX", E(p_nr4), {}), 474: ("two inside days", "IDX", E(p_inside2), {}),
    475: ("gap up that holds", "IDX", E(p_gap_hold), {}), 476: ("gap down that fills", "IDX", E(p_gap_fill), {}),
    477: ("close above yesterday's high", "IDX", E(p_above_high), {}), 478: ("close above the 3-day high", "IDX", E(p_above_high3), {}),
    479: ("three-bar reversal", "IDX", E(p_3bar), {}), 480: ("strong close", "IDX", E(p_strong), {}),
    481: ("hammer, 24 funds", "X", E(p_hammer), {}), 482: ("bullish engulfing, 24 funds", "X", E(p_bull_engulf), {}),
    483: ("inside day, 24 funds", "X", E(p_inside), {}), 484: ("narrowest day of 4, 24 funds", "X", E(p_nr4), {}),
    485: ("close above the 3-day high, 24 funds", "X", E(p_above_high3), {}), 486: ("key reversal up, 24 funds", "X", E(p_keyrev), {}),
    487: ("gap down that fills, 24 funds", "X", E(p_gap_fill), {}), 488: ("strong close, 24 funds", "X", E(p_strong), {}),
    489: ("hammer, BTC ETH", "COIN", E(p_hammer), {}), 490: ("bullish engulfing, BTC ETH", "COIN", E(p_bull_engulf), {}),
    491: ("inside day, BTC ETH", "COIN", E(p_inside), {}), 492: ("narrowest day of 4, BTC ETH", "COIN", E(p_nr4), {}),
    493: ("close above the 3-day high, BTC ETH", "COIN", E(p_above_high3), {}), 494: ("key reversal up, BTC ETH", "COIN", E(p_keyrev), {}),
    495: ("strong close, BTC ETH", "COIN", E(p_strong), {}), 496: ("three up closes, BTC ETH", "COIN", E(p_up3), {}),
    497: ("weak weekly close, index funds", "IDX", W(w_cp(-1, 0.25)), {}), 498: ("three down weeks, index funds", "IDX", W(w_down3), {}),
    499: ("strong weekly close, BTC ETH", "COIN", W(w_cp(0.75, 2), "W-SUN"), {}), 500: ("inside week, index funds", "IDX", W(w_inside), {}),
}
assert sorted(SPECS) == list(range(351, 501))
FAMILY = {i: "dip" if i <= 406 else "trend" if i <= 458 else "pattern" for i in SPECS}


def panel(sid):
    name, g, fn, kw = SPECS[sid]
    G = group(g)
    return G, fn(G).reindex(G["idx"])


def gsig(sid, P=None, G=None):
    name, g, fn, kw = SPECS[sid]
    if P is None:
        G, P = panel(sid)
    oc, cost = kw.get("oc", False), G["cost"]
    R = sb.nz(b5.returns(G, oc), f"g6{g}{'oc' if oc else ''}")
    ok = (P.notna().all(1) & R.notna().all(1)).values
    Pv, Rv, ix = P.values[ok].astype(float), R.values[ok], G["idx"][ok]
    if len(ix) < 500:
        raise Missing("too little history")
    pm = Pv.mean(0)
    mode = np.array([pd.Series(Pv[:, j]).round(6).mode().iloc[0] for j in range(Pv.shape[1])])
    ann = 365 if g in ("COIN", "ALT") else 252

    def net(p, cm):
        return (p * (Rv - 2 * cost * cm)).mean(1) if oc else (p * Rv - cost * cm * np.abs(np.diff(p, axis=0, prepend=p[:1]))).mean(1)

    def run(cm=1.0, rng=None):
        return net(Pv if rng is None else np.roll(Pv, int(rng.integers(60, len(Pv) - 60)), axis=0), cm), (pm * Rv).mean(1)

    def info():
        out = {"share of days in": round(float(Pv.mean()), 2)}
        if kw.get("dip") and not oc:
            K = np.nan_to_num(np.maximum(each(G, r_weak).reindex(G["idx"]).values[ok], each(G, r_down3).reindex(G["idx"]).values[ok]))
            P2 = Pv * (1 - K)
            out["share of its days already known dip days"] = round(float(1 - P2.sum() / max(Pv.sum(), 1e-9)), 2)
            out["score with known dip days taken out"] = round(sb.score("edge", net(P2, 1.0), (P2.mean(0) * Rv).mean(1), ann), 2)
        return out

    return dict(id=sid, name=name, kind="edge", ann=ann, index=ix, run=run, note="", info=info,
                n_act=int((np.abs(Pv - mode) > 1e-9).any(1).sum()))


# ------------------------------------------------------------------ run / report
def run_all(only, budget, K, force):
    t0, d = time.time(), out_dir()
    for sid in sorted(SPECS):
        if only and sid not in only:
            continue
        f = os.path.join(d, f"{sid:03d}.json")
        if os.path.exists(f) and not force and "missing" not in json.load(open(f)):
            continue
        if time.time() - t0 > budget:
            print(f"  time budget used; rerun to continue (next: #{sid})")
            return
        t1 = time.time()
        try:
            res = sb.judge(gsig(sid), K)
        except Missing as e:
            res = dict(id=sid, name=SPECS[sid][0], missing=str(e))
        json.dump(res, open(f, "w"), indent=1, default=float)
        print(f"  #{sid:<3d} done in {time.time() - t1:4.0f}s" + (f"   NOT RUN: {res['missing']}" if "missing" in res else ""), flush=True)
    print("  all requested signals done -> --report")


def load_dir(d):
    return [json.load(open(os.path.join(d, f))) for f in sorted(os.listdir(d)) if f.endswith(".json")] if os.path.isdir(d) else []


def verdict(r, o):
    legs = [o, r["T_h1"] > 0 and r["T_h2"] > 0, r["T_2x"] > 0, r["kind"] == "dial" or r["own_sh_2x"] > 0, r["n_act"] >= 100]
    return "KEEP" if all(legs) else ("beats luck, fails " + "/".join(n for n, g in zip(["", "halves", "costs", "own return", "count"], legs) if not g) if o else "no")


def report():
    res = load_dir(out_dir())
    ran = [r for r in res if "missing" not in r]
    left = sorted(set(SPECS) - {r["id"] for r in res})
    older = [] if sb.NOISE else [r for d in ("signal_bench", "signal_bench2", "signal_bench3", "signal_bench4", "signal_bench5")
                                 for r in load_dir(os.path.join(ROOT, "out", d)) if "missing" not in r]
    print(f"\n  SIGNAL BENCH, BATCH 6 {'-- FAKE PRICES (nothing should be kept)' if sb.NOISE else '-- real data'}: {len(ran)} signals judged"
          + (f", {len(left)} not yet run ({', '.join('#%d' % i for i in left)})" if left else ""))
    if not ran:
        return
    pool = ran + older
    ok_all = sb.bh_pass([r["p"] for r in pool])
    keeps = []
    for fam in ("dip", "trend", "pattern"):
        print(f"\n  {fam.upper()}S")
        print(f"  {'#':>3s} {'signal':36s} {'grp':5s} {'from':10s} {'to':10s} {'score':>6s} {'1st half':>8s} {'2nd half':>8s}"
              f" {'2x cost':>7s} {'own Sharpe':>10s} {'luck p':>7s}  verdict")
        for r, o in sorted([z for z in zip(ran, ok_all[:len(ran)]) if FAMILY[z[0]["id"]] == fam], key=lambda z: z[0]["p"]):
            v = verdict(r, o)
            keeps += [r["id"]] if v == "KEEP" else []
            print(f"  {r['id']:>3d} {r['name'][:36]:36s} {SPECS[r['id']][1]:5s} {r['start']:10s} {r['end']:10s} {r['T']:>+6.2f} {r['T_h1']:>+8.2f}"
                  f" {r['T_h2']:>+8.2f} {r['T_2x']:>+7.2f} {r['own_sh']:>+10.2f} {r['p']:>7.4f}  {v}")
    print()
    for r in sorted(ran, key=lambda z: z["id"]):
        print(f"      #{r['id']} " + "; ".join(f"{k}: {v}" for k, v in r.get("info", {}).items()))
    print(f"\n  score = Sharpe of (signal - the same things at the signal's average size). luck p = share of {ran[0]['K']} broken versions scoring"
          f" at least as well.\n  KEEP = passes a {sb.FDR:.0%} false-discovery cut across all {len(pool)} signals judged in batches 1-6, score > 0 in both halves"
          f" and at double costs, own return positive at double costs, 100+ active days.")
    print(f"  VERDICT, BATCH 6: {('KEEP ' + ', '.join('#%d' % i for i in sorted(keeps))) if keeps else 'nothing kept'}")
    for fam in ("dip", "trend", "pattern"):
        ids = [i for i in SPECS if FAMILY[i] == fam]
        print(f"    {fam}s: {sum(i in keeps for i in ids)} of {len(ids)} kept")
    for r in res:
        if "missing" in r:
            print(f"  NOT RUN #{r['id']}: {r['missing']}")


def status(only=()):
    for sid in sorted(SPECS):
        if only and sid not in only:
            continue
        try:
            s = gsig(sid)
            print(f"  #{sid:<3d} ready   {s['name']:36s} {SPECS[sid][1]:5s} {str(s['index'][0])[:10]} -> {str(s['index'][-1])[:10]}  ({len(s['index'])} days, {s['n_act']} active)", flush=True)
        except Missing as e:
            print(f"  #{sid:<3d} MISSING {e}", flush=True)


def check(only=()):
    """No signal may use later data: drop the last 300 days and the remaining positions must not change."""
    bad = 0
    for sid in sorted(SPECS):
        if only and sid not in only:
            continue
        try:
            b5.CUT = 0
            _, P1 = panel(sid)
            b5.CUT = 300
            _, P2 = panel(sid)
        except Missing as e:
            print(f"  #{sid} MISSING {e}")
            continue
        finally:
            b5.CUT = 0
        a, b = P1.reindex(P2.index).values.astype(float), P2.values.astype(float)
        diff = int(((np.isnan(a) != np.isnan(b)) | (np.abs(np.nan_to_num(a) - np.nan_to_num(b)) > 1e-9)).sum())
        bad += diff > 0
        if diff:
            print(f"  #{sid} {SPECS[sid][0]}: {diff} POSITIONS CHANGE -> USES LATER DATA", flush=True)
    print("  CHECK " + ("OK: none of the signals checked uses later data" if not bad else f"FAILED for {bad} signal(s)"))


def smoke():
    ok = True
    n = 300
    up = pd.DataFrame({"o": np.linspace(100, 200, n), "h": np.linspace(101, 202, n), "l": np.linspace(99, 198, n), "c": np.linspace(100.5, 201, n)})
    dnb = pd.DataFrame({"o": up.c.values[::-1], "h": up.h.values[::-1], "l": up.l.values[::-1], "c": up.o.values[::-1]})
    tr = [("Heikin-Ashi", ha_up), ("Kaufman", kama_up), ("Hull", hull_up), ("slope", lambda d: slope_up(d, 20)), ("50-day", lambda d: fl(d.c > sma(d.c, 50), sma(d.c, 50)))]
    good = all(f(up).iloc[-1] == 1 and f(dnb).iloc[-1] == 0 for _, f in tr)
    ok &= bool(good)
    print(f"  trend rules say up on a steady rise and down on a steady fall -> {'ok' if good else 'BAD'}")
    b = pd.DataFrame({"o": [10, 10, 10, 9.0, 9.6, 9.0], "h": [10.5, 10.5, 10.2, 9.1, 9.7, 10.4], "l": [9.5, 9.5, 8.9, 8.0, 8.5, 8.9], "c": [10, 10, 9.0, 8.9, 9.5, 10.3]})
    good = _bull_engulf(pd.DataFrame({"o": [10, 9.8, 9.0], "h": [10.1, 9.9, 10.2], "l": [9.7, 9.0, 8.9], "c": [9.8, 9.1, 10.0]})).iloc[-1] == 1
    good &= _inside(pd.DataFrame({"o": [10, 10.0], "h": [11, 10.5], "l": [9, 9.5], "c": [10, 10.2]})).iloc[-1] == 1
    good &= fl(cpos(b) < 0.2, b.c).iloc[3] == 0 and fl(cpos(b) < 0.2, b.c).iloc[2] == 1
    ok &= bool(good)
    print(f"  engulfing, inside day and weak close are recognised on hand-made bars -> {'ok' if good else 'BAD'}")
    idx = pd.bdate_range("2020-01-01", periods=40)
    d = pd.DataFrame({"o": 10.0, "h": 11.0, "l": 9.0, "c": np.r_[np.full(35, 10.0), 9.2, 9.2, 9.2, 9.2, 9.2]}, idx)
    p = weekly(d, w_cp(-1, 0.25))
    wk = d.index.to_period("W-FRI")
    first_weak = wk[35]
    good = p[wk == first_weak].fillna(0).sum() == 0 and (p[wk == first_weak + 1] == 1).all()
    ok &= bool(good)
    print(f"  a weekly rule is held only in the week after it is seen -> {'ok' if good else 'BAD'}")
    leak = lambda dd: fl(dd.c.shift(-1) > dd.c, dd.c)  # noqa: E731
    g = np.random.default_rng(5)
    c = pd.Series(100 * np.cumprod(1 + g.normal(0, 0.01, 900)))
    dd = pd.DataFrame({"o": c, "h": c * 1.01, "l": c * 0.99, "c": c})
    a, bb = leak(dd).iloc[:600], leak(dd.iloc[:600])
    good = bool(((a.isna() != bb.isna()) | ((a.fillna(0) - bb.fillna(0)).abs() > 1e-9)).any())
    a, bb = d_double7(dd).iloc[:600], d_double7(dd.iloc[:600])
    good &= not bool(((a.isna() != bb.isna()) | ((a.fillna(0) - bb.fillna(0)).abs() > 1e-9)).any())
    ok &= good
    print(f"  the later-data check catches a rule that peeks and clears one that does not -> {'ok' if good else 'BAD'}")
    print("  SMOKE " + ("OK" if ok else "FAILED"))
    sys.exit(0 if ok else 1)


def main():
    ap = argparse.ArgumentParser()
    for f in ("smoke", "fetch", "status", "check", "run", "report", "noise", "force"):
        ap.add_argument("--" + f, action="store_true")
    ap.add_argument("--only", default="")
    ap.add_argument("--budget", type=float, default=150)
    ap.add_argument("--k", type=int, default=K_NULL)
    a = ap.parse_args()
    sb.NOISE = a.noise
    only = {int(x) for x in a.only.split(",") if x}
    if a.smoke:
        smoke()
    elif a.fetch:
        fetch(a.budget)
    elif a.status:
        status(only)
    elif a.check:
        check(only)
    elif a.run:
        run_all(only, a.budget, a.k, a.force)
    elif a.report:
        report()
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
