#!/usr/bin/env python3
"""
range_break_crypto.py -- RANGE_BREAK (alteration C of Blake's expected-range idea, 2026-11-16):
in Bitcoin and Ether, trade WITH a break of the top of the day's expected range, not against it.
PRE-REGISTERED 2026-11-16 (prereg/RANGE_BREAK_PREREG.md). No tuning after results.

Where it comes from: FLOOR_TOUCH_X (same day) showed that SHORTING the top of the option-implied
range lost 35 bp a trade in BTC and 41 bp in ETH before costs, 2021-03 -> 2026-10, on Binance.
The flip (buy that break) is therefore known to have made money on those years. This script asks
whether it also did on years that run never touched: 2017-01 -> 2021-03.

Rule BREAK (per coin, one trade a day at most, long only, flat by the end of the UTC day)
  range    one day's expected move = the standard deviation of the last 30 daily returns x 1.13
           (1.13 = how much option prices have run above actual movement on average since 2021;
            Deribit's option index does not exist before 2021-03, so actual movement stands in)
  ceiling  = yesterday's close x (1 + expected move); the day must open under it
  entry    a resting buy-stop at the ceiling: filled AT the ceiling on any day whose high is over it
  exit     sell at that day's close (midnight UTC)
  size     1% / the day's expected move
  costs    10 bp a side (20 bp a round trip); also judged at double
  BOOK     BTC and ETH, equal weight. Coinbase daily bars (UTC days).
PASS (all six):
  1  at least 100 trades in each window
  2  Sharpe >= 0.5 in the UNSEEN window 2017-01-01 -> 2021-03-24
  3  Sharpe >= 0.7 in the SEEN window 2021-03-25 -> 2026-10-31
  4  50/50 equal-risk monthly blend with CHIMERA > 1.42
  5  whole Sharpe > 0 at double costs
  6  luck test: whole Sharpe above 95% of 500 RANDOM books (per coin the same number of trades,
     random days, same sizing, bought at the open and sold at the close) -- "is it more than
     being long crypto on random days"
EFFECT (a second, weaker verdict, stated because the bar above needs roughly +50 bp a trade and
the seen years showed +35 to +41): the continuation is CONFIRMED on unseen years if the unseen
window's average trade before costs is above the 20 bp round trip with t >= 2 (daily totals).
An effect that is confirmed but fails PASS is real and too small to be a strategy at these costs.
GOAL FIT (reported with any pass; a pass that misses either is real but not a main-strategy
candidate): daily correlation with Bitcoin's own return <= 0.30; yearly return / worst drop >= 1.7.
Info rows, not judged: BTC and ETH alone; the same rule with Deribit's index as the range
(2021-03 on); costs of 35 bp a side (Coinbase retail tier); FADE (short the break).

Run (repo root):
    python3.10 scripts/range_break_crypto.py --fetch
    python3.10 scripts/range_break_crypto.py --smoke
    python3.10 scripts/range_break_crypto.py --counts
    python3.10 scripts/range_break_crypto.py --run | tee logs/range_break_crypto.txt
"""
import argparse
import os
import sys
import time
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "archive"))
import structural_screen as ss  # noqa: E402
import floor_touch_x as ftx  # noqa: E402  (bday, combine, to_vol)

DIR = os.path.join(ROOT, "data", "floor_x")
UNSEEN = ("2017-01-01", "2021-03-25")
SEEN = ("2021-03-25", "2026-11-01")
WINS = (UNSEEN, SEEN)
COINS = ("BTC", "ETH")
SCALE = 1.13
COST = 10.0
N_RANDOM = 500
CB = "https://api.exchange.coinbase.com/products/{s}-USD/candles"


def _p(name):
    return os.path.join(DIR, name + ".csv")


