#!/usr/bin/env python3
"""
floor_touch_x.py -- FLOOR_TOUCH_X: Blake's expected-range idea on every asset class that has a
free option-implied volatility index (2026-11-16). Second ground for FLOOR_TOUCH stage 1, which
failed on the S&P 500 (SPY minutes) the same day. Blake, 17:46 ET: "why are we just testing it
on SPY why not a bunch of asset classes".
PRE-REGISTERED 2026-11-16 (prereg/FLOOR_TOUCH_X_PREREG.md), before any of these rules was run on
real prices of these assets. No tuning after results.

What is tested: the expected-range half of the idea (range from option prices; buy the bottom,
sell the close). NOT tested: the market-maker ceiling / floor (needs option-chain history).

Rule LIMIT (per asset, one trade a day at most, long only, flat overnight)
  floor   = yesterday's close x (1 - yesterday's volatility index / 100 / sqrt(252))
            (sqrt(365) for crypto, which trades every day)
  day     counts only if it OPENS above the floor
  fill    a resting buy order at the floor: filled AT the floor on any day whose low is under it
  exit    sell at that day's close
  size    every trade sized to the same expected swing: 1% / the day's expected move
  costs   per side: 1 bp for the most liquid funds and stocks, 2 bp for the rest, 10 bp for crypto
  (Daily bars are enough because the fill price is the floor itself and the exit is the close.
   Stage 1 instead bought one minute after the touch; the two are compared on SPY / QQQ / GLD
   minutes as an info section.)
Assets (asset / volatility index), in seven classes:
  US_INDEX  QQQ/VXN  IWM/RVX  DIA/VXD                     (SPY/VIX already seen: info only)
  INTL      EEM/VXEEM  EFA/VXEFA  FXI/VXFXI  EWZ/VXEWZ
  STOCKS    AAPL/VXAPL  AMZN/VXAZN  GOOG/VXGOG  GS/VXGS  IBM/VXIBM
  METALS    GLD/GVZ  SLV/VXSLV  GDX/VXGDX (gold miners)
  OIL       USO/OVX
  BONDS     TLT/VXTLT
  CRYPTO    BTC, ETH / Deribit volatility index (Binance daily bars, UTC days, 2021-03 on)
Judged rows (two):
  BOOK      all seven classes, equal weight per class (a class = the average of its assets)
  NONSTOCK  METALS + OIL + BONDS + CRYPTO only (the classes that are not a copy of the S&P)
Info rows, not judged: each class alone; SPY; HALF and WIDE (floor at 0.5x and 1.5x the expected
  move); CEIL (the mirror: sell short at the top of the range, buy back at the close).
Control (must NOT pass): RANDOM -- per asset, as many trades as LIMIT, on random days, bought at
  the open and sold at the close.
Rows are shown scaled to 10% yearly volatility (one constant per row; printed as leverage).
PASS (all, per judged row): >= 100 trades; Sharpe >= 0.5 in 2012-07 -> 2021-10; >= 0.7 in
  2021-11 -> end; 50/50 equal-risk monthly blend with CHIMERA > 1.42; whole Sharpe > 0 at 2x costs.
Data: daily open/high/low/close adjusted for splits and dividends (Yahoo) through 2026-11-13;
  volatility indexes from CBOE; Bitcoin / Ether daily bars from Binance through 2026-10-31.

Run (repo root):
    python3.10 scripts/floor_touch_x.py --fetch
    python3.10 scripts/floor_touch_x.py --smoke
    python3.10 scripts/floor_touch_x.py --counts      # how often the rule fires; no returns
    python3.10 scripts/floor_touch_x.py --run | tee logs/floor_touch_x.txt
"""
import argparse
import glob
import io
import os
import sys
import time
import warnings
import zipfile

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "archive"))
import fx_screen as fx  # noqa: E402
import structural_screen as ss  # noqa: E402
import insure_screen as ins  # noqa: E402  (CBOE loader)
import floor_touch as ft  # noqa: E402  (stage 1 rules, for the minute comparison)

