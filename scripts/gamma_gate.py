#!/usr/bin/env python3
"""
gamma_gate.py -- GAMMA_GATE (alteration B of Blake's expected-range idea, 2026-11-16): fade the
edge of the S&P's expected range only on days when option market makers are positioned to trade
AGAINST price moves ("long gamma": they sell rallies and buy dips to stay hedged).
PRE-REGISTERED 2026-11-16 (prereg/GAMMA_GATE_PREREG.md). No tuning after results.

This is the free version of the market-maker half of the idea: a daily, whole-market estimate of
that positioning (SqueezeMetrics' GEX series, free CSV, 2011 on, built from open interest with the
usual guess that dealers are long the calls and short the puts). It is NOT the per-strike
ceiling / floor ("walls"), which needs option-chain history, and NOT real dealer positions,
which are paid data.

Rule (SPY, the FLOOR_TOUCH_X trade unchanged)
  floor   = yesterday's close x (1 - yesterday's VIX / 100 / sqrt(252)); day opens above it;
            a resting buy at the floor fills at the floor when the day's low is under it; sold at
            the close; sized 1% / expected move; 1 bp a side.
  gate    HIGH = yesterday's GEX above the median of the 252 trading days ending yesterday
          LOW  = at or below it
  HIGH (judged)  take the floor buy only on HIGH days
PASS (all six): >= 100 trades; Sharpe >= 0.5 in 2012-07 -> 2021-10; >= 0.7 in 2021-11 -> end;
  50/50 equal-risk monthly blend with CHIMERA > 1.42; whole Sharpe > 0 at 2x costs; luck test:
  whole Sharpe above 95% of 1,000 books that take the same NUMBER of floor fills picked at random
  ("does the gate beat picking days blindly").
EFFECT (second, weaker verdict): the gate SORTS trades if the average HIGH trade minus the average
  LOW trade is positive with t >= 2.
Info rows, not judged: ALL (already seen: -2.0 bp), LOW, HIGH on both sides (floor buy + ceiling
  short), TOP FIFTH (GEX in the top fifth of its last 252 days), LOW-FOLLOW (on LOW days buy a
  break of the TOP of the range instead), and HIGH applied to QQQ / IWM / DIA with their own
  volatility indexes.

Run (repo root):
    python3.10 scripts/gamma_gate.py --fetch
    python3.10 scripts/gamma_gate.py --smoke
    python3.10 scripts/gamma_gate.py --counts
    python3.10 scripts/gamma_gate.py --run | tee logs/gamma_gate.txt
"""
import argparse
import os
import subprocess
import sys
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "archive"))
import fx_screen as fx  # noqa: E402
import structural_screen as ss  # noqa: E402
import insure_screen as ins  # noqa: E402
import floor_touch_x as ftx  # noqa: E402

WINS = (fx.EARLY, fx.RECENT)
GEX = os.path.join(ftx.DIR, "DIX.csv")
URL = "https://squeezemetrics.com/monitor/static/DIX.csv"
N_RANDOM = 1000
END = "2026-11-14"


def fetch():
    if not os.path.exists(GEX):
        txt = subprocess.run(["curl", "-sL", "-m", "60", "-A", "Mozilla/5.0", URL], capture_output=True,
                             text=True).stdout
        if not txt.startswith("date,price,dix,gex"):
            sys.exit("  GEX download failed")
        open(GEX, "w").write(txt)
    g = load_gex()
    print(f"  GEX: {len(g)} days {g.index[0].date()} -> {g.index[-1].date()}")


def load_gex():
    d = pd.read_csv(GEX, index_col=0, parse_dates=True)
    g = d["gex"].astype(float)
    return g[g.index < END]


def gates(gex, idx):
    """yesterday's GEX against its own last 252 days (all known before today's open)."""
    y = gex.shift(1)
    med = y.rolling(252).median()
    q80 = y.rolling(252).quantile(0.8)
    ok = med.notna()
    hi = (y > med) & ok
    lo = (y <= med) & ok
    top = (y > q80) & ok
    f = lambda s: s.reindex(idx).fillna(False).astype(bool)  # noqa: E731
    return f(hi), f(lo), f(top)


def series(a, gate, side="floor", cmult=1.0, follow=False):
    """FLOOR_TOUCH_X trade for one asset, kept only where gate is True.
    follow=True (with side='ceil'): buy the break of the top instead of shorting it."""
    r = ftx.asset_run(a, side=side, cmult=cmult)
    g = r["g"]
    x = r["x"]
    if follow:
        sig = a["vol"].reindex(a["P"].index).shift(1) / 100 / np.sqrt(a["ann"])
        w = (0.01 / sig).reindex(g.index)
        g = -g
        xx = pd.Series(0.0, x.index)
        xx[g.index[g.index.isin(x.index)]] = (w * (g - 2 * a["cost"] / 1e4 * cmult))[g.index.isin(x.index)]
        x = xx
    keep = gate.reindex(x.index).fillna(False)
    x = x.where(keep, 0.0)
    g = g[gate.reindex(g.index).fillna(False)]
    lo = WINS[0][0]
    return x[x.index >= lo], g[g.index >= lo]


