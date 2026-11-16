"""
pivot2.py -- two follow-ups to pivot_screen.py. PRE-REGISTERED 2026-11-16, before either was run.
No tuning after results.

===== TEST A: WEEKLY_BREAK (python3.10 scripts/archive/pivot2.py weekly) ==========================
Blake, 18:54 ET: "huh what about this idea" -- the one side row of pivot_screen.py whose numbers
cleared the bar (Sharpe 1.00 / 0.77, blend 1.59). It was one of seven side rows on data it was found
on, so it is re-tested here ONLY on data that run never touched. Rule unchanged (pivot_screen.weekly_run):
  last week's P = (H+L+C)/3, R1 = 2P - L. If the week opens under R1, buy the first break above it
  (at R1, or at the open if a later day gaps over it); sell at the week's last close. Long only,
  sized 1% / weekly volatility.
Two unseen grounds, both judged:
  OLD    the same 18 funds and stocks, from each one's first day to 2012-06 (pivot_screen began 2012-07).
  FRESH  41 other funds and stocks in 7 classes, 2012-07 -> now, 2 bp a side (stocks 1):
         sectors XLE XLF XLK XLV XLU XLP XLI XLB XLY | countries EWJ EWG EWU EWA EWC EWT EWY INDA |
         bonds IEF SHY LQD HYG TIP EMB | commodities DBA DBC UNG CPER PPLT CORN |
         currencies FXE FXY FXB FXA UUP | property VNQ | stocks MSFT JPM XOM JNJ WMT
PASS = both:
  FRESH: >= 100 trades; Sharpe >= 0.5 (2012-07 -> 2021-10) and >= 0.7 (2021-11 -> end); blend with
         CHIMERA > 1.42; Sharpe > 0 at double costs; Sharpe above HOLD (the same book simply held);
         Sharpe above 95% of 200 RANDOM books (same number of trades, random entry days, same exit).
  OLD:   Sharpe >= 0.5; above HOLD; above 95% of 200 RANDOM books.
It is a weekly breakout, i.e. trend following, which has failed here before; and it only buys.

===== TEST B: WALL_PIVOT (python3.10 scripts/archive/pivot2.py wall) ==============================
Blake, 18:54 ET: "taking our iv wall idea but combining it with price pivots".
Both halves failed alone today (FLOOR_TOUCH_X: +0.8 bp; pivot S1: -1.0 bp). The question is whether
the level holds when the two AGREE. Dealer "walls" from option positions are still untested (no
option-chain history); the wall here is the edge of the option-implied daily range.
  floor = yesterday's close x (1 - yesterday's volatility index / 100 / sqrt(252)); S1 = classic pivot.
  CONFLUENCE day: floor and S1 are within 0.2 of the day's expected move of each other.
  Trade (JUDGED): the day opens above both; a resting buy at the midpoint of the two fills if the low
  goes under it; sold at the close. Long only, sized 1% / expected move, FLOOR_TOUCH_X's costs.
  Same 20 assets in 7 classes, 2012-07 -> 2026-11-13 (crypto from 2021).
PASS (all): >= 100 trades; Sharpe >= 0.5 (2012-07 -> 2021-10) and >= 0.7 (2021-11 -> end); blend with
  CHIMERA > 1.42; Sharpe > 0 at double costs. Control RANDOM (random days, bought at the open) must fail.
KILL-ONLY: these bars were already used for both parent ideas, so a PASS would still owe a test on
  unseen data. Info rows: the floor on non-confluence days; the same at the top (ceiling + R1),
  as a short and as a break.

    python3.10 scripts/archive/pivot2.py --smoke
    python3.10 scripts/archive/pivot2.py fetch
    python3.10 scripts/archive/pivot2.py weekly | tee logs/archive/pivot2_weekly.txt
    python3.10 scripts/archive/pivot2.py wall   | tee logs/archive/pivot2_wall.txt
"""
import argparse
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
import floor_touch_x as fx_  # noqa: E402
import pivot_screen as pv  # noqa: E402

