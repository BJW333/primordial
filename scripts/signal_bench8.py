"""
signal_bench8.py -- BATCH 8 of the signal scorecard: 50 signals (601-650) that are not in any textbook:
rules that check themselves, conditions that might make the known dip bounce bigger, combinations of
the findings, and data not used before (implied correlation, the dispersion index, the shape of the
yield curve, the Bitcoin order book, daily volume from 30-minute bars).

PRE-REGISTERED 2026-11-17 (Blake, 12:43 ET: "find 50 more and do research; be really creative, create
something new, and test them"). Every rule, cost, luck test and the pass rule below was fixed before any
real-data run. No tuning.

WHY THESE. 500 signals left four findings and one thin fifth. More textbook rules only re-find them. So
this batch asks different questions:
  1. Can a rule protect itself? Trade a rule only where it has paid over the past year ("signal
     momentum"; Ehsani and Linnainmaa 2022 find that factors which did well keep doing well).
  2. What makes the dip bounce bigger? Fear, bonds, breadth, trend, volatility, volume, time of month.
  3. Do the findings add up? Bond month-end with the pension trigger; quiet coins with the coin trend
     gate; the coin crash bounce in up- and downtrends; the dip bounce overnight when fear is high.
  4. New data and cross-market rules.
The combinations in group 3 are the ones the ledger said needed their own pre-registered test.

SCORECARD (as before): edge score T = Sharpe of (signal - the same things held at the signal's average
size). Luck p = share of 2,000 broken versions (positions moved in time; random picks for pickers; same
hours on other days for the three intraday rules) scoring at least as well. KEEP = p passes a 10%
false-discovery cut across EVERY signal judged in batches 1-8 (550); T > 0 in both halves and at double
costs; own return positive at double costs; 100+ active periods. --check proves the daily group rules
use no later data (the three intraday rules are checked by batch 7's scramble test).
Costs per side: funds and index 1 bp, large stocks 5 bp, Bitcoin and Ether 5 bp, other coins 10 bp.
Groups (from batches 5-7): IDX = SPY QQQ IWM DIA; X = 24 funds; SECT = 9 sector funds; WORLD = 11 foreign
stock funds; COIN = Bitcoin, Ether (daily); ALT = 8 large coins (daily); IDX30 = the index funds on
30-minute bars; CH8 = 8 coins hourly. "Weak close" = close in the bottom fifth of the day's range.

SIGNALS
 Rules that check themselves (a rule is traded on a fund or coin only while its own result there over
 the prior 252 days is positive)
  601 self-checking dip, 24 funds        weak close -> next day
  602 self-checking trend, 24 funds      above the 50-day average
  603 dip or trend, 24 funds             each fund uses whichever of the two did better (if positive)
  604 self-checking dip, 8 coins         605 self-checking trend, 8 coins      606 dip or trend, 8 coins
  607 self-checking bounce, 100 years    US market the day after three falls, only while the rule's own
                                         prior 3 years are positive (index prices before the 1990s are
                                         stale: a test of the self-check, not of tradable profit)
  608 best dip sign of the year          index funds: of six dip signs, use the one with the best prior
                                         252 days in that fund
  609 dip rule in a choppy market        index funds: weak close -> next day, only while the 60-day
                                         day-to-day correlation of returns is negative
  610 trend rule in a trending market    index funds: above the 50-day average, only while that
                                         correlation is positive
 What makes the bounce bigger? (index funds; weak close -> next day, with one more condition)
  611 with panic (VIX up 10%+ that day)          612 without fear (VIX flat or down)
  613 with bonds up (flight to safety)           614 with bonds down (everything sold)
  615 broad: 6+ of 9 sectors closed weak (held whether or not the fund itself did)
  616 narrow: the fund closed weak, 3 or fewer sectors did
  617 above the 200-day average                  618 under the 200-day average
  619 in a rough month (20-day volatility above its 1-year median)     620 in a calm month
  627 in the last 4 trading days of a month      628 in the first 4 trading days
  636 dip score: the average of three readings (how low the close sat in the day's range, RSI(2), where
      the 3-day return ranks in the past year) is 0.8 or more -> next day
  637 weak close on heavy volume (1.5x the 20-day average; 2016-)      640 on light volume (under 0.8x)
 Combining the findings
  621 bond month-end with the pension trigger    long-bond fund on the last 4 days of a month in which
                                                 stocks beat bonds up to 5 days before the end
  622 uncrowded coins with the trend gate        #140's picks, held only while Bitcoin is above its
                                                 50-day average
  623 least speculative coins with the trend gate   #297's picks, same gate
  624 coin crash bounce in an uptrend            #596's rule, coin above its 50-day (1,200-hour) average
  625 coin crash bounce in a downtrend           the same, coin under that average
  626 weak close -> overnight when fear is high  index funds, VIX above its 1-year median
 New data, cross-market
  629 implied correlation high       S&P fund when Cboe's 3-month implied correlation is above its
                                     80th percentile of the prior year
  630 dispersion priced high         S&P fund when Cboe's dispersion index is above that percentile
  641 near-term correlation fear     S&P fund when 1-month implied correlation is above 3-month
  631 hump in the yield curve        long-bond fund when 2 x 5-year - 2-year - 10-year yield is above
                                     its 5-year median (2 days late)
  633 stocks up with VIX up          index funds: always in, but out the next day
  634 stocks down with VIX down      index funds the next day
  635 9-day fear above 1-month fear  S&P fund the next day
  639 bids outweigh offers           Bitcoin when the day's order-book depth within 1% of price leans to
                                     the bid side more than its 90-day median (Binance futures, 2023-)
  642 deep bids outweigh offers      the same within 5% of price
  643 US weak close -> foreign funds overnight   11 foreign stock funds, bought at the US close
  644 US strong close -> foreign funds overnight
  645 leveraged-fund flow            index funds: up 1.5%+ on the day at 15:30 -> the last half hour
  646 on a weak S&P day, the 3 sectors that fell most -> next day
  647 on a weak S&P day, the 3 sectors that fell least -> next day
  648 broad coin dip                 6+ of 8 coins down 5%+ on the day -> all 8 the next day
  649 coin dip on a weak stock day   Bitcoin and Ether after a down day on which the S&P fund closed weak
  650 coins while tech stocks trend  Bitcoin and Ether while the Nasdaq fund is above its 50-day average
 Inside CHIMERA's picks
  632 drop the 5 picks with the highest beta      638 drop the 5 picks most correlated with the rest

USAGE
  python3.10 scripts/signal_bench8.py --smoke | --fetch | --status | --check | --run [--noise] | --report [--noise]
"""
import argparse
import json
import os
import sys
import time
import zipfile

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "archive"))
import signal_bench as sb  # noqa: E402
import signal_bench2 as b2  # noqa: E402
import signal_bench3 as b3  # noqa: E402
import signal_bench4 as b4  # noqa: E402
import signal_bench5 as b5  # noqa: E402
import signal_bench6 as b6  # noqa: E402
import signal_bench7 as b7  # noqa: E402
from signal_bench5 import bars, cpos, each, fl, group, rsi  # noqa: E402

