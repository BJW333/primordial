#!/usr/bin/env python3
"""
break_x.py -- BREAK_X (2026-11-16): buy a break of the TOP of the day's expected range in stock,
bond, gold, silver and oil funds and big stocks (everything in FLOOR_TOUCH_X except crypto).
Blake, 18:32 ET: "why are we just testing this idea with crypto tho why nit other asset classes";
18:38: "test them".
PRE-REGISTERED 2026-11-16 (prereg/BREAK_X_PREREG.md). No tuning after results.

What is already known: FLOOR_TOUCH_X's info rows (2012-07 on, option-index range) showed that
shorting this break lost about 3 to 5 bp a trade in these assets, so buying it made that before
costs. That window is SEEN. History before 2012-07 was never looked at: UNSEEN.

Rule BREAK (per asset, one trade a day at most, long only, flat overnight)
  expected move = standard deviation of the last 30 daily returns x 1.13 (option indexes do not
                  go back far enough; same stand-in as RANGE_BREAK)
  ceiling  = yesterday's close x (1 + expected move); the day must open under it
  entry    buy-stop at the ceiling, filled AT the ceiling when the day's high is over it
  exit     sell at the close
  size     1% / expected move
  costs    1 bp a side (SPY QQQ IWM DIA EEM EFA AAPL AMZN GOOG GLD TLT), 2 bp (FXI EWZ GS IBM SLV
           GDX USO), plus 1 bp a trade for the stop filling above the level
Judged rows (two): BOOK (US_INDEX, INTL, STOCKS, METALS, OIL, BONDS; equal weight per class) and
  NONSTOCK (METALS, OIL, BONDS).
PASS (per row, all six): >= 100 trades in each window; Sharpe >= 0.5 in the UNSEEN window
  2000-01 -> 2012-06; >= 0.7 in the SEEN window 2012-07 -> 2026-11; 50/50 equal-risk monthly blend
  with CHIMERA > 1.42; whole Sharpe > 0 at 2x costs; luck test: whole Sharpe above 95% of 300
  RANDOM books (per asset the same number of trades, random days, bought at the open, sold at the
  close).
EFFECT (weaker, per row): CONFIRMED on unseen years if the unseen window's average trade before
  costs is above 4 bp with t >= 2 on daily totals.
Info rows, not judged: each class; the last five years alone; the stock-index funds on their own.
Data: Yahoo daily bars adjusted for splits and dividends, 1999 -> 2026-11-13.

Run (repo root):
    python3.10 scripts/break_x.py --fetch
    python3.10 scripts/break_x.py --smoke
    python3.10 scripts/break_x.py --counts
    python3.10 scripts/break_x.py --run | tee logs/break_x.txt
"""
import argparse
import os
import sys
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "archive"))
import structural_screen as ss  # noqa: E402
import floor_touch_x as ftx  # noqa: E402
import range_break_crypto as rb  # noqa: E402

DIR = os.path.join(ftx.DIR, "long")
UNSEEN = ("2000-01-01", "2012-07-01")
SEEN = ("2012-07-01", "2026-11-14")
WINS = (UNSEEN, SEEN)
END = "2026-11-14"
SCALE, SLIP, N_RANDOM = 1.13, 1.0, 300
UNIVERSE = [("US_INDEX", "SPY", 1), ("US_INDEX", "QQQ", 1), ("US_INDEX", "IWM", 1), ("US_INDEX", "DIA", 1),
            ("INTL", "EEM", 1), ("INTL", "EFA", 1), ("INTL", "FXI", 2), ("INTL", "EWZ", 2),
            ("STOCKS", "AAPL", 1), ("STOCKS", "AMZN", 1), ("STOCKS", "GOOG", 1), ("STOCKS", "GS", 2),
            ("STOCKS", "IBM", 2),
            ("METALS", "GLD", 1), ("METALS", "SLV", 2), ("METALS", "GDX", 2),
            ("OIL", "USO", 2), ("BONDS", "TLT", 1)]
CLASSES = ["US_INDEX", "INTL", "STOCKS", "METALS", "OIL", "BONDS"]
NONSTOCK = ["METALS", "OIL", "BONDS"]
JUDGED = ("BOOK", "NONSTOCK")


def _p(t):
    return os.path.join(DIR, t + ".csv")


def fetch():
    import yfinance as yf
    os.makedirs(DIR, exist_ok=True)
    need = [a for _c, a, _k in UNIVERSE if not os.path.exists(_p(a))]
    if need:
        d = yf.download(need, start="1999-01-01", end=END, auto_adjust=True, progress=False, group_by="ticker")
        for t in need:
            x = d[t][["Open", "High", "Low", "Close"]].dropna()
            x.columns = ["open", "high", "low", "close"]
            x.index = pd.to_datetime(x.index).tz_localize(None)
            x.index.name = "date"
            x.to_csv(_p(t))
    for _c, a, _k in UNIVERSE:
        x = pd.read_csv(_p(a), index_col=0, parse_dates=True)
        print(f"  {a}: {len(x)} days {x.index[0].date()} -> {x.index[-1].date()}")