DIR = os.path.join(ROOT, "data", "pivot_x")
WINS, SPLIT, N_RANDOM, TOL = fx_.WINS, "2012-07-01", 200, 0.2
OLD = [(c, a, k) for c, a, _, k in fx_.UNIVERSE if c != "CRYPTO"] + [("US_INDEX", "SPY", 1)]
FRESH = ([("SECTOR", t, 2) for t in "XLE XLF XLK XLV XLU XLP XLI XLB XLY".split()]
         + [("COUNTRY", t, 2) for t in "EWJ EWG EWU EWA EWC EWT EWY INDA".split()]
         + [("BOND", t, 2) for t in "IEF SHY LQD HYG TIP EMB".split()]
         + [("COMMOD", t, 2) for t in "DBA DBC UNG CPER PPLT CORN".split()]
         + [("FX", t, 2) for t in "FXE FXY FXB FXA UUP".split()]
         + [("PROPERTY", "VNQ", 2)]
         + [("STOCK", t, 1) for t in "MSFT JPM XOM JNJ WMT".split()])


# ------------------------------------------------------------------ shared
def fetch():
    import yfinance as yf
    os.makedirs(DIR, exist_ok=True)
    for _, t, _ in OLD + FRESH:
        p = os.path.join(DIR, t + ".csv")
        if os.path.exists(p):
            continue
        d = yf.download(t, start="1993-01-01", end="2026-11-14", auto_adjust=True, progress=False)
        if isinstance(d.columns, pd.MultiIndex):
            d.columns = d.columns.get_level_values(0)
        d = d[["Open", "High", "Low", "Close"]].dropna()
        d.columns = ["open", "high", "low", "close"]
        d.index.name = "date"
        d.to_csv(p)
        print(f"  {t}: {len(d)} days from {d.index[0].date()}")


def load(univ, lo=None, hi=None):
    A = {}
    for c, t, k in univ:
        p = os.path.join(DIR, t + ".csv")
        if not os.path.exists(p):
            sys.exit(f"  missing {p}: run `fetch` first")
        P = fx_.clean(pd.read_csv(p, index_col=0, parse_dates=True))
        P = P[(P.index >= (lo or "1900")) & (P.index < (hi or "2100"))]
        if len(P) > 300:
            A[t] = dict(cls=c, P=P, cost=k, ann=252)
    return A


def bookit(A, series):
    """series: {asset: daily Series}. Equal weight inside a class, then across classes."""
    cls = sorted({a["cls"] for a in A.values()})
    M = pd.concat({t: fx_.bday(s) for t, s in series.items() if len(s)}, axis=1).sort_index()
    for t in M.columns:                                  # NaN outside the asset's own life, 0 inside
        a, b = series[t].index[0], series[t].index[-1]
        col = M[t].fillna(0.0)
        col[(M.index < a) | (M.index > b)] = np.nan
        M[t] = col
    C = pd.concat([M[[t for t in M.columns if A[t]["cls"] == c]].mean(axis=1) for c in cls], axis=1)
    return C.mean(axis=1).dropna()


def scale(x):
    sd = x.std() * np.sqrt(252)
    return x * (0.10 / sd) if sd > 0 else x


# ------------------------------------------------------------------ A: weekly break
def hold_run(a):
    P = a["P"]
    v = P["close"].pct_change().rolling(20, min_periods=15).std().shift(1)
    return (0.01 / v * P["close"].pct_change()).dropna()


