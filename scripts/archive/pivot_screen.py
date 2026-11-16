"""
pivot_screen.py -- PIVOT: classic floor-trader pivot points on 20 assets in 7 classes.
PRE-REGISTERED 2026-11-16, before any pivot rule was run on this data. No tuning after results.

Blake, 18:45 ET: "i want to explore the idea of pivot points can we test that?"
Prior, stated now: today's FLOOR_TOUCH_X bought the bottom of the OPTION-implied daily range on
these same assets and earned nothing (+0.8 bp on 10,056 trades); a break of the top continued, most
of all in Bitcoin / Ether. Pivot levels are different (built from yesterday's high, low and close)
but the family is the same, so the odds are low.

Levels (from the previous day, the standard formulas)
  P = (high + low + close) / 3      R1 = 2P - low     S1 = 2P - high
  R2 = P + (high - low)             S2 = P - (high - low)
Trades (daily bars; the fill is the level itself, so no intraday data is needed)
  S1_BOUNCE (JUDGED)  day opens above S1; a resting buy at S1 fills if the low goes under it;
                      sold at that day's close. Long only, one trade per asset per day.
  info S2_BOUNCE      same at S2.
  info R1_BREAK / R2_BREAK   day opens under the level; buy-stop at it; sold at the close.
                      (Before costs this is the exact mirror of shorting the level.)
  info P_BIAS         the textbook "above the pivot is bullish": open above P -> long open to close.
  info WEEKLY S1 / R1 the same levels from LAST WEEK's bar; first touch in the week, held to the
                      week's last close (the slow version).
  info S1 -> P on minute bars (SPY, QQQ, GLD only, 2016-2026): buy the touch of S1, sell at P if it
                      is reached later that day, stop at S2, else the close -- the textbook trade.
  Size: 1% / the asset's 20-day daily volatility. Costs per side: 1-2 bp funds and stocks, 10 crypto.
  Classes are equal-weighted; BOOK = all seven. Rows shown at 10% yearly volatility.
Assets: SPY QQQ IWM DIA | EEM EFA FXI EWZ | AAPL AMZN GOOG GS IBM | GLD SLV GDX | USO | TLT | BTC ETH
  (Yahoo adjusted daily bars 2012-07 -> 2026-11-13; Binance daily bars for crypto from 2021).
PASS (all, for S1_BOUNCE on BOOK): >= 100 trades; Sharpe >= 0.5 in 2012-07 -> 2021-10; >= 0.7 in
  2021-11 -> end; 50/50 equal-risk monthly blend with CHIMERA > 1.42; Sharpe > 0 at double costs.
Control (must NOT pass): RANDOM -- the same number of trades on random days, bought at the open.

Run (repo root):
    python3.10 scripts/archive/pivot_screen.py --smoke
    python3.10 scripts/archive/pivot_screen.py | tee logs/archive/pivot_screen.txt
"""
import argparse
import glob
import os
import sys
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import structural_screen as ss  # noqa: E402
import floor_touch_x as fx_  # noqa: E402  (universe, daily-bar loader, combine helpers)

WINS, TGT, MIN_TRADES = fx_.WINS, 0.10, 100
CLASSES = fx_.CLASSES


def levels(P):
    h, l, c = P["high"].shift(1), P["low"].shift(1), P["close"].shift(1)
    p = (h + l + c) / 3
    return dict(P=p, R1=2 * p - l, S1=2 * p - h, R2=p + (h - l), S2=p - (h - l))


def asset_run(a, rule="S1_BOUNCE", cmult=1.0, rnd=None):
    """-> dict(x = daily net return Series, g = gross return per trade)."""
    P = a["P"]
    L = levels(P)
    vol = P["close"].pct_change().rolling(20, min_periods=15).std().shift(1)
    ok = np.isfinite(vol) & (vol > 0) & np.isfinite(L["P"])
    kind, name = rule.split("_")[1], rule.split("_")[0]
    if kind == "BOUNCE":
        lv = L[name]
        hit = ok & (P["open"] > lv) & (P["low"] < lv)
        gross = P["close"] / lv - 1
    elif kind == "BREAK":
        lv = L[name]
        hit = ok & (P["open"] < lv) & (P["high"] > lv)
        gross = P["close"] / lv - 1
    else:                                               # P_BIAS
        hit = ok & (P["open"] > L["P"])
        gross = P["close"] / P["open"] - 1
    if rnd is not None:
        pick = rnd.choice(np.flatnonzero(ok.to_numpy()), size=int(hit.sum()), replace=False)
        hit = pd.Series(False, P.index)
        hit.iloc[pick] = True
        gross = P["close"] / P["open"] - 1
    x = pd.Series(np.where(hit, 0.01 / vol * (gross - 2 * a["cost"] / 1e4 * cmult), 0.0), P.index)
    return dict(x=x[ok.idxmax():] if ok.any() else x.iloc[:0], g=gross[hit])


