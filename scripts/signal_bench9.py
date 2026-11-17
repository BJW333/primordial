"""
signal_bench9.py -- BATCH 9 of the signal scorecard: 50 price and structural patterns (651-700). "Structural"
means the pattern has a mechanical reason: who trades when (night against day), flows that are forced
or scheduled (rebalancing, auctions, index extension, coupon reinvestment), the fear premium found in
batch 8 looked for in new places, and the structure of coin markets.

PRE-REGISTERED 2026-11-17 (Blake, 13:08 ET: "do some research and come up with 50 more price or
structural pattern ideas that have a high probability of working; be very creative, come up with new
ideas, and test them"). Every rule, cost, luck test and the pass rule below was fixed before any
real-data run. No tuning.

WHY THESE. 550 signals left four findings and a thin fifth: a fear premium after weak closes in stocks,
forced buying of bonds into month-end, quiet coins, the coin trend, the coin crash bounce. All five are
flows or premiums with a mechanical reason; nothing that was only a shape on a chart survived. So this
batch looks only where there is a mechanism, and none of the 50 repeats an earlier signal (turn of the
month, option-expiry week, Fed days, holidays, month-end dollar, weekend futures gap, the funding clock
and the alt-season switch were all tested before and are not here).
  1. NIGHT AGAINST DAY (651-657). A fund's return splits into the night (close to next open) and the day
     (open to close). Foreign stock funds trade in New York while their home markets are shut, so their
     home market's whole session arrives in the night. Asian funds have no overlap with New York at all;
     European and American ones overlap for part of the day. Prediction: Asia more than Europe.
  2. FORCED AND SCHEDULED FLOWS (658-673, 687). Relatives of the month-end bond finding in funds not yet
     tested, the stock side of pension rebalancing, rebalancing on a threshold instead of a calendar
     (Harvey, Mazzoleni, Melone 2025), the cash raised before month-end (Etula and others 2020), the
     Treasury auction cycle (Lou, Yan, Zhang 2013), index extension in refunding months, municipal
     coupon reinvestment, funds that lever up as volatility falls, the commodity index roll (Mou 2011).
  3. THE FEAR PREMIUM IN NEW PLACES (674-686, 700). Batch 8: the bounce after a weak close is paid for
     fear. So: a fund that is short volatility, junk bonds, narrow industry funds, a weak close before a
     weekend, around a Fed decision, alone or in a cluster, in and after option-expiry week, a weekend
     fall in Bitcoin as Monday's fear, and the day everything was sold.
  4. COIN STRUCTURE (688-699). The trend gate on the third quiet-coin pick, both quiet measures at once,
     funding falling against a coin's own past, the crash bounce split by whether Bitcoin crashed too
     (in stocks the bounce belongs to the market's fall), an uptrend split by crowding and by stretch,
     and two trend gates that are not moving averages.
STATED ODDS BEFORE THE RUN: night against day in foreign funds about 60%; month-end in the other bond
funds about 50%; slices of the weak close (678-685) will mostly pass as relatives of finding A, and what
matters there is each pair; gated coin picks about 50%; everything else 5-20%.

SCORECARD (as before): edge score T = Sharpe of (signal - the same things held at the signal's average
size). Luck p = share of 2,000 broken versions scoring at least as well. KEEP = p passes a 10%
false-discovery cut across EVERY signal judged in batches 1-9 (600); T > 0 in both halves and at double
costs; own return positive at double costs; 100+ active periods.
LUCK TESTS, by kind of rule:
  night against day    each day a coin is tossed for which half is held (the night or the day), costs
                       the same; the comparison is half the fund held all the time
  calendar windows     the window is moved to another place in the same month (as batch 4)
  chosen months        the same window, in the same number of months picked at random (tests the trigger)
  conditional rules    positions moved in time (as before); coin pickers: random picks, gate moved in time;
                       the two hourly rules: same hours on other days (as batch 7)
Costs per side: funds 1 bp, the inverse-volatility fund 5 bp, Bitcoin and Ether 5 bp, other coins 10 bp.
"Weak close" = close in the bottom fifth of the day's range. All fund prices are dividend-adjusted.
--check proves the conditional daily rules use no later data (calendar rules use only the calendar).

SIGNALS
 Night against day (hold the night, close to next open, every day; 2 trades a day)
  651 11 foreign stock funds     652 5 Asian funds (EWJ EWY EWT FXI EWA)    653 4 European and American
  funds (EWG EWU EWC EWZ)        654 4 US index funds     655 9 US sector funds    656 gold and silver
  funds                          657 5 bond funds (TLT IEF LQD HYG TIP)
 Forced and scheduled flows
  658 month-end, Treasury and aggregate bond funds   IEF and AGG on the last 4 trading days of a month
  659 month-end, junk and emerging-market bonds      HYG and EMB, the same days
  660 municipal coupons                              MUB on the first 3 trading days of a month
  661 bond month-end in refunding months             TLT, last 4 days, February May August November only
  662 bond month-end in the other months             TLT, last 4 days, the other 8 months
  663 bond quarter-end                               TLT, last 4 days of March June September December
  664 bond give-back                                 TLT always, but out on the first 3 days of a month
  665 stocks into month-end when they lagged         S&P fund, last 4 days, in months when stocks trailed
                                                     bonds up to 5 days before the end (pensions buy)
  666 stocks into month-end when they led: out       S&P fund always, but out on those 4 days in months
                                                     when stocks beat bonds (pensions sell)
  687 stocks after pensions sold                     S&P fund on the first 3 days after such a month
  667 threshold rebalancing, bonds                   TLT the day after the 5-day gap (stocks minus bonds)
                                                     is in the top tenth of its past year
  668 threshold rebalancing, stocks: out             S&P fund always, but out on that day
  669 dash for cash: out                             S&P fund always, but out on the 8th- to 4th-last
                                                     trading days of a month
  670 after the auction                              TLT for 5 days after every 10- or 30-year auction
  671 before the auction: out                        TLT always, but out on the 3 days ending on auction day
  672 volatility falling fast                        index funds the day after 20-day volatility is 20%+
                                                     under its level 10 days earlier
  673 commodity index roll: out                      DBC always, but out on business days 5 to 9 of a month
 The fear premium in new places
  674 short-volatility fund after a weak close       SVXY the day after the S&P fund closes weak
  675 short-volatility fund after a VIX jump         SVXY the day after the VIX rises 10%+
  676 junk bonds after a weak stock close            HYG and JNK the day after the S&P fund closes weak
  677 weak close, 12 industry funds                  SMH XBI KRE XHB XRT ITB XOP IYT IBB KBE XME GDX
  678 weak close on a Friday    679 on a Monday    680 Tuesday to Thursday   (index funds -> next day)
  681 weak close around a Fed decision               index funds, decision day or the day before (2003-)
  682 lone weak close                                index funds, no other weak close in the prior 10 days
  683 weak closes in a cluster                       index funds, 2+ other weak closes in the prior 5 days
  684 weak close in option-expiry week               the week of the third Friday
  685 weak close the week after expiry
  686 Bitcoin fell over the weekend                  Bitcoin down 1%+ from Friday's to Sunday's close ->
                                                     index funds, Monday's open to Monday's close
  700 the day everything was sold                    TLT the day after the S&P fund closed weak and TLT fell
 Coin structure
  688 old coins with the trend gate                  #137's monthly picks, held week by week only while
                                                     Bitcoin is above its 50-day average
  689 crash bounce, Bitcoin crashed too              #596's rule (coin down 6%+ in 6 hours -> hold 6 hours)
                                                     when Bitcoin fell 3%+ in the same 6 hours
  690 crash bounce, the coin fell alone              the same when Bitcoin did not (7 coins)
  691 uptrend, uncrowded                             Bitcoin, Ether: above the 50-day average with 7-day
                                                     funding under its 1-year median
  692 uptrend, crowded                               the same with funding at or above that median
  693 the stronger of Bitcoin and Ether              hold the one with the higher 50-day return, if positive
  694 uptrend, not stretched                         8 coins: above the 50-day average by 30% or less
  695 uptrend, stretched                             8 coins: more than 30% above it
  696 funding falling                                weekly, the 3 of 13 coins whose 7-day funding is
                                                     furthest under their own 60-day average
  697 both quiet measures with the trend gate        weekly, the 3 of 13 with the lowest combined rank on
                                                     funding and on futures against spot volume, same gate
  698 Bitcoin near its high                          8 coins while Bitcoin is within 25% of its 1-year
                                                     closing high
  699 rising floor                                   8 coins while Bitcoin's low of the last 7 days is
                                                     above its low of the 7 days before

USAGE
  python3.10 scripts/signal_bench9.py --smoke | --fetch | --status | --check | --run [--noise] | --report [--noise]
"""
import argparse
import contextlib
import io
import json
import os
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "archive"))
import signal_bench as sb  # noqa: E402
import signal_bench3 as b3  # noqa: E402
import signal_bench4 as b4  # noqa: E402
import signal_bench5 as b5  # noqa: E402
import signal_bench6 as b6  # noqa: E402
import signal_bench7 as b7  # noqa: E402
import signal_bench8 as b8  # noqa: E402
from signal_bench5 import cpos, each, fl  # noqa: E402