def random_books(A, counts, n=N_RANDOM, seed=5):
    """n random books: per asset the same number of trades, random entry day, held to that week's end."""
    rng = np.random.default_rng(seed)
    prep = {}
    for t, a in A.items():
        P = a["P"]
        wk = P.index.to_period("W-FRI")
        last = pd.Series(np.arange(len(P)), P.index).groupby(wk).transform("max").values
        v = (P["close"].pct_change().rolling(20, min_periods=15).std().shift(1) * np.sqrt(5)).values
        ok = np.flatnonzero(np.isfinite(v) & (v > 0))
        prep[t] = (P, last, v, ok)
    out = []
    for _ in range(n):
        S = {}
        for t, (P, last, v, ok) in prep.items():
            k = min(counts.get(t, 0), len(ok))
            x = np.zeros(len(P))
            if k:
                i = rng.choice(ok, size=k, replace=False)
                r = P["close"].values[last[i]] / P["open"].values[i] - 1
                np.add.at(x, last[i], 0.01 / v[i] * (r - 2 * A[t]["cost"] / 1e4))
            S[t] = pd.Series(x, P.index).iloc[25:]
        out.append(ss.sh_d(bookit(A, S)))
    return np.array(out)


def weekly_ground(name, A, fresh):
    R = {t: pv.weekly_run(a, name="R1") for t, a in A.items()}
    R2 = {t: pv.weekly_run(a, name="R1", cmult=2.0) for t, a in A.items()}
    x, x2 = bookit(A, {t: r["x"] for t, r in R.items()}), bookit(A, {t: r["x"] for t, r in R2.items()})
    h = bookit(A, {t: hold_run(a) for t, a in A.items()})
    g = pd.concat([r["g"] for r in R.values()])
    rs = random_books(A, {t: len(r["g"]) for t, r in R.items()})
    bp, t_, win = pv.stat(g)
    sx, sh_, p95 = ss.sh_d(x), ss.sh_d(h.reindex(x.index)), np.percentile(rs, 95)
    print(f"\n  ===== {name}: {len(A)} assets, {x.index[0].date()} -> {x.index[-1].date()}, {len(g):,} trades,"
          f" {bp:+.1f} bp before costs (t {t_:+.1f}), win {win:.0f}%")
    xs = scale(x)
    print(f"  WEEKLY_BREAK: Sharpe {sx:.2f} ({ss.ann_d(xs)*100:+.1f}% a year at 10% vol, worst {ss.dd(xs)*100:.0f}%)"
          f" | at double costs {ss.sh_d(x2):+.2f} | HOLD the same book {sh_:.2f} | RANDOM books: median {np.median(rs):.2f},"
          f" 95th pct {p95:.2f}, beaten {(sx > rs).mean()*100:.0f}%")
    ok = bool(len(g) >= 100 and sx > sh_ and sx > p95)
    if fresh:
        s0, s1 = ss.sh_d(ss.w(x, WINS[0])), ss.sh_d(ss.w(x, WINS[1]))
        b, c, bad = ss.blend_d(xs)
        print(f"  2012-07 -> 2021-10 Sharpe {s0:.2f} (need 0.5) | 2021-11 -> end {s1:.2f} (need 0.7) | blend with CHIMERA"
              f" {b:.2f} (need > 1.42), corr {c:+.2f}, {bad*100:+.1f}% in its bad months")
        ok = bool(ok and s0 >= 0.5 and s1 >= 0.7 and b > ss.CHIM_SH and ss.sh_d(x2) > 0)
    else:
        ok = bool(ok and sx >= 0.5)
    yrs = sorted(set(xs.index.year))
    print("  by year, % at 10% vol: " + ", ".join(f"{y} {((1 + xs[xs.index.year == y]).prod() - 1)*100:+.0f}" for y in yrs))
    cls = sorted({a["cls"] for a in A.values()})
    print("  by class, bp before costs: " + ", ".join(
        f"{c} {pv.stat(pd.concat([R[t]['g'] for t in A if A[t]['cls'] == c]))[0]:+.0f}" for c in cls))
    print(f"  {name}: {'PASS' if ok else 'FAIL'}")
    return ok