ROOT, DATA, Missing, need = sb.ROOT, sb.DATA, sb.Missing, sb.need
D8 = os.path.join(DATA, "signal_bench8")
TMP = "/tmp/sb8"
K_NULL = 2000


def out_dir():
    d = os.path.join(ROOT, "out", "signal_bench8_noise" if sb.NOISE else "signal_bench8")
    os.makedirs(d, exist_ok=True)
    return d


def fetch(budget):
    t0 = time.time()
    left = lambda: budget - (time.time() - t0)  # noqa: E731
    os.makedirs(D8, exist_ok=True)
    todo = 0
    for n in ("COR3M", "COR1M", "DSPX", "VIX9D"):
        p = os.path.join(DATA, "volidx", n + ".csv")
        if not os.path.exists(p) and left() > 30:
            print(f"  {n}: {'ok' if b3.get(f'https://cdn.cboe.com/api/global/us_indices/daily_prices/{n}_History.csv', p, 30) else 'FAILED'}", flush=True)
        todo += not os.path.exists(p)
    for n in ("DGS2", "DGS5"):
        p = os.path.join(DATA, "fred", n + ".csv")
        if not os.path.exists(p) and left() > 55:
            print(f"  FRED {n}: {'ok' if b3.get(f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={n}', p, 45) else 'FAILED'}", flush=True)
        todo += not os.path.exists(p)
    p = os.path.join(D8, "depth_btc.csv")
    part = os.path.join(D8, "depth_btc_part.csv")
    if not os.path.exists(p) and left() > 40:
        days = [str(d)[:10] for d in pd.date_range("2023-01-01", "2026-10-31")]
        have = pd.read_csv(part) if os.path.exists(part) else pd.DataFrame(columns=["date", "bid1", "ask1", "bid5", "ask5"])
        got = set(have.date)
        rows = have.values.tolist()
        while left() > 35:
            batch = [d for d in days if d not in got][:120]
            if not batch:
                break
            jobs = [(f"https://data.binance.vision/data/futures/um/daily/bookDepth/BTCUSDT/BTCUSDT-bookDepth-{d}.zip", os.path.join(TMP, "depth", d + ".zip")) for d in batch]
            b3.pool_get(jobs, left, 12)
            for d, (_, f) in zip(batch, jobs):
                if os.path.exists(f):
                    try:
                        with zipfile.ZipFile(f) as zf:
                            x = pd.read_csv(zf.open(zf.namelist()[0]))
                        m = x.groupby("percentage").notional.mean()
                        rows.append([d, m.get(-1, np.nan), m.get(1, np.nan), m.get(-5, np.nan), m.get(5, np.nan)])
                    except Exception:  # noqa: BLE001
                        rows.append([d, np.nan, np.nan, np.nan, np.nan])
                    os.remove(f)
                    got.add(d)
                elif os.path.exists(f + ".none"):
                    rows.append([d, np.nan, np.nan, np.nan, np.nan])
                    got.add(d)
            pd.DataFrame(rows, columns=["date", "bid1", "ask1", "bid5", "ask5"]).to_csv(part, index=False)
        if all(d in got for d in days):
            pd.DataFrame(rows, columns=["date", "bid1", "ask1", "bid5", "ask5"]).sort_values("date").to_csv(p, index=False)
        print(f"  Bitcoin order-book depth: {len(got)}/{len(days)} days {'-> ok' if os.path.exists(p) else '(rerun)'}", flush=True)
    todo += not os.path.exists(p)
    print("  fetch complete" if not todo else f"  {todo} item(s) still missing: rerun --fetch")