WINS = (fx.EARLY, fx.RECENT)
DIR = os.path.join(ROOT, "data", "floor_x")
END = "2026-11-14"                         # Yahoo end (exclusive): data through 2026-11-13
TGT = 0.10
MIN_TRADES = 100
JUDGED = ("BOOK", "NONSTOCK")
NONSTOCK = ("METALS", "OIL", "BONDS", "CRYPTO")
UNIVERSE = [  # class, asset, volatility index, cost per side (bp)
    ("US_INDEX", "QQQ", "VXN", 1), ("US_INDEX", "IWM", "RVX", 1), ("US_INDEX", "DIA", "VXD", 1),
    ("INTL", "EEM", "VXEEM", 1), ("INTL", "EFA", "VXEFA", 1), ("INTL", "FXI", "VXFXI", 2),
    ("INTL", "EWZ", "VXEWZ", 2),
    ("STOCKS", "AAPL", "VXAPL", 1), ("STOCKS", "AMZN", "VXAZN", 1), ("STOCKS", "GOOG", "VXGOG", 1),
    ("STOCKS", "GS", "VXGS", 2), ("STOCKS", "IBM", "VXIBM", 2),
    ("METALS", "GLD", "GVZ", 1), ("METALS", "SLV", "VXSLV", 2), ("METALS", "GDX", "VXGDX", 2),
    ("OIL", "USO", "OVX", 2),
    ("BONDS", "TLT", "VXTLT", 1),
    ("CRYPTO", "BTC", "DVOL", 10), ("CRYPTO", "ETH", "DVOL", 10),
]
CLASSES = ["US_INDEX", "INTL", "STOCKS", "METALS", "OIL", "BONDS", "CRYPTO"]
DERIBIT = "https://www.deribit.com/api/v2/public/get_volatility_index_data"
BINANCE = "https://data.binance.vision/data/spot/monthly/klines/{s}USDT/1d/{s}USDT-1d-{y}-{m:02d}.zip"


# ------------------------------------------------------------------ data
def _p(name):
    return os.path.join(DIR, name + ".csv")


def fetch():
    """download once; a file already on disk is never fetched again."""
    import requests
    os.makedirs(DIR, exist_ok=True)
    tick = [a for c, a, v, k in UNIVERSE if c != "CRYPTO"] + ["SPY"]
    need = [t for t in tick if not os.path.exists(_p(t))]
    if need:
        import yfinance as yf
        d = yf.download(need, start="2009-06-01", end=END, auto_adjust=True, progress=False,
                        group_by="ticker")
        for t in need:
            x = d[t][["Open", "High", "Low", "Close"]].dropna()
            x.columns = ["open", "high", "low", "close"]
            x.index = pd.to_datetime(x.index).tz_localize(None)
            x.index.name = "date"
            if len(x) < 2000:
                sys.exit(f"  Yahoo returned too little for {t} ({len(x)} days)")
            x.to_csv(_p(t))
            print(f"  {t}: {len(x)} days {x.index[0].date()} -> {x.index[-1].date()}")
    for s in ("BTC", "ETH"):
        if not os.path.exists(_p(s)):
            rows = []
            for y in range(2021, 2027):
                for m in range(1, 13):
                    if (y, m) > (2026, 10):
                        continue
                    r = requests.get(BINANCE.format(s=s, y=y, m=m), timeout=60)
                    r.raise_for_status()
                    z = zipfile.ZipFile(io.BytesIO(r.content))
                    k = pd.read_csv(z.open(z.namelist()[0]), header=None)
                    k = k[pd.to_numeric(k[0], errors="coerce").notna()].astype(float)
                    rows.append(k.iloc[:, :5])
            k = pd.concat(rows)
            t = k[0].where(k[0] < 1e14, k[0] / 1000)             # 2025+ files are in microseconds
            x = pd.DataFrame({"open": k[1].values, "high": k[2].values, "low": k[3].values,
                              "close": k[4].values}, index=pd.to_datetime(t.values, unit="ms"))
            x.index.name = "date"
            x = x[~x.index.duplicated()].sort_index()
            x.to_csv(_p(s))
            print(f"  {s}: {len(x)} days {x.index[0].date()} -> {x.index[-1].date()}")
        if not os.path.exists(_p("DVOL_" + s)):
            rows, end = [], int(pd.Timestamp("2026-11-01").timestamp() * 1000)
            while True:
                r = requests.get(DERIBIT, params=dict(currency=s, start_timestamp=1577836800000,
                                                      end_timestamp=end, resolution="1D"), timeout=30)
                r.raise_for_status()
                res = r.json()["result"]
                rows += res["data"]
                if not res.get("continuation") or not res["data"]:
                    break
                end = res["continuation"]
                time.sleep(0.3)
            d = pd.DataFrame(rows, columns=["t", "open", "high", "low", "close"]).drop_duplicates("t")
            d = d.sort_values("t")
            d.index = pd.to_datetime(d["t"], unit="ms")
            d.index.name = "date"
            d[["close"]].to_csv(_p("DVOL_" + s))
            print(f"  DVOL_{s}: {len(d)} days {d.index[0].date()} -> {d.index[-1].date()}")
    for c, a, v, k in UNIVERSE + [("", "SPY", "VIX", 1)]:
        if v != "DVOL":
            s = ins.cboe(v)
            print(f"  {v}: {len(s)} days {s.index[0].date()} -> {s.index[-1].date()}")