def weekly():
    a = weekly_ground("OLD (same funds, before 2012-07)", load(OLD, hi=SPLIT), fresh=False)
    b = weekly_ground("FRESH (41 other funds, 2012-07 on)", load(FRESH, lo="2012-01-01"), fresh=True)
    print("\n  pass = BOTH grounds (see the rules at the top of the script)")
    print(f"  VERDICT: WEEKLY_BREAK {'PASS -> next: paper version / futures confirmation' if (a and b) else 'FAIL -> closed'}")


# ------------------------------------------------------------------ B: wall + pivot
def wall_run(a, rule="CONF_FLOOR", cmult=1.0, rnd=None):
    P = a["P"]
    sig = a["vol"].reindex(P.index).shift(1) / 100 / np.sqrt(a["ann"])
    prev = P["close"].shift(1)
    L = pv.levels(P)
    ok = np.isfinite(sig) & (sig > 0) & np.isfinite(prev) & np.isfinite(L["P"])
    floor, ceil = prev * (1 - sig), prev * (1 + sig)
    near_lo = (L["S1"] - floor).abs() <= TOL * sig * prev
    near_hi = (L["R1"] - ceil).abs() <= TOL * sig * prev
    if rule == "CONF_FLOOR":
        z = (L["S1"] + floor) / 2
        hit = ok & near_lo & (P["open"] > np.maximum(L["S1"], floor)) & (P["low"] < z)
        gross = P["close"] / z - 1
    elif rule == "ALONE_FLOOR":
        hit = ok & ~near_lo & (P["open"] > floor) & (P["low"] < floor)
        gross = P["close"] / floor - 1
    else:                                               # CONF_CEIL_BREAK (long) / CONF_CEIL_SHORT
        z = (L["R1"] + ceil) / 2
        hit = ok & near_hi & (P["open"] < np.minimum(L["R1"], ceil)) & (P["high"] > z)
        gross = (P["close"] / z - 1) * (1 if rule == "CONF_CEIL_BREAK" else -1)
    if rnd is not None:
        pick = rnd.choice(np.flatnonzero(ok.to_numpy()), size=int(hit.sum()), replace=False)
        hit = pd.Series(False, P.index)
        hit.iloc[pick] = True
        gross = P["close"] / P["open"] - 1
    x = pd.Series(np.where(hit, 0.01 / sig * (gross - 2 * a["cost"] / 1e4 * cmult), 0.0), P.index)
    return dict(x=x[ok.idxmax():] if ok.any() else x.iloc[:0], g=gross[hit])


def wall(A=None):
    if A is None:
        A = fx_.load_real(with_spy=True)
        A["SPY"]["cls"] = "US_INDEX"
    print(ss.HDR + "trades  bp before costs (t)  win  Sharpe at 2x costs")
    J = pv.row(A, "WALL_PIVOT judged", wall_run, rule="CONF_FLOOR")
    C = pv.row(A, "ctl RANDOM", wall_run, rule="CONF_FLOOR", rnd_seed=31)
    pv.row(A, "info floor alone", wall_run, rule="ALONE_FLOOR")
    pv.row(A, "info top: short", wall_run, rule="CONF_CEIL_SHORT")
    pv.row(A, "info top: break", wall_run, rule="CONF_CEIL_BREAK")
    print("  by class, bp before costs (t): " + ", ".join(
        "{} {:+.1f} ({:+.1f})".format(c, *pv.stat(pv.book(A, wall_run, classes=[c], rule="CONF_FLOOR")[1])[:2])
        for c in pv.CLASSES))
    print("\n  pass = WALL_PIVOT: >= 100 trades AND Sharpe >= 0.5 (2012-07 -> 2021-10) AND >= 0.7 (2021-11 -> end) AND blend"
          " with CHIMERA > 1.42 AND Sharpe > 0 at double costs")
    print(f"  VERDICT: WALL_PIVOT {'PASS (kill-only ground: owes a test on unseen data)' if J.get('ok') else 'FAIL -> closed'}"
          f" | control RANDOM {'PASSED (bad!)' if C.get('ok') else 'fails (good)'}")