# ------------------------------------------------------------------ helpers
def ret(d):
    return d.c.pct_change()


def weakf(d):
    return fl(cpos(d) < 0.2, d.c)


def on_fund(s, d):
    """A dated series from somewhere else, on a fund's own days (NaN where missing)."""
    return s.reindex(d.index)


def gated(P0, R, n=252):
    """Trade a rule only while its own result over the prior n days is positive."""
    s = (P0 * R).rolling(n).sum().shift(1)
    return P0 * (s > 0).astype(float).where(s.notna())


def best_of(Ps, R, n=252):
    """Each day use the rule whose prior n-day result is highest, if that is positive."""
    Pv = np.stack([P.reindex(index=R.index, columns=R.columns).values.astype(float) for P in Ps])
    S = np.stack([(pd.DataFrame(p, R.index, R.columns) * R).rolling(n).sum().shift(1).values for p in Pv])
    k = np.argmax(np.where(np.isfinite(S), S, -np.inf), axis=0)[None]
    out = np.where(np.take_along_axis(S, k, 0)[0] > 0, np.take_along_axis(Pv, k, 0)[0], 0.0)
    return pd.DataFrame(np.where(np.isfinite(S).all(0), out, np.nan), R.index, R.columns)


def RR(G):
    return each(G, ret)


def vix_chg():
    v = b4.vol("VIX")
    return v / v.shift(1) - 1


def sect_weak_count():
    G = group("SECT")
    return each(G, lambda d: (cpos(d) < 0.2).astype(float)).dropna().sum(1)


def spy_flag(f):
    return f(bars("SPY"))


def daily_vol(sym):
    raw = b7.raw_m30()
    return pd.Series(np.nansum(raw[sym]["v"], 1), raw["days"])


def autocorr(d):
    r = ret(d)
    return r.rolling(60).corr(r.shift(1))


DIPS6 = [b5.r_weak, b5.r_rsi2, b5.r_down3, b5.r_lowband, b5.r_bot20, b6.d_willr]
T50 = b6.t_above(50)


def f_615(G):
    c = sect_weak_count()
    return each(G, lambda d: fl(on_fund(c, d) >= 6, on_fund(c, d)).shift(1))


def f_616(G):
    c = sect_weak_count()
    return each(G, lambda d: fl((cpos(d) < 0.2) & (on_fund(c, d) <= 3), on_fund(c, d)).shift(1))


def month_edge(d, last):
    per = d.index.to_period("M")
    k = pd.Series(1, d.index).groupby(per).cumcount(ascending=not last)
    f = pd.Series((k < 4).values, d.index)
    return f.where(per != per[-1]) if last else f


def f_month(last):
    def g(d):
        m = month_edge(d, last)
        return fl((cpos(d) < 0.2) & (m == True), m.astype(float)).shift(1)  # noqa: E712
    return lambda G: each(G, g)


def f_636(G):
    def g(d):
        r3 = d.c / d.c.shift(3) - 1
        score = ((1 - cpos(d)) + (1 - rsi(d.c, 2) / 100) + (1 - r3.rolling(252).rank(pct=True))) / 3
        return fl(score >= 0.8, score).shift(1)
    return each(G, g)


def f_vol(heavy):
    def f(G):
        out = {}
        for s in G["names"]:
            d, v = G["bars"][s], daily_vol(s)
            rel = on_fund(v / v.rolling(20).mean().shift(1), d)
            out[s] = fl((cpos(d) < 0.2) & ((rel >= 1.5) if heavy else (rel < 0.8)), rel).shift(1)
        return pd.DataFrame(out)
    return f


def f_626(G):
    v = b4.vol("VIX")
    hi = fl(v > v.rolling(252).median(), v.rolling(252).median())
    return each(G, lambda d: fl((cpos(d) < 0.2) & (on_fund(hi, d) > 0), on_fund(hi, d)).shift(1))


def f_us_to_world(strong):
    def f(G):
        s = bars("SPY")
        flag = fl((cpos(s) > 0.8) if strong else (cpos(s) < 0.2), s.c)
        return each(G, lambda d: on_fund(flag, d).shift(1))
    return f


def f_sect(most):
    def f(G):
        R = RR(G).reindex(G["idx"])
        w = on_fund(spy_flag(weakf), R)
        rk = R.rank(axis=1, ascending=most, method="first")
        return ((rk <= 3).astype(float).mul(w, axis=0)).where(R.notna().all(1) & w.notna()).shift(1)
    return f