ROOT, DATA, Missing, need = sb.ROOT, sb.DATA, sb.Missing, sb.need
D9 = os.path.join(DATA, "signal_bench9")
K_NULL = 2000
IND = ["SMH", "XBI", "KRE", "XHB", "XRT", "ITB", "XOP", "IYT", "IBB", "KBE", "XME", "GDX"]
NEW = ["AGG", "MUB", "JNK", "SVXY"] + IND[:-1]
b5.GROUPS.update({"ASIA": (["EWJ", "EWY", "EWT", "FXI", "EWA"], 0.0001, "2004-11-01"), "EURAM": (["EWG", "EWU", "EWC", "EWZ"], 0.0001, "2004-11-01"),
                  "METAL": (["GLD", "SLV"], 0.0001, "2006-05-01"), "BOND": (["TLT", "IEF", "LQD", "HYG", "TIP"], 0.0001, "2007-05-01"),
                  "JUNK": (["HYG", "JNK"], 0.0001, "2008-01-02"), "IND": (IND, 0.0001, "2006-07-03")})
_bars5 = b5.bars


def bars(sym):
    """Batch 5's daily bars, plus the funds downloaded for this batch (same format, same --check cut)."""
    p = os.path.join(D9, f"daily_{sym}.csv")
    if (sym, b5.CUT) not in b5._B and sym in NEW:
        d = pd.read_csv(need(p, f"no daily bars for {sym} (--fetch)"), index_col=0, parse_dates=True)
        d = d[["open", "high", "low", "close"]].rename(columns={"open": "o", "high": "h", "low": "l", "close": "c"})
        d = d[~d.index.duplicated()].sort_index().dropna()
        b5._B[(sym, b5.CUT)] = d.iloc[:len(d) - b5.CUT] if b5.CUT else d
    return _bars5(sym)


