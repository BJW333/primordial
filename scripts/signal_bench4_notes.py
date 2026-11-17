"""
signal_bench4_notes.py -- descriptions of batch 4's six KEEPs, written AFTER the verdict (2026-11-17).
Nothing here changes a verdict or a rule. It answers, for each KEEP: when did it work, can it be traded
as tested, and is it something we already have. Also re-checks batch 3's two weekday signals with the
calendar luck test introduced in batch 4 (INFO only).

  python3.10 scripts/signal_bench4_notes.py [201 211 221 287 251 297 130]
"""
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "archive"))
import signal_bench as sb  # noqa: E402
import signal_bench2 as b2  # noqa: E402
import signal_bench3 as b3  # noqa: E402
import signal_bench4 as b4  # noqa: E402


def eras(idx, x, b, cuts, ann):
    out = []
    for a, e in zip(cuts[:-1], cuts[1:]):
        m = (idx >= a) & (idx < e)
        if m.sum() > 60:
            out.append(f"{a[:4]}-{str(int(e[:4]) - 1)}: {sb.score('edge', x[m], b[m], ann):+.2f} ({(x[m] - b[m]).mean() * ann * 100:+.1f}%/yr)")
    return "; ".join(out)


def n201():
    s = b4.sig_201()
    x, b = s["run"](1.0, None)
    idx = s["index"]
    print("  #201 same-month seasonality (industries)")
    print("    score and extra return over all industries, by era: " + eras(idx, x, b, ["1931", "1960", "1990", "2010", "2027"], 252))
    print(f"    picks {x.mean() * 252 * 100:.1f}% a year, all industries {b.mean() * 252 * 100:.1f}%; worst drop of the picks {((np.cumprod(1 + x)) / np.maximum.accumulate(np.cumprod(1 + x)) - 1).min() * 100:.0f}%")
    for c in (2.0, 4.0):
        x2, b2_ = s["run"](c, None)
        print(f"    at {int(5 * c)} bp a side: score {sb.score('edge', x2, b2_, 252):+.2f}; since 2010 {sb.score('edge', x2[idx >= '2010'], b2_[idx >= '2010'], 252):+.2f}")
    print("    tradable? there are no funds for 49 industries; it would be baskets of stocks, re-picked every month (5 new industries most months).")


