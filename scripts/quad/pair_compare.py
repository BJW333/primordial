"""How two QuantConnect backtests move together. usage: python3 pair_compare.py A.json nameA B.json nameB"""
import json, sys
import numpy as np, pandas as pd
def curve(path, key="Strategy Equity", ser="Equity"):
    d = json.load(open(path)); vals = d["charts"][key]["series"][ser]["values"]
    ts = pd.to_datetime([v[0] for v in vals], unit="s", utc=True).tz_convert("America/New_York"); s = pd.Series([v[-1] for v in vals], index=ts, dtype=float)
    x = s[ts.strftime("%H:%M") == "00:00"]                       # midnight points carry the previous day's close
    q = pd.Series(x.values, index=x.index.normalize().tz_localize(None) - pd.Timedelta(days=1)); q = q[~q.index.duplicated(keep="last")]
    return q[q.index.dayofweek < 5], d
def st(e):
    r = e.pct_change().dropna(); yrs = (e.index[-1] - e.index[0]).days / 365.25; dd = e / e.cummax() - 1
    return dict(ret=((e.iloc[-1] / e.iloc[0]) ** (1 / yrs) - 1) * 100, vol=r.std() * 252 ** .5 * 100, sharpe=r.mean() / r.std() * 252 ** .5, maxdd=dd.min() * 100, worst_day=r.min() * 100, worst_month=e.resample("ME").last().pct_change().min() * 100)
def yrs(e):
    y = e.groupby(e.index.year).last(); return ((y / y.shift(1).fillna(e.iloc[0]) - 1) * 100).round(0).astype(int).to_dict()
pa, na, pb, nb = sys.argv[1:5]
a, da = curve(pa); b, db = curve(pb); bench, _ = curve(pa, "Benchmark", "Benchmark")
idx = a.index.intersection(b.index); idx = idx[idx.isin(bench.index)]; a, b, bench = a.loc[idx], b.loc[idx], bench.loc[idx]
# drop non-trading weekdays (holidays: no move in either equity book and none in the benchmark)
keep = bench.pct_change().fillna(1) != 0; keep.iloc[0] = True; a, b, bench = a[keep], b[keep], bench[keep]
ra, rb, rs = a.pct_change().dropna(), b.pct_change().dropna(), bench.pct_change().dropna()
print("overlap:", a.index[0].date(), "->", a.index[-1].date(), len(a), "days")
for n, e in [(na, a), (nb, b), ("S&P 500 (SPY)", bench)]: print("  %-14s" % n, {k: round(float(v), 2) for k, v in st(e).items()}, yrs(e))
print("daily correlation %s vs %s: %.2f | monthly: %.2f | weekly: %.2f" % (na, nb, ra.corr(rb), a.resample("ME").last().pct_change().corr(b.resample("ME").last().pct_change()), a.resample("W").last().pct_change().corr(b.resample("W").last().pct_change())))
print("daily correlation with SPY: %s %.2f, %s %.2f | monthly: %.2f, %.2f" % (na, ra.corr(rs), nb, rb.corr(rs), a.resample("ME").last().pct_change().corr(bench.resample("ME").last().pct_change()), b.resample("ME").last().pct_change().corr(bench.resample("ME").last().pct_change())))
for n1, r1, n2, r2 in [(na, ra, nb, rb), (nb, rb, na, ra)]:
    w = r1.nsmallest(30).index; print("on %s's 30 worst days (avg %.2f%%): %s averaged %.2f%%, fell on %d of 30; its normal day %.2f%%" % (n1, r1.loc[w].mean() * 100, n2, r2.loc[w].mean() * 100, (r2.loc[w] < 0).sum(), r2.mean() * 100))
w = rs.nsmallest(30).index; print("on SPY's 30 worst days (avg %.2f%%): %s %.2f%%, %s %.2f%%" % (rs.loc[w].mean() * 100, na, ra.loc[w].mean() * 100, nb, rb.loc[w].mean() * 100))
ma, mb = a.resample("ME").last().pct_change().dropna(), b.resample("ME").last().pct_change().dropna()
print("months: both down %d, only %s down %d, only %s down %d, both up %d (of %d)" % (((ma < 0) & (mb < 0)).sum(), na, ((ma < 0) & (mb >= 0)).sum(), nb, ((ma >= 0) & (mb < 0)).sum(), ((ma >= 0) & (mb >= 0)).sum(), len(ma)))
dda, ddb = a / a.cummax() - 1, b / b.cummax() - 1
print("days more than 5%% under water: %s %.0f%%, %s %.0f%%, both at once %.0f%% (if unrelated: %.0f%%)" % (na, (dda < -.05).mean() * 100, nb, (ddb < -.05).mean() * 100, ((dda < -.05) & (ddb < -.05)).mean() * 100, (dda < -.05).mean() * (ddb < -.05).mean() * 100))
print("worst drop dates: %s %s (%.1f%%; %s then at %.1f%%) | %s %s (%.1f%%; %s then at %.1f%%)" % (na, dda.idxmin().date(), dda.min() * 100, nb, ddb.loc[dda.idxmin()] * 100, nb, ddb.idxmin().date(), ddb.min() * 100, na, dda.loc[ddb.idxmin()] * 100))
print("mixes, re-set monthly:")
R = pd.concat([ra, rb], axis=1, keys=["a", "b"]).dropna(); month = R.index.to_period("M")
for wa in [1.0, 0.75, 0.5, 0.25, 0.0]:
    eq = [1.0]; va, vb = wa, 1 - wa; last = None
    for (t, row), m in zip(R.iterrows(), month):
        if m != last: tot = va + vb; va, vb = tot * wa, tot * (1 - wa); last = m
        va *= 1 + row.a; vb *= 1 + row.b; eq.append(va + vb)
    e = pd.Series(eq[1:], index=R.index); s = st(e); print("  %3.0f%% %s / %3.0f%% %s: %5.1f%% a year, worst drop %5.1f%%, Sharpe %.2f, worst day %.1f%%, worst month %.1f%% | %s" % (wa * 100, na, (1 - wa) * 100, nb, s["ret"], s["maxdd"], s["sharpe"], s["worst_day"], s["worst_month"], yrs(e)))
rc = ra.rolling(126).corr(rb).dropna(); print("6-month rolling daily correlation: min %.2f, median %.2f, max %.2f, latest %.2f" % (rc.min(), rc.median(), rc.max(), rc.iloc[-1]))