def clean(P):
    P = P.copy()
    P["low"] = P[["open", "low", "close"]].min(axis=1)
    P["high"] = P[["open", "high", "close"]].max(axis=1)
    return P[(P > 0).all(axis=1)]


def load_real(with_spy=True):
    """-> {asset: dict(cls, P, vol, cost, ann)}"""
    A = {}
    for c, a, v, k in UNIVERSE + ([("SPY_SEEN", "SPY", "VIX", 1)] if with_spy else []):
        if not os.path.exists(_p(a)):
            sys.exit(f"  missing {_p(a)} -- run --fetch first")
        P = clean(pd.read_csv(_p(a), index_col=0, parse_dates=True))
        if v == "DVOL":
            vol = pd.read_csv(_p("DVOL_" + a), index_col=0, parse_dates=True)["close"]
            ann = 365
        else:
            vol, ann = ins.cboe(v), 252
        A[a] = dict(cls=c, P=P, vol=vol, cost=k, ann=ann)
    return A


# ------------------------------------------------------------------ rule
def asset_run(a, k=1.0, side="floor", cmult=1.0, rnd=None):
    """one asset -> dict(x = daily net return from its first usable day, g = gross per trade
    (Series by date), elig = days that opened inside the range, under = share of touch days that
    closed beyond the level)."""
    P = a["P"]
    sig = a["vol"].reindex(P.index).shift(1) / 100 / np.sqrt(a["ann"])
    prev = P["close"].shift(1)
    ok = np.isfinite(sig) & (sig > 0) & np.isfinite(prev)
    if side == "floor":
        lvl = prev * (1 - k * sig)
        elig = ok & (P["open"] > lvl)
        hit = elig & (P["low"] < lvl)
        gross = P["close"] / lvl - 1
    else:
        lvl = prev * (1 + k * sig)
        elig = ok & (P["open"] < lvl)
        hit = elig & (P["high"] > lvl)
        gross = 1 - P["close"] / lvl
    under = float((gross[hit] < 0).mean()) if hit.any() else np.nan
    if rnd is not None:
        pick = rnd.choice(np.flatnonzero(ok.to_numpy()), size=int(hit.sum()), replace=False)
        hit = pd.Series(False, P.index)
        hit.iloc[pick] = True
        gross = P["close"] / P["open"] - 1
    w = 0.01 / sig
    x = pd.Series(np.where(hit, w * (gross - 2 * a["cost"] / 1e4 * cmult), 0.0), P.index)
    if not ok.any():
        return dict(x=x.iloc[:0], g=gross.iloc[:0], elig=0, under=np.nan)
    x = x[ok.idxmax():]
    return dict(x=x, g=gross[hit], elig=int(elig.sum()), under=under)


def bday(x):
    """weekend days (crypto) are added to the next business day."""
    idx = x.index.map(lambda d: (d + pd.offsets.BDay(0)).normalize())
    return x.groupby(idx).sum()


def inside0(s):
    a, b = s.first_valid_index(), s.last_valid_index()
    f = s.fillna(0.0)
    if a is None:
        return s
    f[(f.index < a) | (f.index > b)] = np.nan
    return f


def combine(series):
    """equal-weight average of the series present on each day."""
    if not series:
        return pd.Series(dtype=float)
    return pd.concat(series, axis=1).sort_index().apply(inside0).mean(axis=1, skipna=True).dropna()