def tstat(g):
    return g.mean() / g.std() * np.sqrt(len(g)) if len(g) > 5 else np.nan


def show(name, x0, g, quiet=False):
    if len(g) < 30:
        if not quiet:
            print(f"  {name:<17}| too few trades ({len(g)})")
        return None
    x, lev = ftx.to_vol(x0)
    extra = f"{len(g):5d}  {g.mean()*1e4:+6.1f} ({tstat(g):+.1f})  {(g > 0).mean()*100:3.0f}%  {lev:4.1f}x"
    if quiet:
        d = dict(s0=ss.sh_d(ss.w(x, WINS[0])), s1=ss.sh_d(ss.w(x, WINS[1])), sw=ss.sh_d(x),
                 blend=ss.blend_d(x)[0])
    else:
        d = ss.line(name, x, WINS, extra)
    d["x"] = x
    return d


def luck(x_all, g_all, n_take, sw, n=N_RANDOM, seed=5):
    """books that keep n_take of the floor fills at random; share with whole Sharpe >= real."""
    rng = np.random.default_rng(seed)
    days = g_all.index.to_numpy()
    out = np.empty(n)
    for k in range(n):
        keep = rng.choice(days, size=n_take, replace=False)
        x = x_all.where(x_all.index.isin(keep), 0.0)
        out[k] = ss.sh_d(x)
    return float((out >= sw).mean()), float(np.median(out)), float(np.quantile(out, 0.95))


def report(A, gex, quiet=False, n_random=N_RANDOM):
    spy = A["SPY"]
    idx = spy["P"].index
    hi, lo, top = gates(gex, idx)
    allg = pd.Series(True, idx)
    valid = hi | lo                                          # days with a gate reading
    x_all, g_all = series(spy, valid)
    x_hi, g_hi = series(spy, hi)
    x_lo, g_lo = series(spy, lo)
    if not quiet:
        print(ss.HDR + "trades  bp/trade before cost (t)  win%  leverage")
    d = show("HIGH (judged)", x_hi, g_hi, quiet)
    if d is None:
        return dict(ok=False, sorts=False)
    s2 = ss.sh_d(series(spy, hi, cmult=2.0)[0])
    p, med, q95 = luck(x_all, g_all, len(g_hi), ss.sh_d(x_hi), n_random)
    ok = bool(len(g_hi) >= 100 and d["s0"] >= 0.5 and d["s1"] >= 0.7 and d["blend"] > ss.CHIM_SH
              and s2 > 0 and p <= 0.05)
    diff = g_hi.mean() - g_lo.mean()
    se = np.sqrt(g_hi.var() / len(g_hi) + g_lo.var() / len(g_lo))
    sorts = bool(diff > 0 and diff / se >= 2.0)
    if quiet:
        return dict(ok=ok, sorts=sorts, sw=d["sw"], p=p)
    show("  LOW", x_lo, g_lo)
    show("  ALL (seen)", x_all, g_all)
    xt, gt = series(spy, top)
    show("  TOP FIFTH", xt, gt)
    xc, gc = series(spy, hi, side="ceil")
    xb = x_hi.add(xc, fill_value=0.0)
    show("  HIGH both sides", xb, pd.concat([g_hi, gc]))
    show("  HIGH ceiling short", xc, gc)
    xf, gf = series(spy, lo, side="ceil", follow=True)
    show("  LOW-FOLLOW (buy top)", xf, gf)
    oth = [series(A[k], hi) for k in ("QQQ", "IWM", "DIA") if k in A]
    if oth:
        show("  HIGH on QQQ/IWM/DIA", ftx.combine([o[0] for o in oth]), pd.concat([o[1] for o in oth]))
        otl = [series(A[k], lo) for k in ("QQQ", "IWM", "DIA")]
        show("  LOW on QQQ/IWM/DIA", ftx.combine([o[0] for o in otl]), pd.concat([o[1] for o in otl]))
    print(f"  whole Sharpe at 2x costs: {s2:+.2f}")
    print(f"  luck test, {n_random} books of {len(g_hi)} randomly kept floor fills: median whole Sharpe {med:+.2f},"
          f" 95th percentile {q95:+.2f}; real {ss.sh_d(x_hi):+.2f}; share at or above real = {p:.3f}")
    print(f"  EFFECT: HIGH {g_hi.mean()*1e4:+.1f} bp ({len(g_hi)}) minus LOW {g_lo.mean()*1e4:+.1f} bp ({len(g_lo)})"
          f" = {diff*1e4:+.1f} bp, t {diff/se:+.1f} -> the gate {'SORTS trades' if sorts else 'does NOT sort trades'}"
          " (needs positive with t >= 2)")
    x = d["x"]
    print("\n  by year, % at 10% vol:    HIGH    (HIGH trades / LOW trades)")
    for y in sorted(set(x.index.year)):
        xs = x[x.index.year == y]
        print(f"    {y}                 {((1 + xs).prod() - 1) * 100:+8.1f}    {int((g_hi.index.year == y).sum()):3d} / {int((g_lo.index.year == y).sum()):3d}")
    print("\n  pass = >= 100 trades AND Sharpe >= 0.5 (2012-07 -> 2021-10) AND >= 0.7 (2021-11 -> end) AND blend"
          " with CHIMERA > 1.42 AND whole Sharpe > 0 at 2x costs AND luck share <= 0.05")
    print(f"  VERDICT: HIGH {'PASS' if ok else 'FAIL'}")
    return dict(ok=ok, sorts=sorts)