def weekly_run(a, name="S1", cmult=1.0):
    P = a["P"]
    wk = P.index.to_period("W-FRI") if a["ann"] == 252 else P.index.to_period("W-SUN")
    W = P.groupby(wk).agg(high=("high", "max"), low=("low", "min"), close=("close", "last"))
    L = levels(W)[name]
    vol = (P["close"].pct_change().rolling(20, min_periods=15).std().shift(1) * np.sqrt(5))
    out, g = {}, {}
    for w_, d in P.groupby(wk):
        lv = L.get(w_, np.nan)
        if not np.isfinite(lv) or len(d) < 2:
            continue
        o0 = d["open"].iloc[0]
        if name == "S1":
            if not o0 > lv:
                continue
            t = np.flatnonzero((d["low"] < lv).values)
        else:
            if not o0 < lv:
                continue
            t = np.flatnonzero((d["high"] > lv).values)
        if not len(t):
            continue
        k = t[0]
        o = d["open"].iloc[k]
        fill = lv if (k == 0 or (o > lv if name == "S1" else o < lv)) else o       # gapped through: the open
        v = vol.get(d.index[k], np.nan)
        if not np.isfinite(v) or v <= 0:
            continue
        r = d["close"].iloc[-1] / fill - 1
        out[d.index[-1]] = 0.01 / v * (r - 2 * a["cost"] / 1e4 * cmult)
        g[d.index[k]] = r
    x = pd.Series(out).reindex(P.index).fillna(0.0)
    return dict(x=x[x.index >= P.index[25]] if len(P) > 25 else x, g=pd.Series(g, dtype=float))


def book(A, runner, classes=CLASSES, rnd_seed=None, **kw):
    cs, G = [], []
    for i, c in enumerate(classes):
        xs = []
        for j, (name, a) in enumerate(A.items()):
            if a["cls"] != c:
                continue
            if rnd_seed is not None:
                kw["rnd"] = np.random.default_rng(rnd_seed + 100 * i + j)
            r = runner(a, **kw)
            if len(r["x"]):
                xs.append(fx_.bday(r["x"]))
                G.append(r["g"][r["g"].index >= WINS[0][0]])
        if xs:
            cs.append(fx_.combine(xs))
    x = fx_.combine(cs)
    return x[x.index >= WINS[0][0]], (pd.concat(G) if G else pd.Series(dtype=float))


def stat(g):
    """bp per trade, t on DAILY TOTALS (same-day trades move together), win rate."""
    if len(g) < 5:
        return np.nan, np.nan, np.nan
    d = g.groupby(g.index.map(lambda t: (t + pd.offsets.BDay(0)).normalize())).sum()
    return g.mean() * 1e4, d.mean() / d.std() * np.sqrt(len(d)), (g > 0).mean() * 100


def row(A, label, runner, **kw):
    x0, g = book(A, runner, **kw)
    if len(g) < 30 or len(x0) < 300:
        print(f"  {label:<17}| too few trades ({len(g)})")
        return dict(ok=False)
    kw2 = dict(kw, cmult=2.0)
    x2, _ = book(A, runner, **kw2)
    sd = x0.std() * np.sqrt(252)
    x = x0 * (TGT / sd)
    bp, t, win = stat(g)
    d = ss.line(label, x, WINS, f"{len(g):6d}  {bp:+6.1f} ({t:+.1f})  {win:3.0f}%   {ss.sh_d(x2):+.2f}")
    ok = bool(len(g) >= MIN_TRADES and d["s0"] >= 0.5 and d["s1"] >= 0.7 and d["blend"] > ss.CHIM_SH and ss.sh_d(x2) > 0)
    return dict(ok=ok, x=x, g=g, bp=bp)


def minute_info():
    """S1 -> P with a stop at S2, minute bars, raw prices (SPY, QQQ, GLD)."""
    print("\n  the textbook trade on minute bars (buy S1, sell at P, stop at S2, else the close), info only")
    for sym in ("SPY", "QQQ", "GLD"):
        fs = sorted(glob.glob(os.path.join(ROOT, "data", "minute", f"{sym}_*_sip.csv.gz")))
        if not fs:
            continue
        df = pd.concat([pd.read_csv(f, index_col=0, parse_dates=True) for f in fs]).sort_index()
        df = df[~df.index.duplicated(keep="last")]
        mod = df.index.hour * 60 + df.index.minute
        df = df[(mod >= 570) & (mod < 960)]
        res, prev = [], None
        for day, gq in df.groupby(df.index.normalize()):
            if len(gq) < 380:
                prev = None
                continue
            h, l, c, o = gq["high"].values, gq["low"].values, gq["close"].values, gq["open"].values
            if prev is not None:
                p = sum(prev) / 3
                s1, s2 = 2 * p - prev[0], p - (prev[0] - prev[1])
                if o[0] > s1:
                    t = np.flatnonzero(l < s1)
                    if len(t):
                        k = t[0]
                        ex, why = c[-1], "close"
                        for j in range(k, len(c)):
                            if l[j] <= s2:
                                ex, why = s2, "stop"
                                break
                            if j > k and h[j] >= p:
                                ex, why = p, "target"
                                break
                        res.append((ex / s1 - 1, why))
            prev = (h.max(), l.min(), c[-1])
        r = pd.DataFrame(res, columns=["r", "why"])
        if len(r) > 20:
            tt = r.r.mean() / r.r.std() * np.sqrt(len(r))
            print(f"    {sym}: {len(r)} trades, {r.r.mean()*1e4:+.1f} bp before costs (t {tt:+.1f}), win {(r.r > 0).mean()*100:.0f}%;"
                  f" reached P {(r.why == 'target').mean()*100:.0f}%, stopped at S2 {(r.why == 'stop').mean()*100:.0f}%")