def book(A, classes, **kw):
    """-> (daily series from 2012-07, number of trades, gross per trade for every asset)."""
    rnd = kw.pop("rnd_seed", None)
    cs, n, G = [], 0, []
    for i, c in enumerate(classes):
        xs = []
        for j, (name, a) in enumerate(A.items()):
            if a["cls"] != c:
                continue
            r = asset_run(a, rnd=(np.random.default_rng(rnd + 100 * i + j) if rnd is not None else None), **kw)
            if len(r["x"]):
                xs.append(bday(r["x"]))
                g = r["g"][r["g"].index >= WINS[0][0]]
                n += len(g)
                G.append(g)
        if xs:
            cs.append(combine(xs))
    x = combine(cs)
    return x[x.index >= WINS[0][0]], n, (pd.concat(G) if G else pd.Series(dtype=float))


def to_vol(x):
    sd = x.std() * np.sqrt(252)
    return (x * (TGT / sd), TGT / sd) if sd > 0 else (x, 1.0)


def day_t(g):
    """bp per trade and a t-statistic that counts each DAY once (same-day trades move together)."""
    if len(g) < 5:
        return np.nan, np.nan
    m = g.groupby(g.index.map(lambda d: (d + pd.offsets.BDay(0)).normalize())).mean()
    return g.mean() * 1e4, m.mean() / m.std() * np.sqrt(len(m))


def passed(d, n, s2x):
    return bool(n >= MIN_TRADES and d["s0"] >= 0.5 and d["s1"] >= 0.7 and d["blend"] > ss.CHIM_SH
                and s2x > 0)


def one_row(A, name, classes, quiet=False, **kw):
    x0, n, g = book(A, classes, **kw)
    if n < 30 or len(x0) < 300:
        if not quiet:
            print(f"  {name:<17}| too few trades ({n})")
        return dict(ok=False, n=n, x=None, sw=np.nan, s2=np.nan)
    x2, _, _ = book(A, classes, cmult=2.0, **kw)
    x, lev = to_vol(x0)
    bp, t = day_t(g)
    extra = f"{n:5d}  {bp:+6.2f} ({t:+.1f})  {(g > 0).mean()*100:3.0f}%  {lev:4.1f}x"
    if quiet:
        dd = dict(s0=ss.sh_d(ss.w(x, WINS[0])), s1=ss.sh_d(ss.w(x, WINS[1])), sw=ss.sh_d(x),
                  blend=ss.blend_d(x)[0])
    else:
        dd = ss.line(name, x, WINS, extra)
    return dict(ok=passed(dd, n, ss.sh_d(x2)), n=n, x=x, sw=dd["sw"], s2=ss.sh_d(x2), bp=bp, t=t)