def f_648(G):
    R = RR(G).reindex(G["idx"])
    broad = ((R <= -0.05).sum(1) >= 6).astype(float).where(R.notna().all(1))
    return pd.DataFrame({s: broad.shift(1) for s in G["names"]})


def f_649(G):
    w = spy_flag(weakf)
    return each(G, lambda d: fl((ret(d) < 0) & (on_fund(w, d).fillna(0) > 0), ret(d)).shift(1))


def f_650(G):
    q = bars("QQQ")
    up = fl(q.c > q.c.rolling(50).mean(), q.c.rolling(50).mean())
    return each(G, lambda d: up.reindex(d.index, method="ffill").shift(1))


def f_dip_or_trend(G):
    R = RR(G)
    return best_of([each(G, b5.r_weak), each(G, T50)], R)


def vc(d):
    return on_fund(vix_chg(), d)


def tl(d):
    return on_fund(ret(bars("TLT")), d)


def v20(d):
    v = ret(d).rolling(20).std()
    return v, v.rolling(252).median()


def W(cond, dep):
    return lambda G: each(G, lambda d: fl((cpos(d) < 0.2) & cond(d), dep(d)).shift(1))


# sid -> (name, group, positions(G), kind of return: cc close to close, on overnight, oc open to close)
DAILY = {
    601: ("self-checking dip, 24 funds", "X", lambda G: gated(each(G, b5.r_weak), RR(G)), "cc"),
    602: ("self-checking trend, 24 funds", "X", lambda G: gated(each(G, T50), RR(G)), "cc"),
    603: ("dip or trend, 24 funds", "X", f_dip_or_trend, "cc"),
    604: ("self-checking dip, 8 coins", "ALT", lambda G: gated(each(G, b5.r_weak), RR(G)), "cc"),
    605: ("self-checking trend, 8 coins", "ALT", lambda G: gated(each(G, T50), RR(G)), "cc"),
    606: ("dip or trend, 8 coins", "ALT", f_dip_or_trend, "cc"),
    608: ("best dip sign of the year", "IDX", lambda G: best_of([each(G, f) for f in DIPS6], RR(G)), "cc"),
    609: ("dip rule in a choppy market", "IDX", lambda G: each(G, lambda d: b5.r_weak(d) * fl(autocorr(d) < 0, autocorr(d)).shift(1)), "cc"),
    610: ("trend rule in a trending market", "IDX", lambda G: each(G, lambda d: T50(d) * fl(autocorr(d) > 0, autocorr(d)).shift(1)), "cc"),
    611: ("weak close with panic", "IDX", W(lambda d: vc(d) >= 0.10, vc), "cc"),
    612: ("weak close without fear", "IDX", W(lambda d: vc(d) <= 0, vc), "cc"),
    613: ("weak close, bonds up", "IDX", W(lambda d: tl(d) > 0, tl), "cc"),
    614: ("weak close, bonds down", "IDX", W(lambda d: tl(d) < 0, tl), "cc"),
    615: ("broad weak day (6+ sectors)", "IDX", f_615, "cc"),
    616: ("narrow weak close (3 or fewer sectors)", "IDX", f_616, "cc"),
    617: ("weak close above the 200-day average", "IDX", W(lambda d: d.c > d.c.rolling(200).mean(), lambda d: d.c.rolling(200).mean()), "cc"),
    618: ("weak close under the 200-day average", "IDX", W(lambda d: d.c < d.c.rolling(200).mean(), lambda d: d.c.rolling(200).mean()), "cc"),
    619: ("weak close in a rough month", "IDX", W(lambda d: v20(d)[0] > v20(d)[1], lambda d: v20(d)[1]), "cc"),
    620: ("weak close in a calm month", "IDX", W(lambda d: v20(d)[0] <= v20(d)[1], lambda d: v20(d)[1]), "cc"),
    626: ("weak close -> overnight when fear is high", "IDX", f_626, "on"),
    627: ("weak close in the last 4 days of a month", "IDX", f_month(True), "cc"),
    628: ("weak close in the first 4 days of a month", "IDX", f_month(False), "cc"),
    633: ("stocks up with VIX up: out", "IDX", lambda G: each(G, lambda d: (1 - fl((ret(d) > 0) & (vc(d) > 0), vc(d), ret(d))).shift(1)), "cc"),
    634: ("stocks down with VIX down", "IDX", lambda G: each(G, lambda d: fl((ret(d) < 0) & (vc(d) < 0), vc(d), ret(d)).shift(1)), "cc"),
    636: ("dip score", "IDX", f_636, "cc"),
    637: ("weak close on heavy volume", "IDX", f_vol(True), "cc"),
    640: ("weak close on light volume", "IDX", f_vol(False), "cc"),
    643: ("US weak close -> foreign funds overnight", "WORLD", f_us_to_world(False), "on"),
    644: ("US strong close -> foreign funds overnight", "WORLD", f_us_to_world(True), "on"),
    646: ("weak S&P day: sectors that fell most", "SECT", f_sect(True), "cc"),
    647: ("weak S&P day: sectors that fell least", "SECT", f_sect(False), "cc"),
    648: ("broad coin dip", "ALT", f_648, "cc"),
    649: ("coin dip on a weak stock day", "COIN", f_649, "cc"),
    650: ("coins while tech stocks trend", "COIN", f_650, "cc"),
}
RET = {"cc": ret, "on": lambda d: d.o / d.c.shift(1) - 1, "oc": lambda d: d.c / d.o - 1}