def load_real():
    A = {}
    for c, a, k in UNIVERSE:
        if not os.path.exists(_p(a)):
            sys.exit("  run --fetch first")
        A[a] = dict(cls=c, P=ftx.clean(pd.read_csv(_p(a), index_col=0, parse_dates=True)), cost=k)
    return A


def run_one(a, cmult=1.0, rnd=None):
    P = a["P"]
    sig = np.log(P["close"]).diff().rolling(30).std().shift(1) * SCALE
    prev = P["close"].shift(1)
    ok = np.isfinite(sig) & (sig > 0) & np.isfinite(prev)
    lvl = prev * (1 + sig)
    hit = ok & (P["open"] < lvl) & (P["high"] > lvl)
    gross = P["close"] / lvl - 1
    if rnd is not None:
        pick = rnd.choice(np.flatnonzero(ok.to_numpy()), size=int(hit.sum()), replace=False)
        hit = pd.Series(False, P.index)
        hit.iloc[pick] = True
        gross = P["close"] / P["open"] - 1
    c = (2 * a["cost"] + SLIP) / 1e4 * cmult
    x = pd.Series(np.where(hit, 0.01 / sig * (gross - c), 0.0), P.index)
    x = x[ok.idxmax():] if ok.any() else x.iloc[:0]
    return x, gross[hit]


def book(A, classes, keys=None, seed=None, **kw):
    cs, G = [], []
    for i, c in enumerate(classes):
        xs = []
        for j, (name, a) in enumerate(A.items()):
            if a["cls"] != c or (keys and name not in keys):
                continue
            x, g = run_one(a, rnd=(np.random.default_rng(1000 * seed + 37 * i + j) if seed is not None else None), **kw)
            if len(x):
                xs.append(x)
                G.append(g)
        if xs:
            cs.append(ftx.combine(xs))
    x = ftx.combine(cs)
    g = pd.concat(G) if G else pd.Series(dtype=float)
    lo, hi = UNSEEN[0], SEEN[1]
    return x[(x.index >= lo) & (x.index < hi)], g[(g.index >= lo) & (g.index < hi)]


def nwin(g, w):
    return int(((g.index >= w[0]) & (g.index < w[1])).sum())


def show(name, x0, g, quiet=False):
    if len(g) < 30:
        if not quiet:
            print(f"  {name:<17}| too few trades ({len(g)})")
        return None
    x, lev = ftx.to_vol(x0)
    extra = (f"{nwin(g, UNSEEN):5d}/{nwin(g, SEEN):5d}  {g.mean()*1e4:+6.1f} ({rb.tot_t(g):+.1f})"
             f"  {(g > 0).mean()*100:3.0f}%  {lev:4.1f}x")
    if quiet:
        d = dict(s0=ss.sh_d(ss.w(x, WINS[0])), s1=ss.sh_d(ss.w(x, WINS[1])), sw=ss.sh_d(x),
                 blend=ss.blend_d(x)[0])
    else:
        d = ss.line(name, x, WINS, extra)
    d["x"] = x
    return d


def judge(A, name, classes, quiet, n_random):
    x0, g = book(A, classes)
    d = show(name + ("" if quiet else " (judged)"), x0, g, quiet)
    if d is None:
        return dict(ok=False, sw=np.nan, p=np.nan, eff=False)
    s2 = ss.sh_d(book(A, classes, cmult=2.0)[0])
    null = np.array([ss.sh_d(book(A, classes, seed=k)[0]) for k in range(n_random)])
    p = float((null >= d["sw"]).mean())
    ok = bool(nwin(g, UNSEEN) >= 100 and nwin(g, SEEN) >= 100 and d["s0"] >= 0.5 and d["s1"] >= 0.7
              and d["blend"] > ss.CHIM_SH and s2 > 0 and p <= 0.05)
    gu = g[g.index < UNSEEN[1]]
    eff = bool(len(gu) > 30 and gu.mean() * 1e4 > 4 and rb.tot_t(gu) >= 2.0)
    return dict(ok=ok, sw=d["sw"], p=p, s2=s2, x=d["x"], g=g, gu=gu, eff=eff, null=null)