def n211():
    r = sb.spy()
    d = b4.px("SPY")
    dn = (r < 0).astype(float)
    pos = (dn.shift(1) * dn.shift(2) * dn.shift(3)).reindex(r.index)
    on, day = (d["open"] / d["close"].shift(1) - 1).reindex(r.index), (d["close"] / d["open"] - 1).reindex(r.index)
    a = pos == 1
    print("  #211 after three down days (S&P fund)")
    print(f"    days held: {int(a.sum())} of {len(r)} ({a.mean():.0%}); average return on those days {r[a].mean() * 1e4:+.1f} bp, other days {r[pos == 0].mean() * 1e4:+.1f} bp")
    for lo, hi in (("1993", "2004"), ("2004", "2015"), ("2015", "2027")):
        m = a & (r.index >= lo) & (r.index < hi)
        print(f"    {lo}-{int(hi) - 1}: {int(m.sum())} days, {r[m].mean() * 1e4:+.1f} bp a day (all days {r[(r.index >= lo) & (r.index < hi)].mean() * 1e4:+.1f} bp)")
    print(f"    the held day splits into overnight {on[a].mean() * 1e4:+.1f} bp and open-to-close {day[a].mean() * 1e4:+.1f} bp.")
    s2 = b2.timing_rt(0, "next open", day.dropna(), pos.reindex(day.dropna().index), 0.0001, 252)
    j = sb.judge(s2, 2000)
    print(f"    bought at the NEXT OPEN instead of the third down close (no need to trade on the close you are measuring): "
          f"score {j['T']:+.2f}, halves {j['T_h1']:+.2f} / {j['T_h2']:+.2f}, own Sharpe {j['own_sh']:+.2f}, luck p {j['p']:.4f}")
    x = (pos * r - 0.0001 * pos.diff().abs()).dropna()
    eq = (1 + x).cumprod()
    yr = x.groupby(x.index.year).sum()
    print(f"    held alone, after costs: {x.mean() * 252 * 100:+.1f}% a year in the market {a.mean():.0%} of days; worst drop {(eq / eq.cummax() - 1).min() * 100:.0f}%;"
          f" positive in {(yr > 0).sum()} of {len(yr)} years (negative: {', '.join(f'{y} {v * 100:+.1f}%' for y, v in yr[yr <= 0].items())});"
          f" worst days {', '.join(f'{str(d)[:10]} {v * 100:.1f}%' for d, v in x.nsmallest(3).items())}")
    print("    by number of falls in a row (INFO, not tuned: the rule tested is 3): " + "; ".join(
        f"{n}: {int(m.sum())} days, {r[m].mean() * 1e4:+.0f} bp (since 2015 {r[m & (r.index >= '2015')].mean() * 1e4:+.0f})"
        for n, m in ((n, pd.Series(np.prod([dn.shift(k) for k in range(1, n + 1)], axis=0), r.index) == 1) for n in (1, 2, 3, 4, 5))))
    out = []
    for sym in ("QQQ", "IWM", "DIA", "EFA", "EEM", "TLT", "GLD"):
        q = b4.px(sym)["close"].pct_change().dropna()
        d_ = (q < 0).astype(float)
        m = (d_.shift(1) * d_.shift(2) * d_.shift(3)) == 1
        h = len(q) // 2
        out.append(f"{sym} {q[m].mean() * 1e4:+.0f} bp ({q.iloc[:h][m.iloc[:h]].mean() * 1e4:+.0f} / {q.iloc[h:][m.iloc[h:]].mean() * 1e4:+.0f} by half; other days {q[~m].mean() * 1e4:+.0f})")
    print("    the same rule on other funds (INFO): " + "; ".join(out))
    mk = b4.mkt()
    mk = mk[mk.index < "1993"]
    d_ = (mk < 0).astype(float)
    m = (d_.shift(1) * d_.shift(2) * d_.shift(3)) == 1
    print(f"    before 1993 (US market index, 1926-1992; index prices were stale, so INFO only): {mk[m].mean() * 1e4:+.0f} bp after three falls against {mk[~m].mean() * 1e4:+.0f} bp on other days."
          " The bounce is a feature of the last 30 years, not of the 60 before.")
    v = b4.vol("VIX").reindex(r.index).shift(1)
    calm = a & (v < v.rolling(252).median())
    print(f"    VIX the night before: {v[a].mean():.1f} on held days against {v.mean():.1f} on all days; held days with VIX below its 1-year median {r[calm].mean() * 1e4:+.0f} bp ({int(calm.sum())} days),"
          f" above {r[a & ~calm].mean() * 1e4:+.0f} bp ({int((a & ~calm).sum())} days)")
    st = sb.steady_daily()
    if st is not None:
        d2 = pd.concat([x.rename("x"), st.rename("c")], axis=1).dropna()
        print(f"    correlation with CHIMERA's picker: {d2.x.corr(d2.c):+.2f} daily, {d2.resample('M').sum().corr().iloc[0, 1]:+.2f} monthly")