def panel(sid):
    name, g, fn, mode = DAILY[sid]
    G = group(g)
    return G, fn(G).reindex(G["idx"]), mode


def gd(sid):
    name, g, fn, mode = DAILY[sid]
    G, P, mode = panel(sid)
    cost, ann = G["cost"], 365 if g in ("COIN", "ALT") else 252
    R = sb.nz(each(G, RET[mode]).reindex(G["idx"]), f"g8{g}{mode}")
    ok = (P.notna().all(1) & R.notna().all(1)).values
    Pv, Rv, ix = P.values[ok].astype(float), R.values[ok], G["idx"][ok]
    if len(ix) < 500:
        raise Missing("too little history")
    pm = Pv.mean(0)
    mode_ = np.array([pd.Series(Pv[:, j]).round(6).mode().iloc[0] for j in range(Pv.shape[1])])

    def net(p, cm):
        return (p * (Rv - 2 * cost * cm)).mean(1) if mode != "cc" else (p * Rv - cost * cm * np.abs(np.diff(p, axis=0, prepend=p[:1]))).mean(1)

    def run(cm=1.0, rng=None):
        return net(Pv if rng is None else np.roll(Pv, int(rng.integers(60, len(Pv) - 60)), axis=0), cm), (pm * Rv).mean(1)

    def info():
        inn = np.abs(Pv - mode_) > 1e-9
        return {"share of days in": round(float(Pv.mean()), 2),
                "next-period % on its days / other days": f"{Rv[inn].mean() * 100:+.3f} / {Rv[~inn].mean() * 100:+.3f}" if inn.any() and (~inn).any() else ""}

    return dict(id=sid, name=name, kind="edge", ann=ann, index=ix, run=run, note="", info=info,
                n_act=int((np.abs(Pv - mode_) > 1e-9).any(1).sum()))


# ------------------------------------------------------------------ the other 16
def sig_607():
    r = b4.mkt()
    d3 = ((r < 0) & (r.shift(1) < 0) & (r.shift(2) < 0)).astype(float).shift(1)
    s = (d3 * r).rolling(756).sum().shift(1)
    return sb.timing(607, "self-checking bounce, 100 years", r, d3 * (s > 0).astype(float).where(s.notna()), 0.0001,
                     note="index prices before the 1990s are stale: a test of the self-check, not of tradable profit")


def sig_621():
    r = sb.px_ret("TLT")
    S, T = bars("SPY").c.reindex(r.index), bars("TLT").c.reindex(r.index)
    pos, last = pd.Series(0.0, r.index), None
    for _, ix in pd.Series(np.arange(len(r)), r.index.to_period("M")).groupby(level=0):
        ix = ix.values
        if last is not None and len(ix) >= 12:
            j = ix[-5]
            if S.iloc[j] / S.iloc[last] > T.iloc[j] / T.iloc[last]:
                pos.iloc[ix[-4:]] = 1.0
        last = ix[-1]
    return sb.timing(621, "bond month-end with the pension trigger", r, b3.drop_last(pos, "M"), 0.0001)


def _blocks(mod, fname, builder):
    """The weekly picks of an earlier coin signal, taken from its own code."""
    keep = getattr(mod, builder)
    setattr(mod, builder, lambda sid, name, R, idx, blocks, cost, **k: blocks)
    try:
        return getattr(mod, fname)()
    finally:
        setattr(mod, builder, keep)


def gated_coins(sid, name, blocks):
    cp = b3.coin_panel()
    R, P, btc = cp["Rc"], cp["P"], cp["col"]["BTCUSDT"]
    gate = np.array([bool(P[s - 1, btc] > np.nanmean(P[max(0, s - 50):s, btc])) for s, _, _, _ in blocks])
    ix = np.concatenate([np.arange(s, e) for s, e, _, _ in blocks])
    nb, gm = len(blocks), gate.mean()

    def run(cm=1.0, rng=None):
        g = gate if rng is None else np.roll(gate, int(rng.integers(5, nb - 5)))
        xs, bs, prev = [], [], set()
        for (s, e, el, top), on in zip(blocks, g):
            H = R[s:e]
            bs.append(gm * np.nan_to_num(np.nanmean(H[:, el], 1)))
            if not on:
                xs.append(np.zeros(e - s))
                prev = set()
                continue
            pk = top if rng is None else rng.choice(el, len(top), replace=False)
            x = np.nan_to_num(np.nanmean(H[:, pk], 1))
            now = set(int(v) for v in pk)
            x[0] -= 2 * 0.001 * cm * len(now - prev) / len(now)
            prev = now
            xs.append(x)
        return np.concatenate(xs), np.concatenate(bs)

    return dict(id=sid, name=name, kind="edge", ann=365, index=cp["dates"][ix], run=run, note="", n_act=int(gate.sum()),
                info=lambda: {"weeks in": int(gate.sum()), "weeks": nb})


