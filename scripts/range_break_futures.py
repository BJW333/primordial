#!/usr/bin/env python3
"""
range_break_futures.py -- RANGE_BREAK_FUT (2026-11-16): RANGE_BREAK's rule traded the way CME
Bitcoin and Ether futures would allow: futures fees, futures hours (shut Friday 5pm to Sunday
6pm New York, and 5-6pm each day). Blake, 18:30 ET: "ig we can test it with futures"; 18:38:
"test them".
PRE-REGISTERED 2026-11-16 (prereg/RANGE_BREAK_FUT_PREREG.md). No tuning after results.

What this is and is not: the SAME rule on the SAME two coins and the same years RANGE_BREAK
already used. It is NOT new evidence that the effect exists. It answers: what is left at
futures fees, with weekends gone, and with the cautious entry (buy after the breaking hour ends).

Prices: Binance spot hourly bars for BTC and ETH (on disk, 2017-08 on), cut into CME sessions
  (6pm -> 5pm New York, Monday-Friday trade dates). A futures price is spot plus a slowly moving
  premium, so same-session returns are the same to within a few bp. Yahoo's daily futures bars
  were tried first and dropped: it is unclear which hours their open, high and close cover
  (median gap between one close and the next open: 46 bp). They are shown as one info row.
Rule BREAK (per coin, one trade a session at most, long only, flat at the session close)
  expected move = standard deviation of the last 30 session returns x 1.13
  ceiling  = last session's close x (1 + expected move); the session must open under it
  break    the first hour whose high is over the ceiling
  entry    buy at the CLOSE of that hour (no trade if it is the session's last hour)
  exit     sell at the session's close (5pm New York)
  size     1% / expected move; BOOK = BTC and ETH, equal weight
  costs    5 bp a side (micro contracts: commission about 3 bp, spread about 2)
PASS (all six): >= 100 trades in each window; Sharpe >= 0.5 in 2017-11 -> 2021-10; >= 0.7 in
  2021-11 -> 2026-10; 50/50 equal-risk monthly blend with CHIMERA > 1.42; whole Sharpe > 0 at 2x
  costs; luck test: whole Sharpe above 95% of 500 RANDOM books (same number of trades per coin,
  random sessions, bought at the close of the real trades' hours, sold at the session close).
GOAL FIT, reported with any pass: daily correlation with Bitcoin <= 0.30; yearly return / worst
  drop >= 1.7.
Info rows, not judged: each coin alone; filled AT the ceiling (RANGE_BREAK's assumption); costs of
  2 and 10 bp a side; the same rule on all seven days (what weekends add); Yahoo futures bars.

Run (repo root):
    python3.10 scripts/range_break_futures.py --smoke
    python3.10 scripts/range_break_futures.py --counts
    python3.10 scripts/range_break_futures.py --run | tee logs/range_break_futures.txt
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
import fx_screen as fx  # noqa: E402
import structural_screen as ss  # noqa: E402
import floor_touch_x as ftx  # noqa: E402

EARLY = ("2017-11-01", fx.EARLY[1])
RECENT = (fx.RECENT[0], "2026-11-01")
WINS = (EARLY, RECENT)
COST, SCALE, N_RANDOM, NS = 5.0, 1.13, 500, 23
COINS = ("BTC", "ETH")


def load_hourly(sym):
    out = []
    for d in ("binance_1h_early", "binance_1h"):
        p = os.path.join(ROOT, "data", d, sym + "USDT.npz")
        if os.path.exists(p):
            z = np.load(p)
            out.append(pd.DataFrame(dict(o=z["o"], hi=z["hi"], c=z["c"]),
                                    index=pd.to_datetime(z["h"].astype("int64") * 3600, unit="s")))
    if not out:
        sys.exit(f"  no hourly data for {sym}")
    x = pd.concat(out).sort_index()
    return x[~x.index.duplicated()]


def sessions(H, weekends=False):
    """hourly bars (UTC) -> session x 23 matrices. A session runs 6pm -> 5pm New York and carries
    the date it ends on; the 5-6pm hour is dropped. weekends=True keeps Saturday / Sunday dates."""
    et = H.index.tz_localize("UTC").tz_convert("America/New_York")
    slot = (et.hour - 18) % 24
    date = (et + pd.Timedelta(hours=6)).tz_localize(None).normalize()
    keep = slot < NS
    if not weekends:
        keep &= date.dayofweek < 5
    H, slot, date = H[keep], slot[keep], date[keep]
    days = pd.DatetimeIndex(sorted(set(date)))
    di = pd.Series(np.arange(len(days)), index=days).reindex(date).to_numpy()
    M = {}
    for k in ("o", "hi", "c"):
        a = np.full((len(days), NS), np.nan)
        a[di, slot] = H[k].to_numpy()
        M[k] = a
    M["days"] = days
    return M


def trades(M):
    """-> (DataFrame of breaks, per-session arrays for the random books)."""
    full = np.isfinite(M["c"]).sum(axis=1) >= NS - 1
    # close = the last hour's close whenever that bar exists (an exchange outage earlier in the
    # session must not blank the close: one blank close would switch the rule off for 30 sessions)
    sc = pd.Series(M["c"][:, NS - 1], M["days"])
    sig = (np.log(sc.ffill()).diff().rolling(30, min_periods=25).std().shift(1) * SCALE).to_numpy()
    prev = sc.shift(1).to_numpy()
    scv = sc.to_numpy()
    ceil = prev * (1 + sig)
    ok = full & np.isfinite(ceil) & np.isfinite(scv) & (M["o"][:, 0] < ceil)
    over = M["hi"] > ceil[:, None]
    rows = []
    for d in np.flatnonzero(ok & over.any(axis=1)):
        j = int(np.argmax(over[d]))
        px = M["c"][d, j]
        late = scv[d] / px - 1 if (j <= NS - 2 and np.isfinite(px)) else np.nan
        rows.append((M["days"][d], j, late, scv[d] / ceil[d] - 1, 0.01 / sig[d]))
    T = pd.DataFrame(rows, columns=["date", "j", "g", "g_lvl", "w"])
    with np.errstate(invalid="ignore", divide="ignore"):
        R = scv[:, None] / M["c"] - 1
    return T, dict(ok=full & np.isfinite(sig) & np.isfinite(scv), R=R, sig=sig, days=M["days"])


def series(idx, dates, con):
    return pd.Series(np.asarray(con, float)).groupby(pd.DatetimeIndex(dates)).sum().reindex(idx).fillna(0.0)


def build(S, cost=COST, cmult=1.0, at_level=False, keys=None, seed=None, weekends=False):
    """S: {coin: session matrices}. -> (book series, gross per trade with dates)."""
    xs, G = [], []
    for i, k in enumerate(keys or list(S)):
        T, aux = trades(S[k])
        idx = aux["days"][aux["ok"].argmax():] if aux["ok"].any() else aux["days"][:0]
        if at_level:
            g, Tk = T.g_lvl, T
        else:
            Tk = T[np.isfinite(T.g)]
            g = Tk.g
        if seed is not None:
            rng = np.random.default_rng(1000 * seed + i)
            pool = np.flatnonzero(aux["ok"])
            d = rng.choice(pool, size=min(len(Tk), len(pool)), replace=False)
            js = rng.permutation(Tk.j.to_numpy())[:len(d)]
            g = pd.Series(np.nan_to_num(aux["R"][d, js]))
            dates, w = aux["days"][d], 0.01 / aux["sig"][d]
        else:
            dates, w = Tk.date, Tk.w.to_numpy()
        x = series(idx, dates, w * (np.asarray(g) - 2 * cost / 1e4 * cmult))
        xs.append(ftx.bday(x) if weekends else x)
        G.append(pd.Series(np.asarray(g), index=pd.DatetimeIndex(dates)))
    x = ftx.combine(xs)
    g = pd.concat(G)
    lo, hi = EARLY[0], RECENT[1]
    return x[(x.index >= lo) & (x.index < hi)], g[(g.index >= lo) & (g.index < hi)]


def nwin(g, w):
    return int(((g.index >= w[0]) & (g.index < w[1])).sum())


def tot_t(g):
    s = g.groupby(g.index.normalize()).sum()
    return s.mean() / s.std() * np.sqrt(len(s)) if len(s) > 5 and s.std() > 0 else np.nan


def show(name, x0, g, quiet=False):
    if len(g) < 30:
        if not quiet:
            print(f"  {name:<17}| too few trades ({len(g)})")
        return None
    x, lev = ftx.to_vol(x0)
    extra = (f"{nwin(g, EARLY):4d}/{nwin(g, RECENT):4d}  {g.mean()*1e4:+6.1f} ({tot_t(g):+.1f})"
             f"  {(g > 0).mean()*100:3.0f}%  {lev:4.1f}x")
    if quiet:
        d = dict(s0=ss.sh_d(ss.w(x, WINS[0])), s1=ss.sh_d(ss.w(x, WINS[1])), sw=ss.sh_d(x),
                 blend=ss.blend_d(x)[0])
    else:
        d = ss.line(name, x, WINS, extra)
    d["x"] = x
    return d


def report(H, quiet=False, n_random=N_RANDOM, yahoo=True):
    S = {k: sessions(h) for k, h in H.items()}
    x0, g = build(S)
    if not quiet:
        print(ss.HDR + "trades e/r  bp/trade before cost (t, daily totals)  win%  leverage")
    d = show("BREAK (judged)", x0, g, quiet)
    if d is None:
        return dict(ok=False, sw=np.nan, p=np.nan)
    s2 = ss.sh_d(build(S, cmult=2.0)[0])
    null = np.array([ss.sh_d(build(S, seed=k)[0]) for k in range(n_random)])
    p = float((null >= d["sw"]).mean())
    ok = bool(nwin(g, EARLY) >= 100 and nwin(g, RECENT) >= 100 and d["s0"] >= 0.5 and d["s1"] >= 0.7
              and d["blend"] > ss.CHIM_SH and s2 > 0 and p <= 0.05)
    if quiet:
        return dict(ok=ok, sw=d["sw"], p=p)
    for k in S:
        show("  " + k + " alone", *build(S, keys=[k]))
    show("  filled at the level", *build(S, at_level=True))
    show("  at 2 bp a side", *build(S, cost=2.0))
    show("  at 10 bp a side", *build(S, cost=10.0))
    S7 = {k: sessions(h, weekends=True) for k, h in H.items()}
    show("  all 7 days", *build(S7, weekends=True))
    show("  one RANDOM book", *build(S, seed=0))
    if yahoo:
        try:
            import range_break_crypto as rb
            rows = []
            for k in COINS:
                P = ftx.clean(pd.read_csv(os.path.join(ftx.DIR, "FUT_" + k + ".csv"), index_col=0, parse_dates=True))
                r = rb.coin_run(dict(P=P, dvol=pd.Series(dtype=float)), cost=COST)
                gy = r["g"][(r["g"].index >= EARLY[0]) & (r["g"].index < RECENT[1])]
                rows.append(f"{k} {len(gy)} trades {gy.mean()*1e4:+.1f} bp")
            print("    Yahoo futures daily bars, filled at the level (info, bar hours unclear): " + "; ".join(rows))
        except Exception as e:  # noqa: BLE001
            print(f"    Yahoo futures rows unavailable ({type(e).__name__})")
    x = d["x"]
    bsc = pd.Series(S["BTC"]["c"][:, NS - 1], S["BTC"]["days"]).pct_change()
    j = pd.concat([x, bsc], axis=1).dropna()
    cb = j.iloc[:, 0].corr(j.iloc[:, 1])
    ann, worst = ss.ann_d(x), ss.dd(x)
    xr = ss.w(x, RECENT)
    print(f"  whole Sharpe at 2x costs: {s2:+.2f}")
    print(f"  luck test, {n_random} RANDOM books: median whole Sharpe {np.median(null):+.2f}, 95th percentile"
          f" {np.quantile(null, 0.95):+.2f}; real {d['sw']:+.2f}; share at or above real = {p:.3f}")
    print(f"  goal fit (at 10% vol): {ann*100:+.1f}% a year, worst drop {worst*100:.0f}%, ratio {ann/abs(worst):.2f}"
          f" (need 1.7); correlation with Bitcoin {cb:+.2f} (need <= 0.30)")
    print(f"  recent window alone (2021-11 on): {ss.ann_d(xr)*100:+.1f}% a year, Sharpe {ss.sh_d(xr):+.2f}, worst drop"
          f" {ss.dd(xr)*100:.0f}%, {nwin(g, RECENT)} trades, {g[g.index >= RECENT[0]].mean()*1e4:+.1f} bp before costs")
    print("\n  by year, % at 10% vol:   BREAK   trades   bp before costs")
    for y in sorted(set(x.index.year)):
        xs, gy = x[x.index.year == y], g[g.index.year == y]
        print(f"    {y}                 {((1 + xs).prod() - 1) * 100:+8.1f}    {len(gy):4d}    {gy.mean()*1e4 if len(gy) else float('nan'):+7.1f}")
    fit = bool(cb <= 0.30 and ann / abs(worst) >= 1.7)
    print("\n  pass = >= 100 trades per window AND Sharpe >= 0.5 (2017-11 -> 2021-10) AND >= 0.7 (2021-11 -> 2026-10) AND"
          " blend with CHIMERA > 1.42 AND whole Sharpe > 0 at 2x costs AND luck share <= 0.05")
    print(f"  VERDICT: BREAK on futures hours and fees {'PASS' if ok else 'FAIL'}"
          + (f" | goal fit: {'yes' if fit else 'NO'}" if ok else ""))
    return dict(ok=ok, sw=d["sw"], p=p)


def counts(H):
    print("  COUNTS ONLY, no returns.")
    for k, h in H.items():
        M = sessions(h)
        T, aux = trades(M)
        T = T[(T.date >= EARLY[0]) & (T.date < RECENT[1])]
        late = T[np.isfinite(T.g)]
        g = pd.Series(1.0, index=pd.DatetimeIndex(late.date))
        print(f"  {k}: {len(M['days'])} sessions {M['days'][0].date()} -> {M['days'][-1].date()}; breaks {len(T)},"
              f" tradable (not in the last hour) {len(late)}: early {nwin(g, EARLY)}, recent {nwin(g, RECENT)}")
        print("      break hour of the session (0 = 6pm New York): "
              + " ".join(f"{a}:{b}" for a, b in late.j.value_counts().sort_index().items()))
        M7 = sessions(h, weekends=True)
        T7, _ = trades(M7)
        T7 = T7[(T7.date >= EARLY[0]) & (T7.date < RECENT[1])]
        print(f"      with weekends kept: {len(T7)} breaks")


def fake(seed, k_cont=0.0, drift=0.0):
    """two fake coins, hourly bars 2017-08 -> 2026-10, shared market move. k_cont: after each
    session's breaking hour (found on the noise version) the rest of that session drifts up by
    k_cont x the expected move. drift: a steady hourly up-drift (a bull market)."""
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2017-08-17", "2026-10-31 23:00", freq="h")
    n = len(idx)
    mkt = rng.normal(drift, 0.005, n)
    out = {}
    for k in COINS:
        r = mkt + rng.normal(0, 0.004, n)
        wig = np.abs(rng.normal(0, 0.0015, n))

        def bars(r):
            c = 100 * np.cumprod(1 + r)
            o = np.concatenate([[100.0], c[:-1]])
            return pd.DataFrame(dict(o=o, hi=np.maximum(o, c) * (1 + wig), c=c), index=idx)
        H = bars(r)
        if k_cont:
            M = sessions(H)
            T, aux = trades(M)
            et = idx.tz_localize("UTC").tz_convert("America/New_York")
            slot = (et.hour - 18) % 24
            date = (et + pd.Timedelta(hours=6)).tz_localize(None).normalize()
            pos = pd.Series(np.arange(n), index=pd.MultiIndex.from_arrays([date, slot]))
            pos = pos[~pos.index.duplicated()]
            sig = dict(zip(aux["days"], aux["sig"]))
            for _, t in T.iterrows():
                j = int(t.j)
                if j > NS - 2:
                    continue
                a, b = pos.get((t.date, j + 1)), pos.get((t.date, NS - 1))
                if a is None or b is None or b < a:
                    continue
                r[a:b + 1] += k_cont * sig[t.date] / (b - a + 1)
            H = bars(r)
        out[k] = H
    return out


def smoke():
    print("===== SMOKE 1: NOISE (should FAIL)")
    report(fake(3), n_random=100, yahoo=False)
    print("\n===== SMOKE 2: BULL MARKET, no continuation (should FAIL)")
    r = report(fake(3, drift=0.00006), quiet=True, n_random=100)
    print(f"  {'PASS' if r['ok'] else 'fail'} (Sharpe {r['sw']:+.2f}, luck {r['p']:.2f})")
    print("\n===== SMOKE 3: PLANTED continuation (should PASS)")
    r = report(fake(3, k_cont=0.25), quiet=True, n_random=100)
    print(f"  {'PASS' if r['ok'] else 'fail'} (Sharpe {r['sw']:+.2f}, luck {r['p']:.2f})")
    print("\n===== SMOKE 4: false-pass count, 8 noise + 8 bull histories")
    fp = 0
    for s in range(60, 68):
        for dr in (0.0, 0.00006):
            fp += report(fake(s, drift=dr), quiet=True, n_random=40)["ok"]
    print(f"  false passes: {fp} of 16")


def main():
    ap = argparse.ArgumentParser()
    for f in ("smoke", "counts", "run"):
        ap.add_argument("--" + f, action="store_true")
    a = ap.parse_args()
    if a.smoke:
        return smoke()
    if a.counts or a.run:
        H = {k: load_hourly(k) for k in COINS}
        return counts(H) if a.counts else report(H)
    ap.print_help()


if __name__ == "__main__":
    main()
