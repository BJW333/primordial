#!/usr/bin/env python3
"""
alone_touch.py -- ALONE_TOUCH, stage 1 (alteration A of Blake's expected-range idea, 2026-11-16):
buy a large stock at the bottom of its own expected range ONLY when the market is not falling
with it, sell at the close.
PRE-REGISTERED 2026-11-16 (prereg/ALONE_TOUCH_PREREG.md). No tuning after results.

Why: FLOOR_TOUCH_X showed (after its verdict) that fills on days when one asset hit its floor
alone averaged +33 bp and fills on days when 8 or more did averaged -31 bp. That count is only
known at the close. This script asks the tradable version: what the MARKET was doing at the
start of the hour in which the stock reached its floor.

Rule (per stock, one trade a day at most, long only, flat overnight)
  expected move = standard deviation of the stock's last 20 daily returns x 1.13 (no free option
                  index exists for 100 stocks; actual movement stands in, same scaling as
                  range_break_crypto)
  floor   = yesterday's close x (1 - expected move); the day must open above it
  fill    a resting buy at the floor: filled AT the floor in the first hourly bar whose low is
          under it; sold at that day's close
  market  z = SPY's move from yesterday's close to the START of that hour, divided by SPY's own
          expected move (same definition). Known before the fill.
            ALONE  z > -0.25   (market flat or up while the stock is down a full expected move)
            MID    -0.5 < z <= -0.25
            CROWD  z <= -0.5   (market falling too)
  size    1% / the stock's expected move; each stock is one slot of the book (1 / number of stocks)
  costs   2 bp a side
  Universe: about 100 of the largest US stocks (the S&P 100 as it stands today) + SPY.
  Data: Yahoo hourly bars, regular hours, about the last 730 trading days (all Yahoo gives).
STAGE 1 VERDICT for ALONE (kill-only; the sample is under three years, so the house windows
cannot be applied). PASS only if all five hold:
  1  at least 300 trades
  2  average trade after the 4 bp round trip > 0 with t >= 2 (t on each day's TOTAL)
  3  average trade after costs > 0 in both halves of the sample
  4  luck test: book Sharpe above 95% of 500 books that keep the same number of fills chosen at
     random from ALL fills ("does the market filter beat picking fills blindly")
  5  book Sharpe > 0 at double costs
EFFECT (second, weaker verdict): the split is REAL if ALONE minus CROWD (average trade before
  costs) is positive with t >= 2, standard error from resampling whole days 1,000 times.
A pass owes the full test: minute bars for the same stocks, 2016 on, point-in-time membership,
house pass bar. A fail closes it.
Info rows, not judged: ALL, MID, CROWD, ALONE minus SPY's move from the end of the fill hour
  to the close (is it just the market?), ALONE split into fills in the first hour and later.

Run (repo root):
    python3.10 scripts/alone_touch.py --fetch
    python3.10 scripts/alone_touch.py --smoke
    python3.10 scripts/alone_touch.py --counts
    python3.10 scripts/alone_touch.py --run | tee logs/alone_touch.txt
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

DIR = os.path.join(ROOT, "data", "floor_x", "h1")
END = "2026-11-14"
SCALE, LOOK, COST, TGT = 1.13, 20, 2.0, 0.10
NSLOT = 7
N_RANDOM, N_BOOT = 500, 1000
STOCKS = """AAPL ABBV ABT ACN ADBE AIG AMD AMGN AMT AMZN AVGO AXP BA BAC BK BKNG BLK BMY BRK-B C CAT
CHTR CL CMCSA COF COP COST CRM CSCO CVS CVX DE DHR DIS DUK EMR FDX GD GE GILD GM GOOG GS HD HON IBM
INTC INTU ISRG JNJ JPM KO LIN LLY LMT LOW MA MCD MDLZ MDT MET META MMM MO MRK MS MSFT NEE NFLX NKE
NOW NVDA ORCL PEP PFE PG PLTR PM PYPL QCOM RTX SBUX SCHW SO SPG T TGT TMO TMUS TSLA TXN UNH UNP UPS
USB V VZ WFC WMT XOM""".split()


def _p(t):
    return os.path.join(DIR, t + ".csv")


def fetch():
    import yfinance as yf
    os.makedirs(DIR, exist_ok=True)
    need = [t for t in STOCKS + ["SPY"] if not os.path.exists(_p(t))]
    for i in range(0, len(need), 25):
        chunk = need[i:i + 25]
        d = yf.download(chunk, period="730d", interval="1h", auto_adjust=False, progress=False,
                        group_by="ticker")
        for t in chunk:
            try:
                x = d[t][["Open", "High", "Low", "Close"]].dropna()
            except KeyError:
                print(f"  {t}: MISSING")
                continue
            x.columns = ["open", "high", "low", "close"]
            x.index = pd.to_datetime(x.index).tz_localize(None)
            x.index.name = "time"
            x = x[x.index < END]
            if len(x) < 3000:
                print(f"  {t}: too short ({len(x)} bars), skipped")
                continue
            x.to_csv(_p(t))
    have = [t for t in STOCKS + ["SPY"] if os.path.exists(_p(t))]
    x = pd.read_csv(_p("SPY"), index_col=0, parse_dates=True)
    print(f"  {len(have) - 1} stocks + SPY on disk; SPY {len(x)} bars {x.index[0]} -> {x.index[-1]}")


def to_mats(H):
    """hourly bars -> dict of day x 7 matrices (open, low, close) + day index + daily close."""
    H = H[~H.index.duplicated()].sort_index()
    slot = ((H.index.hour * 60 + H.index.minute - 570) // 60).to_numpy()
    H = H[(slot >= 0) & (slot < NSLOT)]
    slot = slot[(slot >= 0) & (slot < NSLOT)]
    day = H.index.normalize()
    days = pd.DatetimeIndex(sorted(set(day)))
    di = pd.Series(np.arange(len(days)), index=days).reindex(day).to_numpy()
    M = {}
    for k in ("open", "low", "close"):
        a = np.full((len(days), NSLOT), np.nan)
        a[di, slot] = H[k].to_numpy()
        M[k] = a
    M["days"] = days
    M["dc"] = pd.Series(H["close"].groupby(day).last().reindex(days).to_numpy(), days)
    M["do"] = pd.Series(H["open"].groupby(day).first().reindex(days).to_numpy(), days)
    M["nb"] = pd.Series(np.isfinite(M["low"]).sum(axis=1), days)
    return M


def exp_move(dc):
    return np.log(dc).diff().rolling(LOOK).std().shift(1) * SCALE


def load_real():
    out = {}
    for t in STOCKS + ["SPY"]:
        if os.path.exists(_p(t)):
            out[t] = to_mats(pd.read_csv(_p(t), index_col=0, parse_dates=True))
    if "SPY" not in out:
        sys.exit("  run --fetch first")
    return out


def find_fills(D):
    """-> DataFrame of fills: date, stock, gross, w (size), z (market state), slot, hedge (SPY's
    move from the END of the fill hour to the close; measuring it from the start of the hour
    counts the market's fall BEFORE the fill and made this row +22 bp on pure noise)."""
    S = D["SPY"]
    s_prev = S["dc"].shift(1)
    s_sig = exp_move(S["dc"])
    s_pos = pd.Series(np.arange(len(S["days"])), index=S["days"])
    rows = []
    for name, M in D.items():
        if name == "SPY":
            continue
        sig = exp_move(M["dc"])
        prev = M["dc"].shift(1)
        floor = (prev * (1 - sig)).to_numpy()
        ok = np.isfinite(floor) & (M["nb"].to_numpy() >= 6) & (M["do"].to_numpy() > floor)
        under = M["low"] < floor[:, None]
        for d in np.flatnonzero(ok & under.any(axis=1)):
            j = int(np.argmax(under[d]))
            day = M["days"][d]
            k = s_pos.get(day)
            if k is None:
                continue
            so = S["open"][k, j]
            z = (so / s_prev.iloc[k] - 1) / s_sig.iloc[k] if np.isfinite(so) else np.nan
            if not np.isfinite(z):
                continue
            sc = S["close"][k, j]
            rows.append((day, name, M["dc"].iloc[d] / floor[d] - 1, 0.01 / sig.iloc[d], z, j,
                         S["dc"].iloc[k] / sc - 1 if np.isfinite(sc) else 0.0))
    F = pd.DataFrame(rows, columns=["date", "stock", "gross", "w", "z", "slot", "hedge"])
    F["grp"] = np.where(F.z > -0.25, "ALONE", np.where(F.z <= -0.5, "CROWD", "MID"))
    return F.sort_values("date").reset_index(drop=True)


def book(F, days, n_stocks, cmult=1.0, col="gross"):
    """daily book return: every stock is a 1/n slot."""
    c = F["w"] * (F[col] - 2 * COST / 1e4 * cmult) / n_stocks
    return c.groupby(F["date"]).sum().reindex(days).fillna(0.0)


def tot_t(v, dates):
    s = pd.Series(v).groupby(pd.Series(dates).to_numpy()).sum()
    return s.mean() / s.std() * np.sqrt(len(s)) if len(s) > 5 and s.std() > 0 else np.nan


def to_vol(x):
    sd = x.std() * np.sqrt(252)
    return (x * (TGT / sd), TGT / sd) if sd > 0 else (x, 1.0)


def row(name, F, days, n_stocks, quiet=False, col="gross"):
    if len(F) < 30:
        if not quiet:
            print(f"  {name:<22}| too few trades ({len(F)})")
        return None
    g = F[col]
    net = g - 2 * COST / 1e4
    x, lev = to_vol(book(F, days, n_stocks, col=col))
    out = dict(n=len(F), bp=g.mean() * 1e4, net=net.mean() * 1e4, t=tot_t(net.to_numpy(), F["date"]),
               sh=ss.sh_d(x), x=x)
    if not quiet:
        print(f"  {name:<22}| {len(F):6d} | {g.mean()*1e4:+7.1f} | {net.mean()*1e4:+7.1f} ({out['t']:+.1f}) |"
              f" {(g > 0).mean()*100:3.0f}% | {ss.ann_d(x)*100:+6.1f}% {out['sh']:+5.2f} {ss.dd(x)*100:5.0f}% | {lev:5.1f}x")
    return out


def luck(F_all, n_take, days, n_stocks, sh, n=N_RANDOM, seed=9):
    rng = np.random.default_rng(seed)
    c = (F_all["w"] * (F_all["gross"] - 2 * COST / 1e4) / n_stocks).to_numpy()
    dcode = pd.Categorical(F_all["date"], categories=days).codes
    out = np.empty(n)
    for k in range(n):
        pick = rng.choice(len(c), size=n_take, replace=False)
        x = np.bincount(dcode[pick], weights=c[pick], minlength=len(days))
        out[k] = x.mean() / x.std() * np.sqrt(252) if x.std() > 0 else 0.0
    return float((out >= sh).mean()), float(np.median(out)), float(np.quantile(out, 0.95))


def split_t(F, a="ALONE", b="CROWD", n=N_BOOT, seed=3):
    """ALONE minus CROWD average trade, standard error from resampling whole days."""
    A, B = F[F.grp == a], F[F.grp == b]
    if len(A) < 30 or len(B) < 30:
        return np.nan, np.nan
    diff = A.gross.mean() - B.gross.mean()
    days = np.array(sorted(set(F["date"])))
    code = pd.Categorical(F["date"], categories=days).codes
    isA, isB, g = (F.grp == a).to_numpy(), (F.grp == b).to_numpy(), F.gross.to_numpy()
    sa = np.bincount(code, weights=g * isA, minlength=len(days))
    na = np.bincount(code, weights=isA.astype(float), minlength=len(days))
    sb = np.bincount(code, weights=g * isB, minlength=len(days))
    nb = np.bincount(code, weights=isB.astype(float), minlength=len(days))
    rng = np.random.default_rng(seed)
    out = np.empty(n)
    for k in range(n):
        i = rng.integers(0, len(days), len(days))
        out[k] = sa[i].sum() / max(na[i].sum(), 1) - sb[i].sum() / max(nb[i].sum(), 1)
    return diff, diff / out.std()


def report(D, quiet=False, n_random=N_RANDOM):
    days = D["SPY"]["days"]
    n_stocks = len(D) - 1
    F = find_fills(D)
    first = F["date"].min()
    days = days[days >= first]
    A = F[F.grp == "ALONE"]
    if not quiet:
        print(f"  {n_stocks} stocks, {len(days)} days {days[0].date()} -> {days[-1].date()}; {len(F):,} floor fills")
        print(f"  {'row':<22}| trades | bp gross | bp after costs (t, daily totals) | win | at 10% vol: year Sharpe worst | leverage")
    r = row("ALONE (judged)", A, days, n_stocks, quiet)
    if r is None:
        return dict(ok=False, real=False)
    mid = A["date"].sort_values().iloc[len(A) // 2]
    h1 = (A[A.date < mid].gross.mean() - 2 * COST / 1e4) * 1e4
    h2 = (A[A.date >= mid].gross.mean() - 2 * COST / 1e4) * 1e4
    x2 = book(A, days, n_stocks, cmult=2.0)
    s2 = ss.sh_d(x2)
    p, med, q95 = luck(F, len(A), days, n_stocks, r["sh"], n_random)
    ok = bool(r["n"] >= 300 and r["net"] > 0 and r["t"] >= 2.0 and h1 > 0 and h2 > 0 and p <= 0.05 and s2 > 0)
    diff, dt = split_t(F)
    real = bool(np.isfinite(dt) and diff > 0 and dt >= 2.0)
    if quiet:
        return dict(ok=ok, real=real, sh=r["sh"], p=p)
    row("  MID", F[F.grp == "MID"], days, n_stocks)
    row("  CROWD", F[F.grp == "CROWD"], days, n_stocks)
    row("  ALL", F, days, n_stocks)
    Ah = A.assign(hg=A.gross - A.hedge)
    row("  ALONE minus SPY", Ah, days, n_stocks, col="hg")
    row("  ALONE, first hour", A[A.slot == 0], days, n_stocks)
    row("  ALONE, later hours", A[A.slot > 0], days, n_stocks)
    spy = D["SPY"]["dc"].pct_change().reindex(days)
    print(f"  halves (bp after costs): first {h1:+.1f}, second {h2:+.1f}   | book Sharpe at 2x costs {s2:+.2f}"
          f"   | correlation of the ALONE book with SPY's daily return {r['x'].corr(spy):+.2f}")
    print(f"  luck test, {n_random} books of {len(A)} randomly kept fills: median Sharpe {med:+.2f}, 95th percentile"
          f" {q95:+.2f}; real {r['sh']:+.2f}; share at or above real = {p:.3f}")
    print(f"  EFFECT: ALONE minus CROWD = {diff*1e4:+.1f} bp before costs, t {dt:+.1f} (days resampled) ->"
          f" the split is {'REAL' if real else 'NOT confirmed'} (needs positive with t >= 2)")
    by = A.assign(y=A.date.dt.year).groupby("y").gross.agg(["size", "mean"])
    print("  ALONE by year (trades, bp gross): " + "  ".join(f"{y}: {int(v['size'])}, {v['mean']*1e4:+.1f}" for y, v in by.iterrows()))
    print("\n  pass = >= 300 trades AND after-cost average > 0 with t >= 2 AND both halves > 0 AND luck share <= 0.05"
          " AND Sharpe > 0 at 2x costs")
    print(f"  VERDICT (stage 1): ALONE {'PASS -> full minute-bar test owed' if ok else 'FAIL -> closed'}")
    return dict(ok=ok, real=real)


def counts(D):
    F = find_fills(D)
    print(f"  COUNTS ONLY, no returns. {len(D)-1} stocks; fills {len(F):,} from {F.date.min().date()} to {F.date.max().date()}")
    print("  " + "  ".join(f"{k}: {v:,}" for k, v in F.grp.value_counts().items()))
    print("  fills by hour slot (0 = 9:30-10:30): " + " ".join(f"{k}:{v}" for k, v in F.slot.value_counts().sort_index().items()))
    print(f"  days with any ALONE fill: {F[F.grp=='ALONE'].date.nunique()}; fills per stock: median"
          f" {int(F.groupby('stock').size().median())}")


# ------------------------------------------------------------------ fake data
def fake(seed, k_alone=0.0, n_stocks=30, n_days=740, n5=78):
    """a fake market + stocks (market move + own move), 5-minute steps rolled into 7 hourly bars.
    The first step under a stock's floor is moved to sit exactly ON the floor. k_alone: after
    that crossing, only if the market's z at the start of that hour is above -0.25, the rest of
    the day drifts up by k_alone x the stock's expected move."""
    rng = np.random.default_rng(seed)
    days = pd.bdate_range("2023-12-19", periods=n_days)
    edges = [min(12 * j, n5) for j in range(NSLOT + 1)]
    edges[-1] = n5
    stamps = [pd.Timedelta(minutes=570 + 60 * j) for j in range(NSLOT)]

    def bars(path, low_extra=None, jbar=None):
        o = [path[edges[j]] for j in range(NSLOT)]
        c = [path[edges[j + 1]] for j in range(NSLOT)]
        lo = [path[edges[j]:edges[j + 1] + 1].min() for j in range(NSLOT)]
        hi = [path[edges[j]:edges[j + 1] + 1].max() for j in range(NSLOT)]
        if jbar is not None:
            lo[jbar] = min(lo[jbar], low_extra)
        return o, hi, lo, c

    m_px, m_close, m_rows, m_paths = 100.0, [100.0], [], []
    for d in range(n_days):
        r = rng.normal(0, 0.009 / np.sqrt(n5 + 1), n5 + 1)
        path = m_px * np.cumprod(1 + r)
        m_paths.append((path, m_px, list(m_close)))
        o, hi, lo, c = bars(path)
        m_rows += [(days[d] + stamps[j], o[j], hi[j], lo[j], c[j]) for j in range(NSLOT)]
        m_px = path[-1]
        m_close.append(m_px)
    out = {"SPY": pd.DataFrame(m_rows, columns=["time", "open", "high", "low", "close"]).set_index("time")}
    for i in range(n_stocks):
        px, closes, rows = 50.0, [50.0], []
        own = 0.012 + 0.008 * rng.random()
        for d in range(n_days):
            mpath, mprev, mcl = m_paths[d]
            mr = np.diff(np.concatenate([[mprev], mpath])) / np.concatenate([[mprev], mpath[:-1]])
            r = mr + rng.normal(0, own / np.sqrt(n5 + 1), n5 + 1)
            path = px * np.cumprod(1 + r)
            low_extra, jbar = None, None
            if len(closes) > LOOK + 1:
                sig = np.std(np.diff(np.log(closes[-(LOOK + 1):])), ddof=1) * SCALE
                floor = px * (1 - sig)
                if path[0] > floor:
                    hit = np.flatnonzero(path[1:] < floor)
                    if len(hit):
                        s = int(hit[0]) + 1
                        path[s:] *= floor / path[s]
                        jbar = min((s - 1) // 12, NSLOT - 1)
                        low_extra = floor * (1 - 1e-9)
                        if k_alone and len(mcl) > LOOK + 1 and s < n5:
                            msig = np.std(np.diff(np.log(mcl[-(LOOK + 1):])), ddof=1) * SCALE
                            z = (mpath[edges[jbar]] / mprev - 1) / msig
                            if z > -0.25:
                                path[s + 1:] *= np.cumprod(np.full(n5 - s, 1 + k_alone * sig / (n5 - s)))
            o, hi, lo, c = bars(path, low_extra, jbar)
            rows += [(days[d] + stamps[j], o[j], hi[j], lo[j], c[j]) for j in range(NSLOT)]
            px = path[-1]
            closes.append(px)
        out[f"S{i:02d}"] = pd.DataFrame(rows, columns=["time", "open", "high", "low", "close"]).set_index("time")
    return {k: to_mats(v) for k, v in out.items()}


def smoke():
    print("===== SMOKE 1: NOISE (ALONE should FAIL; split not real)")
    report(fake(2), n_random=200)
    print("\n===== SMOKE 2: PLANTED bounce only when the market is holding up (ALONE should PASS; split real)")
    report(fake(2, k_alone=0.15), n_random=200)
    print("\n===== SMOKE 3: false-pass / false-'real' count on 12 noise histories")
    fp = fr = 0
    for s in range(300, 312):
        r = report(fake(s), quiet=True, n_random=100)
        fp += r["ok"]
        fr += r["real"]
    print(f"  false passes: {fp} of 12; false 'real': {fr} of 12")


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
        D = load_real()
        return counts(D) if a.counts else report(D)
    ap.print_help()


if __name__ == "__main__":
    main()
