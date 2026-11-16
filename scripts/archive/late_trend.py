"""
late_trend.py -- LATE_TREND: follow the day's move in the S&P 500 for the last half hour, only on
days when options dealers are likely to be forced to chase it.
PRE-REGISTERED 2026-11-16, before this rule was run on any data. No tuning after results.

Idea (Baltussen, Da, Lammers, Martens, JFE 2021; 60+ futures, 1974-2020): the market's return from
yesterday's close to 3:30pm predicts the last half hour, because options market makers who are
"short gamma" must buy after rises and sell after falls before the close. The paper finds the effect
only on those days. Mechanical hedging, not a fund's view and not a calendar.

HONEST NOTE: spy_noise_band.py (a different intraday trend rule) was already run on these same
2016-2026 minutes, and I have seen that it lost in calm years and won in volatile ones. That is
part of why the "dealers must chase" condition is here. So this run is KILL-ONLY: a FAIL closes the
idea; a PASS only earns the real test on years never looked at (2004-2015, QuantConnect).

Rule
  signal  r = SPY price at 3:30pm / yesterday's 4:00pm close - 1   (price = close of the 3:29 bar)
  trade   long if r > 0, short if r < 0; filled one minute later (close of the 3:30 bar);
          out at the close of the 3:59 bar. Flat overnight, one round trip a day.
  GATED   (the judged row) trade only if yesterday's VIX close was above the median of the previous
          252 VIX closes  (stand-in for "dealers short gamma": fixed now, not tuned)
  ALWAYS  every day (info).   CALM  only the other days (info).
  costs   priced as E-mini S&P futures, as spy_noise_band: 1 tick + $2.50 per side (~0.5-1.5 bp).
  Rows are shown scaled to 10% yearly volatility (one constant per row; printed as leverage).
PASS (all, for GATED): Sharpe >= 0.5 in 2016-01 -> 2021-10; >= 0.7 in 2021-11 -> end; 50/50
  equal-risk monthly blend with CHIMERA > 1.42; whole-period Sharpe > 0 at 2x costs.
Control (must NOT pass): RANDOM -- GATED's days, direction by coin flip.
Data: SPY 1-minute bars already cached in data/minute (Alpaca SIP, raw prices), full days only;
      VIX daily closes from CBOE.

Run (repo root):
    python3.10 scripts/archive/late_trend.py --smoke
    python3.10 scripts/archive/late_trend.py | tee logs/archive/late_trend.txt
"""
import argparse
import glob
import os
import sys
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, HERE)
import fx_screen as fx  # noqa: E402
import structural_screen as ss  # noqa: E402
import insure_screen as ins  # noqa: E402  (CBOE loader)

WINS = (fx.EARLY, fx.RECENT)
PER_SIDE_PTS = 0.25 + 2.50 / 50          # ES points: 1 tick + $2.50 commission
TGT = 0.10


def load_days():
    """-> DataFrame per full trading day: prev (yesterday's last bar close), p1 (3:29 close),
    p2 (3:30 close), p3 (3:59 close)."""
    fs = sorted(glob.glob(os.path.join(ROOT, "data", "minute", "SPY_*_sip.csv.gz")))
    if not fs:
        sys.exit("  no SPY minute files in data/minute (run scripts/archive/spy_noise_band.py once)")
    df = pd.concat([pd.read_csv(f, index_col=0, parse_dates=True) for f in fs]).sort_index()
    df = df[~df.index.duplicated(keep="last")]
    mod = df.index.hour * 60 + df.index.minute
    df = df[(mod >= 570) & (mod < 960)]
    mod = df.index.hour * 60 + df.index.minute
    day = df.index.normalize()
    n = df.groupby(day).size()
    pick = lambda m: df["close"][mod == m].groupby(day[mod == m]).last()  # noqa: E731
    T = pd.concat([pick(929), pick(930), pick(959)], axis=1, keys=["p1", "p2", "p3"])
    T = T[n.reindex(T.index) >= 380].dropna()
    T["prev"] = T["p3"].shift(1)
    return T.dropna()