b5.bars = bars


def out_dir():
    d = os.path.join(ROOT, "out", "signal_bench9_noise" if sb.NOISE else "signal_bench9")
    os.makedirs(d, exist_ok=True)
    return d


def fetch(budget):
    os.makedirs(D9, exist_ok=True)
    miss = [s for s in NEW if not os.path.exists(os.path.join(D9, f"daily_{s}.csv"))]
    if miss:
        import yfinance as yf
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            d = yf.download(miss, start="1999-01-01", interval="1d", auto_adjust=True, progress=False, group_by="ticker")
        for s in miss:
            try:
                x = d[s][["Open", "High", "Low", "Close"]].dropna()
            except Exception:
                continue
            if len(x) > 500:
                x.columns = ["open", "high", "low", "close"]
                x.index.name = "date"
                x.to_csv(os.path.join(D9, f"daily_{s}.csv"))
    have = [s for s in NEW if os.path.exists(os.path.join(D9, f"daily_{s}.csv"))]
    print(f"  funds from Yahoo: {len(have)}/{len(NEW)}" + ("" if len(have) == len(NEW) else f"  missing {sorted(set(NEW) - set(have))}"))


# ------------------------------------------------------------------ helpers
def cret(sym):
    return sb.nz(bars(sym).c.pct_change().dropna(), "c9" + sym)


def mean_ret(syms):
    return pd.concat([cret(s) for s in syms], axis=1).dropna().mean(1)


def weak(sym="SPY"):
    d = bars(sym)
    return fl(cpos(d) < 0.2, d.c)


def months(idx):
    """(month, positions of its trading days) for every finished month but the first."""
    per = idx.to_period("M")
    g = pd.Series(np.arange(len(idx)), per).groupby(level=0)
    out = [(p, ix.values) for p, ix in g]
    return [(p, ix) for p, ix in out[1:-1] if len(ix) >= 12]


def cal_pos(idx, pick, base=0.0):
    """base everywhere, the opposite on the days `pick` chooses in each month; the unfinished month is blank."""
    pos = pd.Series(base, idx)
    for _, ix in months(idx):
        pos.iloc[pick(ix)] = 1.0 - base
    per = idx.to_period("M")
    return pos.where((per != per[-1]) & (per != per[0]))


def cal(sid, name, r, pos, cost=0.0001):
    return b4.timing_unit(sid, name, r, pos, cost, r.index.year * 12 + r.index.month)


def month_pick(sid, name, r, pick, chosen, cost=0.0001, out=False):
    """Hold (or, with out=True, step aside) on the days `pick` chooses, in the months marked True in `chosen`.
    Luck test: the same number of months, picked at random from the months that could have been chosen."""
    r = r.dropna()
    M = [(p, pick(ix)) for p, ix in months(r.index) if p in chosen]
    if len(M) < 60:
        raise Missing("too few months")
    s0 = M[0][1][0] - 3 if M[0][1][0] >= 3 else 0
    rv, W, ch = r.values[s0:], [w - s0 for _, w in M], np.array([bool(chosen[p]) for p, _ in M])
    base = 1.0 if out else 0.0

    def build(c):
        p = np.full(len(rv), base)
        for w, on in zip(W, c):
            if on:
                p[w] = 1.0 - base
        return p

    pv = build(ch)

    def run(cm=1.0, rng=None):
        p = pv if rng is None else build(rng.permutation(ch))
        return p * rv - cost * cm * np.abs(np.diff(p, prepend=p[:1])), pv.mean() * rv

    def info():
        a = [float(rv[w].sum()) for w, on in zip(W, ch) if on]
        o = [float(rv[w].sum()) for w, on in zip(W, ch) if not on]
        return {"months chosen": f"{int(ch.sum())} of {len(ch)}", "% per window, chosen / other months": f"{np.mean(a) * 100:+.2f} / {np.mean(o) * 100:+.2f}"}

    return dict(id=sid, name=name, kind="edge", ann=252, index=r.index[s0:], run=run, note="", info=info, n_act=int(sum(len(w) for w, on in zip(W, ch) if on)))


def stocks_led(idx):
    """month -> did stocks beat bonds from the prior month-end to 5 trading days before this month's end?"""
    S, T = bars("SPY").c.reindex(idx), bars("TLT").c.reindex(idx)
    per = idx.to_period("M")
    out, last = {}, None
    for p, ix in pd.Series(np.arange(len(idx)), per).groupby(level=0):
        ix = ix.values
        if last is not None and len(ix) >= 12 and p != per[-1] and np.isfinite(S.iloc[last]) and np.isfinite(T.iloc[last]):
            j = ix[-5]
            out[p] = bool(S.iloc[j] / S.iloc[last] > T.iloc[j] / T.iloc[last])
        last = ix[-1]
    return out