def report(A, minute=True, info=True):
    print(ss.HDR + "trades  bp before costs (t)  win  Sharpe at 2x costs")
    J = row(A, "S1_BOUNCE (judged)", asset_run, rule="S1_BOUNCE")
    C = row(A, "ctl RANDOM", asset_run, rule="S1_BOUNCE", rnd_seed=77)
    for lab, rule in (("S2_BOUNCE", "S2_BOUNCE"), ("R1_BREAK", "R1_BREAK"), ("R2_BREAK", "R2_BREAK"), ("P_BIAS", "P_BIAS")) if info else ():
        row(A, "info " + lab, asset_run, rule=rule)
    if info:
        row(A, "info WEEKLY S1", weekly_run, name="S1")
        row(A, "info WEEKLY R1", weekly_run, name="R1")
        print("\n  by class, bp per trade before costs (t on daily totals):   S1_BOUNCE        R1_BREAK")
    for c in CLASSES if info else ():
        s = stat(book(A, asset_run, classes=[c], rule="S1_BOUNCE")[1])
        b = stat(book(A, asset_run, classes=[c], rule="R1_BREAK")[1])
        print(f"    {c:<10} {s[0]:+7.1f} ({s[1]:+.1f})   {b[0]:+7.1f} ({b[1]:+.1f})")
    if J.get("x") is not None:
        x = J["x"]
        print("  S1_BOUNCE by year, % at 10% vol: " + ", ".join(
            f"{y} {((1 + x[x.index.year == y]).prod() - 1)*100:+.1f}" for y in sorted(set(x.index.year))))
    if minute:
        minute_info()
    print("\n  pass = S1_BOUNCE on BOOK: >= 100 trades AND Sharpe >= 0.5 (2012-07 -> 2021-10) AND >= 0.7 (2021-11 -> end)"
          " AND blend with CHIMERA > 1.42 AND Sharpe > 0 at double costs")
    print(f"  VERDICT: PIVOT S1_BOUNCE {'PASS' if J['ok'] else 'FAIL -> closed'}"
          f" | control RANDOM {'PASSED (bad!)' if C['ok'] else 'fails (good)'}")


def fake(seed, k):
    """Fake assets, 120 intraday steps. Paths cross S1 exactly (else a fill at the level loses on pure
    noise). The planted bounce is offset by a small intraday drift so the market as a whole earns
    nothing and RANDOM has nothing to pick up. Only S1 is built this way: info rows are not shown."""
    rng = np.random.default_rng(seed)
    days = pd.bdate_range("2012-01-03", "2026-11-13")
    A = {}
    for c, a, _, cost in fx_.UNIVERSE:
        sig = 0.012 * rng.uniform(0.7, 1.6)
        px, prev, rows = 100.0, None, []
        for _d in days:
            o = px * np.exp(rng.normal(0, sig * 0.35))
            path = o * np.exp(np.cumsum(rng.normal(-0.38 * k / 120, sig * 0.9 / np.sqrt(120), 120)))
            if prev is not None:
                p = sum(prev) / 3
                s1 = 2 * p - prev[0]
                t = np.flatnonzero(path < s1)
                if o > s1 and len(t):
                    path[t[0]:] *= s1 / path[t[0]] * 0.99999
                    path[t[0] + 1:] *= np.exp(k)
            h, l, cl = max(o, path.max()), min(o, path.min()), path[-1]
            rows.append((o, h, l, cl))
            prev, px = (h, l, cl), cl
        A[a] = dict(cls=c, P=pd.DataFrame(rows, index=days, columns=["open", "high", "low", "close"]), cost=cost, ann=252)
    return A


def smoke():
    for label, k in (("NOISE (everything should FAIL)", 0.0), ("PLANTED (+15 bp after a touch of S1: S1_BOUNCE should PASS)", 0.0015)):
        print(f"\n===== SMOKE {label}")
        report(fake(4, k), minute=False, info=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    if a.smoke:
        return smoke()
    A = fx_.load_real(with_spy=True)
    A["SPY"]["cls"] = "US_INDEX"
    print("  " + ", ".join(f"{k} from {v['P'].index[0].date()}" for k, v in A.items() if k in ("SPY", "GLD", "BTC"))
          + f"; {len(A)} assets, last day {max(v['P'].index[-1] for v in A.values()).date()}")
    report(A)


if __name__ == "__main__":
    main()