def n221():
    f = b4.french("Portfolios_Formed_on_ME_Daily_CSV.zip")
    sm, big = f["Lo 20"].dropna(), f["Hi 20"].dropna()
    print("  #221 small caps in January (Ken French smallest fifth)")
    for lo, hi in (("1926", "1960"), ("1960", "1990"), ("1990", "2010"), ("2010", "2027")):
        m = (sm.index >= lo) & (sm.index < hi)
        jan = m & (sm.index.month == 1)
        print(f"    {lo}-{int(hi) - 1}: small caps in January {sm[jan].mean() * 21 * 100:+.1f}% a month, other months {sm[m & ~jan].mean() * 21 * 100:+.1f}%;"
              f" largest fifth in January {big[jan].mean() * 21 * 100:+.1f}%")
    iw, sp = b4.px("IWM")["close"].pct_change().dropna(), b4.px("SPY")["close"].pct_change()
    jan = iw.index.month == 1
    yrs = np.log1p(iw[jan]).groupby(iw[jan].index.year).sum()
    ysp = np.log1p(sp.reindex(iw.index)[jan]).groupby(iw[jan].index.year).sum()
    print(f"    tradable check, small-cap fund (IWM) {iw.index[0].year + 1}-2026: January {iw[jan].mean() * 21 * 100:+.1f}% a month, other months {iw[~jan].mean() * 21 * 100:+.1f}%;"
          f" IWM beat the S&P fund in {(yrs > ysp).sum()} of {len(yrs)} Januaries (average gap {(yrs - ysp).mean() * 100:+.1f}%)")


def n287():
    c, r = b2.btc_hour_ret()
    ts = b2.hours_to_ts(r.index)
    ev = (r <= -0.03)
    pos = b4.held(ev, 4).shift(1)
    x = (pos * r - 0.0005 * pos.diff().abs()).fillna(0.0)
    print("  #287 liquidation bounce (Bitcoin, hourly)")
    yr = pd.Series(ts.year, r.index)
    print("    3%-in-an-hour falls and the strategy's return, by year: " + "; ".join(
        f"{y}: {int(ev[yr == y].sum())} falls, {x[yr == y].sum() * 100:+.0f}%" for y in sorted(yr.unique())))
    late = b4.held(ev, 3).shift(2)
    s2 = sb.timing(0, "an hour late", r, late, 0.0005, ann=8760)
    j = sb.judge(s2, 1000)
    print(f"    entered ONE HOUR LATER (hours 2-4 after the fall; the first hour needs a fill at the bottom of a cascade): score {j['T']:+.2f},"
          f" halves {j['T_h1']:+.2f} / {j['T_h2']:+.2f}, own Sharpe {j['own_sh']:+.2f}, luck p {j['p']:.4f}")
    m = ts >= "2022-01-01"
    s3 = sb.timing(0, "since 2022", r[m], pos[m], 0.0005, ann=8760)
    j = sb.judge(s3, 1000)
    print(f"    2022-2026 only: {int(ev[m].sum())} falls, score {j['T']:+.2f}, own Sharpe {j['own_sh']:+.2f}, luck p {j['p']:.4f}")


