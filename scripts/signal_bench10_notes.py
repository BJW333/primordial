"""
signal_bench10_notes.py -- a second look at batch 10's 4 KEEPs, written AFTER the verdict (2026-11-17).
Nothing here changes a verdict or a rule. Questions: does the round number matter or is #726 a plain
breakout; is "little supply overhead" (#731) anything but "near the high"; is #705 the dip bounce; which
pairs carry #748 and does it survive a day's delay.

  python3.10 scripts/signal_bench10_notes.py
"""
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "archive"))
import signal_bench as sb  # noqa: E402
import signal_bench9 as b9  # noqa: E402
import signal_bench10 as b  # noqa: E402

pc = lambda v: f"{np.nanmean(v) * 100:+.2f}%"  # noqa: E731


def al(P, Rm):
    Rm = Rm.reindex(index=P.index, columns=P.columns)
    ok = (P.notna().all(1) & Rm.notna().all(1)).values
    return P.values[ok], Rm.values[ok], P.index[ok]


def by_year(x, ix):
    y = pd.Series(x, ix).groupby(ix.year).sum() * 100
    return "; ".join(f"{k}: {v:+.0f}%" for k, v in y.items())


def thirds(x, bm, ann):
    n = len(x) // 3
    return " / ".join(f"{sb.score('edge', x[a:e], bm[a:e], ann):+.2f}" for a, e in ((0, n), (n, 2 * n), (2 * n, len(x))))