def sig_622():
    return gated_coins(622, "uncrowded coins with the trend gate", _blocks(b3, "sig_140", "tpicker"))


def sig_623():
    return gated_coins(623, "least speculative coins with the trend gate", _blocks(b4, "sig_297", "fpicker"))


def crash(up):
    def f(v):
        m, c6 = b7.sma(v.c, 1200), b7.chg(v, 6)
        return b7.nxt(fl((c6 <= -0.06) & ((v.c > m) if up else (v.c < m)), m, c6), 6)
    return b7.C(f)


b7.SPECS[624] = ("coin crash bounce in an uptrend", "CH8", crash(True), {})
b7.SPECS[625] = ("coin crash bounce in a downtrend", "CH8", crash(False), {})
b7.SPECS[645] = ("leveraged-fund flow: up 1.5% at 15:30 -> last half hour", "IDX30", b7.M(lambda v: b7.hold(v, v.ret[:, 11] >= 0.015, 13, 14)), {})


def spy_when(sid, name, flag, late=1):
    r = sb.spy()
    return sb.timing(sid, name, r, b4.on_days(flag, r.index, late), 0.0001)


def sig_629():
    return spy_when(629, "implied correlation high", b4.above_pct(b4.vol("COR3M"), 252, 0.8))


def sig_630():
    return spy_when(630, "dispersion priced high", b4.above_pct(b4.vol("DSPX"), 252, 0.8))


def sig_641():
    q = (b4.vol("COR1M") - b4.vol("COR3M")).dropna()
    return spy_when(641, "near-term correlation fear", q > 0)


def sig_635():
    q = (b4.vol("VIX9D") - b4.vol("VIX")).dropna()
    return spy_when(635, "9-day fear above 1-month fear", q > 0)


def sig_631():
    r = sb.px_ret("TLT")
    h = (2 * sb.fred("DGS5") - sb.fred("DGS2") - sb.fred("DGS10")).dropna()
    med = h.rolling(1260).median().shift(1)
    return sb.timing(631, "hump in the yield curve", r, b3.avail((h > med).where(med.notna()), r.index, 2), 0.0001)


def depth():
    d = pd.read_csv(need(os.path.join(D8, "depth_btc.csv"), "order-book depth not downloaded (--fetch)"), index_col=0, parse_dates=True)
    return (d.bid1 - d.ask1) / (d.bid1 + d.ask1), (d.bid5 - d.ask5) / (d.bid5 + d.ask5)


def sig_639():
    q = depth()[0].dropna()
    med = q.rolling(90).median().shift(1)
    return b3.btc_edge(639, "bids outweigh offers (within 1%)", (q > med).where(med.notna()), 1)


def sig_642():
    q = depth()[1].dropna()
    med = q.rolling(90).median().shift(1)
    return b3.btc_edge(642, "deep bids outweigh offers (within 5%)", (q > med).where(med.notna()), 1)


def chimera_drop(sid, name, score_fn, look):
    S, book = b4.chimera_book()
    R = S["R"]
    blocks = []
    for ia, s, e, cols in book:
        if ia < look:
            continue
        with np.errstate(all="ignore"):
            sc = np.nan_to_num(score_fn(R[ia - look + 1:ia + 1], cols, ia), nan=-1e9)
        blocks.append((s, e, cols, cols[np.argsort(sc, kind="stable")[:len(cols) - 5]]))
    return b2.picker(sid, name, R, S["idx"], blocks, 0.0, note="no extra trading: the picks kept are held at CHIMERA's own cost",
                     info=lambda: {"months": len(blocks)})


def sig_632():
    ub = b4.univ()[0]
    return chimera_drop(632, "CHIMERA: drop the 5 highest-beta picks", lambda W, cols, ia: b4.beta_corr(W[:, cols], ub[ia - 125:ia + 1])[0], 126)


def sig_638():
    def sc(W, cols, ia):
        C = pd.DataFrame(W[:, cols]).corr().values
        np.fill_diagonal(C, np.nan)
        return np.nanmean(C, 1)
    return chimera_drop(638, "CHIMERA: drop the 5 most correlated picks", sc, 63)


OTHER = {607: sig_607, 621: sig_621, 622: sig_622, 623: sig_623, 624: lambda: b7.gsig(624), 625: lambda: b7.gsig(625), 645: lambda: b7.gsig(645),
         629: sig_629, 630: sig_630, 641: sig_641, 635: sig_635, 631: sig_631, 639: sig_639, 642: sig_642, 632: sig_632, 638: sig_638}
