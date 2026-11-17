"""
signal_bench5.py -- BATCH 5 of the signal scorecard: 50 chart signals (301-350): dips, trend indicators,
ranges, range forecasts and next-day direction models.

PRE-REGISTERED 2026-11-17 (Blake, 10:38 and 11:00 ET: "50 more signals: ranges, indicators, prediction,
directional prediction; do research, then test them"). The list, groups, costs and pass rule were fixed in
the plan written before any run (project doc claude/2026-11-17-signal-bench-batch5-plan.md; that chat's
script was lost when the computer link dropped, so this file is written from the plan). The exact
indicator settings below are the textbook ones and were fixed here, before any real-data run. No tuning.

NOT REPEATED (closed in the ledger): pivot points, the option-implied expected range, breaks of last
week's range, big-coin breakouts, opening gaps on single stocks, the 200-day average as a trend switch,
ADX, on-balance volume, MACD dips on single stocks, the S&P intraday trend.

GROUPS (a signal runs on every member of its group; the members' results are averaged day by day)
  IDX   4 US stock index funds: SPY QQQ IWM DIA, 2000-2026, 1 bp a side
  X     24 funds: EFA EEM TLT IEF LQD HYG TIP GLD SLV USO DBC DBA VNQ XLB XLE XLF XLI XLK XLP XLU XLV XLY
        UUP FXE, 2007-2026, 1 bp a side
  COIN  Bitcoin and Ether daily bars (Binance, UTC days), 2017-2026, 5 bp a side

SCORECARD (as batches 1-4)
  edge: score T = Sharpe of (signal - the same funds held at the signal's average size).
  dial: T = Sharpe(signal) - Sharpe(fixed size).
  Luck p = share of 2,000 broken versions (all positions moved in time by the same random amount)
  scoring at least as well.
  KEEP = all of: (1) p passes a 10% false-discovery cut across EVERY signal judged in batches 1-5 (250);
  (2) T > 0 in both halves; (3) T > 0 at double costs; (4) edge signals: own return after double costs
  positive; (5) 100+ active days. A KEEP is a candidate, not a strategy.
  A rule seen at today's close is traded at that close. Any pass is re-run bought at the next open
  (scripts/signal_bench5_notes.py).
  --check proves no signal uses later data: positions are recomputed with the last 300 days removed and
  must be identical on the days that remain.
  KNOWN IN ADVANCE: batch 4's #211 (S&P after three down days) passed; 301-310 are its relatives. Each
  prints its score with #211's days taken out, to show whether it adds anything.

SIGNALS (settings: RSI = Wilder; bands = 20-day average +/- 2 standard deviations; ATR = Wilder;
"close position" = (close - low) / (high - low) of the day; a signal seen at the close of day t is
held from that close)
 Dips in US index funds (IDX)
  301 RSI(2) under 10                     next day
  302 weak close                          close position under 0.2; next day
  303 under the lower band                next day
  304 10-day closing low                  next 5 days
  305 down 3%+ in three days              next day
  306 washout day                         day's range 2x its 20-day average and close position under 0.25;
                                          next 3 days
  307 stochastic turning up               14-day stochastic (3-day smoothed) under 20 and higher than
                                          yesterday; next 5 days
  308 first up day after 3+ down days     next 3 days
  309 overbought exit                     always in, but out the day after RSI(2) is above 95
  310 RSI(14) swing                       in when RSI(14) is under 30, out when it is above 50
 The same and trend indicators on 24 funds (X)
  311 RSI(2) under 10                     next day
  312 weak close                          next day
  313 band swing                          in under the lower band, out above the 20-day average
  314 after three down days               #211's rule on 24 funds; next day
  315 MACD                                in while MACD (12, 26) is above its 9-day signal line
  316 parabolic SAR                       in while the SAR (0.02, 0.2) is below price
  317 supertrend                          in while supertrend (10, 3) is up
  318 above the cloud                     in while the close is above the Ichimoku cloud (9, 26, 52)
  319 Aroon                               in while Aroon-up (25) is above 70 and above Aroon-down
  320 CCI                                 in while CCI (20) is above +100
  321 Donchian                            in on a close above the prior 55-day high, out under the prior
                                          20-day low
  322 Keltner                             in above the 20-day average + 2 ATR(10), out under the average
  323 golden cross                        in while the 50-day average is above the 200-day
 Ranges and bar patterns
  324 narrowest day of 7 in an uptrend    IDX; range the smallest of 7 days, close above the 50-day
                                          average; next day
  325 inside day, then a breakout         X; yesterday inside the day before, today closes above that
                                          earlier day's high; next 3 days
  326 squeeze, then a breakout            X; band width in the lowest fifth of its prior 126 days within
                                          the last 5 days, today closes above the upper band; next 10 days
  327 outside day up                      IDX; higher high, lower low, higher close; next 3 days
  328 wide up day                         X; range 1.5x its 20-day average, close position above 0.75;
                                          next 3 days
  329 top of the 20-day range             X; close in the top quarter of the 20-day high-low range; next day
  330 bottom of the 20-day range          IDX; close in the bottom quarter; next day
  331 open above yesterday's high         IDX; held from that open to the close
  332 monthly breakout                    X; month closes above the prior month's high; next month
 Range forecasts (a model of tomorrow's high-low range from the past 1, 5 and 22 days; refitted every
 January on earlier data only)
  333 wide day expected                   IDX; in when the forecast is above its median of the prior year
  334 range-forecast dial                 IDX; half size when the forecast is in the top fifth of the
                                          prior year. dial.
  335 wide day expected                   COIN
 Bitcoin and Ether (COIN)
  336 RSI(2) under 10    337 weak close    338 band swing    339 MACD    340 supertrend
  341 above the 20-day average    342 above the cloud    343 after three down days
  344 narrowest day of 7 in an uptrend
 Direction models (trained on earlier data only, refitted every January, first used after 3 years)
  345 pattern table                       IDX; 24 states = last three days up/down x close position (low,
                                          middle, high); in when the state's past next-day return beats
                                          the fund's past average (20+ cases)
  346 logistic model                      IDX; chance of an up day from 8 inputs (1-, 5-, 20-day return in
                                          units of volatility, close position, RSI(2), today's range
                                          against normal, distance from the 200-day average, volatility
                                          against its 1-year level); one model for the group; in above 55%
  347 logistic model                      X
  348 logistic model                      COIN
  349 look-alike days                     IDX; the 50 most similar past days of the same fund on the same
                                          8 inputs; in when their next-day return beats the fund's average
  350 three of five dip signs             IDX; three or more of 301, 302, 303, 305 and three down days

USAGE
  python3.10 scripts/signal_bench5.py --smoke | --fetch | --status | --check | --run [--noise] | --report [--noise]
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

ROOT, DATA, Missing, need = sb.ROOT, sb.DATA, sb.Missing, sb.need
D5 = os.path.join(DATA, "signal_bench5")
TMP = "/tmp/sb5"
K_NULL = 2000
CUT = 0                                     # --check: drop this many days from the end of every series
GROUPS = {"IDX": (["SPY", "QQQ", "IWM", "DIA"], 0.0001, "2000-06-01"),
          "X": (["EFA", "EEM", "TLT", "IEF", "LQD", "HYG", "TIP", "GLD", "SLV", "USO", "DBC", "DBA", "VNQ", "XLB", "XLE", "XLF",
                 "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "UUP", "FXE"], 0.0001, "2007-05-01"),
          "COIN": (["BTCUSDT", "ETHUSDT"], 0.0005, "2017-08-17")}


def out_dir():
    d = os.path.join(ROOT, "out", "signal_bench5_noise" if sb.NOISE else "signal_bench5")
    os.makedirs(d, exist_ok=True)
    return d


def fetch(budget):
    t0 = time.time()
    left = lambda: budget - (time.time() - t0)  # noqa: E731
    os.makedirs(D5, exist_ok=True)
    todo = 0
    months = [str(m) for m in pd.period_range("2017-08", "2026-10", freq="M")]
    for s in GROUPS["COIN"][0]:
        p = os.path.join(D5, f"daily_{s}.csv")
        if not os.path.exists(p) and left() > 40:
            jobs = [(f"https://data.binance.vision/data/spot/monthly/klines/{s}/1d/{s}-1d-{m}.zip", os.path.join(TMP, "kl", f"{s}-{m}.zip")) for m in months]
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


# ------------------------------------------------------------------ data
_B = {}


def bars(sym):
    """Daily open, high, low, close of one fund or coin (whole history; --check drops the last CUT days)."""
    if (sym, CUT) not in _B:
        p = os.path.join(D5, f"daily_{sym}.csv") if sym.endswith("USDT") else os.path.join(DATA, "pivot_x", sym + ".csv")
        d = pd.read_csv(need(p, f"no daily bars for {sym} (--fetch)"), index_col=0, parse_dates=True)
        d = d[["open", "high", "low", "close"]].rename(columns={"open": "o", "high": "h", "low": "l", "close": "c"})
        d = d[~d.index.duplicated()].sort_index().dropna()
        _B[(sym, CUT)] = d.iloc[:len(d) - CUT] if CUT else d
    return _B[(sym, CUT)]


def group(g):
    names, cost, start = GROUPS[g]
    B = {s: bars(s) for s in names}
    idx = None
    for d in B.values():
        idx = d.index if idx is None else idx.intersection(d.index)
    return dict(g=g, names=names, cost=cost, bars=B, idx=idx[idx >= start])


def each(G, f):
    return pd.DataFrame({s: f(G["bars"][s]) for s in G["names"]})


# ------------------------------------------------------------------ indicators (all use data up to and including the day)
def fl(cond, *deps):
    """True/False -> 1/0, NaN where any input is not yet known."""
    out = cond.astype(float)
    for d in deps:
        out = out.where(d.notna())
    return out


def held(f, n):
    return f.rolling(n, min_periods=n).max()


def rsi(c, n):
    d = c.diff()
    up = d.clip(lower=0).ewm(alpha=1.0 / n, adjust=False, min_periods=n).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1.0 / n, adjust=False, min_periods=n).mean()
    return (100 - 100 / (1 + up / dn.replace(0, 1e-12))).where(up.notna())


def cpos(d):
    return ((d.c - d.l) / (d.h - d.l).replace(0, np.nan)).fillna(0.5)


def atr(d, n):
    tr = pd.concat([d.h - d.l, (d.h - d.c.shift(1)).abs(), (d.l - d.c.shift(1)).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1.0 / n, adjust=False, min_periods=n).mean()


def bands(c):
    m, s = c.rolling(20).mean(), c.rolling(20).std()
    return m, m + 2 * s, m - 2 * s


def down3(d):
    dn = fl(d.c < d.c.shift(1), d.c.shift(1))
    return dn * dn.shift(1) * dn.shift(2)


def latch(enter, leave):
    """1 from the day `enter` is true until the day `leave` is true."""
    e, x = enter.values.astype(float), leave.values.astype(float)
    out, on, live = np.full(len(e), np.nan), 0.0, False
    for i in range(len(e)):
        if np.isnan(e[i]) or np.isnan(x[i]):
            continue
        live = True
        if on and x[i] > 0:
            on = 0.0
        elif not on and e[i] > 0:
            on = 1.0
        out[i] = on
    return pd.Series(out, enter.index)


def supertrend(d, n=10, m=3.0):
    a, mid, c = atr(d, n).values, ((d.h + d.l) / 2).values, d.c.values
    ub, lb = mid + m * a, mid - m * a
    out, st = np.full(len(c), np.nan), 1.0
    for i in range(1, len(c)):
        if np.isnan(a[i]) or np.isnan(a[i - 1]):
            continue
        if not (ub[i] < ub[i - 1] or c[i - 1] > ub[i - 1]):
            ub[i] = ub[i - 1]
        if not (lb[i] > lb[i - 1] or c[i - 1] < lb[i - 1]):
            lb[i] = lb[i - 1]
        if st > 0 and c[i] < lb[i]:
            st = 0.0
        elif st == 0 and c[i] > ub[i]:
            st = 1.0
        out[i] = st
    return pd.Series(out, d.index)


def psar_up(d, af0=0.02, afmax=0.2):
    h, l = d.h.values, d.l.values
    out = np.full(len(h), np.nan)
    bull, sar, ep, af = True, l[0], h[0], af0
    for i in range(2, len(h)):
        sar = sar + af * (ep - sar)
        if bull:
            sar = min(sar, l[i - 1], l[i - 2])
            if l[i] < sar:
                bull, sar, ep, af = False, ep, l[i], af0
            elif h[i] > ep:
                ep, af = h[i], min(af + af0, afmax)
        else:
            sar = max(sar, h[i - 1], h[i - 2])
            if h[i] > sar:
                bull, sar, ep, af = True, ep, h[i], af0
            elif l[i] < ep:
                ep, af = l[i], min(af + af0, afmax)
        if i >= 30:
            out[i] = 1.0 if bull else 0.0
    return pd.Series(out, d.index)


def cloud_up(d):
    hh, ll = lambda n: d.h.rolling(n).max(), lambda n: d.l.rolling(n).min()  # noqa: E731
    ten, kij = (hh(9) + ll(9)) / 2, (hh(26) + ll(26)) / 2
    a, b = ((ten + kij) / 2).shift(26), ((hh(52) + ll(52)) / 2).shift(26)
    return fl(d.c > np.maximum(a, b), a, b)


def aroon_up(d, n=25):
    up = 100 * d.h.rolling(n + 1).apply(np.argmax, raw=True) / n
    dn = 100 * d.l.rolling(n + 1).apply(np.argmin, raw=True) / n
    return fl((up > 70) & (up > dn), up, dn)


def cci(d, n=20):
    tp = (d.h + d.l + d.c) / 3
    mad = tp.rolling(n).apply(lambda w: np.abs(w - w.mean()).mean(), raw=True)
    return (tp - tp.rolling(n).mean()) / (0.015 * mad)


def rng_(d):
    return (d.h - d.l) / d.c


# rules: each returns the position HELD DURING day t (decided at the close of day t-1)
def r_rsi2(d):
    r = rsi(d.c, 2)
    return fl(r < 10, r).shift(1)


def r_weak(d):
    return fl(cpos(d) < 0.2, d.c).shift(1)


def r_lowband(d):
    m, u, lo = bands(d.c)
    return fl(d.c < lo, lo).shift(1)


def r_low10(d):
    return held(fl(d.c <= d.c.rolling(10).min(), d.c.rolling(10).min()), 5).shift(1)


def r_down3pct(d):
    ch = d.c / d.c.shift(3) - 1
    return fl(ch <= -0.03, ch).shift(1)


def r_washout(d):
    av = rng_(d).rolling(20).mean().shift(1)
    return held(fl((rng_(d) >= 2 * av) & (cpos(d) < 0.25), av), 3).shift(1)


def r_stoch(d):
    k = (100 * (d.c - d.l.rolling(14).min()) / (d.h.rolling(14).max() - d.l.rolling(14).min()).replace(0, np.nan)).rolling(3).mean()
    return held(fl((k < 20) & (k > k.shift(1)), k, k.shift(1)), 5).shift(1)


def r_firstup(d):
    dn = fl(d.c < d.c.shift(1), d.c.shift(1))
    f = fl((d.c > d.c.shift(1)) & (dn.shift(1) * dn.shift(2) * dn.shift(3) > 0), dn.shift(3))
    return held(f, 3).shift(1)


def r_obexit(d):
    r = rsi(d.c, 2)
    return (1 - fl(r > 95, r)).shift(1)


def r_rsi14(d):
    r = rsi(d.c, 14)
    return latch(fl(r < 30, r), fl(r > 50, r)).shift(1)


def r_bandswing(d):
    m, u, lo = bands(d.c)
    return latch(fl(d.c < lo, lo), fl(d.c > m, m)).shift(1)


def r_down3(d):
    return down3(d).shift(1)


def r_macd(d):
    m = d.c.ewm(span=12, adjust=False, min_periods=26).mean() - d.c.ewm(span=26, adjust=False, min_periods=26).mean()
    s = m.ewm(span=9, adjust=False, min_periods=9).mean()
    return fl(m > s, s).shift(1)


def r_psar(d):
    return psar_up(d).shift(1)


def r_super(d):
    return supertrend(d).shift(1)


def r_cloud(d):
    return cloud_up(d).shift(1)


def r_aroon(d):
    return aroon_up(d).shift(1)


def r_cci(d):
    x = cci(d)
    return fl(x > 100, x).shift(1)


def r_donchian(d):
    hi, lo = d.c.rolling(55).max().shift(1), d.c.rolling(20).min().shift(1)
    return latch(fl(d.c > hi, hi), fl(d.c < lo, hi)).shift(1)


def r_keltner(d):
    mid = d.c.ewm(span=20, adjust=False, min_periods=20).mean()
    up = mid + 2 * atr(d, 10)
    return latch(fl(d.c > up, up), fl(d.c < mid, up)).shift(1)


def r_golden(d):
    a, b = d.c.rolling(50).mean(), d.c.rolling(200).mean()
    return fl(a > b, b).shift(1)


def r_nr7(d):
    r, av = d.h - d.l, d.c.rolling(50).mean()
    return fl((r <= r.rolling(7).min()) & (d.c > av), av).shift(1)


def r_inside(d):
    ins = (d.h.shift(1) <= d.h.shift(2)) & (d.l.shift(1) >= d.l.shift(2))
    return held(fl(ins & (d.c > d.h.shift(2)), d.h.shift(2)), 3).shift(1)


def r_squeeze(d):
    m, u, lo = bands(d.c)
    w = (u - lo) / m
    thr = w.rolling(126).quantile(0.2).shift(1)
    sq = held(fl(w < thr, thr), 5).shift(1)
    return held(fl((sq > 0) & (d.c > u), sq), 10).shift(1)


def r_outside(d):
    return held(fl((d.h > d.h.shift(1)) & (d.l < d.l.shift(1)) & (d.c > d.c.shift(1)), d.c.shift(1)), 3).shift(1)


def r_wideup(d):
    av = rng_(d).rolling(20).mean().shift(1)
    return held(fl((rng_(d) >= 1.5 * av) & (cpos(d) > 0.75), av), 3).shift(1)


def _pos20(d):
    hh, ll = d.h.rolling(20).max(), d.l.rolling(20).min()
    return (d.c - ll) / (hh - ll).replace(0, np.nan)


def r_top20(d):
    p = _pos20(d)
    return fl(p > 0.75, p).shift(1)


def r_bot20(d):
    p = _pos20(d)
    return fl(p < 0.25, p).shift(1)


def r_gapup(d):
    return fl(d.o > d.h.shift(1), d.h.shift(1))                 # known at the open; held open to close


def r_month(d):
    per = d.index.to_period("M")
    mc, mh = d.c.groupby(per).last(), d.h.groupby(per).max()
    return sb.month_pos(d.index, fl(mc > mh.shift(1), mh.shift(1)))


def r_sma20(d):
    m = d.c.rolling(20).mean()
    return fl(d.c > m, m).shift(1)


def r_dip5(d):
    r, (m, u, lo), ch = rsi(d.c, 2), bands(d.c), d.c / d.c.shift(3) - 1
    n = fl(r < 10, r) + fl(cpos(d) < 0.2, d.c) + fl(d.c < lo, lo) + fl(ch <= -0.03, ch) + down3(d)
    return fl(n >= 3, n).shift(1)


# ------------------------------------------------------------------ models (trained on earlier data only, refitted every January)
def feats(d):
    c = d.c
    r = c.pct_change()
    v20, rr = r.rolling(20).std(), rng_(d)
    return pd.DataFrame({"r1": r / v20, "r5": (c / c.shift(5) - 1) / (v20 * 5 ** 0.5), "r20": (c / c.shift(20) - 1) / (v20 * 20 ** 0.5),
                         "cp": cpos(d), "rsi2": rsi(c, 2) / 100, "rr": rr / rr.rolling(20).mean(), "d200": c / c.rolling(200).mean() - 1,
                         "vr": v20 / r.rolling(252).std()})


def state(d):
    u = fl(d.c > d.c.shift(1), d.c.shift(1))
    cp = cpos(d)
    return pd.DataFrame({"st": (u * 4 + u.shift(1) * 2 + u.shift(2)) * 3 + (cp >= 1 / 3).astype(float) + (cp >= 2 / 3).astype(float)})


def _std(Xtr, Xte):
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-12
    return np.clip((Xtr - mu) / sd, -5, 5), np.clip((Xte - mu) / sd, -5, 5)


def fp_logit(Xtr, ytr, Xte):
    Z, Zt = _std(Xtr, Xte)
    A, yb = np.c_[np.ones(len(Z)), Z], (ytr > 0).astype(float)
    w = np.zeros(A.shape[1])
    for _ in range(30):
        p = 1 / (1 + np.exp(-A @ w))
        step = np.linalg.solve((A * (p * (1 - p) + 1e-9)[:, None]).T @ A + 1e-2 * np.eye(A.shape[1]), A.T @ (yb - p) - 1e-2 * np.r_[0, w[1:]])
        w += step
        if np.abs(step).max() < 1e-9:
            break
    return (1 / (1 + np.exp(-np.c_[np.ones(len(Zt)), Zt] @ w)) > 0.55).astype(float)


def fp_knn(Xtr, ytr, Xte, k=50):
    Z, Zt = _std(Xtr, Xte)
    out, base, n2 = np.zeros(len(Zt)), ytr.mean(), (Z ** 2).sum(1)
    for i in range(0, len(Zt), 512):
        a = Zt[i:i + 512]
        d2 = (a ** 2).sum(1)[:, None] + n2[None, :] - 2 * a @ Z.T
        out[i:i + 512] = ytr[np.argpartition(d2, k - 1, axis=1)[:, :k]].mean(1) > base
    return out


def fp_table(Xtr, ytr, Xte):
    s, base = Xtr[:, 0].astype(int), ytr.mean()
    cnt, tot = np.bincount(s, minlength=24), np.bincount(s, weights=ytr, minlength=24)
    good = (cnt >= 20) & (tot / np.maximum(cnt, 1) > base)
    return good[Xte[:, 0].astype(int)].astype(float)


_M = {}


def yearly(G, fp, pooled, xfn=feats, min_rows=750):
    key = (G["g"], fp.__name__, pooled, CUT)
    if key in _M:
        return _M[key]
    names = G["names"]
    F = {s: xfn(G["bars"][s]) for s in names}
    Y = {s: G["bars"][s].c.shift(-1) / G["bars"][s].c - 1 for s in names}
    NX = {s: pd.Series(G["bars"][s].index, G["bars"][s].index).shift(-1) for s in names}
    out = {s: pd.Series(np.nan, G["bars"][s].index) for s in names}
    years = sorted({y for s in names for y in F[s].index.year})
    for y in years[1:]:
        cut = pd.Timestamp(year=y, month=1, day=1)
        tr = {s: ((F[s].index < cut) & (NX[s] < cut) & F[s].notna().all(1) & Y[s].notna()).values for s in names}
        te = {s: ((F[s].index.year == y) & F[s].notna().all(1)).values for s in names}
        if pooled:
            if sum(m.sum() for m in tr.values()) < min_rows * len(names) or not any(m.any() for m in te.values()):
                continue
            Xtr = np.vstack([F[s].values[tr[s]] for s in names])
            ytr = np.concatenate([Y[s].values[tr[s]] for s in names])
            sig = fp(Xtr, ytr, np.vstack([F[s].values[te[s]] for s in names]))
            k = 0
            for s in names:
                n = int(te[s].sum())
                out[s].values[te[s]] = sig[k:k + n]
                k += n
        else:
            for s in names:
                if tr[s].sum() >= min_rows and te[s].any():
                    out[s].values[te[s]] = fp(F[s].values[tr[s]], Y[s].values[tr[s]], F[s].values[te[s]])
    _M[key] = pd.DataFrame(out).shift(1)                       # seen at the close, held the next day
    return _M[key]


def range_fc(d):
    """Forecast, made at each close, of the next day's log high/low range (past 1, 5, 22 days; yearly refit)."""
    lr = np.log((d.h / d.l).clip(lower=1 + 1e-6))
    X = pd.DataFrame({"d": lr, "w": lr.rolling(5).mean(), "m": lr.rolling(22).mean()})
    y, nx = lr.shift(-1), pd.Series(d.index, d.index).shift(-1)
    f = pd.Series(np.nan, d.index)
    for yr in sorted(set(d.index.year))[1:]:
        cut = pd.Timestamp(year=yr, month=1, day=1)
        tr = ((d.index < cut) & (nx < cut) & X.notna().all(1) & y.notna()).values
        te = ((d.index.year == yr) & X.notna().all(1)).values
        if tr.sum() >= 750 and te.any():
            beta = np.linalg.lstsq(np.c_[np.ones(tr.sum()), X.values[tr]], y.values[tr], rcond=None)[0]
            f.values[te] = np.c_[np.ones(te.sum()), X.values[te]] @ beta
    return f


