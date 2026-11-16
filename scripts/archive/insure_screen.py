"""
insure_screen.py -- INSURE, stage 1: are SELLERS of option insurance on oil, gold, long bonds and
silver paid for it? (the volatility premium outside stocks)
PRE-REGISTERED 2026-11-16, before any implied-vs-realized number was looked at (only the first and
last dates of the data files were checked). No tuning after results.

Idea: producers, bond holders and small traders pay up for protection, so options cost more than the
moves that follow. Studies (Tilgenkamp 1996-2015; Fallon-Park-Yu 1995-2015) put the Sharpe of selling
it at ~1 for commodities and government bonds. Nothing after 2015. The stock version (VIX) already
failed here because it crashes together with CHIMERA.

WHAT THIS IS: a paper calculation, not a tradable backtest. Stage 2 (real option prices on
QuantConnect) happens only if this passes.
  Price of insurance = the CBOE volatility index for each fund's options (annualised, 30 days):
      OIL  OVX / USO      GOLD  GVZ / GLD      BOND  VXTLT / TLT      SILVER  VXSLV / SLV
  Each day one slice is sold: a 21-trading-day "variance swap" struck at (index - HAIRCUT)^2.
      It pays strike - (the fund's realised variance over the next 21 days, close to close).
      Every slice sells the same dollar premium (size = 1 / index^2), 21 slices are always open.
      Marked every day at the current index, so a volatility spike hurts the day it happens.
  HAIRCUT = 1.0 volatility point given up on every sale (stand-in for option spreads); 2.0 = "2x".
  Each leg is scaled to 10% yearly volatility (one constant per leg); BOOK = equal-risk average of
  the legs alive that day (needs 2+), rescaled to 10%.
JUDGED ROW (one): BOOK. A single leg passing while BOOK fails is NOT promoted.
PASS (all): Sharpe >= 0.5 in 2012-07 -> 2021-10; >= 0.7 in 2021-11 -> end; 50/50 equal-risk monthly
  blend with CHIMERA > 1.42; whole-period Sharpe > 0 at the 2.0-point haircut.
Control (must NOT pass): RANDOM -- every slice is randomly sold or bought, haircut always against it.
Info rows: each leg alone; STOCK (VIX / SPY) for comparison; premium table; by-year table.

Run (repo root):
    python3.10 scripts/archive/insure_screen.py --smoke
    python3.10 scripts/archive/insure_screen.py | tee logs/archive/insure_screen.txt
"""
import argparse
import os
import subprocess
import sys
import time
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import fx_screen as fx  # noqa: E402  (windows, CHIM table)
import structural_screen as ss  # noqa: E402  (stats helpers)

DIR = os.path.join(ROOT, "data", "volidx")
LEGS = {"OIL": ("OVX", "USO"), "GOLD": ("GVZ", "GLD"), "BOND": ("VXTLT", "TLT"), "SILVER": ("VXSLV", "SLV")}
N, HAIR, TGT = 21, 1.0, 0.10
WINS = (fx.EARLY, fx.RECENT)
CBOE = "https://cdn.cboe.com/api/global/us_indices/daily_prices/{}_History.csv"