def report(A, quiet=False):
    present = [c for c in CLASSES if any(a["cls"] == c for a in A.values())]
    non = [c for c in present if c in NONSTOCK]
    res = {}
    if not quiet:
        print(ss.HDR + "trades  bp/trade before cost (t by day)  win%  leverage")
    res["BOOK"] = one_row(A, "BOOK" + ("" if quiet else " (judged)"), present, quiet)
    res["NONSTOCK"] = one_row(A, "NONSTOCK" + ("" if quiet else " (judged)"), non, quiet)
    res["ctl RANDOM"] = one_row(A, "ctl RANDOM", present, quiet, rnd_seed=7)
    if quiet:
        return res
    for c in present:
        one_row(A, "  " + c, [c])
    if any(a["cls"] == "SPY_SEEN" for a in A.values()):
        one_row(A, "  SPY (seen)", ["SPY_SEEN"])
    one_row(A, "BOOK HALF", present, k=0.5)
    one_row(A, "BOOK WIDE", present, k=1.5)
    one_row(A, "BOOK CEIL (short)", present, side="ceil")
    one_row(A, "NONSTOCK CEIL", non, side="ceil")
    print("  whole Sharpe at 2x costs: " + "  ".join(f"{k} {res[k]['s2']:+.2f}" for k in JUDGED))

    print("\n  per asset, 2012-07 on (crypto 2021 on), before costs:")
    print(f"    {'asset':<6}{'class':<9}{'days':>6}{'touch':>7}{'%':>5} | {'floor: bp/trade (t)':>20}"
          f"{'win':>5}{'closed under':>13} | {'ceiling short: n, bp (t)':>26}")
    pos = {}
    for name, a in A.items():
        r, rc = asset_run(a), asset_run(a, side="ceil")
        g = r["g"][r["g"].index >= WINS[0][0]]
        gc = rc["g"][rc["g"].index >= WINS[0][0]]
        nd = int((r["x"].index >= WINS[0][0]).sum())
        t = g.mean() / g.std() * np.sqrt(len(g)) if len(g) > 5 else np.nan
        tc = gc.mean() / gc.std() * np.sqrt(len(gc)) if len(gc) > 5 else np.nan
        pos.setdefault(a["cls"], []).append(g)
        print(f"    {name:<6}{a['cls'][:8]:<9}{nd:6d}{len(g):7d}{len(g)/max(nd,1)*100:5.0f} |"
              f" {g.mean()*1e4:+12.1f} ({t:+.1f}){(g > 0).mean()*100:5.0f}%{(g < 0).mean()*100:12.0f}% |"
              f" {len(gc):8d} {gc.mean()*1e4:+8.1f} ({tc:+.1f})")
    cp = [c for c in present if pd.concat(pos[c]).mean() > 0]
    print(f"  classes with a positive average floor trade before costs: {len(cp)} of {len(present)}"
          f" ({', '.join(cp) if cp else 'none'})")

    print("\n  by year, % at 10% vol:    " + "  ".join(f"{k:>9}" for k in JUDGED))
    for y in sorted(set(res["BOOK"]["x"].index.year)):
        vals = []
        for k in JUDGED:
            x = res[k]["x"]
            xs = x[x.index.year == y] if x is not None else []
            vals.append(f"{((1 + xs).prod() - 1) * 100:+9.1f}" if len(xs) else "      n/a")
        print(f"    {y}                  " + "  ".join(vals))
    print("\n  pass = >= 100 trades AND Sharpe >= 0.5 (2012-07 -> 2021-10) AND >= 0.7 (2021-11 -> end) AND"
          " blend with CHIMERA > 1.42 AND whole Sharpe > 0 at 2x costs")
    anyp = any(res[k]["ok"] for k in JUDGED)
    print("  VERDICT: " + " | ".join(f"{k} {'PASS' if res[k]['ok'] else 'FAIL'}" for k in JUDGED))
    print(f"           {'-> a pass: owes the option-chain stage and unseen data' if anyp else '-> closed on this ground too'}"
          f" | control RANDOM {'PASSED (bad!)' if res['ctl RANDOM']['ok'] else 'fails (good)'}")
    return res


# ------------------------------------------------------------------ minute comparison (info)
def load_minute(sym):
    """floor_touch.load_real for any symbol in data/minute."""
    fs = sorted(glob.glob(os.path.join(ROOT, "data", "minute", sym + "_*_sip.csv.gz")))
    if not fs:
        return None
    orig = ft.glob.glob
    ft.glob.glob = lambda p: fs
    try:
        return ft.load_real()
    finally:
        ft.glob.glob = orig


def minute_touch_days(M, sig):
    """days (floor side) on which any regular-hours minute low was under the floor, opened above."""
    lvl = M["prev"] * (1 - sig)
    okd = np.isfinite(lvl) & (M["O"][:, 0] > lvl)
    return set(M["days"][okd & (np.nanmin(M["L"], axis=1) < lvl)])


def minute_info(returns=True):
    print("\n  stage-1 rules (buy one minute after the touch, sell 3:59) on the minute data on disk"
          + ("" if returns else "  -- COUNTS ONLY"))
    for sym, v in (("SPY", "VIX"), ("QQQ", "VXN"), ("GLD", "GVZ")):
        M = load_minute(sym)
        if M is None:
            print(f"    {sym}: no minute files")
            continue
        vol = ins.cboe(v)
        sig = ft.day_sigma(M, vol)
        R, T = ft.rows_for(M, sig)
        # agreement between the daily-bar touch days and the minute touch days
        P = clean(pd.read_csv(_p(sym), index_col=0, parse_dates=True))
        a = dict(P=P, vol=vol, cost=1, ann=252)
        dd = asset_run(a)["g"]
        dd = set(dd.index[(dd.index >= M["days"][0]) & (dd.index <= M["days"][-1])
                          & dd.index.isin(M["days"])])
        mm = minute_touch_days(M, sig)
        print(f"    {sym}: {len(M['days'])} full days {M['days'][0].date()} -> {M['days'][-1].date()};"
              f" touch days daily-bars {len(dd)}, minutes {len(mm)}, both {len(dd & mm)}")
        if not returns:
            continue
        C = M["C"]
        for name in ("BASE", "QUIET", "DIPCOUNT", "BOTH", "CEIL"):
            d, bar, short, _s = R[name]
            d, bar = np.asarray(d, int), np.asarray(bar, int)
            if len(d) < 20:
                print(f"      {name:<9} too few ({len(d)})")
                continue
            g = (C[d, ft.NB - 1] / C[d, bar + 1] - 1) * (-1.0 if short else 1.0)
            print(f"      {name:<9}{len(d):5d} trades  {g.mean()*1e4:+6.2f} bp ({g.mean()/g.std()*np.sqrt(len(g)):+.1f})"
                  f"  win {(g > 0).mean()*100:3.0f}%" + ("   (already seen)" if sym == "SPY" else ""))