def r_wide(d):
    f = range_fc(d)
    med = f.rolling(252).median().shift(1)
    return fl(f > med, med, f).shift(1)


def r_widedial(d):
    f = range_fc(d)
    thr = f.rolling(252).quantile(0.8).shift(1)
    return (1 - 0.5 * fl(f > thr, thr, f)).shift(1)


# ------------------------------------------------------------------ the 50
E = lambda f: (lambda G: each(G, f))  # noqa: E731
SPECS = {
    301: ("RSI(2) under 10", "IDX", E(r_rsi2), {"rel": True}),
    302: ("weak close", "IDX", E(r_weak), {"rel": True}),
    303: ("under the lower band", "IDX", E(r_lowband), {"rel": True}),
    304: ("10-day closing low", "IDX", E(r_low10), {"rel": True}),
    305: ("down 3% in three days", "IDX", E(r_down3pct), {"rel": True}),
    306: ("washout day", "IDX", E(r_washout), {"rel": True}),
    307: ("stochastic turning up", "IDX", E(r_stoch), {"rel": True}),
    308: ("first up day after 3 down", "IDX", E(r_firstup), {"rel": True}),
    309: ("overbought exit", "IDX", E(r_obexit), {"rel": True}),
    310: ("RSI(14) swing", "IDX", E(r_rsi14), {"rel": True}),
    311: ("RSI(2) under 10, 24 funds", "X", E(r_rsi2), {}),
    312: ("weak close, 24 funds", "X", E(r_weak), {}),
    313: ("band swing, 24 funds", "X", E(r_bandswing), {}),
    314: ("three down days, 24 funds", "X", E(r_down3), {}),
    315: ("MACD", "X", E(r_macd), {}),
    316: ("parabolic SAR", "X", E(r_psar), {}),
    317: ("supertrend", "X", E(r_super), {}),
    318: ("above the cloud", "X", E(r_cloud), {}),
    319: ("Aroon", "X", E(r_aroon), {}),
    320: ("CCI above 100", "X", E(r_cci), {}),
    321: ("Donchian 55 / 20", "X", E(r_donchian), {}),
    322: ("Keltner breakout", "X", E(r_keltner), {}),
    323: ("golden cross", "X", E(r_golden), {}),
    324: ("narrowest day of 7, uptrend", "IDX", E(r_nr7), {}),
    325: ("inside day, then breakout", "X", E(r_inside), {}),
    326: ("squeeze, then breakout", "X", E(r_squeeze), {}),
    327: ("outside day up", "IDX", E(r_outside), {}),
    328: ("wide up day", "X", E(r_wideup), {}),
    329: ("top of the 20-day range", "X", E(r_top20), {}),
    330: ("bottom of the 20-day range", "IDX", E(r_bot20), {}),
    331: ("open above yesterday's high", "IDX", E(r_gapup), {"oc": True}),
    332: ("monthly breakout", "X", E(r_month), {}),
    333: ("wide day expected", "IDX", E(r_wide), {}),
    334: ("range-forecast dial", "IDX", E(r_widedial), {"kind": "dial"}),
    335: ("wide day expected, coins", "COIN", E(r_wide), {}),
    336: ("RSI(2) under 10, coins", "COIN", E(r_rsi2), {}),
    337: ("weak close, coins", "COIN", E(r_weak), {}),
    338: ("band swing, coins", "COIN", E(r_bandswing), {}),
    339: ("MACD, coins", "COIN", E(r_macd), {}),
    340: ("supertrend, coins", "COIN", E(r_super), {}),
    341: ("above the 20-day average, coins", "COIN", E(r_sma20), {}),
    342: ("above the cloud, coins", "COIN", E(r_cloud), {}),
    343: ("three down days, coins", "COIN", E(r_down3), {}),
    344: ("narrowest day of 7, coins", "COIN", E(r_nr7), {}),
    345: ("pattern table", "IDX", lambda G: yearly(G, fp_table, False, xfn=state), {}),
    346: ("logistic model, index funds", "IDX", lambda G: yearly(G, fp_logit, True), {}),
    347: ("logistic model, 24 funds", "X", lambda G: yearly(G, fp_logit, True), {}),
    348: ("logistic model, coins", "COIN", lambda G: yearly(G, fp_logit, True), {}),
    349: ("look-alike days", "IDX", lambda G: yearly(G, fp_knn, False), {}),
    350: ("three of five dip signs", "IDX", E(r_dip5), {"rel": True}),
}


