"""
signal_bench7_notes.py -- a second look at batch 7's four KEEPs and at what the intraday tests say about
the dip bounce, written AFTER the verdict (2026-11-17). Nothing here changes a verdict or a rule.

  python3.10 scripts/signal_bench7_notes.py [night split coin trend]
"""
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "archive"))
import signal_bench as sb  # noqa: E402
import signal_bench5 as b5  # noqa: E402
import signal_bench7 as b7  # noqa: E402


def pr(sid, shift=0):
    """Positions, returns, cost and dates on the flat slot grid (warm-up removed)."""
    G, P = b7.positions(sid)
    w = G["warm"]
    P = np.nan_to_num(P[w:])
    if shift:
        P = np.r_[np.zeros((shift, P.shape[1])), P[:-shift]]
    return G, P, G["R"][w:], G["idx"][w:]


def net(P, R, cost):
    return P * R - cost * np.abs(np.diff(P, axis=0, prepend=P[:1]))


def trades(P, R, cost):
    """Net return of every trade (entry to exit), all members."""
    out = []
    x = net(P, R, cost)
    for j in range(P.shape[1]):
        on = P[:, j] > 0
        st = np.flatnonzero(on & ~np.r_[False, on[:-1]])
        en = np.flatnonzero(~on & np.r_[False, on[:-1]])
        en = en if len(en) == len(st) else np.r_[en, len(on) - 1]
        cs = np.r_[0, np.cumsum(x[:, j])]
        out.append(cs[en + 1] - cs[st])
    return np.concatenate(out)


def by_year(x, idx):
    s = pd.Series(x, idx).groupby(idx.year).sum() * 100
    return "; ".join(f"{y} {v:+.1f}%" for y, v in s.items()), s


def night():
    print("  INDEX FUNDS: LATE-DAY WEAKNESS IS BOUGHT BACK OVERNIGHT (#541, #539 kept; #502, #505, #507 the same idea, luck p 0.04-0.10)")
    X = {}
    for sid in (541, 539, 502, 505, 507, 508, 536):
        G, P, R, idx = pr(sid)
        x = net(P, R, G["cost"]).mean(1)
        t = trades(P, R, G["cost"])
        d = pd.Series(x, idx).groupby(idx).sum()
        X[sid] = d
        yr = d.groupby(d.index.year).sum()
        eq = (1 + d).cumprod()
        print(f"    #{sid} {b7.SPECS[sid][0]:44s} {len(t) / (len(d) / 5):4.1f} trades a week over the 4 funds; {np.mean(t > 0):.0%} of trades gain; {t.mean() * 100:+.3f}% a trade after costs;"
              f" alone {d.mean() * 252 * 100:+.1f}% a year, Sharpe {sb.sh(d.values, 252):+.2f}, worst drop {(eq / eq.cummax() - 1).min() * 100:.0f}%; positive years {(yr > 0).sum()} of {len(yr)}")
    C = pd.DataFrame(X).corr()
    print(f"    how alike (correlation of daily results): #541 with #539 {C.loc[541, 539]:+.2f}, #541 with weak close #502 {C.loc[541, 502]:+.2f}, #539 with #502 {C.loc[539, 502]:+.2f}")
    G, P1, R, idx = pr(541)
    P = np.maximum.reduce([pr(s)[1] for s in (541, 539, 502)])
    x = net(P, R, G["cost"]).mean(1)
    t = trades(P, R, G["cost"])
    d = pd.Series(x, idx).groupby(idx).sum()
    eq = (1 + d).cumprod()
    txt, yr = by_year(d.values, d.index)
    print(f"    ANY of the three (#541, #539, #502) -> overnight, INFO only (put together after the results): {len(t) / (len(d) / 5):.1f} trades a week over the 4 funds;"
          f" {np.mean(t > 0):.0%} gain; {t.mean() * 100:+.3f}% a trade; {d.mean() * 252 * 100:+.1f}% a year, Sharpe {sb.sh(d.values, 252):+.2f}, worst drop {(eq / eq.cummax() - 1).min() * 100:.0f}%")
    print(f"        by year: {txt}")
    x2 = (P * R - 2 * G["cost"] * np.abs(np.diff(P, axis=0, prepend=P[:1]))).mean(1)
    print(f"        at 2 bp a side: {x2.sum() / (len(d) / 252) * 100:+.1f}% a year; at 0 bp: {(P * R).mean(1).sum() / (len(d) / 252) * 100:+.1f}% a year."
          f" All nights, all four funds, no rule: {R[::14].mean(1).sum() / (len(d) / 252) * 100:+.1f}% a year before costs.")
    st = sb.steady_daily()
    if st is not None:
        z = pd.concat([d.rename("x"), st.rename("c")], axis=1).dropna()
        print(f"        correlation with CHIMERA's picker: {z.x.corr(z.c):+.2f} daily, {z.resample('M').sum().corr().iloc[0, 1]:+.2f} monthly")
    per = []
    for j, s in enumerate(G["names"]):
        tj = trades(P[:, [j]], R[:, [j]], G["cost"])
        per.append(f"{s} {tj.mean() * 100:+.3f}% ({len(tj)})")
    print("        by fund (net % a trade, trades): " + ", ".join(per))


