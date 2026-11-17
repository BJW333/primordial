"""
diversifier_analysis.py -- which asset makes CHIMERA-REGIME's Sharpe go up
WITHOUT giving up its return? Runs on:
  - CHIMERA-REGIME daily equity (QC results JSON)
  - REGIME logs (momentum share per month + lock dates -> T-bill sleeve size)
  - diversifier_probe.csv (daily closes of ~40 candidates from QC)

THREE WAYS TO ADD AN ASSET
  SLEEVE   put it where the T-bills sit (no borrowing; return comes from
           replacing T-bills)
  OVERLAY  keep CHIMERA exactly as is and ADD k x the asset on margin
           (k = 20 / 35 / 50% of the account), paying T-bills + 1%/yr on the
           borrowed money. Keeps CHIMERA's full return and adds the asset's
           excess return -- the only way to raise Sharpe without lowering
           return, if the asset barely moves with CHIMERA.
  PAIRS    best 2-asset overlay (each 0-50%, 10% steps), PICKED on
           2017-03 -> 2021-05 and CHECKED on 2021-06 -> 2026-05.

Sharpe = return above T-bills (BIL) / volatility, daily, annualized.
"""
import argparse
import itertools
import json
import re

import numpy as np
import pandas as pd

BORROW = 0.01 / 252
SPLIT = pd.Timestamp("2021-06-01")


def equity(fn):
    j = json.load(open(fn))
    v = j["charts"]["Strategy Equity"]["series"]["Equity"]["values"]
    # QC stamps each day's close at 05:00 UTC (midnight New York) of the NEXT
    # day: move every point back 6 hours so it lands on its real trading day
    t = pd.to_datetime([x[0] for x in v], unit="s") - pd.Timedelta(hours=6)
    s = pd.Series([x[4] for x in v], index=t.normalize())
    return s[~s.index.duplicated(keep="last")].sort_index()


def sleeve_from_logs(fn, idx):
    ev = []
    for line in open(fn):
        m = re.search(r"^(\d{4}-\d\d-\d\d) \S+ \S+: momentum (\d+)%", line)
        if m:
            ev.append((pd.Timestamp(m[1]), "share", int(m[2]) / 100))
        m = re.search(r"^(\d{4}-\d\d-\d\d) \S+ \S+: up .* locked", line)
        if m:
            ev.append((pd.Timestamp(m[1]), "lock", None))
    ev.sort()
    out, j, share, locked = [], 0, 0.7, False
    for d in idx:
        while j < len(ev) and ev[j][0] < d:
            if ev[j][1] == "share":
                share, locked = ev[j][2], False
            else:
                locked = True
            j += 1
        out.append(0.0 if locked else 1 - share)
    return pd.Series(out, idx)