def main():
    print("\n  NOTES ON THE KEEPS (written after the verdict; descriptions, not new verdicts)")
    print("  #726 FRESH CLOSE ABOVE A ROUND NUMBER (8 coins): does the round number matter?")
    f5 = lambda d: (d.c.shift(-5) / d.c - 1)  # noqa: E731
    rows = []
    for s in b.ALT:
        d = b.bars(s)
        mx = d.c.shift(1).rolling(30).max()
        hi = d.c > mx
        cross = b.level(d.c) > b.level(mx.fillna(d.c))
        rows.append(pd.DataFrame({"hi": hi, "cross": cross & mx.notna(), "f": f5(d), "s": s}))
    E = pd.concat(rows)
    E = E[E.index >= "2020-09-01"]
    a, c = E[E.cross], E[E.hi & ~E.cross]
    print(f"    next 5 days after a new 30-day closing high that crossed a round number: {pc(a.f)} ({len(a)} events); after a new 30-day high that crossed none: {pc(c.f)} ({len(c)});"
          f" all days: {pc(E.f)}")
    print("    by coin, after a crossing: " + ", ".join(f"{k[:-4]} {v * 100:+.1f}% ({n})" for k, v, n in zip(*[a.groupby('s').f.mean().index, a.groupby('s').f.mean().values, a.groupby('s').f.size().values])))
    ya = a.groupby(a.index.year).f.agg(["mean", "size"])
    yc = c.groupby(c.index.year).f.mean()
    print("    by year, crossing / plain new high (events): " + "; ".join(f"{y}: {ya.loc[y, 'mean'] * 100:+.1f}% / {yc.get(y, np.nan) * 100:+.1f}% ({int(ya.loc[y, 'size'])})" for y in ya.index))
    P, Rm = b.coins(b.r_round)
    Pv, Rv, ix = al(P, Rm)
    x = (Pv * Rv - 0.001 * np.abs(np.diff(Pv, axis=0, prepend=Pv[:1]))).mean(1)
    print(f"    the rule's book of 8 coins, summed by year: {by_year(x, ix)}; in the market {Pv.mean():.0%} of coin-days")

    print("  #731 LITTLE SUPPLY OVERHEAD (8 coins): is it anything but 'near the high'?")
    P, Rm = b.coins(b.r_overhead)
    Pv, Rv, ix = al(P, Rm)
    near = pd.DataFrame({s: (b.bars(s).c >= 0.9 * b.bars(s).c.rolling(180).max()).astype(float).shift(1) for s in b.ALT}).reindex(ix).values
    on, nh = Pv > 0.5, near > 0.5
    print(f"    share of its days that are also within 10% of the 180-day high: {(on & nh).sum() / on.sum():.0%}. Next day: on its days {pc(Rv[on])}; near the high but with supply overhead {pc(Rv[nh & ~on])};"
          f" little overhead but not near the high {pc(Rv[on & ~nh])} ({int((on & ~nh).sum())} coin-days); other days {pc(Rv[~on & ~nh])}")
    x = (Pv * Rv - 0.001 * np.abs(np.diff(Pv, axis=0, prepend=Pv[:1]))).mean(1)
    print(f"    by year: {by_year(x, ix)}; in the market {Pv.mean():.0%} of coin-days; since 2022 its days made {pc(Rv[on & (ix.year >= 2022)[:, None]])} a day")

    print("  #705 S&P FUND CHEAP TO ITS SECTORS: is it the dip bounce?")
    P, Rm = b.SIG[705][2]()
    d = pd.concat([P["SPY"].rename("p"), Rm["SPY"].rename("r"), b9.weak().shift(1).rename("w")], axis=1).dropna()
    on, w = d.p.values == 1, d.w.values == 1
    oo = (b.bars("SPY").o.shift(-1) / b.bars("SPY").o - 1).reindex(d.index).values
    late = np.r_[False, on[:-1]]
    x = on * d.r.values - 0.0001 * np.abs(np.diff(on.astype(float), prepend=0))
    bm = on.mean() * d.r.values
    print(f"    on its days ({on.mean():.0%}) the S&P fund made {pc(d.r.values[on])} against {pc(d.r.values[~on])}; {(on & w).sum() / on.sum():.0%} of its days follow a weak close."
          f" After a weak close {pc(d.r.values[on & w])}; not after one {pc(d.r.values[on & ~w])} (weak close without the gap: {pc(d.r.values[~on & w])})")
    print(f"    bought at the next open and held to the open after: {pc(oo[on])}; a day late: {pc(d.r.values[late])}; by third: {thirds(x, bm, 252)}; as a rule {x.mean() * 25200:+.1f}% a year")
    e = b.resid("SPY", b.b5.GROUPS["SECT"][0]).dropna()
    print(f"    the gap itself: a typical day is {e.std() * 100:.2f}% wide and its next-day link is {e.autocorr(1):+.2f} (negative = it closes)")

    r3 = b.bars("SPY").c.pct_change(3).shift(1).reindex(d.index).values
    v20 = b.bars("SPY").c.pct_change().rolling(20).std().shift(1).reindex(d.index)
    rough = (v20 > v20.rolling(252).median()).values
    print(f"    what the gap marks: the S&P fund's 3 days into its days averaged {pc(r3[on])} (other days {pc(r3[~on])}); {rough[on].mean():.0%} of its days are in a rough month (other days {rough[~on].mean():.0%})."
          f" In calm months its days made {pc(d.r.values[on & ~rough])}, in rough months {pc(d.r.values[on & rough])}")
    print("  #748 COUNTRY TWINS")
    P, Rm = b.SIG[748][2]()
    Pv, Rv, ix = al(P, Rm)
    xs = Pv * Rv - 0.0001 * np.abs(np.diff(Pv, axis=0, prepend=Pv[:1]))
    bm = Pv.mean(0) * Rv
    cols = list(P.columns)
    print("    by pair (score): " + "; ".join(f"{cols[k]}/{cols[k + 1]} {sb.score('edge', xs[:, k:k + 2].mean(1), bm[:, k:k + 2].mean(1), 252):+.2f}" for k in (0, 2, 4)))
    P1 = np.roll(Pv, 1, axis=0)
    P1[0] = 0
    x1 = (P1 * Rv - 0.0001 * np.abs(np.diff(P1, axis=0, prepend=P1[:1]))).mean(1)
    x, bb = xs.mean(1), bm.mean(1)
    print(f"    on time: score {sb.score('edge', x, bb, 252):+.2f}, {x.mean() * 25200:+.1f}% a year against {bb.mean() * 25200:+.1f}% for the same funds at the same average size; a day late: score {sb.score('edge', x1, bb, 252):+.2f};"
          f" by third: {thirds(x, bb, 252)}; held leg next day {pc(Rv[Pv > 0.5])}, other days {pc(Rv[Pv < 0.5])}")
    wk = pd.DataFrame({c: (b9.cpos(b.bars(c)) < 0.2).astype(float).shift(1) for c in cols}).reindex(ix).values > 0.5
    r5 = pd.DataFrame({c: b.bars(c).c.pct_change(5).shift(1) for c in cols}).reindex(ix).values
    h = Pv > 0.5
    print(f"    is it the foreign-fund dip bounce (#385)? {(h & wk).sum() / h.sum():.0%} of held days follow the leg's own weak close: those made {pc(Rv[h & wk])}, the rest {pc(Rv[h & ~wk])}."
          f" The held leg's own 5 days before: {pc(r5[h])} (other days {pc(r5[~h])})")
    print("  NEAR MISSES, for the record: share-class twins (#701) +0.46, p 0.0335, first half +0.14; above last year's close, 8 coins (#733) +1.05, p 0.052, second half +0.02;"
          " back above the holders' cost (#729) +0.73, p 0.0485; USDT in demand (#734) +0.58, p 0.0775. The control worked: fast funds do not follow their own up days (#722: -1.01).")


if __name__ == "__main__":
    main()
