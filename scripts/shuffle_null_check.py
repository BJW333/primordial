#!/usr/bin/env python3
"""
shuffle_null_check.py -- POST-HOC DIAGNOSTIC, written 2026-11-16 AFTER the
MAJORS and MAJORS_CONFIRM verdicts (both failed only on the luck test). It
changes no verdict. Question: was the luck test built right?

The registered shuffle re-deals each coin's hourly moves after dividing by its
trailing volatility, then multiplies back by the real volatility path. If big
falls happen when volatility is high (they do in crypto), that can hand the
shuffled world MORE upward drift than the real one, which would make the test
too hard for any long-only rule. Check: does plain HOLD score the same in the
shuffled world as in the real one?

Two shuffles are compared, for HOLD and for the breakout row:
  vol  = the registered one (majors_screen.shuffled)
  day  = fixed here before running: each coin's 24 hourly moves of a UTC day
         stay together; whole days are re-dealt in one common random order.
         Every coin keeps exactly its own set of daily moves (same drift, same
         big days); only their ORDER changes -- which is the breakout's claim.

    python3.10 scripts/shuffle_null_check.py --period early|late --kind vol|day --n 100
"""
import argparse, json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import combo_binance as cb
import majors_screen as mj
import majors_confirm as mc


def shuffled_days(C, rng):
    N, T = C.shape
    key = rng.random(T // 24 + 1)
    out = np.full_like(C, np.nan)
    for i in range(N):
        live = np.flatnonzero(np.isfinite(C[i]))
        if len(live) < 100:
            continue
        a, b = live[0], live[-1] + 1
        x = C[i, a:b]
        r = np.r_[0.0, x[1:] / x[:-1] - 1]
        d0, d1 = -(-a // 24), b // 24                      # whole UTC days inside the coin's life
        if d1 - d0 >= 2:
            blocks = r[d0 * 24 - a:d1 * 24 - a].reshape(-1, 24)
            r[d0 * 24 - a:d1 * 24 - a] = blocks[np.argsort(key[d0:d1], kind="stable")].ravel()
        out[i, a:b] = x[0] * np.cumprod(1 + r)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--period", required=True)
    ap.add_argument("--kind", required=True)
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--budget", type=int, default=140)
    a = ap.parse_args()
    if a.period == "early":
        cfg = mc.CFG
        syms, load = mc.early_cache()
        load, _ = mc.bridge(syms, load, cfg)
    else:
        cfg = mj.CFG
        syms, load = cb.cache()
    P = mj.prepare(syms, load, cfg)
    lo, hi = cfg["h_judge"] - cfg["h_first"], cfg["h_hold"] - cfg["h_first"]
    path = os.path.join(cb.ROOT, "out", f"null_check_{a.period}_{a.kind}.json")
    rows = json.load(open(path)) if os.path.exists(path) else []
    pnl, _, hold, _ = mj.run_rows(P["C"], P["E"], cfg)
    real = dict(hold=mj.stats(hold, lo, hi), breakout=mj.stats(pnl["breakout"], lo, hi))
    t0 = time.time()
    while len(rows) < a.n and time.time() - t0 < a.budget:
        rng = np.random.default_rng([11, len(rows)])
        Cs = mj.shuffled(P["C"], cfg, rng) if a.kind == "vol" else shuffled_days(P["C"], rng)
        ps, _, hs, _ = mj.run_rows(Cs, P["E"], cfg)
        h, b = mj.stats(hs, lo, hi), mj.stats(ps["breakout"], lo, hi)
        rows.append([h["sharpe"], h["ann"], b["sharpe"], b["ann"]])
        json.dump(rows, open(path, "w"))
    R = np.array(rows)
    print(f"{a.period} / {a.kind} shuffle: {len(R)} of {a.n} runs")
    print(f"  HOLD      real Sharpe {real['hold']['sharpe']:+.2f} ({100 * real['hold']['ann']:+.1f}% a year)   "
          f"shuffled typical {np.median(R[:, 0]):+.2f} ({100 * np.median(R[:, 1]):+.1f}% a year)")
    print(f"  BREAKOUT  real Sharpe {real['breakout']['sharpe']:+.2f}   shuffled typical {np.median(R[:, 2]):+.2f}, "
          f"95% mark {np.quantile(R[:, 2], 0.95):+.2f}, runs at or above real: {int((R[:, 2] >= real['breakout']['sharpe']).sum())} "
          f"-> p {(1 + (R[:, 2] >= real['breakout']['sharpe']).sum()) / (1 + len(R)):.3f}")


if __name__ == "__main__":
    main()