def night_day(sid, name, g):
    """Hold the night only. Compared with half the fund held day and night. Luck: a coin toss each day for night or day."""
    G = b5.group(g)
    c = G["cost"]
    N = sb.nz(each(G, b8.RET["on"]).reindex(G["idx"]), f"n9{g}")
    D = sb.nz(each(G, b8.RET["oc"]).reindex(G["idx"]), f"d9{g}")
    ok = (N.notna().all(1) & D.notna().all(1)).values
    Nv, Dv, ix = N.values[ok], D.values[ok], G["idx"][ok]
    if len(ix) < 500:
        raise Missing("too little history")
    half = (0.5 * (Nv + Dv)).mean(1)

    def run(cm=1.0, rng=None):
        leg = Nv if rng is None else np.where((rng.random(len(Nv)) < 0.5)[:, None], Dv, Nv)
        return (leg - 2 * c * cm).mean(1), half

    return dict(id=sid, name=name, kind="edge", ann=252, index=ix, run=run, note="", n_act=len(ix),
                info=lambda: {"night % a year before costs": round(float(Nv.mean() * 25200), 1), "day % a year": round(float(Dv.mean() * 25200), 1)})


def opex_week(idx, after=False):
    fri = idx - pd.to_timedelta(idx.weekday, unit="D") + pd.Timedelta(days=4 - (7 if after else 0))
    return pd.Series((fri.day >= 15) & (fri.day <= 21), idx)


def fed_days(idx):
    f = pd.DatetimeIndex(pd.to_datetime(pd.read_csv(need(os.path.join(DATA, "fomc_dates.csv"), "no Fed calendar"))["date"]))
    s = pd.Series(idx.isin(f.union(f - pd.offsets.BDay(1))), idx)
    return s.where(idx >= f.min() - pd.Timedelta(days=7))


def btc_weekend(idx):
    b = bars("BTCUSDT").c.asfreq("D")
    w = (b.shift(1) / b.shift(3) - 1).reindex(idx)                 # on a Monday: Sunday's close over Friday's
    return fl((w <= -0.01) & (idx.weekday == 0), w)


def btc_flag(f):
    v = f(bars("BTCUSDT"))
    return lambda G: each(G, lambda d: v.reindex(d.index).shift(1))


def wk(days):
    return lambda G: each(G, lambda d: fl((cpos(d) < 0.2) & pd.Series(np.isin(d.index.weekday, days), d.index), d.c).shift(1))


def wc(cond, dep):
    return lambda G: each(G, lambda d: fl((cpos(d) < 0.2) & cond(d), dep(d)).shift(1))


def prior_weak(d, n):
    return (cpos(d) < 0.2).astype(float).shift(1).rolling(n).sum()


def v20(d):
    return d.c.pct_change().rolling(20).std()


def m50(d):
    return d.c.rolling(50).mean()


def f_funding(low):
    def fn(G):
        F, out = b3.fund_panel(), {}
        for s in G["names"]:
            d = G["bars"][s]
            f7 = F[s].rolling(7, min_periods=7).mean()
            med = f7.rolling(365, min_periods=365).median().reindex(d.index)
            f7 = f7.reindex(d.index)
            out[s] = fl((d.c > m50(d)) & ((f7 < med) if low else (f7 >= med)), m50(d), f7, med).shift(1)
        return pd.DataFrame(out)
    return fn


def f_693(G):
    r50 = each(G, lambda d: d.c / d.c.shift(50) - 1)
    best = r50.eq(r50.max(1), axis=0) & (r50 > 0)
    return best.astype(float).where(r50.notna().all(1)).shift(1)


def spy_weak_on(G):
    w = weak()
    return each(G, lambda d: w.reindex(d.index).shift(1))


# sid -> (name, group, positions(G), kind of return: cc close to close, oc open to close)   [judged by batch 8's machinery]
DAILY = {
    672: ("volatility falling fast", "IDX", lambda G: each(G, lambda d: fl(v20(d) < 0.8 * v20(d).shift(10), v20(d).shift(10)).shift(1)), "cc"),
    676: ("junk bonds after a weak stock close", "JUNK", spy_weak_on, "cc"),
    677: ("weak close, 12 industry funds", "IND", lambda G: each(G, b5.r_weak), "cc"),
    678: ("weak close on a Friday", "IDX", wk([4]), "cc"),
    679: ("weak close on a Monday", "IDX", wk([0]), "cc"),
    680: ("weak close, Tuesday to Thursday", "IDX", wk([1, 2, 3]), "cc"),
    681: ("weak close around a Fed decision", "IDX", wc(lambda d: fed_days(d.index) == True, lambda d: fed_days(d.index)), "cc"),  # noqa: E712
    682: ("lone weak close", "IDX", wc(lambda d: prior_weak(d, 10) == 0, lambda d: prior_weak(d, 10)), "cc"),
    683: ("weak closes in a cluster", "IDX", wc(lambda d: prior_weak(d, 5) >= 2, lambda d: prior_weak(d, 5)), "cc"),
    684: ("weak close in option-expiry week", "IDX", wc(lambda d: opex_week(d.index), lambda d: d.c), "cc"),
    685: ("weak close the week after expiry", "IDX", wc(lambda d: opex_week(d.index, True), lambda d: d.c), "cc"),
    686: ("Bitcoin fell over the weekend", "IDX", lambda G: each(G, lambda d: btc_weekend(d.index)), "oc"),
    691: ("uptrend, uncrowded", "COIN", f_funding(True), "cc"),
    692: ("uptrend, crowded", "COIN", f_funding(False), "cc"),
    693: ("the stronger of Bitcoin and Ether", "COIN", f_693, "cc"),
    694: ("uptrend, not stretched", "ALT", lambda G: each(G, lambda d: fl((d.c > m50(d)) & (d.c <= 1.3 * m50(d)), m50(d)).shift(1)), "cc"),
    695: ("uptrend, stretched", "ALT", lambda G: each(G, lambda d: fl(d.c > 1.3 * m50(d), m50(d)).shift(1)), "cc"),
    698: ("Bitcoin near its high", "ALT", btc_flag(lambda b: fl(b.c >= 0.75 * b.c.rolling(365).max(), b.c.rolling(365).max())), "cc"),
    699: ("rising floor", "ALT", btc_flag(lambda b: fl(b.l.rolling(7).min() > b.l.rolling(7).min().shift(7), b.l.rolling(7).min().shift(7))), "cc"),
}
b8.DAILY.update(DAILY)