def split():
    print("  WHERE THE DIP BOUNCE IS EARNED: the day after a weak close in the index funds, split into its parts (daily bars, % average)")
    G = b5.group("IDX")
    for lo, hi in (("2000-06-01", "2016-01-01"), ("2016-01-01", "2027-01-01")):
        rows = []
        for s in G["names"]:
            d = G["bars"][s]
            d = d[(d.index >= lo) & (d.index < hi)]
            w = (b5.cpos(d) < 0.2).shift(1).fillna(False).values             # yesterday closed weak
            on, day = (d.o / d.c.shift(1) - 1).values, (d.c / d.o - 1).values
            nxt_on = np.r_[on[1:], np.nan]
            rows.append([np.nanmean(on[w]), np.nanmean(on[~w]), np.nanmean(day[w]), np.nanmean(day[~w]), np.nanmean(nxt_on[w]), np.nanmean(nxt_on[~w])])
        a = np.mean(rows, 0) * 100
        print(f"    {lo[:4]}-{int(hi[:4]) - 1}: the night after {a[0]:+.3f} (other nights {a[1]:+.3f}); the next day's session {a[2]:+.3f} (other sessions {a[3]:+.3f});"
              f" the night after that {a[4]:+.3f} (others {a[5]:+.3f})")
    print("    30-minute bars, 2016-2026 (from the log, after costs): weak close -> overnight +0.089% a trade (score +0.77); -> next day's first hour -0.022% (score -0.44);"
          " -> next day from 10:30 to the close +0.067% (beats luck, gone at double costs).")
    print("    So the bounce is about 40% the night after, about half the next session from 10:30 on, nothing in the first hour.")
    print("    CLARIFICATION of the batch 5 and 6 notes: 'bought at the next open' there meant bought at the next open and held to the open after (the session plus the following"
          " night), which is why about two-thirds was left.")


def coin():
    print("  #596 A COIN DOWN 6%+ OVER 6 HOURS -> THE NEXT 6 HOURS (8 coins, 2020-2026)")
    G, P, R, idx = pr(596)
    x = net(P, R, G["cost"]).mean(1)
    t = trades(P, R, G["cost"])
    txt, yr = by_year(x, idx)
    weeks = len(x) / 168
    print(f"    {len(t)} trades ({len(t) / weeks:.1f} a week over 8 coins); {np.mean(t > 0):.0%} gain; {t.mean() * 100:+.2f}% a trade after 10 bp a side; median {np.median(t) * 100:+.2f}%;"
          f" worst {t.min() * 100:.0f}%, best {t.max() * 100:+.0f}%")
    n = pd.Series((np.diff(P, axis=0, prepend=0) > 0).sum(1), idx).groupby(idx.year).sum()
    print("    by year (trades, summed return of the rule): " + "; ".join(f"{y}: {int(n[y])}, {yr[y]:+.0f}%" for y in yr.index))
    for late in (1, 2):
        G2, P2, R2, i2 = pr(596, shift=late)
        x2 = net(P2, R2, G["cost"]).mean(1)
        print(f"    entered {late} hour(s) late: {x2.sum() / x.sum():.0%} of the return is left; {trades(P2, R2, G['cost']).mean() * 100:+.2f}% a trade")
    per = []
    for j, s in enumerate(G["names"]):
        tj = trades(P[:, [j]], R[:, [j]], G["cost"])
        per.append(f"{s[:-4]} {tj.mean() * 100:+.2f}% ({len(tj)})")
    print("    by coin (net % a trade, trades): " + ", ".join(per))
    top = np.sort(t)[::-1]
    print(f"    the 10 best trades are {top[:10].sum() / t.sum():.0%} of the total; without them {np.sort(t)[:-10].mean() * 100:+.2f}% a trade")
    x3 = (P * R - 3 * G["cost"] * np.abs(np.diff(P, axis=0, prepend=P[:1]))).mean(1)
    print(f"    at 30 bp a side (a fast market): {x3.sum() / x.sum():.0%} of the return is left")


def trend():
    print("  #568 BITCOIN AND ETHER WHILE THE 20-HOUR AVERAGE IS ABOVE THE 100-HOUR")
    G, P, R, idx = pr(568)
    x = net(P, R, G["cost"]).mean(1)
    hold = R.mean(1)
    d, h = pd.Series(x, idx).groupby(idx.normalize()).sum(), pd.Series(hold, idx).groupby(idx.normalize()).sum()
    eq, eh = (1 + d).cumprod(), (1 + h).cumprod()
    t = trades(P, R, G["cost"])
    print(f"    {d.mean() * 365 * 100:+.0f}% a year, Sharpe {sb.sh(d.values, 365):.2f}, worst drop {(eq / eq.cummax() - 1).min() * 100:.0f}% | holding {h.mean() * 365 * 100:+.0f}%, {sb.sh(h.values, 365):.2f},"
          f" {(eh / eh.cummax() - 1).min() * 100:.0f}% | {len(t) / (len(x) / 168):.1f} trades a week over both coins, {np.mean(t > 0):.0%} gain, {t.mean() * 100:+.2f}% a trade")
    yr = (np.log1p(pd.DataFrame({"s": d, "h": h})).groupby(d.index.year).sum().apply(np.expm1)) * 100
    print("    by year (compounded), rule / holding: " + "; ".join(f"{y}: {a:+.0f}% / {b:+.0f}%" for y, a, b in zip(yr.index, yr.s, yr.h)))
    print("    The faster hourly trend rules lose after costs (scores: 50-hour average -0.45, above 24 hours ago -0.88, hourly MACD -0.18, Kaufman -2.52):"
          " the coin trend works on a slow clock only.")


if __name__ == "__main__":
    print("\n  NOTES ON THE KEEPS (written after the verdict; descriptions, not new verdicts)")
    for k in sys.argv[1:] or ["night", "split", "coin", "trend"]:
        globals()[k]()
