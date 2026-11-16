#!/usr/bin/env python3
"""
breakout_report.py -- the breakout ride, examined on the PAST FIVE YEARS
(2021-11-01 .. 2026-10-31), at Blake's direction (2026-11-16, 16:51 ET).

The rule is NOT changed: majors_screen.py's "breakout" row (10 most-traded coins,
buy a 20-day closing high, sell a 10-day closing low, 10 equal slots, long only,
0.10% a side, decisions at closes traded one hour later).

Five years = four already seen (2021-11 .. 2025-10) + the HELD-BACK YEAR
(2025-11-01 .. 2026-10-31), which this opens for the first and only time.

    --verdict   the held-back year, judged by the bar written in MAJORS before
                anything was run:  Sharpe >= 0.7  AND  profit > HOLD's profit
                scaled to the same average amount invested.  Then the five-year
                headline and the year-by-year table.
    --detail    description only (no pass/fail): trades, drawdowns, months,
                costs, neighbouring settings, time-shift luck test, monthly
                series. Run AFTER --verdict.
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
import shuffle_null_check as sn

OUT = os.path.join(cb.ROOT, "out")
VERDICT = os.path.join(OUT, "breakout_5y_verdict.json")
DETAIL = os.path.join(OUT, "breakout_5y_detail.json")
CFG = mj.CFG
H5 = cb.hour_of("2021-11-01") - CFG["h_first"]          # five-year window start
HH = CFG["h_hold"] - CFG["h_first"]                      # held-back year start
HE = CFG["h_end"] - CFG["h_first"]                       # end of data


def book(C, E, cfg, cost=None, late=0, row="breakout"):
    """Hourly profit of the row, its invested share, HOLD, and per-coin pieces."""
    cost = cfg["cost_side"] if cost is None else cost
    N, T = C.shape
    g, x, hold, hx, parts = np.zeros(T), np.zeros(T), np.zeros(T), np.zeros(T), []
    with np.errstate(invalid="ignore", divide="ignore"):
        for i in range(N):
            c = C[i]
            r = np.zeros(T)
            r[1:] = np.nan_to_num(c[1:] / c[:-1] - 1)
            p = mj.positions(c, E[i], cfg)[row]
            if late:
                p = np.r_[np.zeros(late), p[:-late]]
            eff = np.r_[0.0, p[:-1]]
            held = np.r_[0.0, eff[:-1]]
            gi = held * r - cost * np.abs(eff - held)
            g += gi / cfg["top"]
            x += held / cfg["top"]
            h = np.r_[0.0, 0.0, (E[i] & np.isfinite(c)).astype(float)[:-2]]
            hold += (h * r - cost * np.abs(np.r_[0.0, np.diff(h)])) / cfg["top"]
            hx += h / cfg["top"]
            parts.append((held, r, gi))
    return g, x, hold, hx, parts


def days_of(lo, hi):
    return pd.to_datetime(((CFG["h_first"] + lo) // 24 + np.arange((hi - lo) // 24)) * 86400, unit="s")


def daily(g, lo, hi):
    return pd.Series(g[lo:hi][:(hi - lo) // 24 * 24].reshape(-1, 24).sum(1), days_of(lo, hi))


def line(name, g, lo, hi):
    s = mj.stats(g, lo, hi)
    return f"{name:22s} {100 * s['ann']:+7.1f}% a year   Sharpe {s['sharpe']:+5.2f}   worst drop {100 * s['worst']:4.0f}%   total {100 * s['total']:+8.1f}%"


def btc_hold(P):
    c = P["C"][P["syms"].index("BTCUSDT")]
    r = np.zeros(len(c))
    r[1:] = np.nan_to_num(c[1:] / c[:-1] - 1)
    return r


def verdict(P):
    g, x, hold, hx, _ = book(P["C"], P["E"], CFG)
    chk = mj.run_rows(P["C"], P["E"], CFG)[0]["breakout"]
    assert np.allclose(g, chk), "report code does not reproduce the registered row"
    btc = btc_hold(P)
    s, h = mj.stats(g, HH, HE), mj.stats(hold, HH, HE)
    ratio = float(x[HH:HE].mean() / max(hx[HH:HE].mean(), 1e-9))
    legs = {"Sharpe >= 0.7": s["sharpe"] >= 0.7, "beats HOLD at the same size": s["total"] > ratio * h["total"]}
    print("HELD-BACK YEAR 2025-11-01 .. 2026-10-31 (first and only look)")
    print("  " + line("BREAKOUT", g, HH, HE))
    print("  " + line("HOLD (top-10 coins)", hold, HH, HE))
    print("  " + line("Bitcoin, just held", btc, HH, HE))
    print(f"  breakout invested {100 * ratio:.0f}% of what HOLD has invested; HOLD at that size made {100 * ratio * h['total']:+.1f}%")
    for k, v in legs.items():
        print(f"  [{'yes' if v else 'NO '}] {k}")
    passed = bool(all(legs.values()))
    print("  HELD-BACK YEAR: " + ("PASS" if passed else "FAIL"))
    print("\nFIVE YEARS 2021-11-01 .. 2026-10-31")
    for name, series in (("BREAKOUT", g), ("HOLD (top-10 coins)", hold), ("Bitcoin, just held", btc)):
        print("  " + line(name, series, H5, HE))
    print(f"  breakout's average invested share: {100 * x[H5:HE].mean():.0f}% of capital (HOLD: {100 * hx[H5:HE].mean():.0f}%)")
    d = pd.DataFrame({"b": daily(g, H5, HE), "h": daily(hold, H5, HE), "t": daily(btc, H5, HE)})
    print("\n  year        breakout     HOLD   Bitcoin")
    yr = {}
    for y, k in d.groupby(d.index.year):
        v = (1 + k).prod() - 1
        yr[int(y)] = [float(v.b), float(v.h), float(v.t)]
        print(f"  {y}{' (Nov-Dec)' if y == 2021 else ' (Jan-Oct)' if y == 2026 else '          '} {100 * v.b:+7.1f}% {100 * v.h:+7.1f}% {100 * v.t:+7.1f}%")
    json.dump(dict(passed=passed, legs={k: bool(v) for k, v in legs.items()}, holdout=s, holdout_hold=h,
                   ratio=ratio, five=mj.stats(g, H5, HE), five_hold=mj.stats(hold, H5, HE),
                   five_btc=mj.stats(btc, H5, HE), years=yr), open(VERDICT, "w"), indent=1)


def detail(P):
    if not os.path.exists(VERDICT):
        sys.exit("run --verdict first.")
    g, x, hold, hx, parts = book(P["C"], P["E"], CFG)
    btc = btc_hold(P)
    res = {}
    # ---- trades
    T = []
    for i, (held, r, gi) in enumerate(parts):
        on = np.flatnonzero(np.diff(np.r_[0, held[H5:HE], 0]))
        for a, b in zip(on[::2], on[1::2]):
            seg = slice(H5 + a, H5 + b)
            T.append((P["syms"][i], a, b - a, float(np.prod(1 + r[seg]) * (1 - CFG["cost_side"]) ** 2 - 1)))
    t = pd.DataFrame(T, columns=["coin", "start", "hours", "ret"])
    w, l = t[t.ret > 0], t[t.ret <= 0]
    res["trades"] = dict(n=len(t), win=float(len(w) / len(t)), avg_win=float(w.ret.mean()), avg_loss=float(l.ret.mean()),
                         med_days=float(t.hours.median() / 24), med_win_days=float(w.hours.median() / 24),
                         med_loss_days=float(l.hours.median() / 24), best=float(t.ret.max()), worst=float(t.ret.min()),
                         coins=int(t.coin.nunique()), per_year=float(len(t) / 5))
    top = t.sort_values("ret", ascending=False)
    res["trades"]["top10_share"] = float(top.ret.head(10).sum() / t.ret.sum())
    res["trades"]["without_top10_avg"] = float(top.ret.iloc[10:].mean())
    print("TRADES (five years)")
    print(f"  {len(t)} trades in {t.coin.nunique()} coins, about {len(t) / 5:.0f} a year; {100 * len(w) / len(t):.0f}% made money")
    print(f"  average winner {100 * w.ret.mean():+.1f}% (held {w.hours.median() / 24:.0f} days, typical); "
          f"average loser {100 * l.ret.mean():+.1f}% (held {l.hours.median() / 24:.0f} days)")
    print(f"  best trade {100 * t.ret.max():+.0f}%, worst {100 * t.ret.min():+.0f}%; the 10 best trades are "
          f"{100 * res['trades']['top10_share']:.0f}% of the sum of all trade returns; average of the rest {100 * res['trades']['without_top10_avg']:+.2f}%")
    by = t.groupby("coin").ret.agg(["sum", "count"]).sort_values("sum")
    res["coins"] = dict(best=by.tail(5)[::-1].reset_index().values.tolist(), worst=by.head(5).reset_index().values.tolist())
    print("  best coins (sum of trade returns): " + ", ".join(f"{c} {100 * s:+.0f}% ({int(n)})" for c, s, n in res["coins"]["best"]))
    print("  worst coins: " + ", ".join(f"{c} {100 * s:+.0f}% ({int(n)})" for c, s, n in res["coins"]["worst"]))
    print("  examples of the best trades: " + "; ".join(
        f"{c} {days_of(H5, HE)[a // 24]:%Y-%m-%d} {h / 24:.0f}d {100 * rr:+.0f}%" for c, a, h, rr in top.head(4).values))
    # ---- drawdowns, months
    d = daily(g, H5, HE)
    eq = (1 + d).cumprod()
    dd = eq / eq.cummax() - 1
    eps, cur = [], None
    for day, v in dd.items():
        if v < 0 and cur is None:
            cur = [day, day, v]
        elif v < 0 and v < cur[2]:
            cur[1], cur[2] = day, v
        elif v == 0 and cur is not None:
            eps.append((cur[0], cur[1], day, cur[2]))
            cur = None
    if cur is not None:
        eps.append((cur[0], cur[1], None, cur[2]))
    eps.sort(key=lambda e: e[3])
    res["drawdowns"] = [[f"{a:%Y-%m-%d}", f"{b:%Y-%m-%d}", f"{c:%Y-%m-%d}" if c is not None else None, float(v)] for a, b, c, v in eps[:4]]
    print("\nWORST DROPS")
    for a, b, c, v in eps[:4]:
        print(f"  {100 * v:.0f}%: from {a:%Y-%m-%d}, low on {b:%Y-%m-%d}, " + (f"back to even {c:%Y-%m-%d} ({(c - a).days} days)" if c is not None else "not yet recovered at the end of the data"))
    m = (1 + d).resample("ME").prod() - 1
    res["months"] = dict(n=len(m), up=float((m > 0).mean()), flat=float((m.abs() < 1e-9).mean()), best=float(m.max()), worst=float(m.min()))
    print(f"\nMONTHS: {len(m)}; {100 * (m > 0).mean():.0f}% up; best {100 * m.max():+.0f}%, worst {100 * m.min():+.0f}%; "
          f"time with nothing held: {100 * (x[H5:HE] == 0).mean():.0f}% of hours")
    # ---- costs
    print("\nCOSTS (five years): " + "   ".join(
        f"{100 * c:.2f}% a side -> {100 * mj.stats(book(P['C'], P['E'], CFG, cost=c)[0], H5, HE)['ann']:+.1f}% a year"
        for c in (0.0, 0.001, 0.002, 0.0035, 0.005)))
    # ---- neighbouring settings (the rule stays 20 / 10; this only shows whether it is a lucky setting)
    print("\nNEIGHBOURING SETTINGS (description only; five years / held-back year)")
    res["neighbours"] = {}
    for a, b in ((10, 5), (15, 8), (20, 10), (30, 15), (40, 20), (55, 20)):
        gg = book(P["C"], P["E"], dict(CFG, brk_in=a, brk_out=b))[0]
        s5, s1 = mj.stats(gg, H5, HE), mj.stats(gg, HH, HE)
        res["neighbours"][f"{a}/{b}"] = [s5["ann"], s5["sharpe"], s5["worst"], s1["total"]]
        print(f"  buy {a}-day high, sell {b}-day low: {100 * s5['ann']:+6.1f}% a year, Sharpe {s5['sharpe']:+.2f}, worst {100 * s5['worst']:.0f}%   | held-back year {100 * s1['total']:+.1f}%")
    gg = book(P["C"], P["E"], CFG, late=23)[0]
    s5 = mj.stats(gg, H5, HE)
    res["late_day"] = [s5["ann"], s5["sharpe"], s5["worst"]]
    print(f"  same rule, every order a full day late: {100 * s5['ann']:+6.1f}% a year, Sharpe {s5['sharpe']:+.2f}, worst {100 * s5['worst']:.0f}%")
    for name in ("above_avg",):
        s5 = mj.stats(book(P["C"], P["E"], CFG, row=name)[0], H5, HE)
        print(f"  the other trend row from MAJORS (above its 50-day average): {100 * s5['ann']:+6.1f}% a year, Sharpe {s5['sharpe']:+.2f}, worst {100 * s5['worst']:.0f}%")
    # ---- luck (time-shift test, post-hoc tool from shuffle_null_check.py)
    for name, lo in (("five years", H5), ("held-back year", HH)):
        real, null = sn.shift_test(P, lo, HE, CFG, 200, guard_days=60)
        null = np.array(null)
        p = (1 + int((null >= real).sum())) / (1 + len(null))
        res["luck_" + name] = [real, float(np.median(null)), float(np.quantile(null, 0.95)), p]
        print(f"\nLUCK, time-shift test, {name}: real Sharpe {real:+.2f}; shifted runs {np.median(null):+.2f} typical, "
              f"{np.quantile(null, 0.95):+.2f} at the 95% mark; chance of this by luck {p:.3f}")
    # ---- monthly series for a chart, and correlation with Bitcoin
    mm = pd.DataFrame({"b": m, "h": (1 + daily(hold, H5, HE)).resample("ME").prod() - 1,
                       "t": (1 + daily(btc, H5, HE)).resample("ME").prod() - 1})
    res["monthly"] = dict(index=[f"{i:%Y-%m}" for i in mm.index], breakout=(1 + mm.b).cumprod().round(3).tolist(),
                          hold=(1 + mm.h).cumprod().round(3).tolist(), btc=(1 + mm.t).cumprod().round(3).tolist())
    res["corr_btc"] = float(mm.b.corr(mm.t))
    print(f"\nmonthly correlation with Bitcoin: {mm.b.corr(mm.t):+.2f}")
    print("EQUITY " + json.dumps(res["monthly"]))
    json.dump(res, open(DETAIL, "w"), indent=1, default=str)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verdict", action="store_true")
    ap.add_argument("--detail", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    syms, load = cb.cache()
    P = mj.prepare(syms, load, CFG)
    os.makedirs(OUT, exist_ok=True)
    if a.verdict:
        if os.path.exists(VERDICT) and not a.force:
            sys.exit("held-back year already opened (out/breakout_5y_verdict.json). One look only.")
        verdict(P)
    elif a.detail:
        detail(P)


if __name__ == "__main__":
    main()