# ------------------------------------------------------------------ rules on one series
def rebal_flag():
    s, t = bars("SPY").c, bars("TLT").c
    gap = (s / s.shift(5) - 1) - (t / t.shift(5) - 1).reindex(s.index)
    q = gap.rolling(252).quantile(0.9)
    return fl(gap > q, q)


def auction_pos(idx, after):
    a = pd.read_csv(need(os.path.join(b4.D4, "auctions.csv"), "Treasury auctions not downloaded"), parse_dates=["date"])
    pos = pd.Series(0.0 if after else 1.0, idx)
    for dte in sorted(set(a.date)):
        t = int(idx.searchsorted(dte, side="right"))               # first trading day after the auction
        if 3 <= t and t + 5 <= len(idx) and dte >= idx[0]:
            if after:
                pos.iloc[t:t + 5] = 1.0
            else:
                pos.iloc[t - 3:t] = 0.0
    return pos


def everything_sold():
    t = bars("TLT").c.pct_change()
    w = weak().reindex(t.index)
    return fl((w == 1) & (t < 0), w, t).shift(1)


# sid -> (name, returns, positions, cost): conditional rules, luck = positions moved in time
TIMING = {
    667: ("threshold rebalancing, bonds", lambda: (cret("TLT"), rebal_flag().shift(1), 0.0001)),
    668: ("threshold rebalancing, stocks: out", lambda: (cret("SPY"), (1 - rebal_flag()).shift(1), 0.0001)),
    674: ("short-volatility fund after a weak close", lambda: (cret("SVXY"), weak().shift(1), 0.0005)),
    675: ("short-volatility fund after a VIX jump", lambda: (cret("SVXY"), fl(b8.vix_chg() >= 0.10, b8.vix_chg()).shift(1), 0.0005)),
    700: ("the day everything was sold", lambda: (cret("TLT"), everything_sold(), 0.0001)),
}
L4, F3 = (lambda ix: ix[-4:]), (lambda ix: ix[:3])
# sid -> (name, returns, positions): pure calendar windows, luck = the window moved inside the month
CAL = {
    658: ("month-end, Treasury and aggregate bond funds", lambda: (lambda r: (r, cal_pos(r.index, L4)))(mean_ret(["IEF", "AGG"]))),
    659: ("month-end, junk and emerging-market bonds", lambda: (lambda r: (r, cal_pos(r.index, L4)))(mean_ret(["HYG", "EMB"]))),
    660: ("municipal coupons", lambda: (lambda r: (r, cal_pos(r.index, F3)))(cret("MUB"))),
    664: ("bond give-back", lambda: (lambda r: (r, cal_pos(r.index, F3, 1.0)))(cret("TLT"))),
    669: ("dash for cash: out", lambda: (lambda r: (r, cal_pos(r.index, lambda ix: ix[-8:-3], 1.0)))(cret("SPY"))),
    670: ("after the auction", lambda: (lambda r: (r, auction_pos(r.index, True)))(cret("TLT"))),
    671: ("before the auction: out", lambda: (lambda r: (r, auction_pos(r.index, False)))(cret("TLT"))),
    673: ("commodity index roll: out", lambda: (lambda r: (r, cal_pos(r.index, lambda ix: ix[4:9], 1.0)))(cret("DBC"))),
}


def led(shift=0, want=True):
    def f(r):
        t = stocks_led(r.index)
        return {p + shift: (v == want) for p, v in t.items()}
    return f


def by_month(ms):
    return lambda r: {p: p.month in ms for p, _ in months(r.index)}