def counts(A):
    print("  COUNTS ONLY, no returns. 2012-07 on (crypto 2021 on).")
    for name, a in A.items():
        r, rc = asset_run(a), asset_run(a, side="ceil")
        x = r["x"][r["x"].index >= WINS[0][0]]
        g = r["g"][r["g"].index >= WINS[0][0]]
        gc = rc["g"][rc["g"].index >= WINS[0][0]]
        early = int((g.index < pd.Timestamp(WINS[0][1])).sum())
        print(f"  {name:<5} {a['cls']:<9} days {len(x):5d} from {x.index[0].date()}  floor fills {len(g):4d}"
              f" ({len(g)/len(x)*100:4.1f}%; early {early}, recent {len(g)-early})  ceiling fills {len(gc):4d}")
    minute_info(returns=False)


# ------------------------------------------------------------------ fake data
def fake(seed, k_bounce=0.0, n_steps=26):
    """8 fake assets in 4 classes, daily bars built from random-walk intraday steps sized by a
    fake volatility index. The first step under the floor is moved to sit exactly ON the floor
    (a real price crosses the level, it does not jump over it), so on pure noise a fill at the
    floor has zero expected profit. k_bounce: after that crossing the rest of the day drifts up
    by k_bounce x the day's expected move. (The ceiling side is left with the coarse steps'
    overshoot, so CEIL rows on fake data lean negative; CEIL is never judged.)"""
    rng = np.random.default_rng(seed)
    days = pd.bdate_range("2012-01-02", "2026-11-06")
    n = len(days)
    A = {}
    for i in range(8):
        lv = np.zeros(n)
        for t in range(1, n):
            lv[t] = 0.99 * lv[t - 1] + rng.normal(0, 0.05)
        vol = pd.Series((14 + 4 * i) * np.exp(lv), days)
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
                    if k_bounce and j < n_steps:
                        path[j + 1:] *= np.cumprod(np.full(n_steps - j, 1 + k_bounce * s / (n_steps - j)))
            O[d], C[d], H[d], L[d] = path[0], path[-1], path.max(), min(path.min(), low_extra)
            px = C[d]
        P = pd.DataFrame(dict(open=O, high=H, low=L, close=C), index=days)
        A[f"F{i}"] = dict(cls=("METALS", "OIL", "US_INDEX", "STOCKS")[i % 4], P=P, vol=vol, cost=1,
                          ann=252)
    return A


def smoke():
    print("===== SMOKE 1: NOISE (both judged rows should FAIL; control fails)")
    report(fake(8))
    print("\n===== SMOKE 2: PLANTED small bounce after the floor is crossed, about 10 bp a trade"
          " (both should PASS; control fails)")
    report(fake(8, k_bounce=0.06))
    print("\n===== SMOKE 3: false-pass count on NOISE, 12 fake histories x 2 judged rows")
    fp = 0
    for s in range(100, 112):
        res = report(fake(s), quiet=True)
        hit = [k for k in JUDGED if res[k]["ok"]]
        fp += len(hit)
        print(f"    history {s}: " + ("none pass" if not hit else "PASS " + ", ".join(hit))
              + f"   (BOOK whole Sharpe {res['BOOK']['sw']:+.2f})")
    print(f"  false passes: {fp} of 24")


def main():
    ap = argparse.ArgumentParser()
    for f in ("fetch", "smoke", "counts", "run"):
        ap.add_argument("--" + f, action="store_true")
    a = ap.parse_args()
    if a.fetch:
        return fetch()
    if a.smoke:
        return smoke()
    if a.counts:
        return counts(load_real())
    if a.run:
        A = load_real()
        report(A)
        return minute_info()
    ap.print_help()


if __name__ == "__main__":
    main()