def engine(T, vix, cmult=1.0, mode="gated", seed=0):
    """mode: gated | always | calm | random (gated days, coin-flip direction). -> daily net returns."""
    r = T["p1"] / T["prev"] - 1
    med = vix.rolling(252, min_periods=200).median()
    hot = (vix > med).shift(1).reindex(T.index).fillna(False).astype(bool)   # known the evening before
    side = np.sign(r)
    if mode == "random":
        side = pd.Series(np.random.default_rng(seed).choice([-1.0, 1.0], len(T)), T.index)
    on = {"gated": hot, "random": hot, "calm": ~hot, "always": pd.Series(True, T.index)}[mode]
    side = side.where(on, 0.0)
    gross = side * (T["p3"] / T["p2"] - 1)
    cost = side.abs() * 2 * PER_SIDE_PTS / (10.0 * T["p2"]) * cmult
    return gross - cost, gross, side


def to_vol(x):
    sd = x.std() * np.sqrt(252)
    return (x * (TGT / sd), TGT / sd) if sd > 0 else (x, 1.0)


def passed(d, x2):
    return bool(d["s0"] >= 0.5 and d["s1"] >= 0.7 and d["blend"] > ss.CHIM_SH and ss.sh_d(x2) > 0)


def report(T, vix):
    print(f"  {len(T):,} full days {T.index[0].date()} -> {T.index[-1].date()}")
    print(ss.HDR + "trades  bp/trade before cost (t)  leverage")
    out = {}
    for name, mode in (("GATED (judged)", "gated"), ("ALWAYS (info)", "always"), ("CALM (info)", "calm"),
                       ("ctl RANDOM", "random")):
        net, gross, side = engine(T, vix, mode=mode)
        net2, _, _ = engine(T, vix, cmult=2.0, mode=mode)
        x, lev = to_vol(net)
        g = gross[side != 0]
        t = g.mean() / g.std() * np.sqrt(len(g)) if len(g) > 30 else np.nan
        d = ss.line(name, x, WINS, f"{len(g):5d}  {g.mean()*1e4:+6.2f} ({t:+.1f})  {lev:4.1f}x")
        out[mode] = (passed(d, net2), x, ss.sh_d(net2))
    print(f"  GATED at 2x costs: whole Sharpe {out['gated'][2]:+.2f}")
    print("\n  by year, % at 10% vol:   GATED  ALWAYS    CALM")
    for y in sorted(set(T.index.year)):
        row = [((1 + out[m][1][out[m][1].index.year == y]).prod() - 1) * 100 for m in ("gated", "always", "calm")]
        print(f"    {y}                  " + "  ".join(f"{v:+6.1f}" for v in row))
    print("\n  pass = GATED Sharpe >= 0.5 (2016-01 -> 2021-10) AND >= 0.7 (2021-11 -> end) AND blend with CHIMERA"
          " > 1.42 AND whole Sharpe > 0 at 2x costs")
    ok, okc = out["gated"][0], out["random"][0]
    print(f"  VERDICT: GATED {'PASS -> owes the real test on 2004-2015 (QuantConnect)' if ok else 'FAIL -> closed'}"
          f" | control RANDOM {'PASSED (bad!)' if okc else 'fails (good)'}")
    return ok, okc


def smoke():
    days = pd.bdate_range("2016-01-04", "2026-11-06")
    n = len(days)
    for label, k in (("NOISE (everything should FAIL)", 0.0),
                     ("PLANTED (last half hour follows the day on high-VIX days: GATED should PASS)", 0.12)):
        rng = np.random.default_rng(8)
        lv = np.zeros(n)
        for t in range(1, n):
            lv[t] = 0.99 * lv[t - 1] + rng.normal(0, 0.05)
        vix = pd.Series(17 * np.exp(lv), days)
        hot = (vix > vix.rolling(252, min_periods=200).median()).shift(1).fillna(False).values
        sig = vix.values / 100 / np.sqrt(252)
        a = rng.normal(0, 1, n) * sig * 0.95                     # yesterday's close -> 3:30pm
        b = rng.normal(0, 1, n) * sig * 0.28 + np.where(hot, k * a, 0.0)   # 3:30pm -> close
        px, rows = 300.0, []
        for i in range(n):
            p1 = px * (1 + a[i])
            p2 = p1 * (1 + rng.normal(0, 1) * sig[i] * 0.03)
            p3 = p2 * (1 + b[i])
            rows.append((px, p1, p2, p3))
            px = p3
        T = pd.DataFrame(rows, index=days, columns=["prev", "p1", "p2", "p3"])
        print(f"\n===== SMOKE {label}")
        report(T, vix)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    if a.smoke:
        return smoke()
    report(load_days(), ins.cboe("VIX"))


if __name__ == "__main__":
    main()