def stats(r, rf):
    r, rf = r.dropna(), rf.reindex(r.dropna().index)
    a = (1 + r).prod() ** (252 / len(r)) - 1
    ex = r - rf
    s = ex.mean() / ex.std() * np.sqrt(252)
    e = (1 + r).cumprod()
    return a, s, (e / e.cummax() - 1).min()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chimera", required=True)
    ap.add_argument("--logs", required=True)
    ap.add_argument("--probe", required=True)
    a = ap.parse_args()

    C = equity(a.chimera)
    px = pd.read_csv(a.probe, index_col=0, parse_dates=True)
    px.index = px.index.normalize()
    # QC's equity curve has weekend points: align to real trading days FIRST
    tdays = px.index[px["SPY"].notna()] if "SPY" in px else px.index
    tdays = tdays[(tdays >= C.index[0]) & (tdays <= C.index[-1])]
    rc = C.reindex(C.index.union(tdays)).ffill().reindex(tdays).pct_change()
    R = px.reindex(tdays).pct_change(fill_method=None)
    idx = tdays[(tdays >= "2017-03-01")]
    rc, R = rc.reindex(idx).fillna(0), R.reindex(idx)
    rf = R["BIL"].fillna(0).clip(-0.002, 0.002)
    sleeve = sleeve_from_logs(a.logs, idx)
    base = stats(rc, rf)
    mc = (1 + rc).resample("ME").prod() - 1
    worst_m = mc.nsmallest(10).index
    yrs = [2018, 2022, 2023]
    print(f"  CHIMERA-REGIME {idx[0].date()} -> {idx[-1].date()}: {base[0]*100:.1f}%/yr, "
          f"Sharpe {base[1]:.2f}, worst {base[2]*100:.1f}% | avg T-bill sleeve {sleeve.mean():.0%}")
    print(f"  CHIMERA's 10 worst months average {mc[worst_m].mean()*100:+.1f}%")

    rows = []
    for t in R.columns:
        if t == "BIL":
            continue
        x = R[t]
        ok = x.notna()
        if ok.sum() < 504:
            continue
        xs = x[ok].fillna(0)
        st = stats(xs, rf)
        both = pd.concat([rc[ok], xs], axis=1)
        cd = both.corr().iloc[0, 1]
        mm = (1 + both).resample("ME").prod() - 1
        cm = mm.corr().iloc[0, 1]
        wm = mm.reindex(worst_m).dropna()
        bad = wm.iloc[:, 1].mean() if len(wm) else np.nan
        yr = {y: ((1 + xs[xs.index.year == y]).prod() - 1) for y in yrs}
        xf = x.fillna(rf)                      # before launch: behaves like T-bills
        sl = stats(rc + sleeve * (xf - rf), rf)
        ov = {k: stats(rc + k * (xf - rf - BORROW), rf) for k in (0.20, 0.35, 0.50)}
        rows.append(dict(asset=t, start=xs.index[0].date(), cagr=st[0], sharpe=st[1], worst=st[2],
                         corr_d=cd, corr_m=cm, bad_months=bad, y2018=yr[2018], y2022=yr[2022],
                         y2023=yr[2023], sleeve_sh=sl[1], sleeve_cagr=sl[0], sleeve_dd=sl[2],
                         **{f"ov{int(k*100)}_sh": v[1] for k, v in ov.items()},
                         **{f"ov{int(k*100)}_cagr": v[0] for k, v in ov.items()},
                         **{f"ov{int(k*100)}_dd": v[2] for k, v in ov.items()}))
    T = pd.DataFrame(rows).set_index("asset")

    pd.set_option("display.width", 250)
    print("\n  ===== 1 EACH ASSET ALONE vs CHIMERA (sorted by monthly correlation) =====")
    v = T.sort_values("corr_m")[["start", "cagr", "sharpe", "worst", "corr_d", "corr_m",
                                  "bad_months", "y2018", "y2022", "y2023"]].copy()
    for c in ["cagr", "worst", "bad_months", "y2018", "y2022", "y2023"]:
        v[c] = (v[c] * 100).round(1)
    for c in ["sharpe", "corr_d", "corr_m"]:
        v[c] = v[c].round(2)
    print(v.to_string())
    print("  bad_months = asset's average return in CHIMERA's 10 worst months")

    print(f"\n  ===== 2 ADDED TO CHIMERA (base Sharpe {base[1]:.2f}, {base[0]*100:.1f}%/yr, "
          f"worst {base[2]*100:.1f}%) -- top 15 by 35% overlay Sharpe =====")
    w = T.sort_values("ov35_sh", ascending=False).head(15)
    out = pd.DataFrame({
        "sleeve Sharpe": w.sleeve_sh.round(2), "sleeve CAGR": (w.sleeve_cagr * 100).round(1),
        "sleeve worst": (w.sleeve_dd * 100).round(1),
        "+20% Sharpe": w.ov20_sh.round(2), "+35% Sharpe": w.ov35_sh.round(2),
        "+35% CAGR": (w.ov35_cagr * 100).round(1), "+35% worst": (w.ov35_dd * 100).round(1),
        "+50% Sharpe": w.ov50_sh.round(2), "+50% CAGR": (w.ov50_cagr * 100).round(1),
        "+50% worst": (w.ov50_dd * 100).round(1)})
    print(out.to_string())

    print("\n  ===== 3 BEST PAIR OF OVERLAYS: picked 2017-2021, checked 2021-2026 =====")
    cands = list(T.sort_values("ov35_sh", ascending=False).head(10).index)
    first, second = idx < SPLIT, idx >= SPLIT
    grid = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5]
    best = None
    for a1, a2 in itertools.combinations(cands, 2):
        x1, x2 = R[a1].fillna(rf) - rf - BORROW, R[a2].fillna(rf) - rf - BORROW
        for w1, w2 in itertools.product(grid, grid):
            if w1 + w2 == 0 or w1 + w2 > 0.6:
                continue
            r = rc + w1 * x1 + w2 * x2
            s1 = stats(r[first], rf[first])
            if s1[0] < stats(rc[first], rf[first])[0] - 0.005:
                continue
            if best is None or s1[1] > best[0]:
                best = (s1[1], a1, w1, a2, w2)
    if best:
        _, a1, w1, a2, w2 = best
        r = rc + w1 * (R[a1].fillna(rf) - rf - BORROW) + w2 * (R[a2].fillna(rf) - rf - BORROW)
        for nm, m in (("pick 2017-03 -> 2021-05", first), ("CHECK 2021-06 -> 2026-05", second),
                      ("full period", np.ones(len(idx), bool))):
            b, s = stats(rc[m], rf[m]), stats(r[m], rf[m])
            print(f"    {nm:<26} CHIMERA {b[0]*100:5.1f}% / {b[1]:.2f} / {b[2]*100:5.1f}%  ->  "
                  f"+{w1:.0%} {a1} +{w2:.0%} {a2}: {s[0]*100:5.1f}% / {s[1]:.2f} / {s[2]*100:5.1f}%")
        y = lambda r: (1 + r).groupby(r.index.year).prod() - 1  # noqa: E731
        print("    by year: " + "  ".join(f"{yy}: {cb*100:+.0f}/{cn*100:+.0f}"
                                         for yy, cb, cn in zip(y(rc).index, y(rc), y(r))))


if __name__ == "__main__":
    main()