NAMES = {**{i: v[0] for i, v in DAILY.items()}, 607: "self-checking bounce, 100 years", 621: "bond month-end with the pension trigger",
         622: "uncrowded coins with the trend gate", 623: "least speculative coins with the trend gate", 624: "coin crash bounce in an uptrend",
         625: "coin crash bounce in a downtrend", 645: "leveraged-fund flow", 629: "implied correlation high", 630: "dispersion priced high",
         641: "near-term correlation fear", 635: "9-day fear above 1-month fear", 631: "hump in the yield curve", 639: "bids outweigh offers (1%)",
         642: "deep bids outweigh offers (5%)", 632: "CHIMERA: drop the 5 highest-beta picks", 638: "CHIMERA: drop the 5 most correlated picks"}
assert sorted(NAMES) == list(range(601, 651))
FAMILY = {**{i: "self-checking" for i in range(601, 611)}, **{i: "bigger bounce?" for i in (611, 612, 613, 614, 615, 616, 617, 618, 619, 620, 627, 628, 636, 637, 640)},
          **{i: "combined findings" for i in (621, 622, 623, 624, 625, 626)},
          **{i: "new data, cross-market" for i in (629, 630, 641, 631, 633, 634, 635, 639, 642, 643, 644, 645, 646, 647, 648, 649, 650)}, 632: "inside CHIMERA", 638: "inside CHIMERA"}
assert sorted(FAMILY) == list(range(601, 651))


def make(sid):
    return gd(sid) if sid in DAILY else OTHER[sid]()


# ------------------------------------------------------------------ run / report
def run_all(only, budget, K, force):
    t0, d = time.time(), out_dir()
    for sid in sorted(NAMES):
        if only and sid not in only:
            continue
        f = os.path.join(d, f"{sid:03d}.json")
        if os.path.exists(f) and not force and "missing" not in json.load(open(f)):
            continue
        if time.time() - t0 > budget:
            print(f"  time budget used; rerun to continue (next: #{sid})")
            return
        t1 = time.time()
        try:
            res = sb.judge(make(sid), K)
            res["name"] = NAMES[sid]
        except Missing as e:
            res = dict(id=sid, name=NAMES[sid], missing=str(e))
        json.dump(res, open(f, "w"), indent=1, default=float)
        print(f"  #{sid:<3d} done in {time.time() - t1:4.0f}s" + (f"   NOT RUN: {res['missing']}" if "missing" in res else ""), flush=True)
    print("  all requested signals done -> --report")


def load_dir(d):
    return [json.load(open(os.path.join(d, f))) for f in sorted(os.listdir(d)) if f.endswith(".json")] if os.path.isdir(d) else []


def report():
    res = load_dir(out_dir())
    ran = [r for r in res if "missing" not in r]
    left = sorted(set(NAMES) - {r["id"] for r in res})
    older = [] if sb.NOISE else [r for d in ("signal_bench", "signal_bench2", "signal_bench3", "signal_bench4", "signal_bench5", "signal_bench6", "signal_bench7")
                                 for r in load_dir(os.path.join(ROOT, "out", d)) if "missing" not in r]
    print(f"\n  SIGNAL BENCH, BATCH 8 {'-- FAKE PRICES (nothing should be kept)' if sb.NOISE else '-- real data'}: {len(ran)} signals judged"
          + (f", {len(left)} not yet run ({', '.join('#%d' % i for i in left)})" if left else ""))
    if not ran:
        return
    pool = ran + older
    ok_all = sb.bh_pass([r["p"] for r in pool])
    keeps = []
    for fam in ("self-checking", "bigger bounce?", "combined findings", "new data, cross-market", "inside CHIMERA"):
        print(f"\n  {fam.upper()}")
        print(f"  {'#':>3s} {'signal':44s} {'from':10s} {'to':10s} {'score':>6s} {'1st half':>8s} {'2nd half':>8s} {'2x cost':>7s} {'own Sharpe':>10s} {'luck p':>7s}  verdict")
        for r, o in sorted([z for z in zip(ran, ok_all[:len(ran)]) if FAMILY[z[0]["id"]] == fam], key=lambda z: z[0]["p"]):
            v = b6.verdict(r, o)
            keeps += [r["id"]] if v == "KEEP" else []
            print(f"  {r['id']:>3d} {r['name'][:44]:44s} {r['start']:10s} {r['end']:10s} {r['T']:>+6.2f} {r['T_h1']:>+8.2f} {r['T_h2']:>+8.2f} {r['T_2x']:>+7.2f}"
                  f" {r['own_sh']:>+10.2f} {r['p']:>7.4f}  {v}")
    print()
    for r in sorted(ran, key=lambda z: z["id"]):
        i = "; ".join(f"{k}: {v}" for k, v in r.get("info", {}).items() if v != "")
        if i or r.get("note"):
            print(f"      #{r['id']} {i}{' | ' if i and r.get('note') else ''}{r.get('note', '')}")
    print(f"\n  score = Sharpe of (signal - the same things at the signal's average size). luck p = share of {ran[0]['K']} broken versions scoring at least as well."
          f"\n  KEEP = passes a {sb.FDR:.0%} false-discovery cut across all {len(pool)} signals judged in batches 1-8, score > 0 in both halves and at double costs,"
          f" own return positive at double costs, 100+ active periods.")
    print(f"  VERDICT, BATCH 8: {('KEEP ' + ', '.join('#%d' % i for i in sorted(keeps))) if keeps else 'nothing kept'}")
    for r in res:
        if "missing" in r:
            print(f"  NOT RUN #{r['id']}: {r['missing']}")