# sid -> (name, fund, days, chosen months, out?): luck = the same number of months picked at random
MONTH = {
    661: ("bond month-end in refunding months", "TLT", L4, by_month((2, 5, 8, 11)), False),
    662: ("bond month-end in the other months", "TLT", L4, by_month((1, 3, 4, 6, 7, 9, 10, 12)), False),
    663: ("bond quarter-end", "TLT", L4, by_month((3, 6, 9, 12)), False),
    665: ("stocks into month-end when they lagged", "SPY", L4, led(0, False), False),
    666: ("stocks into month-end when they led: out", "SPY", L4, led(0, True), True),
    687: ("stocks after pensions sold", "SPY", F3, led(1, True), False),
}
NIGHT = {651: ("night only, 11 foreign stock funds", "WORLD"), 652: ("night only, 5 Asian funds", "ASIA"), 653: ("night only, 4 European and American funds", "EURAM"),
         654: ("night only, 4 US index funds", "IDX"), 655: ("night only, 9 US sector funds", "SECT"), 656: ("night only, gold and silver", "METAL"),
         657: ("night only, 5 bond funds", "BOND")}


# ------------------------------------------------------------------ coins
def gated9(sid, name, blocks, sub=None):
    """Batch 8's gated picker; with `sub`, monthly picks are held in `sub`-day pieces so the gate is read weekly.
    Luck: random picks (drawn once per original period) and the gate moved in time."""
    cp = b3.coin_panel()
    R, P, btc = cp["Rc"], cp["P"], cp["col"]["BTCUSDT"]
    B = [(a, min(a + (sub or e - s), e), el, top, k) for k, (s, e, el, top) in enumerate(blocks) for a in range(s, e, sub or e - s)]
    gate = np.array([bool(P[s - 1, btc] > np.nanmean(P[max(0, s - 50):s, btc])) for s, _, _, _, _ in B])
    ix = np.concatenate([np.arange(s, e) for s, e, _, _, _ in B])
    nb, gm = len(B), gate.mean()
    if nb < 60:
        raise Missing("too few periods")

    def run(cm=1.0, rng=None):
        g = gate if rng is None else np.roll(gate, int(rng.integers(5, nb - 5)))
        xs, bs, prev, drawn = [], [], set(), {}
        for (s, e, el, top, k), on in zip(B, g):
            H = R[s:e]
            bs.append(gm * np.nan_to_num(np.nanmean(H[:, el], 1)))
            if rng is not None and k not in drawn:
                drawn[k] = rng.choice(el, len(top), replace=False)
            if not on:
                xs.append(np.zeros(e - s))
                prev = set()
                continue
            pk = top if rng is None else drawn[k]
            x = np.nan_to_num(np.nanmean(H[:, pk], 1))
            now = set(int(v) for v in pk)
            x[0] -= 2 * 0.001 * cm * len(now - prev) / len(now)
            prev = now
            xs.append(x)
        return np.concatenate(xs), np.concatenate(bs)

    return dict(id=sid, name=name, kind="edge", ann=365, index=cp["dates"][ix], run=run, note="", n_act=int(gate.sum()),
                info=lambda: {"weeks in": int(gate.sum()), "weeks": nb})


def quiet_scores():
    """Per day and coin (13 large coins): 7-day funding, the same less its 60-day average, futures over spot volume. All known the day before."""
    cp, F, Q = b3.coin_panel(), b3.fund_panel(), b4.coin_q()
    A = b4.ALTS
    cols = np.array([cp["col"].get(s, -1) for s in A])
    f = F.reindex(columns=A)
    a7 = f.rolling(7, min_periods=7).mean().shift(1).reindex(cp["dates"])
    a60 = f.rolling(60, min_periods=60).mean().shift(1).reindex(cp["dates"])
    d = pd.read_csv(need(os.path.join(b4.D4, "perp_vol.csv"), "futures volume not downloaded"), parse_dates=["date"])
    V = d.pivot_table(index="date", columns="sym", values="qv", aggfunc="last").reindex(index=cp["dates"], columns=A)
    ok0 = cols >= 0
    spot = pd.DataFrame(Q[:, cols[ok0]], cp["dates"], np.array(A)[ok0]).reindex(columns=A)
    ratio = (V.rolling(7, min_periods=7).sum() / spot.rolling(7, min_periods=7).sum().replace(0, np.nan)).shift(1)
    return cp, cols, a7, a7 - a60, ratio


def weekly_blocks(cp, cols, score):
    S, blocks = np.asarray(score, float), []
    for a in np.flatnonzero(cp["dates"].weekday == 0):
        if a < 1 or a + 7 > cp["T"]:
            continue
        ok = np.flatnonzero(np.isfinite(S[a]) & (cols >= 0))
        ok = ok[np.isfinite(cp["P"][a - 1, cols[ok]])]
        if len(ok) >= 6:
            blocks.append((a, a + 7, cols[ok], cols[ok[np.argsort(S[a, ok], kind="stable")[:3]]]))
    return blocks


def sig_696():
    cp, cols, _, fall, _ = quiet_scores()
    return b4.fpicker(696, "funding falling", cp["Rc"], cp["dates"], weekly_blocks(cp, cols, fall), 0.001, ann=365)


def sig_697():
    cp, cols, a7, _, ratio = quiet_scores()
    both = (a7.rank(axis=1) + ratio.rank(axis=1)).where(a7.notna() & ratio.notna())
    return gated9(697, "both quiet measures with the trend gate", weekly_blocks(cp, cols, both))


