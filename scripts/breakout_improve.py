#!/usr/bin/env python3
"""
breakout_improve.py -- can the breakout ride be made STEADIER and SAFER?
Blake's goal: about 17% a year with a worst drop near 10%.

Base rule (unchanged): 10 most-traded coins, buy a 20-day closing high, sell a
10-day closing low, 10 equal slots, long only, 0.10% a side.

SIX CHANGES, each with a reason, all fixed before running (no tuning):
  1 vol_size    each position is sized by how wild the coin is: slot x
                min(1, 60% / the coin's last-30-day yearly swing), set when the
                trade opens. Bitcoin gets about a full slot, a memecoin a part.
                (Targets the -30% memecoin trades.)
  2 btc_trend   new buys only while Bitcoin closes above its own 200-day
                average. (Targets falling years like 2022.)
  3 book_vol    the whole book is scaled each day by min(1, 15% / its own
                last-30-day yearly swing). (Hold less when it is wild.)
  4 ensemble    the average of six breakout settings (10/5, 15/8, 20/10, 30/15,
                40/20, 55/20) instead of one. (Targets the "only one setting
                works" weakness.)
  5 top5        only the 5 most-traded coins, 5 equal slots. (Deeper markets,
                fewer freshly hyped coins.)
  6 safe        1 + 2 + 3 + 4 together.

TWO PERIODS: DESIGN 2021-11-01 .. 2026-10-31 (already seen; the changes were
chosen after looking at it) and CHECK 2018-01-01 .. 2020-12-31 (only ever run
with the base rule and the six settings above).

HOW A CHANGE IS JUDGED (pre-stated; prereg/BREAKOUT_IMPROVE_PREREG.md):
  Holding less always shrinks drops, so size-free measures are used:
    Sharpe, and "return per unit of worst drop" (average yearly profit / worst
    drop, both as plain sums so that size cancels out).
  IMPROVES = in BOTH periods: Sharpe at least 0.10 above the base rule AND
             return-per-drop above the base rule.
  GOAL MET = in BOTH periods: sized so the worst drop is 10% (never borrowing:
             total invested stays at or under 100%) it earns 17% a year or more.

    python3.10 scripts/breakout_improve.py --run | tee logs/breakout_improve.txt
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import combo_binance as cb
import majors_screen as mj
import majors_confirm as mc

OUT = os.path.join(cb.ROOT, "out")
RESULT = os.path.join(OUT, "breakout_improve.json")
SETTINGS = ((10, 5), (15, 8), (20, 10), (30, 15), (40, 20), (55, 20))
VOL_POS, VOL_BOOK, BTC_AVG = 0.60, 0.15, 200
NAMES = ["base", "vol_size", "btc_trend", "book_vol", "ensemble", "top5", "safe"]


def day_to_hour(x, T):
    """A value known at each day's close -> every hour of that day (the daily
    rows only read it at the day's last hour)."""
    h = np.repeat(np.asarray(x), 24)[:T]
    return np.r_[h, np.zeros(T - len(h), dtype=h.dtype)]


def book(P, cfg, vol_size=False, btc_trend=False, ensemble=False, book_vol=False):
    """Hourly profit and invested share of one variant."""
    C, E = P["C"], P["E"]
    N, T = C.shape
    cost, top = cfg["cost_side"], cfg["top"]
    S = pd.Series
    ok = np.ones(T, bool)
    if btc_trend:
        b = S(C[P["syms"].index("BTCUSDT")][23::24])
        ok = day_to_hour((b > b.rolling(BTC_AVG, min_periods=100).mean()).to_numpy(), T)
    g, x = np.zeros(T), np.zeros(T)
    with np.errstate(invalid="ignore", divide="ignore"):
        for i in range(N):
            c = C[i]
            r = np.zeros(T)
            r[1:] = np.nan_to_num(c[1:] / c[:-1] - 1)
            el = E[i] & ok
            ps = [mj.positions(c, el, dict(cfg, brk_in=a, brk_out=b))["breakout"] for a, b in (SETTINGS if ensemble else ((cfg["brk_in"], cfg["brk_out"]),))]
            if vol_size:
                cd = S(c[23::24])
                swing = (cd.pct_change().rolling(30, min_periods=15).std() * np.sqrt(365)).to_numpy()
                w_day = np.nan_to_num(np.minimum(1.0, VOL_POS / swing), nan=0.5)
                w_hour = day_to_hour(w_day, T)
                sized = []
                for p in ps:
                    edge = (p > 0) & (np.r_[0.0, p[:-1]] == 0)
                    at = np.maximum.accumulate(np.where(edge, np.arange(T), -1))
                    sized.append(np.where(p > 0, w_hour[np.maximum(at, 0)], 0.0))   # size fixed when the trade opens
                ps = sized
            p = np.mean(ps, axis=0)
            eff = np.r_[0.0, p[:-1]]
            held = np.r_[0.0, eff[:-1]]
            g += (held * r - cost * np.abs(eff - held)) / top
            x += held / top
    if book_vol:
        n = T // 24
        d = pd.Series(g[:n * 24].reshape(-1, 24).sum(1))
        swing = (d.rolling(30, min_periods=15).std() * np.sqrt(365)).shift(1)      # through yesterday
        s = np.nan_to_num(np.minimum(1.0, VOL_BOOK / swing).to_numpy(), nan=1.0)
        s_h = day_to_hour(s, T)
        g = s_h * g - cost * np.abs(np.r_[0.0, np.diff(s_h)]) * x
        x = s_h * x
    return g, x