def report(A, quiet=False, n_random=N_RANDOM):
    present = [c for c in CLASSES if any(a["cls"] == c for a in A.values())]
    non = [c for c in present if c in NONSTOCK]
    if not quiet:
        print(ss.HDR.replace("early", "unseen").replace("recent", "seen  ")
              + "trades  u/s  bp/trade before cost (t, daily totals)  win%  leverage")
    res = {"BOOK": judge(A, "BOOK", present, quiet, n_random), "NONSTOCK": judge(A, "NONSTOCK", non, quiet, n_random)}
    if quiet:
        return res
    for c in present:
        show("  " + c, *book(A, [c]))
    show("  one RANDOM book", *book(A, present, seed=0))
    print()
    for k in JUDGED:
        r = res[k]
        if "x" not in r:
            continue
        x, g = r["x"], r["g"]
        x5 = x[x.index >= "2021-11-01"]
        g5 = g[g.index >= "2021-11-01"]
        print(f"  {k:<9} 2x costs {r['s2']:+.2f} | luck: random median {np.median(r['null']):+.2f}, 95th"
              f" {np.quantile(r['null'], 0.95):+.2f}, real {r['sw']:+.2f}, share at or above {r['p']:.3f} | last five years:"
              f" Sharpe {ss.sh_d(x5):+.2f}, {g5.mean()*1e4:+.1f} bp x {len(g5)} | unseen: {r['gu'].mean()*1e4:+.1f} bp,"
              f" t {rb.tot_t(r['gu']):+.1f} -> effect {'CONFIRMED' if r['eff'] else 'not confirmed'}")
    print("\n  per asset, before costs:   unseen (to 2012-06)        seen (2012-07 on)        last five years")
    for name, a in A.items():
        _x, g = run_one(a)
        g = g[g.index >= UNSEEN[0]]
        u, s, f = g[g.index < UNSEEN[1]], g[g.index >= SEEN[0]], g[g.index >= "2021-11-01"]
        fmt = lambda v: f"{len(v):5d} {v.mean()*1e4:+7.1f} ({v.mean()/v.std()*np.sqrt(len(v)):+.1f})" if len(v) > 5 else "    0     n/a       "  # noqa: E731
        print(f"    {name:<5} {a['cls'][:8]:<9} {fmt(u)}      {fmt(s)}      {fmt(f)}")
    print("\n  by decade-ish, % a year at 10% vol / bp before costs:")
    for lo, hi in (("2000", "2004"), ("2004", "2008"), ("2008", "2012-07"), ("2012-07", "2017"), ("2017", "2021-11"), ("2021-11", "2027")):
        out = []
        for k in JUDGED:
            x, g = res[k]["x"], res[k]["g"]
            xs, gs = x[(x.index >= lo) & (x.index < hi)], g[(g.index >= lo) & (g.index < hi)]
            out.append(f"{k} {ss.ann_d(xs)*100:+6.1f}% / {gs.mean()*1e4:+5.1f} bp ({len(gs)})")
        print(f"    {lo} -> {hi}:  " + "   ".join(out))
    print("\n  pass = >= 100 trades per window AND Sharpe >= 0.5 (2000-01 -> 2012-06) AND >= 0.7 (2012-07 -> 2026-11) AND"
          " blend with CHIMERA > 1.42 AND whole Sharpe > 0 at 2x costs AND luck share <= 0.05")
    print("  VERDICT: " + " | ".join(f"{k} {'PASS' if res[k]['ok'] else 'FAIL'}" for k in JUDGED))
    return res


def counts(A):
    print("  COUNTS ONLY, no returns.")
    for name, a in A.items():
        x, g = run_one(a)
        g = g[g.index >= UNSEEN[0]]
        print(f"  {name:<5} {a['cls']:<9} from {x.index[0].date()}  fills unseen {nwin(g, UNSEEN):4d}  seen {nwin(g, SEEN):4d}")


def fake(seed, k_cont=0.0, drift=0.0):
    """four fake assets in two classes from range_break_crypto's generator (the first step over the
    ceiling lands exactly on it; same volatility estimate as the rule). Two generated histories
    are chained per asset to cover 1998 -> 2026 on business days."""
    A = {}
    for i, cls in enumerate(("METALS", "US_INDEX")):
        F1 = rb.fake(seed * 10 + i, k_cont=k_cont, drift=drift)
        F2 = rb.fake(seed * 10 + i + 5, k_cont=k_cont, drift=drift)
        for j, k in enumerate(F1):
            P1, P2 = F1[k]["P"], F2[k]["P"]
            P = pd.concat([P1, P2 * (P1["close"].iloc[-1] / P2["open"].iloc[0])], ignore_index=True)
            P.index = pd.bdate_range(end="2026-11-13", periods=len(P))
            A[f"{cls[:2]}{j}"] = dict(cls=cls, P=P, cost=1)
    return A


def smoke():
    def v(r):
        return " | ".join(f"{k} {'PASS' if r[k]['ok'] else 'fail'} ({r[k]['sw']:+.2f}, luck {r[k]['p']:.2f})" for k in JUDGED)
    print("===== SMOKE 1: NOISE (both should FAIL)")
    report(fake(5), n_random=60)
    print("\n===== SMOKE 2: BULL MARKET, no continuation (both should FAIL)")
    print("  " + v(report(fake(5, drift=0.0006), quiet=True, n_random=60)))
    print("\n===== SMOKE 3: PLANTED continuation (both should PASS)")
    print("  " + v(report(fake(5, k_cont=0.25), quiet=True, n_random=60)))
    print("\n===== SMOKE 4: false-pass count, 5 noise + 5 bull histories x 2 rows")
    fp = 0
    for s in range(70, 75):
        for dr in (0.0, 0.0006):
            r = report(fake(s, drift=dr), quiet=True, n_random=40)
            fp += sum(r[k]["ok"] for k in JUDGED)
    print(f"  false passes: {fp} of 20")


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
        A = load_real()
        return counts(A) if a.counts else report(A)
    ap.print_help()


if __name__ == "__main__":
    main()
