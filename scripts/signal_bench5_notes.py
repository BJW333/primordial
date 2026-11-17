"""
signal_bench5_notes.py -- a second look at batch 5's 13 KEEPs, written AFTER the verdict (2026-11-17).
Nothing here changes a verdict or a rule. For each KEEP: when it worked, whether it survives being
bought at the next open (the test buys at the close it is measuring), whether it is the same finding
as #211 (S&P after three down days), and for the coin signals how they compare with simply holding.

  python3.10 scripts/signal_bench5_notes.py [dips x dial coins]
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

DIPS = [301, 302, 303, 330, 350, 309, 345, 346, 349]


def parts(sid, P=None):
    G, P0 = b5.panel(sid)
    P = P0 if P is None else P
    R, Day = b5.returns(G), b5.returns(G, True)
    On = b5.each(G, lambda d: d.o / d.c.shift(1) - 1).reindex(G["idx"])
    ok = (P.notna().all(1) & R.notna().all(1) & On.notna().all(1)).values
    return G, P.values[ok].astype(float), R.values[ok], On.values[ok], Day.values[ok], G["idx"][ok]


def sig(P, R, cost, ix, ann=252, kind="edge", On=None, Day=None):
    pm = P.mean(0)

    def net(p, cm):
        if On is None:
            return (p * R - cost * cm * np.abs(np.diff(p, axis=0, prepend=p[:1]))).mean(1)
        prev = np.r_[p[:1], p[:-1]]                                # the position still held overnight into the day
        return (prev * On + p * Day - cost * cm * np.abs(np.diff(p, axis=0, prepend=p[:1]))).mean(1)

    def run(cm=1.0, rng=None):
        return net(P if rng is None else np.roll(P, int(rng.integers(60, len(P) - 60)), axis=0), cm), (pm * R).mean(1)
    return dict(id=0, name="", kind=kind, ann=ann, index=ix, run=run, note="", info=None, n_act=len(ix))


def thirds(x, b, ix, ann=252, kind="edge"):
    n = len(x) // 3
    return " / ".join(f"{sb.score(kind, x[a:e], b[a:e], ann):+.2f} ({ix[a].year}-{ix[e - 1].year})" for a, e in ((0, n), (n, 2 * n), (2 * n, len(x))))


def dips():
    print("  THE DIP FAMILY IN US INDEX FUNDS (#301, 302, 303, 330, 350, 309 and the three models 345, 346, 349)")
    G = b5.group("IDX")
    P211 = b5.each(G, b5.r_down3).reindex(G["idx"])
    E = {}
    for sid in [211] + DIPS:
        G, P, R, On, Day, ix = parts(sid if sid != 211 else 301, P=P211 if sid == 211 else None)
        s = sig(P, R, G["cost"], ix)
        x, b = s["run"](1.0, None)
        E[sid] = pd.Series(x - b, ix)
        act = P != np.round(P.mean(0))                           # days off the usual position
        inn = P > 0.5 if sid != 309 else P < 0.5
        nxt = sb.judge(sig(P, R, G["cost"], ix, On=On, Day=Day), 1000)
        name = "S&P rule #211 on the 4 index funds" if sid == 211 else b5.SPECS[sid][0]
        print(f"    #{sid} {name}: on {inn.mean():.0%} of days; next-day return on those days {R[inn].mean() * 100:+.2f}% against {R[~inn].mean() * 100:+.2f}% on the rest;"
              f" by third {thirds(x, b, ix)}")
        print(f"        bought at the NEXT OPEN: score {nxt['T']:+.2f}, halves {nxt['T_h1']:+.2f} / {nxt['T_h2']:+.2f}, double costs {nxt['T_2x']:+.2f}, own Sharpe {nxt['own_sh']:+.2f}, luck p {nxt['p']:.4f}")
    C = pd.DataFrame(E).dropna().corr()
    print("    how alike they are (correlation of each one's daily edge with #211's and with the weak close #302):")
    print("        " + "; ".join(f"#{k}: {C.loc[k, 211]:+.2f} / {C.loc[k, 302]:+.2f}" for k in DIPS))
    # what the logistic model learned
    F = {s: b5.feats(G["bars"][s]) for s in G["names"]}
    Y = {s: G["bars"][s].c.shift(-1) / G["bars"][s].c - 1 for s in G["names"]}
    X = pd.concat([F[s].assign(y=Y[s]) for s in G["names"]]).dropna()
    X = X[X.index < "2026-01-01"]
    Z = np.clip((X.drop(columns="y").values - X.drop(columns="y").values.mean(0)) / X.drop(columns="y").values.std(0), -5, 5)
    A, yb, w = np.c_[np.ones(len(Z)), Z], (X.y.values > 0).astype(float), np.zeros(9)
    for _ in range(30):
        p = 1 / (1 + np.exp(-A @ w))
        w += np.linalg.solve((A * (p * (1 - p))[:, None]).T @ A + 1e-2 * np.eye(9), A.T @ (yb - p) - 1e-2 * np.r_[0, w[1:]])
    names = ["1-day return", "5-day return", "20-day return", "close position", "RSI(2)", "range against normal", "distance from 200-day", "volatility against 1-year"]
    print("    what the logistic model (#346) learned, weights per one standard deviation (minus = buy when low): "
          + "; ".join(f"{n} {v:+.3f}" for n, v in sorted(zip(names, w[1:]), key=lambda z: -abs(z[1]))))
    # all dip signs together
    PA = None
    for k in (301, 302, 303, 330, 350):
        Pk = b5.panel(k)[1]
        PA = Pk if PA is None else np.maximum(PA, Pk)             # NaN until all five are known
    G, allp, R, On, Day, ix = parts(302, P=PA)
    x, b = sig(allp, R, G["cost"], ix)["run"](1.0, None)
    xo = sig(allp, R, G["cost"], ix, On=On, Day=Day)["run"](1.0, None)[0]
    eq = np.cumprod(1 + x)
    print(f"    ANY of the five dip signs (301, 302, 303, 330, 350), INFO only: in {allp.mean():.0%} of days; {x.mean() * 252 * 100:+.1f}% a year after costs, own Sharpe {sb.sh(x, 252):+.2f},"
          f" worst drop {(eq / np.maximum.accumulate(eq) - 1).min() * 100:.0f}%; holding the four funds all the time {R.mean() * 252 * 100:+.1f}% a year, Sharpe {sb.sh(R.mean(1), 252):+.2f};"
          f" bought at the next open {xo.mean() * 252 * 100:+.1f}% a year, Sharpe {sb.sh(xo, 252):+.2f}")
    st = sb.steady_daily()
    if st is not None:
        d = pd.concat([pd.Series(x, ix).rename("x"), st.rename("c")], axis=1).dropna()
        print(f"        correlation with CHIMERA's picker: {d.x.corr(d.c):+.2f} daily, {d.resample('M').sum().corr().iloc[0, 1]:+.2f} monthly")
    yr = pd.Series(x, ix).groupby(ix.year).sum()
    print(f"        by year: positive in {(yr > 0).sum()} of {len(yr)}; worst {yr.idxmin()} {yr.min() * 100:+.1f}%, best {yr.idxmax()} {yr.max() * 100:+.1f}%; last five: "
          + ", ".join(f"{y} {v * 100:+.1f}%" for y, v in yr.tail(5).items()))


def x():
    print("  #312 WEAK CLOSE ON 24 FUNDS")
    G, P, R, On, Day, ix = parts(312)
    cls = {"stock funds (EFA EEM VNQ and 9 sectors)": ["EFA", "EEM", "VNQ", "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"],
           "bond funds (TLT IEF LQD HYG TIP)": ["TLT", "IEF", "LQD", "HYG", "TIP"],
           "gold, silver, oil, commodities (GLD SLV USO DBC DBA)": ["GLD", "SLV", "USO", "DBC", "DBA"], "currencies (UUP FXE)": ["UUP", "FXE"]}
    for name, mem in cls.items():
        j = [G["names"].index(s) for s in mem]
        s = sig(P[:, j], R[:, j], G["cost"], ix)
        xx, bb = s["run"](1.0, None)
        xo = sig(P[:, j], R[:, j], G["cost"], ix, On=On[:, j], Day=Day[:, j])["run"](1.0, None)[0]
        inn = P[:, j] > 0.5
        print(f"    {name}: after a weak close {R[:, j][inn].mean() * 100:+.3f}% next day against {R[:, j][~inn].mean() * 100:+.3f}%; score {sb.score('edge', xx, bb, 252):+.2f},"
              f" by third {thirds(xx, bb, ix)}; bought at the next open {sb.score('edge', xo, bb, 252):+.2f}")
    nxt = sb.judge(sig(P, R, G["cost"], ix, On=On, Day=Day), 1000)
    print(f"    all 24, bought at the NEXT OPEN: score {nxt['T']:+.2f}, halves {nxt['T_h1']:+.2f} / {nxt['T_h2']:+.2f}, double costs {nxt['T_2x']:+.2f}, luck p {nxt['p']:.4f}")
    per = sorted(((R[:, j][P[:, j] > 0.5].mean() - R[:, j][P[:, j] < 0.5].mean()) * 100, s) for j, s in enumerate(G["names"]))
    print("    gap by fund (% next day after a weak close minus other days): " + ", ".join(f"{s} {v:+.2f}" for v, s in per[::-1]))


def dial():
    print("  #334 RANGE-FORECAST DIAL (half size in the index funds when tomorrow's forecast range is in the top fifth of the past year)")
    G, P, R, On, Day, ix = parts(334)
    s = sig(P, R, G["cost"], ix, kind="dial")
    xx, bb = s["run"](1.0, None)
    eqx, eqb = np.cumprod(1 + xx), np.cumprod(1 + bb)
    print(f"    Sharpe {sb.sh(xx, 252):.2f} with the dial against {sb.sh(bb, 252):.2f} at a fixed size; by third {thirds(xx, bb, ix, kind='dial')};"
          f" worst drop {(eqx / np.maximum.accumulate(eqx) - 1).min() * 100:.0f}% against {(eqb / np.maximum.accumulate(eqb) - 1).min() * 100:.0f}%; at half size {np.mean(P < 0.75):.0%} of days")
    late = np.r_[P[:1], P[:-1]]
    xl = sig(late, R, G["cost"], ix, kind="dial")["run"](1.0, None)[0]
    print(f"    acted on a day late: Sharpe {sb.sh(xl, 252):.2f}")
    st = sb.steady_daily()
    if st is not None:
        f = pd.Series(P[:, 0], ix).reindex(st.index).dropna()
        c = st.reindex(f.index)
        print(f"    the same dial (from the S&P fund) on CHIMERA's picker: Sharpe {sb.sh((f * c).values, 252):.2f} against {sb.sh(c.values, 252):.2f}")
    r = pd.DataFrame(R, ix)
    v = r.rolling(20).std()
    thr = v.rolling(252).quantile(0.8).shift(1)
    pv = (1 - 0.5 * (v > thr).astype(float).where(thr.notna())).shift(1).dropna()
    xv = (pv * r.reindex(pv.index)).mean(1)
    print(f"    for comparison, the same dial built from plain 20-day volatility (INFO; batch 2's volatility dials failed): Sharpe {sb.sh(xv.values, 252):.2f}"
          f" against {sb.sh(r.reindex(pv.index).mean(1).values * pv.values.mean(), 252):.2f}")


def coins():
    print("  COIN TREND: #342 above the cloud and #341 above the 20-day average (Bitcoin and Ether)")
    for sid in (342, 341):
        G, P, R, On, Day, ix = parts(sid)
        s = sig(P, R, G["cost"], ix, ann=365)
        xx, bb = s["run"](1.0, None)
        hold = R.mean(1)
        eqx, eqh = np.cumprod(1 + xx), np.cumprod(1 + hold)
        print(f"    #{sid} {b5.SPECS[sid][0]}: {xx.mean() * 365 * 100:+.0f}% a year, Sharpe {sb.sh(xx, 365):.2f}, worst drop {(eqx / np.maximum.accumulate(eqx) - 1).min() * 100:.0f}%;"
              f" holding both all the time {hold.mean() * 365 * 100:+.0f}%, Sharpe {sb.sh(hold, 365):.2f}, worst drop {(eqh / np.maximum.accumulate(eqh) - 1).min() * 100:.0f}%; in {P.mean():.0%} of days")
        yr = (np.log1p(pd.DataFrame({"s": xx, "h": hold}, ix)).groupby(ix.year).sum().apply(np.expm1)) * 100
        print("        by year (compounded), signal / holding: " + "; ".join(f"{y}: {a:+.0f}% / {b:+.0f}%" for y, a, b in zip(yr.index, yr.s, yr.h)))
        for j, nm in enumerate(("Bitcoin", "Ether")):
            sj = sig(P[:, [j]], R[:, [j]], G["cost"], ix, ann=365)["run"](1.0, None)
            print(f"        {nm} alone: score {sb.score('edge', sj[0], sj[1], 365):+.2f}, Sharpe {sb.sh(sj[0], 365):.2f} against {sb.sh(R[:, j], 365):.2f} holding")
        late = np.r_[P[:1], P[:-1]]
        jl = sb.judge(sig(late, R, G["cost"], ix, ann=365), 1000)
        m = ix >= "2022-01-01"
        j22 = sb.judge(sig(P[m], R[m], G["cost"], ix[m], ann=365), 1000)
        print(f"        acted on a day late: score {jl['T']:+.2f}, halves {jl['T_h1']:+.2f} / {jl['T_h2']:+.2f}, luck p {jl['p']:.4f}."
              f" 2022-2026 only: score {j22['T']:+.2f}, own Sharpe {j22['own_sh']:+.2f}, luck p {j22['p']:.4f}")


if __name__ == "__main__":
    print("\n  NOTES ON THE KEEPS (written after the verdict; descriptions, not new verdicts)")
    for k in sys.argv[1:] or ["dips", "x", "dial", "coins"]:
        globals()[k]()