def status(only=()):
    for sid in sorted(NAMES):
        if only and sid not in only:
            continue
        try:
            s = make(sid)
            print(f"  #{sid:<3d} ready   {NAMES[sid]:44s} {str(s['index'][0])[:10]} -> {str(s['index'][-1])[:10]}  ({len(s['index'])} periods, {s['n_act']} active)", flush=True)
        except Missing as e:
            print(f"  #{sid:<3d} MISSING {e}", flush=True)


def check(only=()):
    """Daily group rules: drop the last 300 days and the remaining positions must not change (the final 25
    days of the shortened series are not compared: month-end rules need the rest of that month's calendar;
    160 days for the two coin rules that read stock funds, because 300 trading days are more calendar days)."""
    bad = 0
    for sid in sorted(DAILY):
        if only and sid not in only:
            continue
        try:
            b5.CUT = 0
            _, P1, _ = panel(sid)
            b5.CUT = 300
            _, P2, _ = panel(sid)
        finally:
            b5.CUT = 0
        P2 = P2.iloc[:-(160 if sid in (649, 650) else 25)]      # 649 / 650 read stock funds, whose last 300 days end earlier than the coins'
        a, b = P1.reindex(P2.index).values.astype(float), P2.values.astype(float)
        diff = int(((np.isnan(a) != np.isnan(b)) | (np.abs(np.nan_to_num(a) - np.nan_to_num(b)) > 1e-9)).sum())
        bad += diff > 0
        if diff:
            print(f"  #{sid} {NAMES[sid]}: {diff} POSITIONS CHANGE -> USES LATER DATA", flush=True)
    print("  CHECK (34 daily group rules) " + ("OK: none uses later data" if not bad else f"FAILED for {bad} signal(s)"))
    b7.check({i for i in (624, 625, 645) if not only or i in only})


def smoke():
    ok = True
    idx = pd.bdate_range("2015-01-01", periods=1200)
    g = np.random.default_rng(3)
    R = pd.DataFrame(g.normal(0, 0.01, (1200, 3)), idx, list("abc"))
    P0 = pd.DataFrame((g.random((1200, 3)) < 0.3).astype(float), idx, list("abc"))
    R["a"] += 0.004 * P0["a"]                                   # the rule works on a,
    R["b"] -= 0.004 * P0["b"]                                   # loses on b, is noise on c
    Pg = gated(P0, R)
    on = Pg.iloc[300:].mean() / P0.iloc[300:].mean()
    good = on["a"] > 0.9 and on["b"] < 0.1 and Pg.iloc[:252].isna().all().all()
    ok &= bool(good)
    print(f"  the self-check keeps a rule on where it works ({on['a']:.0%}), off where it loses ({on['b']:.0%}), and waits a year first -> {'ok' if good else 'BAD'}")
    s = (P0 * R).rolling(252).sum()
    good = bool((Pg.iloc[600]["a"] == P0.iloc[600]["a"] * float(s.iloc[599]["a"] > 0)))
    ok &= good
    print(f"  the self-check on a day uses results up to the day before only -> {'ok' if good else 'BAD'}")
    Pb = best_of([P0, 1 - P0], R)
    good = (Pb["a"].iloc[300:] == P0["a"].iloc[300:]).mean() > 0.9 and Pb["b"].iloc[300:][P0["b"].iloc[300:] == 1].mean() < 0.1
    ok &= bool(good)
    print(f"  'best of two rules' picks the rule that has been working -> {'ok' if good else 'BAD'}")
    d = pd.DataFrame({"o": 10.0, "h": 11.0, "l": 9.0, "c": 10.0}, pd.bdate_range("2024-01-01", "2024-03-29"))
    m = month_edge(d, True)
    good = m["2024-01-26":"2024-01-31"].all() and not m["2024-01-25"] and m["2024-03-01":].isna().all() and month_edge(d, False)["2024-02-01":"2024-02-06"].all()
    ok &= bool(good)
    print(f"  month-end and month-start windows are the right 4 days; an unfinished month is left out -> {'ok' if good else 'BAD'}")
    print("  SMOKE " + ("OK" if ok else "FAILED"))
    sys.exit(0 if ok else 1)


def main():
    ap = argparse.ArgumentParser()
    for f in ("smoke", "fetch", "status", "check", "run", "report", "noise", "force"):
        ap.add_argument("--" + f, action="store_true")
    ap.add_argument("--only", default="")
    ap.add_argument("--budget", type=float, default=150)
    ap.add_argument("--k", type=int, default=K_NULL)
    a = ap.parse_args()
    sb.NOISE = a.noise
    only = {int(x) for x in a.only.split(",") if x}
    if a.smoke:
        smoke()
    elif a.fetch:
        fetch(a.budget)
    elif a.status:
        status(only)
    elif a.check:
        check(only)
    elif a.run:
        run_all(only, a.budget, a.k, a.force)
    elif a.report:
        report()
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