def counts(A, gex):
    spy = A["SPY"]
    hi, lo, top = gates(gex, spy["P"].index)
    since = spy["P"].index >= WINS[0][0]
    print("  COUNTS ONLY, no returns.")
    print(f"  days from 2012-07: HIGH {int((hi & since).sum())}, LOW {int((lo & since).sum())}, TOP FIFTH {int((top & since).sum())}")
    for nm, g in (("HIGH", hi), ("LOW", lo), ("TOP FIFTH", top)):
        _, gg = series(spy, g)
        early = int((gg.index < pd.Timestamp(WINS[0][1])).sum())
        _, gc = series(spy, g, side="ceil")
        print(f"  {nm:<10} floor fills {len(gg):4d} (early {early}, recent {len(gg)-early})   ceiling fills {len(gc):4d}")


# ------------------------------------------------------------------ fake data
def fake(seed, k_high=0.0, n_steps=26):
    """one fake S&P with a fake VIX and a fake GEX series (slow-moving, unrelated to price). The
    first step under the floor is moved to sit exactly ON the floor (see floor_touch_x.fake).
    k_high: after that crossing, on HIGH days only, the rest of the day drifts up by k_high x the
    day's expected move."""
    rng = np.random.default_rng(seed)
    days = pd.bdate_range("2011-05-02", "2026-11-06")
    n = len(days)
    lv, gx = np.zeros(n), np.zeros(n)
    for t in range(1, n):
        lv[t] = 0.99 * lv[t - 1] + rng.normal(0, 0.05)
        gx[t] = 0.97 * gx[t - 1] + rng.normal(0, 0.25)
    vol = pd.Series(16 * np.exp(lv), days)
    gex = pd.Series(2e9 + 1.5e9 * gx, days)
    hi, _lo, _t = gates(gex, days)
    sg = (vol.shift(1) / 100 / np.sqrt(252)).to_numpy()
    O, H, L, C = (np.zeros(n) for _ in range(4))
    px = 100.0
    for d in range(n):
        s = sg[d] if np.isfinite(sg[d]) else 0.01
        r = rng.normal(0, 0.85 * s / np.sqrt(n_steps + 1), n_steps + 1)
        path = px * np.cumprod(1 + r)
        floor = px * (1 - s)
        low_extra = np.inf
        if path[0] > floor:
            hit = np.flatnonzero(path[1:] < floor)
            if len(hit):
                j = int(hit[0]) + 1
                path[j:] *= floor / path[j]
                low_extra = floor * (1 - 1e-9)
                if k_high and hi.iloc[d] and j < n_steps:
                    path[j + 1:] *= np.cumprod(np.full(n_steps - j, 1 + k_high * s / (n_steps - j)))
        O[d], C[d], H[d], L[d] = path[0], path[-1], path.max(), min(path.min(), low_extra)
        px = C[d]
    P = pd.DataFrame(dict(open=O, high=H, low=L, close=C), index=days)
    return {"SPY": dict(cls="X", P=P, vol=vol, cost=1, ann=252)}, gex


def smoke():
    print("===== SMOKE 1: NOISE (HIGH should FAIL; gate should not sort)")
    report(*fake(4), n_random=200)
    print("\n===== SMOKE 2: PLANTED bounce on HIGH days only, about 25 bp a trade (HIGH should PASS; gate sorts)")
    report(*fake(4, k_high=0.30), n_random=200)
    print("\n===== SMOKE 3: false-pass / false-sort count on 20 noise histories")
    fp = fs = 0
    for s in range(200, 220):
        r = report(*fake(s), quiet=True, n_random=100)
        fp += r["ok"]
        fs += r["sorts"]
    print(f"  false passes: {fp} of 20; false 'sorts': {fs} of 20")


def main():
    ap = argparse.ArgumentParser()
    for f in ("fetch", "smoke", "counts", "run"):
        ap.add_argument("--" + f, action="store_true")
    a = ap.parse_args()
    if a.fetch:
        return fetch()
    if a.smoke:
        return smoke()
    if a.counts or a.run:
        A = ftx.load_real()
        gex = load_gex()
        return counts(A, gex) if a.counts else report(A, gex)
    ap.print_help()


if __name__ == "__main__":
    main()