def crash_mkt(with_btc):
    def fn(G):
        b6h = b7.chg(G["views"][G["names"].index("BTCUSDT")], 6)
        return pd.DataFrame({i: b7.nxt(fl((b7.chg(v, 6) <= -0.06) & ((b6h <= -0.03) if with_btc else (b6h > -0.03)), b7.chg(v, 6), b6h), 6)
                             for i, v in enumerate(G["views"])}).values
    return fn


b7.SPECS[689] = ("crash bounce, Bitcoin crashed too", "CH8", crash_mkt(True), {})
b7.SPECS[690] = ("crash bounce, the coin fell alone", "CH8", crash_mkt(False), {})


def sig_690():
    s = b7.gsig(690)
    s["n_act"] = int(s["n_act"] * 8 / 7)                           # Bitcoin cannot fall alone: the count is per coin over the other 7
    return s


OTHER = {688: lambda: gated9(688, "old coins with the trend gate", b8._blocks(b3, "sig_137", "tpicker"), sub=7), 689: lambda: b7.gsig(689), 690: sig_690,
         696: sig_696, 697: sig_697}
NAMES = {**{i: v[0] for i, v in DAILY.items()}, **{i: v[0] for i, v in TIMING.items()}, **{i: v[0] for i, v in CAL.items()},
         **{i: v[0] for i, v in MONTH.items()}, **{i: v[0] for i, v in NIGHT.items()}, 688: "old coins with the trend gate",
         689: "crash bounce, Bitcoin crashed too", 690: "crash bounce, the coin fell alone", 696: "funding falling", 697: "both quiet measures with the trend gate"}
assert sorted(NAMES) == list(range(651, 701)), sorted(set(range(651, 701)) ^ set(NAMES))
FAMS = ("night against day", "forced and scheduled flows", "the fear premium in new places", "coin structure")
FAMILY = {**{i: FAMS[0] for i in range(651, 658)}, **{i: FAMS[1] for i in list(range(658, 674)) + [687]},
          **{i: FAMS[2] for i in list(range(674, 687)) + [700]}, **{i: FAMS[3] for i in range(688, 700)}}
assert sorted(FAMILY) == list(range(651, 701))


def make(sid):
    if sid in DAILY:
        return b8.gd(sid)
    if sid in TIMING:
        r, pos, cost = TIMING[sid][1]()
        return sb.timing(sid, NAMES[sid], r, pos, cost)
    if sid in CAL:
        r, pos = CAL[sid][1]()
        return cal(sid, NAMES[sid], r, pos)
    if sid in MONTH:
        _, sym, pick, chosen, out = MONTH[sid]
        r = cret(sym)
        return month_pick(sid, NAMES[sid], r, pick, chosen(r), out=out)
    if sid in NIGHT:
        return night_day(sid, *NIGHT[sid])
    return OTHER[sid]()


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


def report():
    res = b8.load_dir(out_dir())
    ran = [r for r in res if "missing" not in r]
    left = sorted(set(NAMES) - {r["id"] for r in res})
    older = [] if sb.NOISE else [r for d in ["signal_bench"] + [f"signal_bench{k}" for k in range(2, 9)]
                                 for r in b8.load_dir(os.path.join(ROOT, "out", d)) if "missing" not in r]
    print(f"\n  SIGNAL BENCH, BATCH 9 {'-- FAKE PRICES (nothing should be kept)' if sb.NOISE else '-- real data'}: {len(ran)} signals judged"
          + (f", {len(left)} not yet run ({', '.join('#%d' % i for i in left)})" if left else ""))
    if not ran:
        return
    pool = ran + older
    ok_all = sb.bh_pass([r["p"] for r in pool])
    keeps = []
    for fam in FAMS:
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
          f"\n  KEEP = passes a {sb.FDR:.0%} false-discovery cut across all {len(pool)} signals judged in batches 1-9, score > 0 in both halves and at double costs,"
          f" own return positive at double costs, 100+ active periods.")
    print(f"  VERDICT, BATCH 9: {('KEEP ' + ', '.join('#%d' % i for i in sorted(keeps))) if keeps else 'nothing kept'}")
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