# ------------------------------------------------------------------ data
def cboe(name):
    os.makedirs(DIR, exist_ok=True)
    p = os.path.join(DIR, name + ".csv")
    if not os.path.exists(p) or time.time() - os.path.getmtime(p) > 86400:
        txt = ""
        try:
            import requests
            r = requests.get(CBOE.format(name), headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
            r.raise_for_status()
            txt = r.text
        except Exception:  # noqa: BLE001
            txt = subprocess.run(["curl", "-sL", "-m", "60", "-A", "Mozilla/5.0", CBOE.format(name)],
                                 capture_output=True, text=True).stdout
        if not txt.startswith("DATE"):
            raise RuntimeError(f"CBOE download failed for {name}")
        open(p, "w").write(txt)
    d = pd.read_csv(p)
    col = "CLOSE" if "CLOSE" in d.columns else d.columns[-1]
    s = pd.Series(pd.to_numeric(d[col], errors="coerce").values, pd.to_datetime(d["DATE"])).dropna()
    return s[~s.index.duplicated()].sort_index()


def etf_close(tickers):
    os.makedirs(DIR, exist_ok=True)
    p = os.path.join(DIR, "etf_close.csv")
    if os.path.exists(p) and time.time() - os.path.getmtime(p) < 86400:
        return pd.read_csv(p, index_col=0, parse_dates=True)
    import yfinance as yf
    d = yf.download(tickers, start="2003-06-01", auto_adjust=True, progress=False)["Close"]
    d.index = pd.to_datetime(d.index).tz_localize(None) if getattr(d.index, "tz", None) else pd.to_datetime(d.index)
    d.to_csv(p)
    return d


# ------------------------------------------------------------------ engine
def leg(iv, px, hair=HAIR, random=False, seed=0):
    """iv: volatility index (points). px: fund adjusted close. -> daily P&L per unit of premium sold."""
    px = px.dropna()
    idx = px.index
    r2 = np.nan_to_num((np.log(px).diff() ** 2).values)
    v = iv.reindex(idx)
    k0 = ((v / 100) ** 2).values                                  # mid implied variance, annualised
    mark = ((v.ffill(limit=5) / 100) ** 2).values
    k_sell = (((v - hair).clip(lower=1.0) / 100) ** 2).values
    k_buy = (((v + hair) / 100) ** 2).values
    rng = np.random.default_rng(seed)
    T = len(idx)
    pnl = np.zeros(T)
    first = None
    for s in range(T - 1):
        if not np.isfinite(k0[s]) or k0[s] <= 0:
            continue
        first = s if first is None else first
        sign = -1.0 if (random and rng.random() < 0.5) else 1.0
        K = k_sell[s] if sign > 0 else k_buy[s]
        e = min(s + N, T - 1)
        steps = np.arange(1, e - s + 1)
        m = mark[s + 1:e + 1]
        m = np.where(np.isfinite(m), m, K)
        V = np.cumsum(K / 252 - r2[s + 1:e + 1]) + (N - steps) / 252 * (K - m)   # value of the SHORT slice
        V0 = N / 252 * (K - k0[s])                                              # at the sale: minus haircut
        scale = sign / (N * k0[s] * N / 252)
        pnl[s] += V0 * scale
        pnl[s + 1:e + 1] += np.diff(np.concatenate([[V0], V])) * scale
    out = pd.Series(pnl, idx)
    if first is None:
        return out * np.nan
    out.iloc[:first] = np.nan
    return out


def to_vol(x):
    sd = x.std() * np.sqrt(252)
    return x * (TGT / sd) if sd > 0 else x


def book(legs):
    j = pd.concat([to_vol(x) for x in legs], axis=1)
    b = j.mean(axis=1)[j.notna().sum(axis=1) >= 2]
    return to_vol(b)


def build(IV, PX, hair=HAIR, random=False):
    L = {k: leg(IV[k], PX[k], hair, random, seed=11 + i) for i, k in enumerate(IV)}
    return {k: to_vol(v.dropna()) for k, v in L.items()}


def passed(d, x2):
    return bool(d["s0"] >= 0.5 and d["s1"] >= 0.7 and d["blend"] > ss.CHIM_SH and ss.sh_d(x2) > 0)


def premium_table(IV, PX):
    print("\n  price of insurance vs what followed (volatility points; no haircut)")
    print(f"  {'leg':<8}{'from':<12}| whole: implied  realised  paid on | 2012-21: implied realised | last5y: implied realised")
    for k in IV:
        px = PX[k].dropna()
        r2 = np.log(px).diff() ** 2
        fwd = np.sqrt(r2.rolling(N).sum().shift(-N) * 252 / N) * 100
        j = pd.concat([IV[k].reindex(px.index), fwd], axis=1, keys=["iv", "rv"]).dropna()
        rms = lambda s: np.sqrt((s ** 2).mean())  # noqa: E731
        a, b = ss.w(j, WINS[0]), ss.w(j, WINS[1])
        print(f"  {k:<8}{str(j.index[0].date()):<12}|  {rms(j.iv):7.1f} {rms(j.rv):9.1f} {(j.iv > j.rv).mean()*100:7.0f}% |"
              f"  {rms(a.iv):9.1f} {rms(a.rv):8.1f} |  {rms(b.iv):9.1f} {rms(b.rv):8.1f}")


def report(IV, PX, IVs=None, PXs=None):
    """IV / PX: dicts leg -> Series for the four judged legs. IVs / PXs: stock reference (optional)."""
    premium_table(IV, PX)
    L, L2, R, R2 = build(IV, PX), build(IV, PX, 2 * HAIR), build(IV, PX, random=True), \
        build(IV, PX, 2 * HAIR, random=True)
    B, B2, C, C2 = (book(list(x.values())) for x in (L, L2, R, R2))
    print("\n  rows at 10% yearly volatility, after the haircut")
    print(ss.HDR)
    for k in L:
        d = ss.line(k, L[k], WINS)
        print(f"  {'':<17}  ^ leg alone (info): {'would pass' if passed(d, L2[k]) else 'would fail'}")
    d = ss.line("BOOK (judged)", B, WINS)
    ok = passed(d, B2)
    ss.line("BOOK 2.0pt haircut", B2, WINS)
    dc = ss.line("ctl RANDOM", C, WINS)
    okc = passed(dc, C2)
    if IVs is not None:
        S = to_vol(leg(IVs, PXs).dropna())
        ss.line("STOCK VIX/SPY", S, WINS, "(info)")
    print("\n  by year, % (10% vol scale):  " + "  ".join(f"{k:>6}" for k in list(L) + ["BOOK"]))
    for y in sorted(set(B.index.year)):
        row = [((1 + x[x.index.year == y]).prod() - 1) * 100 if (x.index.year == y).any() else np.nan
               for x in list(L.values()) + [B]]
        print(f"    {y}                       " + "  ".join(f"{v:+6.1f}" if np.isfinite(v) else "     ." for v in row))
    m = (1 + B).groupby(B.index.to_period("M")).prod() - 1
    print("  BOOK worst months: " + ", ".join(f"{p} {v*100:+.1f}%" for p, v in m.nsmallest(5).items())
          + f" | worst day {B.min()*100:+.1f}% ({B.idxmin().date()})")
    print("\n  pass = BOOK Sharpe >= 0.5 (2012-07 -> 2021-10) AND >= 0.7 (2021-11 -> end) AND blend with CHIMERA"
          " > 1.42 AND whole Sharpe > 0 at the 2.0-point haircut")
    print(f"  VERDICT: BOOK {'PASS -> stage 2 (real option prices on QuantConnect)' if ok else 'FAIL -> closed'}"
          f" | control RANDOM {'PASSED (bad!)' if okc else 'fails (good)'}")
    return ok, okc


# ------------------------------------------------------------------ smoke
def smoke():
    days = pd.bdate_range("2009-09-18", "2026-11-13")
    n = len(days)
    for label, prem in (("NOISE (fair price: everything should FAIL)", 0.0),
                        ("PLANTED (insurance 4 points too dear: BOOK should PASS, RANDOM fail)", 4.0)):
        rng = np.random.default_rng(3)
        IV, PX = {}, {}
        for k in LEGS:
            lv = np.zeros(n)
            for t in range(1, n):
                lv[t] = 0.985 * lv[t - 1] + rng.normal(0, 0.06)
            sig = 0.25 * np.exp(lv)                                    # true yearly volatility
            r = rng.normal(0, 1, n) * sig / np.sqrt(252)
            fair = np.sqrt(pd.Series(sig ** 2).rolling(N).mean().shift(-N).ffill().values)
            IV[k] = pd.Series(fair * 100 + prem, days)
            PX[k] = pd.Series(50 * np.exp(np.cumsum(r)), days)
        print(f"\n===== SMOKE {label}")
        report(IV, PX)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    if a.smoke:
        return smoke()
    px = etf_close([f for _, f in LEGS.values()] + ["SPY"])
    IV = {k: cboe(i) for k, (i, _) in LEGS.items()}
    PX = {k: px[f] for k, (_, f) in LEGS.items()}
    print("  data: " + ", ".join(f"{k} {IV[k].index[0].date()} -> {IV[k].index[-1].date()} ({len(IV[k])} days)"
                                 for k in IV))
    report(IV, PX, cboe("VIX"), px["SPY"])


if __name__ == "__main__":
    main()