# ------------------------------------------------------------------ smoke
def fake_wall(seed, k):
    rng = np.random.default_rng(seed)
    days = pd.bdate_range("2012-01-03", "2026-11-13")
    A = {}
    for c, a, _, cost in fx_.UNIVERSE:
        sig = 0.012 * rng.uniform(0.7, 1.6)
        px, prev, rows = 100.0, None, []
        for _d in days:
            o = px * np.exp(rng.normal(0, sig * 0.35))
            path = o * np.exp(np.cumsum(rng.normal(-0.02 * k / 120, sig * 0.9 / np.sqrt(120), 120)))
            if prev is not None:
                p = sum(prev) / 3
                s1, fl = 2 * p - prev[0], prev[2] * (1 - sig)
                z = (s1 + fl) / 2
                if abs(s1 - fl) <= TOL * sig * prev[2] and o > max(s1, fl):
                    t = np.flatnonzero(path < z)
                    if len(t):
                        path[t[0]:] *= z / path[t[0]] * 0.99999
                        path[t[0] + 1:] *= np.exp(k)
            h, l, cl = max(o, path.max()), min(o, path.min()), path[-1]
            rows.append((o, h, l, cl))
            prev, px = (h, l, cl), cl
        P = pd.DataFrame(rows, index=days, columns=["open", "high", "low", "close"])
        A[a] = dict(cls=c, P=P, cost=cost, ann=252, vol=pd.Series(sig * np.sqrt(252) * 100, days))
    return A


def fake_weekly(seed, k):
    rng = np.random.default_rng(seed)
    days = pd.bdate_range("2012-01-03", "2026-11-13")
    wk = days.to_period("W-FRI")
    A = {}
    for c, t, cost in FRESH[:14]:
        sig = 0.012 * rng.uniform(0.7, 1.6)
        px, rows, lastw, cur, r1, armed, boost = 100.0, [], None, [], np.nan, False, False
        for d, w_ in zip(days, wk):
            if w_ != lastw:
                if cur:
                    hh, ll, cc = max(x[1] for x in cur), min(x[2] for x in cur), cur[-1][3]
                    r1 = 2 * (hh + ll + cc) / 3 - ll
                cur, lastw, boost, armed = [], w_, False, None
            o = px * np.exp(rng.normal(0, sig * 0.35))
            if armed is None:
                armed = bool(np.isfinite(r1) and o < r1)
            path = o * np.exp(np.cumsum(rng.normal((k if boost else 0.0) / 60, sig * 0.9 / np.sqrt(60), 60)))
            if armed and not boost:
                tt = np.flatnonzero(path > r1)
                if len(tt):
                    path[tt[0]:] *= r1 / path[tt[0]] * 1.00001
                    path[tt[0] + 1:] *= np.exp(k)
                    boost = True
            bar = (o, max(o, path.max()), min(o, path.min()), path[-1])
            rows.append(bar)
            cur.append(bar)
            px = path[-1]
        A[t] = dict(cls=c, P=pd.DataFrame(rows, index=days, columns=["open", "high", "low", "close"]), cost=cost, ann=252)
    return A


def smoke():
    global N_RANDOM
    N_RANDOM = 40
    for label, k in (("NOISE (should FAIL)", 0.0), ("PLANTED (should PASS)", 0.002)):
        print(f"\n===== SMOKE A weekly break, {label}")
        weekly_ground("FAKE", fake_weekly(3, k), fresh=True)
        print(f"\n===== SMOKE B wall + pivot, {label}")
        wall(fake_wall(4, k * 1.5))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", default="weekly", choices=["weekly", "wall", "fetch"])
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    if a.smoke:
        return smoke()
    {"weekly": weekly, "wall": wall, "fetch": fetch}[a.cmd]()


if __name__ == "__main__":
    main()
