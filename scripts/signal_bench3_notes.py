"""signal_bench3_notes.py -- AFTER-THE-VERDICT descriptions of batch 3's four KEEPs. Info only: no rule is
judged or changed here. Written after logs/signal_bench3.txt existed.
  1. #112 uses an index that is re-estimated every week, so today's file contains later knowledge. A
     sample of 136 archived releases (data/signal_bench3/nfci_vintage_sample.csv) shows how often the
     reading changed. The archive blocked the full download, so the rule is not re-run here.
  2. #137 and #140: which coins, which years, and whether they are one finding or two.
  3. #102: how closely it moves with batch 2's #55, and the last year.
Run: python3.10 scripts/signal_bench3_notes.py >> logs/signal_bench3.txt
"""
import os, sys, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "archive"))
import signal_bench as sb, signal_bench2 as b2, signal_bench3 as b3
sh = sb.sh
print("===== #112 financial-conditions dial: is today's file what was known at the time?")
SMP = os.path.join(b3.D3, "nfci_vintage_sample.csv")
if os.path.exists(SMP):
    rt = pd.read_csv(SMP, parse_dates=["obs"])
    n = b3.fred("NFCI")
    f_rt = pd.Series((rt["last"] > rt["four_weeks_before"]).values, rt["obs"])
    f_now = (n > n.shift(4)).reindex(f_rt.index)
    print(f"  the index is re-estimated every week. Of {len(rt)} weekly releases recovered from the archive ({rt.release.iloc[0]} -> {rt.release.iloc[-1]}),"
          f" the tighter / looser reading as published differs from today's file in {(f_rt != f_now).mean() * 100:.0f}%;"
          f" average size of the revision {(rt['last'] - n.reindex(rt.obs).values).abs().mean():.2f} index points.")
    print("  The archive refused further downloads (807 releases are needed), so the rule has NOT been re-run on as-published data.")
else:
    print("  (no archive sample on disk)")

print("===== #137 old coins and #140 uncrowded coins")
s137, s140 = b3.sig_137(), b3.sig_140()
x1, b1 = s137["run"](); x2, b2_ = s140["run"]()
d1, d2 = pd.Series(x1 - b1, s137["index"]), pd.Series(x2 - b2_, s140["index"])
j = pd.concat([d1.rename("a"), d2.rename("b")], axis=1).dropna()
print(f"  daily correlation of the two edges (picks minus their group): {j.a.corr(j.b):+.2f}")
cp = b3.coin_panel(); btc = pd.Series(np.nan_to_num(cp["Rc"][:, cp["col"]["BTCUSDT"]]), cp["dates"])
for nm, x, b, idx in (("#137 old coins", x1, b1, s137["index"]), ("#140 uncrowded coins", x2, b2_, s140["index"])):
    xs, bs, bt = pd.Series(x, idx), pd.Series(b, idx), btc.reindex(idx)
    eq = (1 + xs).cumprod()
    print(f"  {nm}: picks {xs.mean()*365*100:+.0f}%/yr (plain average), group {bs.mean()*365*100:+.0f}%/yr, Bitcoin {bt.mean()*365*100:+.0f}%/yr; picks Sharpe {sh(xs.values,365):.2f}, Bitcoin {sh(bt.values,365):.2f}; picks minus Bitcoin Sharpe {sh((xs-bt).values,365):+.2f}; worst drop of picks {((eq/eq.cummax())-1).min()*100:.0f}%; correlation with Bitcoin {xs.corr(bt):+.2f}")
    print("    picks minus group, % a year, by year:", {int(k): round(v.mean()*365*100) for k, v in (xs - bs).groupby(idx.year)})
    print("    picks minus Bitcoin, % a year, by year:", {int(k): round(v.mean()*365*100) for k, v in (xs - bt).groupby(idx.year)})
F = b3.fund_panel(); a7 = F.rolling(7, min_periods=7).mean().shift(1)
mon = a7[a7.index.weekday == 0].dropna(how="all")
low = mon.apply(lambda row: list(row.dropna().nsmallest(3).index), axis=1)
cnt = pd.Series([c[:-4] for l in low for c in l]).value_counts()
print("  #140 most picked:", dict(cnt.head(8)), "| average yearly funding of the picks vs all:",
      f"{np.mean([mon.loc[d, l].mean() for d, l in low.items()])*365*100:+.1f}% vs {mon.mean(axis=1).mean()*365*100:+.1f}%")

print("===== #102 corporate-bond month-end and #55 Treasury month-end")
rl, rt_ = sb.px_ret("LQD"), sb.px_ret("TLT")
pl = b3.drop_last(b2.last_n_of_month(rl.index, 4), "M").fillna(0); pt = b3.drop_last(b2.last_n_of_month(rt_.index, 4), "M").fillna(0)
ml, mt = (pl * rl).groupby(rl.index.to_period("M")).sum(), (pt * rt_).groupby(rt_.index.to_period("M")).sum()
jj = pd.concat([ml.rename("l"), mt.rename("t")], axis=1).dropna()
xl = pl * rl
print(f"  monthly correlation of the two month-end returns: {jj.l.corr(jj.t):+.2f}; LQD month-end {xl.mean()*252*100:+.1f}%/yr, Sharpe {sh(xl.values,252):.2f}, other days {((1-pl)*rl).mean()*252*100:+.1f}%/yr")
print(f"  LQD month-end Sharpe 2002-2012 {sh(xl[:'2012'].values,252):+.2f}, 2013-2020 {sh(xl['2013':'2020'].values,252):+.2f}, 2021-2026 {sh(xl['2021':].values,252):+.2f}; month-ends 2025-10 -> 2026-10: {int((ml['2025-10':'2026-10'] > 0).sum())} of 13 positive, total {ml['2025-10':'2026-10'].sum()*100:+.1f}%")
