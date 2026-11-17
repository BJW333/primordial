"""signal_bench2_notes.py -- AFTER-THE-VERDICT descriptions of batch 2's four KEEPs (which funds, which years, how
the trade itself would have behaved). Info only: no rule is judged or changed here. Written after
logs/signal_bench2.txt existed. Run: python3.10 scripts/signal_bench2_notes.py >> logs/signal_bench2.txt
"""
import os, sys, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "archive"))
import signal_bench as sb, signal_bench2 as b2
sh = sb.sh
print("===== #69 overnight persistence, funds")
s = b2.sig_69(); x, b = s["run"](); idx = s["index"]
d = os.path.join(b2.DATA, "pivot_x"); names = sorted(f[:-4] for f in os.listdir(d) if f.endswith(".csv") and f[:-4] not in b2.FUNDS_NOT)
O = pd.DataFrame({n: pd.read_csv(os.path.join(d, n + ".csv"), index_col=0, parse_dates=True)["open"] for n in names})
C = pd.DataFrame({n: pd.read_csv(os.path.join(d, n + ".csv"), index_col=0, parse_dates=True)["close"] for n in names})
on = (O / C.shift(1) - 1); on = on.where(on.abs() < 0.3); idr = (C / O - 1)
on = on[on.notna().sum(1) >= 20]; idr = idr.reindex(on.index)
me = b2.month_ends(on.index); onv, idv = on.values, idr.values
cnt = {}; xs = []; ds = []; dates = []
for a, e in zip(me[:-1], me[1:]):
    if a < 63: continue
    w = onv[a-62:a+1]; el = np.flatnonzero(np.isfinite(w).sum(0) >= 50)
    if len(el) < 15: continue
    top = el[np.argsort(np.nanmean(w[:, el], 0))[-5:]]
    for j in top: cnt[names[j]] = cnt.get(names[j], 0) + 1
    xs.append(np.nan_to_num(np.nanmean(onv[a+1:e+1][:, top], 1))); ds.append(np.nan_to_num(np.nanmean(idv[a+1:e+1][:, top], 1))); dates.append(on.index[a+1:e+1])
xs, ds, dates = np.concatenate(xs), np.concatenate(ds), np.concatenate(dates)
print("  most picked:", sorted(cnt.items(), key=lambda z: -z[1])[:14])
print(f"  picks: overnight {xs.mean()*252*100:+.1f}%/yr, SAME picks in the daytime {ds.mean()*252*100:+.1f}%/yr, held all day {(xs+ds).mean()*252*100:+.1f}%/yr")
yr = pd.Series(x - b, idx).groupby(idx.year).apply(lambda z: sh(z.values, 252))
print("  score by period:", {k: round(sh((x-b)[(idx.year>=k0)&(idx.year<=k1)],252),2) for k,(k0,k1) in {"2000-07":(2000,2007),"2008-14":(2008,2014),"2015-20":(2015,2020),"2021-26":(2021,2026)}.items()})
LIQ = [n for n in ["SPY","QQQ","IWM","DIA","EEM","EFA","TLT","IEF","HYG","LQD","GLD","SLV","XLB","XLE","XLF","XLI","XLK","XLP","XLU","XLV","XLY","GDX","FXI","EWZ","EWJ","VNQ","USO","EMB","TIP","SHY"] if n in names]
cols = [names.index(n) for n in LIQ]; xl, bl = [], []; dl = []
for a, e in zip(me[:-1], me[1:]):
    if a < 63: continue
    w = onv[a-62:a+1][:, cols]; el = np.flatnonzero(np.isfinite(w).sum(0) >= 50)
    if len(el) < 12: continue
    top = el[np.argsort(np.nanmean(w[:, el], 0))[-5:]]; H = onv[a+1:e+1][:, cols]
    xl.append(np.nan_to_num(np.nanmean(H[:, top], 1)) - 0.0002); bl.append(np.nan_to_num(np.nanmean(H[:, el], 1)) - 0.0002); dl.append(on.index[a+1:e+1])