def _same(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return int(((np.isnan(a) != np.isnan(b)) | (np.abs(np.nan_to_num(a) - np.nan_to_num(b)) > 1e-9)).sum())


def check(only=()):
    """Conditional daily rules: drop the last 300 days of every price file and the positions before that must not
    change (the last 25 days of the shortened series are not compared). The two hourly rules use batch 7's scramble test."""
    bad, n = 0, 0
    for sid in sorted(set(DAILY) | set(TIMING)):
        if only and sid not in only:
            continue
        try:
            b5.CUT = 0
            P1 = b8.panel(sid)[1] if sid in DAILY else TIMING[sid][1]()[1]
            b5.CUT = 300
            P2 = b8.panel(sid)[1] if sid in DAILY else TIMING[sid][1]()[1]
        finally:
            b5.CUT = 0
        P2 = P2.iloc[:-25]
        P2 = P2[P2.index <= P1.index[-1]]
        diff = _same(P1.reindex(P2.index).values, P2.values)
        n += 1
        bad += diff > 0
        if diff:
            print(f"  #{sid} {NAMES[sid]}: {diff} POSITIONS CHANGE -> USES LATER DATA", flush=True)
    print(f"  CHECK ({n} conditional daily rules) " + ("OK: none uses later data" if not bad else f"FAILED for {bad} signal(s)"))
    b7.check({i for i in (689, 690) if not only or i in only})


def smoke():
    ok = True
    idx = pd.bdate_range("2024-01-01", "2024-04-30")
    p = cal_pos(idx, L4)
    good = p["2024-02-26":"2024-02-29"].eq(1).all() and p["2024-02-23"] == 0 and p["2024-04-01":].isna().all() and p["2024-01-02":"2024-01-31"].isna().all()
    q = cal_pos(idx, lambda ix: ix[-8:-3], 1.0)
    good &= q["2024-03-20":"2024-03-26"].eq(0).all() and q["2024-03-19"] == 1 and q["2024-03-27"] == 1
    r5 = cal_pos(idx, lambda ix: ix[4:9], 1.0)
    good &= r5["2024-03-07":"2024-03-13"].eq(0).all() and r5["2024-03-06"] == 1 and r5["2024-03-14"] == 1
    ok &= bool(good)
    print(f"  calendar windows land on the right days (last 4, 8th- to 4th-last, business days 5-9); unfinished months are blank -> {'ok' if good else 'BAD'}")
    w = opex_week(pd.bdate_range("2024-01-08", "2024-02-02"))
    a = opex_week(pd.bdate_range("2024-01-08", "2024-02-02"), True)
    good = w["2024-01-15":"2024-01-19"].all() and not w["2024-01-12"] and not w["2024-01-22"] and a["2024-01-22":"2024-01-26"].all() and not a["2024-01-19"] and not a["2024-01-29"]
    ok &= bool(good)
    print(f"  option-expiry week is the week of the third Friday; the week after follows it -> {'ok' if good else 'BAD'}")
    g = np.random.default_rng(5)
    idx = pd.bdate_range("2010-01-01", periods=3000)
    r = pd.Series(g.normal(0, 0.01, 3000), idx)
    ms = months(idx)
    ch = {pp: (k % 3 == 0) for k, (pp, _) in enumerate(ms)}
    for pp, ix in ms:
        if ch[pp]:
            r.iloc[ix[-4:]] += 0.004
    s = month_pick(1, "t", r, L4, ch)
    x, b = s["run"]()
    T = sb.score("edge", x, b, 252)
    nul = [sb.score("edge", *s["run"](1.0, g), 252) for _ in range(200)]
    held = lambda v: int((np.abs(v) > 0.00011).sum())  # noqa: E731
    good = T > np.percentile(nul, 99) and s["n_act"] == 4 * sum(ch.values()) and abs(np.mean([held(s["run"](1.0, g)[0]) for _ in range(5)]) - held(x)) < 40
    so = month_pick(2, "t", -r, L4, ch, out=True)
    xo, bo = so["run"]()
    good &= sb.score("edge", xo, bo, 252) > 0 and len(xo) - held(xo) >= 4 * sum(ch.values()) - 8
    ok &= bool(good)
    print(f"  chosen-months rule: a planted month-end gain in a third of months is found (score {T:+.2f}, broken versions' 99th pct {np.percentile(nul, 99):+.2f}); 'out' works -> {'ok' if good else 'BAD'}")
    b5.GROUPS["_T"] = (["_a", "_b"], 0.0001, "2010-01-01")
    for k, nm in enumerate(["_a", "_b"]):
        nt, dy = 1 + g.normal(0.0006, 0.004, 3000), 1 + g.normal(0, 0.005, 3000)     # the night earns 0.06% a day, the day nothing
        c = 100 * np.cumprod(nt * dy)
        o = c / dy
        b5._B[(nm, 0)] = pd.DataFrame({"o": o, "h": np.maximum(o, c), "l": np.minimum(o, c), "c": c}, idx)
    s = night_day(3, "t", "_T")
    x, b = s["run"]()
    T = sb.score("edge", x, b, 252)
    nul = [sb.score("edge", *s["run"](1.0, g), 252) for _ in range(200)]
    good = T > np.percentile(nul, 99) and np.median(nul) < 0 and abs(s["info"]()["night % a year before costs"] - 15) < 6
    ok &= bool(good)
    print(f"  night against day: a planted night gain is found (score {T:+.2f}, broken versions' median {np.median(nul):+.2f}) -> {'ok' if good else 'BAD'}")
    bi = pd.date_range("2024-01-01", "2024-01-31")
    b5._B[("BTCUSDT", 0)], keep = pd.DataFrame({"o": 1.0, "h": 1.0, "l": 1.0, "c": np.where(bi >= "2024-01-14", 97.0, 100.0)}, bi), b5._B.get(("BTCUSDT", 0))
    f = btc_weekend(pd.bdate_range("2024-01-08", "2024-01-26"))
    good = f["2024-01-15"] == 1 and f.drop(pd.Timestamp("2024-01-15")).eq(0).all()          # fell on Sunday the 14th: only Monday the 15th is marked
    if keep is None:
        del b5._B[("BTCUSDT", 0)]
    else:
        b5._B[("BTCUSDT", 0)] = keep
    ok &= bool(good)
    print(f"  the weekend flag marks only the Monday after Bitcoin fell from Friday's close to Sunday's -> {'ok' if good else 'BAD'}")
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
