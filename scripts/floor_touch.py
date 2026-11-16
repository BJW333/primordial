#!/usr/bin/env python3
"""
floor_touch.py -- FLOOR_TOUCH, stage 1 of Blake's idea (2026-11-16): buy the S&P 500 when it
falls to the bottom of the day's expected range, hold to the close.
PRE-REGISTERED 2026-11-16 (prereg/FLOOR_TOUCH_PREREG.md), before any of these rules was run on
real prices. No tuning after results.

The idea in full: option prices give the day's expected range; option market makers' positions
give a ceiling and a floor; when the two line up, trade the reversal. Stage 1 tests the part
that free data can test: the expected range from the VIX, on the SPY minutes already on disk,
plus two things that sorted trades in earlier Primordial work (quiet volume, dip count). The
market-maker ceiling / floor needs option-chain history and is stage 2.

HONEST NOTE: spy_noise_band.py and late_trend.py were already run on these same 2016-2026
minutes. I know that leaving the normal intraday range tended to CONTINUE slightly, and that
a VIX stand-in for dealer positioning separated nothing. So this run is KILL-ONLY: a FAIL closes
stage 1; a PASS only earns stage 2.

Rule (one trade a day at most, long only, flat overnight)
  floor    = yesterday's close x (1 - yesterday's VIX / 100 / sqrt(252))   (one day's expected move)
  day      counts only if it OPENS above the floor
  touch    first 1-minute bar, 9:30 -> 3:29pm, whose low is at or under the floor
  BASE     buy at the close of the NEXT minute bar; sell at the close of the 3:59 bar
  QUIET    BASE, only on the quieter half of touches. Volume ratio = the 30 minutes of volume ending
           at the touch / the usual volume for that clock window (median of the previous 20 full
           days). QUIET = ratio under the median ratio of all EARLIER floor touches (needs 20).
           (Set from counts alone, before any return was seen: a plain "ratio under 1.0" fired on
           only 11% of touches, 42 trades, too few to judge. The market is rarely quiet in absolute
           terms while it is falling to the floor.)
  DIPCOUNT do not buy the touch. On 5-minute closes: a low = a close under both neighbours; buy
           one minute after the bar that confirms the THIRD OR LATER lower low in a row (each low
           within 2 hours of the last), where that low closed at or under the floor; confirmed
           by 3:29pm; sell at the close        (the combo screen's dip_count, same definition)
  BOTH     DIPCOUNT, only if the volume ratio at the confirming bar is under the median ratio of
           all EARLIER DIPCOUNT signals (needs 20)
  size     every trade sized to the same expected swing: 1% / the day's expected move
  costs    priced as E-mini S&P futures, as late_trend: 1 tick + $2.50 per side
  Rows are shown scaled to 10% yearly volatility (one constant per row; printed as leverage).
Info rows (not judged): BASE_FLAT (no sizing), HALF and WIDE (floor at 0.5x and 1.5x the expected
  move), CEIL (the mirror: sell short at the top of the range, buy back at the close).
PASS (all, per judged row): >= 100 trades; Sharpe >= 0.5 in 2016-01 -> 2021-10; >= 0.7 in
  2021-11 -> end; 50/50 equal-risk monthly blend with CHIMERA > 1.42; whole Sharpe > 0 at 2x costs.
  QUIET / DIPCOUNT / BOTH count as an improvement only if they pass AND beat BASE's whole Sharpe.
Control (must NOT pass): RANDOM -- as many trades as BASE, on random days, at BASE's clock times.
Data: SPY 1-minute bars in data/minute (Alpaca SIP, raw prices), full days only; VIX daily closes
      from CBOE (data/volidx/VIX.csv).

Run (repo root):
    python3.10 scripts/floor_touch.py --smoke
    python3.10 scripts/floor_touch.py --counts        # how often each rule fires; no returns
    python3.10 scripts/floor_touch.py --run | tee logs/floor_touch.txt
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
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, "archive"))
import fx_screen as fx  # noqa: E402
import structural_screen as ss  # noqa: E402
import insure_screen as ins  # noqa: E402  (CBOE loader)

WINS = (fx.EARLY, fx.RECENT)
PER_SIDE_PTS = 0.25 + 2.50 / 50          # ES points: 1 tick + $2.50 commission
TGT = 0.10
NB = 390                                  # 1-minute bars, 9:30 -> 3:59
LAST_SIG = 359                            # last signal bar = 3:29pm; fill on the 3:30 bar
MIN_TRADES = 100
JUDGED = ("BASE", "QUIET", "DIPCOUNT", "BOTH")


# ------------------------------------------------------------------ data
def load_real():
    """-> dict: days (DatetimeIndex of full days), O H L C V arrays (days x 390), prev (the
    previous trading day's last regular-hours close, half days included)."""
    fs = sorted(glob.glob(os.path.join(ROOT, "data", "minute", "SPY_*_sip.csv.gz")))
    if not fs:
        sys.exit("  no SPY minute files in data/minute")
    df = pd.concat([pd.read_csv(f, index_col=0, parse_dates=True) for f in fs]).sort_index()
    df = df[~df.index.duplicated(keep="last")]
    mod = df.index.hour * 60 + df.index.minute
    df = df[(mod >= 570) & (mod < 960)]
    pos = (df.index.hour * 60 + df.index.minute - 570).to_numpy()
    day = df.index.normalize()
    last_close = df["close"].groupby(day).last()                 # every session, half days too
    n = df.groupby(day).size()
    has0 = pd.Series(pos == 0, index=day).groupby(level=0).any()
    full = n.index[(n >= 380) & has0.reindex(n.index).fillna(False)]
    di = pd.Series(np.arange(len(full)), index=full)
    keep = day.isin(full)
    r, c = di.reindex(day[keep]).to_numpy(), pos[keep]
    M = {}
    for k in ("open", "high", "low", "close", "volume"):
        a = np.full((len(full), NB), np.nan)
        a[r, c] = df[k].to_numpy()[keep]
        M[k[0].upper()] = a
    C = pd.DataFrame(M["C"]).ffill(axis=1).to_numpy()            # a missing minute = last price
    for k in ("O", "H", "L"):
        M[k] = np.where(np.isnan(M[k]), C, M[k])
    M["C"], M["V"] = C, np.nan_to_num(M["V"])
    M["days"] = full
    M["prev"] = last_close.shift(1).reindex(full).to_numpy()
    return M


def day_sigma(M, vix):
    """one day's expected move as a fraction, from YESTERDAY's VIX close."""
    return (vix.shift(1).reindex(M["days"]) / 100 / np.sqrt(252)).to_numpy()


# ------------------------------------------------------------------ rules
def quiet_ratio(V, d, t):
    """volume in the 30 minutes ending at bar t / median of the same window, previous 20 days."""
    if d < 20:
        return np.nan
    a = max(0, t - 29)
    base = np.median(V[d - 20:d, a:t + 1].sum(axis=1))
    return V[d, a:t + 1].sum() / base if base > 0 else np.nan


def third_lower_low(c5, floor):
    """5-minute closes -> index of the bar that CONFIRMS the first third-or-later lower low in a
    row whose close is at or under the floor; -1 if none. Mirrors combo_screen's dip_count."""
    prev_low, prev_j, run = np.nan, -99, 0
    for j in range(1, len(c5) - 1):
        if c5[j] < c5[j - 1] and c5[j] < c5[j + 1]:
            run = run + 1 if (c5[j] < prev_low and j - prev_j <= 24) else 0
            prev_low, prev_j = c5[j], j
            if run >= 2 and c5[j] <= floor:
                return j + 1
    return -1


def quieter(r):
    """True where a volume ratio is under the median of all EARLIER ratios (at least 20 of them)."""
    return (r < r.shift(1).expanding(min_periods=20).median()).fillna(False)


def find_trades(M, sig, k=1.0, side="floor"):
    """-> DataFrame per event day: d (day number), t (touch bar), tq (quiet at touch),
    e (DIPCOUNT signal bar or -1), eq (quiet at e)."""
    O, H, L, C, V, prev = M["O"], M["H"], M["L"], M["C"], M["V"], M["prev"]
    rows = []
    for d in range(len(M["days"])):
        if not (np.isfinite(prev[d]) and np.isfinite(sig[d])):
            continue
        if side == "floor":
            lvl = prev[d] * (1 - k * sig[d])
            if not O[d, 0] > lvl:
                continue
            hit = np.flatnonzero(L[d, :LAST_SIG + 1] <= lvl)
        else:
            lvl = prev[d] * (1 + k * sig[d])
            if not O[d, 0] < lvl:
                continue
            hit = np.flatnonzero(H[d, :LAST_SIG + 1] >= lvl)
        if not len(hit):
            continue
        t = int(hit[0])
        e, eq = -1, np.nan
        if side == "floor" and k == 1.0:
            j = third_lower_low(C[d, 4::5], lvl)
            if j >= 0 and 5 * j + 4 <= LAST_SIG:
                e = 5 * j + 4
                eq = quiet_ratio(V, d, e)
        rows.append((d, t, quiet_ratio(V, d, t), e, eq))
    return pd.DataFrame(rows, columns=["d", "t", "tq", "e", "eq"])


def daily(M, sig, d, bar, cmult=1.0, short=False, sized=True):
    """trades (day numbers d, signal bars bar) -> (daily net return series, gross per trade)."""
    C = M["C"]
    d, bar = np.asarray(d, int), np.asarray(bar, int)
    px = C[d, bar + 1]
    gross = (C[d, NB - 1] / px - 1) * (-1.0 if short else 1.0)
    cost = 2 * PER_SIDE_PTS / (10.0 * px) * cmult
    w = 0.01 / sig[d] if sized else np.ones(len(d))
    x = pd.Series(0.0, M["days"])
    x.iloc[d] = w * (gross - cost)
    return x, gross


def rows_for(M, sig, seed=0):
    """-> {row name: (day numbers, signal bars, short?, sized?)}"""
    T = find_trades(M, sig)
    q = T[quieter(T.tq)]
    dc = T[T.e >= 0]
    b = dc[quieter(dc["eq"])]
    out = {"BASE": (T.d, T.t, False, True), "QUIET": (q.d, q.t, False, True),
           "DIPCOUNT": (dc.d, dc.e, False, True), "BOTH": (b.d, b.e, False, True),
           "BASE_FLAT": (T.d, T.t, False, False)}
    for nm, k in (("HALF", 0.5), ("WIDE", 1.5)):
        X = find_trades(M, sig, k=k)
        out[nm] = (X.d, X.t, False, True)
    X = find_trades(M, sig, side="ceil")
    out["CEIL"] = (X.d, X.t, True, True)
    rng = np.random.default_rng(seed)
    ok = np.flatnonzero(np.isfinite(M["prev"]) & np.isfinite(sig))
    rd = np.sort(rng.choice(ok, size=min(len(T), len(ok)), replace=False))
    out["ctl RANDOM"] = (rd, rng.permutation(T.t.to_numpy())[:len(rd)], False, True)
    return out, T


def to_vol(x):
    sd = x.std() * np.sqrt(252)
    return (x * (TGT / sd), TGT / sd) if sd > 0 else (x, 1.0)


def passed(d, n, s2x):
    return bool(n >= MIN_TRADES and d["s0"] >= 0.5 and d["s1"] >= 0.7 and d["blend"] > ss.CHIM_SH
                and s2x > 0)


def report(M, vix, quiet=False):
    sig = day_sigma(M, vix)
    R, T = rows_for(M, sig)
    days = M["days"]
    ok = int((np.isfinite(M["prev"]) & np.isfinite(sig)).sum())
    if not quiet:
        print(f"  {ok:,} full days {days[0].date()} -> {days[-1].date()}; floor touched on {len(T):,}"
              f" ({len(T)/ok*100:.0f}%), median touch at "
              f"{570 + int(T.t.median()) if len(T) else 0:d} min "
              f"({(570 + int(T.t.median()))//60 if len(T) else 0}:{(570 + int(T.t.median()))%60 if len(T) else 0:02d})")
        print(ss.HDR + "trades  bp/trade before cost (t)  win%  leverage")
    res = {}
    for name, (d, bar, short, sized) in R.items():
        n = len(d)
        if n < 30:
            if not quiet:
                print(f"  {name:<17}| too few trades ({n})")
            res[name] = dict(ok=False, n=n, sw=np.nan, x=None)
            continue
        net, gross = daily(M, sig, d, bar, short=short, sized=sized)
        net2, _ = daily(M, sig, d, bar, cmult=2.0, short=short, sized=sized)
        x, lev = to_vol(net)
        t = gross.mean() / gross.std() * np.sqrt(n)
        extra = f"{n:5d}  {gross.mean()*1e4:+6.2f} ({t:+.1f})  {(gross > 0).mean()*100:3.0f}%  {lev:4.1f}x"
        if quiet:
            dd = dict(s0=ss.sh_d(ss.w(x, WINS[0])), s1=ss.sh_d(ss.w(x, WINS[1])), sw=ss.sh_d(x),
                      blend=ss.blend_d(x)[0])
        else:
            dd = ss.line(name + (" (judged)" if name in JUDGED else ""), x, WINS, extra)
        res[name] = dict(ok=passed(dd, n, ss.sh_d(net2)), n=n, sw=dd["sw"], x=x, s2=ss.sh_d(net2),
                         bp=gross.mean() * 1e4, t=t)
    if quiet:
        return res
    print("  whole Sharpe at 2x costs: " + "  ".join(
        f"{k} {res[k]['s2']:+.2f}" for k in JUDGED if res[k]["x"] is not None))
    print("\n  by year, % at 10% vol:    " + "  ".join(f"{k:>8}" for k in JUDGED))
    for y in sorted(set(days.year)):
        vals = []
        for k in JUDGED:
            x = res[k]["x"]
            vals.append(f"{((1 + x[x.index.year == y]).prod() - 1) * 100:+8.1f}" if x is not None else "     n/a")
        print(f"    {y}                  " + "  ".join(vals))
    print("\n  pass = >= 100 trades AND Sharpe >= 0.5 (2016-01 -> 2021-10) AND >= 0.7 (2021-11 -> end) AND"
          " blend with CHIMERA > 1.42 AND whole Sharpe > 0 at 2x costs")
    base_sw = res["BASE"]["sw"]
    v = []
    for k in JUDGED:
        r = res[k]
        tag = "PASS" if r["ok"] else "FAIL"
        if r["ok"] and k != "BASE" and not (r["sw"] > base_sw):
            tag = "PASS (but no better than BASE)"
        v.append(f"{k} {tag}")
    anyp = any(res[k]["ok"] for k in JUDGED)
    print("  VERDICT: " + " | ".join(v))
    print(f"           {'-> stage 2 owed (market-maker floor from option chains)' if anyp else '-> stage 1 closed'}"
          f" | control RANDOM {'PASSED (bad!)' if res['ctl RANDOM']['ok'] else 'fails (good)'}")
    return res


def counts(M, vix):
    sig = day_sigma(M, vix)
    R, T = rows_for(M, sig)
    ok = int((np.isfinite(M["prev"]) & np.isfinite(sig)).sum())
    print(f"  {ok:,} full days {M['days'][0].date()} -> {M['days'][-1].date()}  (COUNTS ONLY, no returns)")
    for k, (d, *_r) in R.items():
        d = np.asarray(d)
        yrs = pd.Series(M["days"][d].year).value_counts().sort_index()
        early = int((M["days"][d] < pd.Timestamp(WINS[0][1])).sum())
        print(f"  {k:<11} {len(d):5d} trades  early {early:4d} / recent {len(d)-early:4d}   "
              + " ".join(f"{y % 100:02d}:{c}" for y, c in yrs.items()))
    print(f"  volume ratio at touch: median {T.tq.median():.2f}, share under 1.0 = {(T.tq < 1).mean()*100:.0f}%")


# ------------------------------------------------------------------ fake data
def fake(seed, k_bounce=0.0, k_quiet=0.0):
    """random-walk minutes sized by a fake VIX. k_bounce: after the first floor touch the rest of
    the day drifts up by k_bounce x the day's expected move. k_quiet: extra, on quiet touches."""
    rng = np.random.default_rng(seed)
    days = pd.bdate_range("2016-01-04", "2026-11-06")
    n = len(days)
    lv = np.zeros(n)
    for t in range(1, n):
        lv[t] = 0.99 * lv[t - 1] + rng.normal(0, 0.05)
    vix = pd.Series(17 * np.exp(lv), days)
    sig = (vix.shift(1) / 100 / np.sqrt(252)).to_numpy()
    u = np.linspace(-1, 1, NB) ** 2 + 0.4                         # U-shaped volume through the day
    V = u * np.exp(rng.normal(0, 0.5, (n, NB))) * 1e5 * np.exp(rng.normal(0, 0.3, (n, 1)))
    O, H, L, C = (np.zeros((n, NB)) for _ in range(4))
    prev = np.full(n, np.nan)
    px = 300.0
    for d in range(n):
        s = sig[d] if np.isfinite(sig[d]) else 0.01
        r = rng.normal(0, 0.85 * s / np.sqrt(NB + 1), NB + 1)     # +1 = the overnight step
        if np.isfinite(sig[d]) and (k_bounce or k_quiet):
            path = px * np.cumprod(1 + r)
            floor = px * (1 - s)
            hit = np.flatnonzero(path[1:LAST_SIG + 2] <= floor)
            if path[0] > floor and len(hit):
                t = int(hit[0])
                k = k_bounce + (k_quiet if (d >= 20 and quiet_ratio(V, d, t) < 1.0) else 0.0)
                m = NB - 1 - (t + 1)
                if m > 0:
                    r[t + 3:] += k * s / max(1, NB + 1 - (t + 3))
        path = px * np.cumprod(1 + r)
        prev[d] = px
        C[d] = path[1:]
        O[d] = path[:-1]
        wig = np.abs(rng.normal(0, 0.3 * s / np.sqrt(NB), NB))
        H[d] = np.maximum(O[d], C[d]) * (1 + wig)
        L[d] = np.minimum(O[d], C[d]) * (1 - wig)
        px = C[d, -1]
    prev[0] = np.nan
    return dict(days=days, O=O, H=H, L=L, C=C, V=V, prev=prev), vix


def smoke():
    print("===== SMOKE 1: NOISE (every row should FAIL)")
    report(*fake(8))
    print("\n===== SMOKE 2: PLANTED bounce after a floor touch (BASE should PASS; RANDOM should fail)")
    report(*fake(8, k_bounce=0.30))
    print("\n===== SMOKE 3: PLANTED bounce only on quiet touches (QUIET should PASS and beat BASE)")
    report(*fake(8, k_quiet=0.45))
    print("\n===== SMOKE 4: false-pass count on NOISE, 12 fake histories x 4 judged rows")
    fp = 0
    for s in range(100, 112):
        res = report(*fake(s), quiet=True)
        hit = [k for k in JUDGED if res[k]["ok"]]
        fp += len(hit)
        print(f"    history {s}: " + ("none pass" if not hit else "PASS " + ", ".join(hit)))
    print(f"  false passes: {fp} of 48")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--counts", action="store_true")
    ap.add_argument("--run", action="store_true")
    a = ap.parse_args()
    if a.smoke:
        return smoke()
    if a.counts:
        return counts(load_real(), ins.cboe("VIX"))
    if a.run:
        return report(load_real(), ins.cboe("VIX"))
    ap.print_help()


if __name__ == "__main__":
    main()