def fetch():
    import requests
    os.makedirs(DIR, exist_ok=True)
    for s in COINS:
        if os.path.exists(_p("CB_" + s)):
            continue
        rows, t0 = [], pd.Timestamp("2016-09-01")
        while t0 < pd.Timestamp("2026-11-01"):
            t1 = t0 + pd.Timedelta(days=299)
            r = requests.get(CB.format(s=s), params=dict(granularity=86400, start=t0.isoformat() + "Z",
                             end=t1.isoformat() + "Z"), headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
            r.raise_for_status()
            rows += r.json()
            t0 = t1 + pd.Timedelta(days=1)
            time.sleep(0.25)
        d = pd.DataFrame(rows, columns=["t", "low", "high", "open", "close", "vol"]).drop_duplicates("t")
        d.index = pd.to_datetime(d["t"], unit="s")
        d.index.name = "date"
        d = d.sort_index()[["open", "high", "low", "close"]]
        d = d[d.index < "2026-11-01"]
        d.to_csv(_p("CB_" + s))
        print(f"  {s}: {len(d)} days {d.index[0].date()} -> {d.index[-1].date()}")


def load_real():
    A = {}
    for s in COINS:
        if not os.path.exists(_p("CB_" + s)):
            sys.exit("  run --fetch first")
        P = ftx.clean(pd.read_csv(_p("CB_" + s), index_col=0, parse_dates=True))
        dv = pd.read_csv(_p("DVOL_" + s), index_col=0, parse_dates=True)["close"]
        A[s] = dict(P=P, dvol=dv)
    return A


def sigma(a, use_dvol=False):
    P = a["P"]
    if use_dvol:
        return a["dvol"].reindex(P.index).shift(1) / 100 / np.sqrt(365)
    r = np.log(P["close"]).diff()
    return r.rolling(30).std().shift(1) * SCALE


def coin_run(a, cost=COST, cmult=1.0, use_dvol=False, fade=False, rnd=None):
    """-> dict(x daily net return, g gross per trade by date)."""
    P = a["P"]
    sig = sigma(a, use_dvol)
    prev = P["close"].shift(1)
    ok = np.isfinite(sig) & (sig > 0) & np.isfinite(prev)
    lvl = prev * (1 + sig)
    hit = ok & (P["open"] < lvl) & (P["high"] > lvl)
    gross = (P["close"] / lvl - 1) * (-1.0 if fade else 1.0)
    if rnd is not None:
        pick = rnd.choice(np.flatnonzero(ok.to_numpy()), size=int(hit.sum()), replace=False)
        hit = pd.Series(False, P.index)
        hit.iloc[pick] = True
        gross = P["close"] / P["open"] - 1
    x = pd.Series(np.where(hit, 0.01 / sig * (gross - 2 * cost / 1e4 * cmult), 0.0), P.index)
    x = x[ok.idxmax():] if ok.any() else x.iloc[:0]
    return dict(x=x, g=gross[hit])


def book(A, coins=COINS, **kw):
    seed = kw.pop("seed", None)
    xs, G = [], []
    for i, c in enumerate(coins):
        r = coin_run(A[c], rnd=(np.random.default_rng(1000 * seed + i) if seed is not None else None), **kw)
        xs.append(ftx.bday(r["x"]))
        G.append(r["g"])
    x = ftx.combine(xs)
    g = pd.concat(G)
    lo, hi = UNSEEN[0], SEEN[1]
    return x[(x.index >= lo) & (x.index < hi)], g[(g.index >= lo) & (g.index < hi)]


def tot_t(g):
    if len(g) < 5:
        return np.nan
    s = g.groupby(g.index.normalize()).sum()
    return s.mean() / s.std() * np.sqrt(len(s))


def nwin(g, w):
    return int(((g.index >= w[0]) & (g.index < w[1])).sum())


def show(name, x0, g, quiet=False):
    x, lev = ftx.to_vol(x0)
    extra = (f"{nwin(g, UNSEEN):4d}/{nwin(g, SEEN):4d}  {g.mean()*1e4:+6.1f} ({tot_t(g):+.1f})"
             f"  {(g > 0).mean()*100:3.0f}%  {lev:4.1f}x")
    if quiet:
        d = dict(s0=ss.sh_d(ss.w(x, WINS[0])), s1=ss.sh_d(ss.w(x, WINS[1])), sw=ss.sh_d(x),
                 blend=ss.blend_d(x)[0])
    else:
        d = ss.line(name, x, WINS, extra)
    d["x"] = x
    return d


def luck(A, sw, n=N_RANDOM):
    """share of RANDOM books whose whole Sharpe is at or above the real one."""
    s = np.array([ss.sh_d(book(A, seed=k)[0]) for k in range(n)])
    return float((s >= sw).mean()), float(np.median(s)), float(np.quantile(s, 0.95))


def report(A, quiet=False, n_random=N_RANDOM, btc_ret=None):
    x0, g = book(A)
    if not quiet:
        print(ss.HDR.replace("early", "unseen").replace("recent", "seen  ")
              + "trades u/s  bp/trade before cost (t, daily totals)  win%  leverage")
    d = show("BREAK (judged)", x0, g, quiet)
    s2 = ss.sh_d(book(A, cmult=2.0)[0])
    p, med, q95 = luck(A, d["sw"], n_random)
    ok = bool(nwin(g, UNSEEN) >= 100 and nwin(g, SEEN) >= 100 and d["s0"] >= 0.5 and d["s1"] >= 0.7
              and d["blend"] > ss.CHIM_SH and s2 > 0 and p <= 0.05)
    if quiet:
        return dict(ok=ok, sw=d["sw"], p=p)
    for c in COINS:
        xc, gc = book(A, coins=(c,))
        show("  " + c + " alone", xc, gc)
    xd, gd = book(A, use_dvol=True)
    if len(gd) > 30:
        show("  option-index range", xd, gd)
    xr, gr = book(A, cost=35.0)
    show("  at 35 bp a side", xr, gr)
    xf, gf = book(A, fade=True)
    show("  FADE (short it)", xf, gf)
    xq, gq = book(A, seed=0)
    show("  one RANDOM book", xq, gq)
    x = d["x"]
    print(f"  whole Sharpe at 2x costs: {s2:+.2f}")
    print(f"  luck test, {n_random} RANDOM books: median whole Sharpe {med:+.2f}, 95th percentile {q95:+.2f};"
          f" real {d['sw']:+.2f}; share at or above real = {p:.3f}")
    ann, worst = ss.ann_d(x), ss.dd(x)
    if btc_ret is not None:
        j = pd.concat([x, ftx.bday(btc_ret)], axis=1).dropna()
        cb = j.iloc[:, 0].corr(j.iloc[:, 1])
        m = (1 + j).groupby(j.index.to_period("M")).prod() - 1
        cm = m.iloc[:, 0].corr(m.iloc[:, 1])
    else:
        cb = cm = np.nan
    print(f"  goal fit (at 10% vol): {ann*100:+.1f}% a year, worst drop {worst*100:.0f}%, ratio {ann/abs(worst):.2f}"
          f" (need 1.7); correlation with Bitcoin daily {cb:+.2f} / monthly {cm:+.2f} (need <= 0.30)")
    print("\n  by year, % at 10% vol:   BREAK")
    for y in sorted(set(x.index.year)):
        xs = x[x.index.year == y]
        print(f"    {y}                 {((1 + xs).prod() - 1) * 100:+8.1f}   trades {int((g.index.year == y).sum())}")
    fit = bool(np.isfinite(cb) and cb <= 0.30 and ann / abs(worst) >= 1.7)
    gu = g[(g.index >= UNSEEN[0]) & (g.index < UNSEEN[1])]
    eff = bool(gu.mean() * 1e4 > 2 * COST and tot_t(gu) >= 2.0)
    print(f"\n  EFFECT in the unseen window: {gu.mean()*1e4:+.1f} bp a trade before costs, t {tot_t(gu):+.1f},"
          f" {len(gu)} trades -> {'CONFIRMED' if eff else 'NOT confirmed'}"
          f" (needs more than the {2*COST:.0f} bp round trip and t >= 2)")
    print("\n  pass = >= 100 trades per window AND Sharpe >= 0.5 unseen AND >= 0.7 seen AND blend with CHIMERA"
          " > 1.42 AND whole Sharpe > 0 at 2x costs AND luck share <= 0.05")
    print(f"  VERDICT: BREAK {'PASS' if ok else 'FAIL'}" + (f" | goal fit: {'yes' if fit else 'NO'}" if ok else ""))
    return dict(ok=ok, sw=d["sw"], p=p)


def counts(A):
    print("  COUNTS ONLY, no returns.")
    for c in COINS:
        g = coin_run(A[c])["g"]
        g = g[(g.index >= UNSEEN[0]) & (g.index < SEEN[1])]
        yrs = pd.Series(g.index.year).value_counts().sort_index()
        print(f"  {c}: fills unseen {nwin(g, UNSEEN)}, seen {nwin(g, SEEN)}   "
              + " ".join(f"{y % 100:02d}:{n}" for y, n in yrs.items()))
        gd = coin_run(A[c], use_dvol=True)["g"]
        print(f"      with the option index as the range (2021-03 on): {nwin(gd, SEEN)} fills")


# ------------------------------------------------------------------ fake data
def fake(seed, k_cont=0.0, drift=0.0, n_steps=24):
    """two fake coins, daily bars from random-walk hourly steps. The first step over the ceiling is
    moved to sit exactly ON it (a real price crosses the level), so on pure noise a fill at the
    ceiling has zero expected profit. k_cont: after the crossing the rest of the day drifts up by
    k_cont x the day's expected move. drift: a steady daily up-drift (a bull market)."""
    rng = np.random.default_rng(seed)
    days = pd.date_range("2016-09-01", "2026-10-31")
    n = len(days)
    A = {}
    for c in COINS:
        lv = np.zeros(n)
        for t in range(1, n):
            lv[t] = 0.985 * lv[t - 1] + rng.normal(0, 0.06)
        s_true = 0.035 * np.exp(lv)
        O, H, L, C = (np.zeros(n) for _ in range(4))
        closes = [100.0]
        for d in range(n):
            px = closes[-1]
            r = rng.normal(drift / n_steps, s_true[d] / np.sqrt(n_steps), n_steps)
            path = np.concatenate([[px], px * np.cumprod(1 + r)])
            hi_extra = -np.inf
            if d > 31:
                est = np.std(np.diff(np.log(closes[-31:])), ddof=1) * SCALE   # same estimate as sigma()
                ceil = px * (1 + est)
                hit = np.flatnonzero(path[1:] > ceil)
                if len(hit):
                    j = int(hit[0]) + 1
                    path[j:] *= ceil / path[j]
                    hi_extra = ceil * (1 + 1e-9)
                    if k_cont and j < n_steps:
                        path[j + 1:] *= np.cumprod(np.full(n_steps - j, 1 + k_cont * est / (n_steps - j)))
            O[d], C[d], H[d], L[d] = path[0], path[-1], max(path.max(), hi_extra), path.min()
            closes.append(C[d])
        P = pd.DataFrame(dict(open=O, high=H, low=L, close=C), index=days)
        A[c] = dict(P=P, dvol=pd.Series(dtype=float))
    return A


def smoke():
    print("===== SMOKE 1: NOISE (should FAIL)")
    report(fake(3), n_random=100)
    print("\n===== SMOKE 2: BULL MARKET, no continuation (steady up-drift; should FAIL on the luck test)")
    report(fake(3, drift=0.0015), n_random=100)
    print("\n===== SMOKE 3: PLANTED continuation after the ceiling is crossed (should PASS)")
    report(fake(3, k_cont=0.25), n_random=100)
    print("\n===== SMOKE 4: false-pass count, 10 noise + 10 bull-market histories")
    fp = 0
    for s in range(50, 60):
        for dr in (0.0, 0.0015):
            r = report(fake(s, drift=dr), quiet=True, n_random=60)
            fp += r["ok"]
            print(f"    history {s} drift {dr}: {'PASS' if r['ok'] else 'fail'}  (Sharpe {r['sw']:+.2f}, luck {r['p']:.2f})")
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
    A = load_real() if (a.counts or a.run) else None
    if a.counts:
        return counts(A)
    if a.run:
        btc = A["BTC"]["P"]["close"].pct_change()
        return report(A, btc_ret=btc[(btc.index >= UNSEEN[0]) & (btc.index < SEEN[1])])
    ap.print_help()


if __name__ == "__main__":
    main()