def n251():
    S = b2.stocks()
    R, idx, EL = S["R"], S["idx"], S["EL"]
    s = b4.sig_251()
    x, b = s["run"](1.0, None)
    ix = s["index"]
    print("  #251 last week's losers (20 large stocks, re-picked every 5 days)")
    print("    score and extra return over the universe, by era: " + eras(ix, x, b, ["2016", "2019", "2022", "2024", "2027"], 252))
    beta = np.cov(x, b)[0, 1] / b.var()
    eq = np.cumprod(1 + x)
    print(f"    picks {x.mean() * 252 * 100:.1f}% a year against {b.mean() * 252 * 100:.1f}% for the universe; beta {beta:.2f};"
          f" after removing beta {(x - beta * b).mean() * 252 * 100:+.1f}% a year (Sharpe {sb.sh(x - beta * b, 252):+.2f}); worst drop {(eq / np.maximum.accumulate(eq) - 1).min() * 100:.0f}%")
    for cm in (2.0, 4.0):
        x2, b2_ = s["run"](cm, None)
        print(f"    at {int(5 * cm)} bp a side: score {sb.score('edge', x2, b2_, 252):+.2f}, picks {x2.mean() * 252 * 100:.1f}% a year")
    blocks = []
    for a in range(70, len(idx) - 7, 5):
        w = R[a - 4:a + 1]
        sc = np.where(np.isfinite(w).all(0), -w.sum(0), np.nan)
        elig = np.flatnonzero(EL[a] & np.isfinite(sc))
        if len(elig) >= 100:
            blocks.append((a + 2, a + 7, elig, elig[np.argsort(sc[elig], kind="stable")[-20:]]))
    j = sb.judge(b3.tpicker(0, "a day late", R, idx, blocks, 0.0005, ann=252), 500)
    print(f"    bought ONE DAY LATER (the tested version buys at the same close that ends the losing week): score {j['T']:+.2f},"
          f" halves {j['T_h1']:+.2f} / {j['T_h2']:+.2f}, at double costs {j['T_2x']:+.2f}, luck p {j['p']:.4f}")
    st = sb.steady_daily()
    if st is not None:
        d = pd.concat([pd.Series(x - b, ix).rename("x"), st.rename("c")], axis=1).dropna()
        print(f"    correlation of its extra return with CHIMERA's picker: {d.x.corr(d.c):+.2f}; of its own return: {pd.concat([pd.Series(x, ix), st], axis=1).dropna().corr().iloc[0, 1]:+.2f}")


def n297():
    s, s140 = b4.sig_297(), b3.sig_140()
    x, b = s["run"](1.0, None)
    ix = s["index"]
    x0, b0 = s140["run"](1.0, None)
    d = pd.concat([pd.Series(x - b, ix).rename("a"), pd.Series(x0 - b0, s140["index"]).rename("b")], axis=1).dropna()
    print("  #297 least speculative (3 of 13 large coins with the least futures against spot volume)")
    print("    score and extra return over the 13 coins, by year: " + eras(ix, x, b, [str(y) for y in range(2021, 2028)], 365))
    print(f"    correlation of its extra return with #140 (uncrowded coins: lowest funding): {d.a.corr(d.b):+.2f} daily,"
          f" {d.resample('W').sum().corr().iloc[0, 1]:+.2f} weekly")
    cp = b3.coin_panel()
    btc = pd.Series(np.nan_to_num(cp["Rc"][:, cp["col"]["BTCUSDT"]]), cp["dates"]).reindex(ix).values
    eq = np.cumprod(1 + x)
    print(f"    picks {x.mean() * 365 * 100:.0f}% a year, the 13 coins {b.mean() * 365 * 100:.0f}%, Bitcoin {btc.mean() * 365 * 100:.0f}%;"
          f" against Bitcoin: Sharpe of the gap {sb.sh(x - btc, 365):+.2f}; worst drop of the picks {(eq / np.maximum.accumulate(eq) - 1).min() * 100:.0f}%")


def n130():
    r = sb.btc_daily_ret()[1]
    wk = r.index.year * 100 + r.index.isocalendar().week.values
    print("  INFO: batch 3's weekday signals under the calendar luck test (rotation inside each week); verdicts are not changed")
    for sid, name, flag in ((130, "Monday Bitcoin", r.index.weekday == 0), (147, "weekend Bitcoin", r.index.weekday >= 5)):
        j = sb.judge(b4.timing_unit(sid, name, r, pd.Series(flag.astype(float), r.index), 0.0005, wk, ann=365), 2000)
        print(f"    #{sid} {name}: score {j['T']:+.2f}, halves {j['T_h1']:+.2f} / {j['T_h2']:+.2f}, at double costs {j['T_2x']:+.2f}, luck p {j['p']:.4f}"
              f" (was {'0.1069' if sid == 130 else '0.7586'} under the old test)")


if __name__ == "__main__":
    which = sys.argv[1:] or ["201", "211", "221", "287", "251", "297", "130"]
    print("\n  NOTES ON THE KEEPS (written after the verdict; descriptions, not new verdicts)")
    for k in which:
        globals()["n" + k]()