def panel(sid):
    name, g, fn, kw = SPECS[sid]
    G = group(g)
    return G, fn(G).reindex(G["idx"])


def returns(G, oc=False):
    f = (lambda d: d.c / d.o - 1) if oc else (lambda d: d.c.pct_change())
    return each(G, f).reindex(G["idx"])


def gsig(sid, P=None, G=None):
    name, g, fn, kw = SPECS[sid]
    if P is None:
        G, P = panel(sid)
    oc, kind, cost = kw.get("oc", False), kw.get("kind", "edge"), G["cost"]
    R = sb.nz(returns(G, oc), f"g5{g}{'oc' if oc else ''}")
    ok = (P.notna().all(1) & R.notna().all(1)).values
    Pv, Rv, ix = P.values[ok].astype(float), R.values[ok], G["idx"][ok]
    if len(ix) < 500:
        raise Missing("too little history")
    pm = Pv.mean(0)
    mode = np.array([pd.Series(Pv[:, j]).round(6).mode().iloc[0] for j in range(Pv.shape[1])])

    def net(p, cm):
        return (p * (Rv - 2 * cost * cm)).mean(1) if oc else (p * Rv - cost * cm * np.abs(np.diff(p, axis=0, prepend=p[:1]))).mean(1)

    def run(cm=1.0, rng=None):
        return net(Pv if rng is None else np.roll(Pv, int(rng.integers(60, len(Pv) - 60)), axis=0), cm), (pm * Rv).mean(1)

    def info():
        out = {"share of days in": round(float(Pv.mean()), 2)}
        if kw.get("rel"):
            F = each(G, r_down3).reindex(G["idx"]).values[ok]
            P2 = Pv * (1 - np.nan_to_num(F)) if sid != 309 else np.where(np.nan_to_num(F) > 0, 1.0, Pv)
            out["score with #211's days taken out"] = round(sb.score(kind, net(P2, 1.0), (P2.mean(0) * Rv).mean(1), 252), 2)
        return out

    return dict(id=sid, name=name, kind=kind, ann=365 if g == "COIN" else 252, index=ix, run=run, note="", info=info,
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


def report():
    res = load_dir(out_dir())
    ran = [r for r in res if "missing" not in r]
    left = sorted(set(SPECS) - {r["id"] for r in res})
    older = [] if sb.NOISE else [r for d in ("signal_bench", "signal_bench2", "signal_bench3", "signal_bench4")
                                 for r in load_dir(os.path.join(ROOT, "out", d)) if "missing" not in r]
    print(f"\n  SIGNAL BENCH, BATCH 5 {'-- FAKE PRICES (nothing should be kept)' if sb.NOISE else '-- real data'}: {len(ran)} signals judged"
          + (f", {len(left)} not yet run ({', '.join('#%d' % i for i in left)})" if left else ""))
    if not ran:
        return
    pool = ran + older
    ok_all = sb.bh_pass([r["p"] for r in pool])
    print(f"  {'#':>3s} {'signal':32s} {'grp':4s} {'from':10s} {'to':10s} {'kind':5s} {'score':>6s} {'1st half':>8s} {'2nd half':>8s}"
          f" {'2x cost':>7s} {'own Sharpe':>10s} {'luck p':>7s}  verdict")
    keeps = []
    for r, o in sorted(zip(ran, ok_all[:len(ran)]), key=lambda z: z[0]["p"]):
        legs = [o, r["T_h1"] > 0 and r["T_h2"] > 0, r["T_2x"] > 0, r["kind"] == "dial" or r["own_sh_2x"] > 0, r["n_act"] >= 100]
        v = "KEEP" if all(legs) else ("beats luck, fails " + "/".join(n for n, g in zip(
            ["", "halves", "costs", "own return", "count"], legs) if not g) if o else "no")
        keeps += [r["id"]] if v == "KEEP" else []
        print(f"  {r['id']:>3d} {r['name'][:32]:32s} {SPECS[r['id']][1]:4s} {r['start']:10s} {r['end']:10s} {r['kind']:5s} {r['T']:>+6.2f} {r['T_h1']:>+8.2f}"
              f" {r['T_h2']:>+8.2f} {r['T_2x']:>+7.2f} {r['own_sh']:>+10.2f} {r['p']:>7.4f}  {v}")
    for r in sorted(ran, key=lambda z: z["id"]):
        print(f"      #{r['id']} " + "; ".join(f"{k}: {v}" for k, v in r.get("info", {}).items()))
    print(f"\n  score: edge = Sharpe of (signal - the same funds at the signal's average size); dial = Sharpe(signal) - Sharpe(fixed size)."
          f"\n  luck p = share of {ran[0]['K']} broken versions scoring at least as well. KEEP = passes a {sb.FDR:.0%} false-discovery cut"
          f" across all {len(pool)} signals judged in batches 1-5, score > 0 in both halves and at double costs, own return positive"
          f" at double costs, 100+ active days.")
    print(f"  VERDICT, BATCH 5: {('KEEP ' + ', '.join('#%d' % i for i in keeps)) if keeps else 'nothing kept'}")
    for r in res:
        if "missing" in r:
            print(f"  NOT RUN #{r['id']}: {r['missing']}")
    if older:
        surv = [r["id"] for r, o in zip(older, ok_all[len(ran):]) if o]
        print(f"  INFO (not a verdict): earlier signals whose luck p still passes the cut across all {len(pool)}: "
              + (", ".join('#%d' % i for i in surv) if surv else "none"))


def status(only=()):
    for sid in sorted(SPECS):
        if only and sid not in only:
            continue
        try:
            s = gsig(sid)
            print(f"  #{sid:<3d} ready   {s['name']:32s} {SPECS[sid][1]:4s} {str(s['index'][0])[:10]} -> {str(s['index'][-1])[:10]}  ({len(s['index'])} days, {s['n_act']} active)", flush=True)
        except Missing as e:
            print(f"  #{sid:<3d} MISSING {e}", flush=True)


def check(only=()):
    """No signal may use later data: drop the last 300 days and the remaining positions must not change."""
    global CUT
    bad = 0
    for sid in sorted(SPECS):
        if only and sid not in only:
            continue
        try:
            CUT = 0
            _, P1 = panel(sid)
            CUT = 300
            _, P2 = panel(sid)
        except Missing as e:
            print(f"  #{sid} MISSING {e}")
            continue
        finally:
            CUT = 0
        a, b = P1.reindex(P2.index).values.astype(float), P2.values.astype(float)
        diff = int(((np.isnan(a) != np.isnan(b)) | (np.abs(np.nan_to_num(a) - np.nan_to_num(b)) > 1e-9)).sum())
        bad += diff > 0
        print(f"  #{sid} {SPECS[sid][0]:32s} {len(P2)} days x {P2.shape[1]}: {'ok' if not diff else f'{diff} POSITIONS CHANGE -> USES LATER DATA'}", flush=True)
    print("  CHECK " + ("OK: no signal uses later data" if not bad else f"FAILED for {bad} signal(s)"))


def smoke():
    ok = True
    T = 3000
    idx = pd.bdate_range("2010-01-01", periods=T)

    def fake(i, plant):
        g = np.random.default_rng(9000 + i)
        r = g.normal(0.0003, 0.01, (T, 4))
        c = 100 * np.cumprod(1 + r, 0)
        B = {}
        for j in range(4):
            o = np.r_[c[0, j], c[:-1, j]]
            B[f"F{j}"] = pd.DataFrame({"o": o, "h": np.maximum(o, c[:, j]) * (1 + np.abs(g.normal(0, 0.003, T))),
                                       "l": np.minimum(o, c[:, j]) * (1 - np.abs(g.normal(0, 0.003, T))), "c": c[:, j]}, idx)
        if plant:
            for j in range(4):
                d = B[f"F{j}"]
                f = np.nan_to_num(r_rsi2(d).values)
                rr = d.c.pct_change().fillna(0).values + 0.004 * f
                cc = 100 * np.cumprod(1 + rr)
                k = cc / d.c.values
                B[f"F{j}"] = d.mul(k, axis=0)
        G = dict(g="T", names=list(B), cost=0.0001, bars=B, idx=idx)
        SPECS[900 + i] = ("t", "T", E(r_rsi2), {})
        return gsig(900 + i, P=each(G, r_rsi2).reindex(idx), G=G)

    ps = [sb.judge(fake(i, False), 200)["p"] for i in range(30)]
    kept, low = int(sb.bh_pass(ps).sum()), int(np.sum(np.array(ps) < 0.05))
    good = kept <= 1 and low <= 5
    ok &= good
    print(f"  30 patternless group signals: {low} with p < 0.05, {kept} kept -> {'ok' if good else 'BAD'}")
    r = sb.judge(fake(40, True), 300)
    got = r["p"] < 0.01 and r["T_h1"] > 0 and r["T_h2"] > 0 and r["T_2x"] > 0
    ok &= got
    print(f"  planted dip effect: score {r['T']:+.2f}, p {r['p']:.3f} -> {'passes (ok)' if got else 'fails (BAD)'}")
    for k in [k for k in SPECS if k >= 900]:
        del SPECS[k]
    up = pd.Series(np.arange(1.0, 60.0))
    good = rsi(up, 2).iloc[-1] > 99 and rsi(up[::-1].reset_index(drop=True), 2).iloc[-1] < 1
    ok &= bool(good)
    print(f"  RSI is 100 on a steady rise and 0 on a steady fall -> {'ok' if good else 'BAD'}")
    lt = latch(pd.Series([0, 1, 0, 0, 1, 0, 0.0]), pd.Series([0, 0, 0, 1, 0, 0, 1.0]))
    good = list(lt.values) == [0, 1, 1, 0, 1, 1, 0]
    ok &= good
    print(f"  in-until-out rule holds between its entry and exit -> {'ok' if good else 'BAD'}")
    d = pd.DataFrame({"o": np.linspace(100, 200, 400), "h": np.linspace(101, 202, 400), "l": np.linspace(99, 198, 400), "c": np.linspace(100.5, 201, 400)})
    good = supertrend(d).iloc[-1] == 1 and psar_up(d).iloc[-1] == 1 and cloud_up(d).iloc[-1] == 1 and r_golden(d).iloc[-1] == 1 and r_macd(d).iloc[-1] in (0, 1)
    dn = d.iloc[::-1].reset_index(drop=True)
    dn = pd.DataFrame({"o": dn.c, "h": dn.h, "l": dn.l, "c": dn.o})
    good &= supertrend(dn).iloc[-1] == 0 and psar_up(dn).iloc[-1] == 0 and cloud_up(dn).iloc[-1] == 0 and r_golden(dn).iloc[-1] == 0
    ok &= bool(good)
    print(f"  trend indicators say up on a steady rise and down on a steady fall -> {'ok' if good else 'BAD'}")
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