xl, bl, dl = np.concatenate(xl), np.concatenate(bl), pd.DatetimeIndex(np.concatenate(dl))
print(f"  30 most liquid funds only: score {sh(xl-bl,252):+.2f}, own Sharpe after 1 bp a side {sh(xl,252):+.2f}, picks {(xl.mean()+0.0002)*252*100:+.1f}%/yr vs all {(bl.mean()+0.0002)*252*100:+.1f}%/yr before costs; since 2015: score {sh((xl-bl)[dl.year>=2015],252):+.2f}, own {sh(xl[dl.year>=2015],252):+.2f}")
print("===== #67 new-listing sag")
s = b2.sig_67(); x, b = s["run"](); idx = s["index"]; act = x != 0
dd = pd.Series((x - b), idx)[act]
print("  seasoned minus new, % a month after the coin's trading cost, by year:", {int(k): round(v.mean()*30*100,1) for k, v in dd.groupby(dd.index.year)})
print(f"  own (Bitcoin minus new coins, after cost): {x[act].mean()*365*100:+.0f}%/yr on active days, swing {x[act].std()*np.sqrt(365)*100:.0f}%, worst day {x.min()*100:+.0f}%, days active {act.mean()*100:.0f}%")
eq = np.cumprod(1 + x); print(f"  worst drop of the short-new / long-Bitcoin book: {((eq/np.maximum.accumulate(eq))-1).min()*100:.0f}%")
print("===== #65 funding carry with a switch")
fd = b2.fund_daily(); f7 = fd.rolling(7).mean().shift(1) * 365; on_ = f7 > 0.10
tb = sb.fred("TB3MS"); tbd = (tb.reindex(pd.date_range(tb.index[0], fd.index[-1])).ffill() / 100 / 365).reindex(fd.index)
for y, g in fd.groupby(fd.index.year):
    o = on_.reindex(g.index).fillna(False)
    print(f"  {y}: funding all year {g.sum()*100:+5.1f}% | switch on {o.mean()*100:3.0f}% of days | earned while on {g[o].sum()*100:+5.1f}% | T-bills {tbd.reindex(g.index).sum()*100:4.1f}% | switches {int(o.astype(int).diff().abs().sum())}")
print("===== #55 Treasury month-end on TLT")
r = sb.px_ret("TLT"); pos = b2.last_n_of_month(r.index, 4); xr = pos * r - 0.0001 * pos.diff().abs().fillna(0)
print(f"  held 4 days a month: {xr.mean()*252*100:+.1f}%/yr, Sharpe {sh(xr.values,252):+.2f}; the other days of the month: {(r*(1-pos)).mean()*252*100:+.1f}%/yr; TLT all days {r.mean()*252*100:+.1f}%/yr")
eq = (1 + xr).cumprod(); print(f"  worst drop {((eq/eq.cummax())-1).min()*100:.0f}%; Sharpe 2002-2012 {sh(xr[:'2012'].values,252):+.2f}, 2013-2020 {sh(xr['2013':'2020'].values,252):+.2f}, 2021-2026 {sh(xr['2021':].values,252):+.2f}")
print("  by year %:", {int(k): round(v.sum()*100,1) for k, v in xr.groupby(xr.index.year)})
ri = sb.px_ret("IEF"); pi = b2.last_n_of_month(ri.index, 4); xi = pi*ri
print(f"  same rule on the 7-10 year fund (IEF): Sharpe {sh(xi.values,252):+.2f}, {xi.mean()*252*100:+.1f}%/yr")
for n in (2,3,5,6):
    p2 = b2.last_n_of_month(r.index, n); print(f"  last {n} days: Sharpe {sh((p2*r).values,252):+.2f}", end=";")
print()
import fx_screen as fx
chim = pd.Series(fx.CHIM); chim.index = pd.PeriodIndex(chim.index, freq="M")
m = xr.groupby(xr.index.to_period("M")).sum(); j = pd.concat([chim.rename("c"), m.rename("s")], axis=1).dropna()
print(f"  monthly correlation with CHIMERA {j.c.corr(j.s):+.2f} over {len(j)} months; average in CHIMERA's months below -3%: {j.s[j.c < -0.03].mean()*100:+.2f}%")