def measures(g, x, lo, hi, btc):
    s = mj.stats(g, lo, hi)
    n = (hi - lo) // 24
    d = g[lo:hi][:n * 24].reshape(-1, 24).sum(1)
    eq = np.cumprod(1 + d)
    under = eq < np.maximum.accumulate(eq)
    run = longest = 0
    for u in under:
        run = run + 1 if u else 0
        longest = max(longest, run)
    # size-free "return per unit of worst drop": plain sums, so doubling the size doubles both
    run_sum = np.cumsum(d)
    drop_sum = float((run_sum - np.maximum.accumulate(run_sum)).min())
    per_drop = float(d.mean() * 365 / abs(drop_sum)) if drop_sum < 0 else 0.0
    # largest size with a 10% worst drop, never borrowing (total invested <= 100%)
    kmax = 1.0 / max(float(x[lo:hi].max()), 1e-9)
    ks = np.linspace(0.02, kmax, 300)
    dd = np.array([(np.cumprod(1 + k * d) / np.maximum.accumulate(np.cumprod(1 + k * d)) - 1).min() for k in ks])
    fit = ks[dd >= -0.10]
    k = float(fit.max()) if len(fit) else float(ks[0])
    at10 = float(np.prod(1 + k * d) ** (365 / len(d)) - 1)
    m = lambda v: pd.Series(v[lo:hi][:n * 24].reshape(-1, 24).sum(1)).groupby(np.arange(n) // 30).apply(lambda q: (1 + q).prod() - 1)
    return dict(ann=s["ann"], sharpe=s["sharpe"], worst=s["worst"], per_drop=per_drop,
                under_days=int(longest), invested=float(x[lo:hi].mean()), size10=k, at10=at10,
                corr_btc=float(m(g).corr(m(btc))))


def run_period(P, cfg, P5, lo, hi):
    c = P["C"][P["syms"].index("BTCUSDT")]
    btc = np.zeros(len(c))
    btc[1:] = np.nan_to_num(c[1:] / c[:-1] - 1)
    v = {"base": book(P, cfg), "vol_size": book(P, cfg, vol_size=True), "btc_trend": book(P, cfg, btc_trend=True),
         "book_vol": book(P, cfg, book_vol=True), "ensemble": book(P, cfg, ensemble=True),
         "top5": book(P5, dict(cfg, top=5)),
         "safe": book(P, cfg, vol_size=True, btc_trend=True, ensemble=True, book_vol=True)}
    assert np.allclose(v["base"][0], mj.run_rows(P["C"], P["E"], cfg)[0]["breakout"]), "base does not reproduce the registered row"
    return {k: measures(g, x, lo, hi, btc) for k, (g, x) in v.items()}


def report(res):
    for label, R in res.items():
        print(f"\n{label}")
        print("variant      a year  Sharpe  worst  return/drop  longest under water  invested  moves with Bitcoin  | sized to a 10% worst drop")
        for n in NAMES:
            m = R[n]
            print(f"{n:11s} {100 * m['ann']:+6.1f}%  {m['sharpe']:+5.2f}  {100 * m['worst']:4.0f}%  {m['per_drop']:9.2f}  {m['under_days']:12d} days  "
                  f"{100 * m['invested']:6.0f}%  {m['corr_btc']:+14.2f}      | size {100 * m['size10']:3.0f}% -> {100 * m['at10']:+5.1f}% a year")
    keys = list(res)
    print("\nVERDICT (must hold in BOTH periods)")
    out = {}
    for n in NAMES[1:]:
        imp = all(res[k][n]["sharpe"] >= res[k]["base"]["sharpe"] + 0.10 and res[k][n]["per_drop"] > res[k]["base"]["per_drop"] for k in keys)
        goal = all(res[k][n]["at10"] >= 0.17 for k in keys)
        out[n] = dict(improves=bool(imp), goal=bool(goal))
        print(f"  {n:11s} improves on the base rule: {'YES' if imp else 'no '}   meets the 17% / 10% goal: {'YES' if goal else 'no'}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    if not a.run:
        sys.exit(__doc__)
    if os.path.exists(RESULT) and not a.force:
        sys.exit("already run once (out/breakout_improve.json).")
    res = {}
    cfg = mj.CFG
    syms, load = cb.cache()
    res["DESIGN 2021-11 .. 2026-10 (already seen)"] = run_period(
        mj.prepare(syms, load, cfg), cfg, mj.prepare(syms, load, dict(cfg, top=5)),
        cb.hour_of("2021-11-01") - cfg["h_first"], cfg["h_end"] - cfg["h_first"])
    cfg = mc.CFG
    syms, load = mc.early_cache()
    load, _ = mc.bridge(syms, load, cfg)
    res["CHECK 2018-01 .. 2020-12"] = run_period(
        mj.prepare(syms, load, cfg), cfg, mj.prepare(syms, load, dict(cfg, top=5)),
        cfg["h_judge"] - cfg["h_first"], cfg["h_hold"] - cfg["h_first"])
    verdict = report(res)
    os.makedirs(OUT, exist_ok=True)
    json.dump(dict(results=res, verdict=verdict), open(RESULT, "w"), indent=1)


if __name__ == "__main__":
    main()
