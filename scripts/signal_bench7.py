"""
signal_bench7.py -- BATCH 7 of the signal scorecard: 100 INTRADAY signals (501-600), meant as building
blocks for a strategy that trades about 10 times a week: 55 on 30-minute bars of US index funds, 45 on
hourly bars of coins. Brings the total judged to 500.

PRE-REGISTERED 2026-11-17 (Blake, 12:14 ET: "100 more signals for a total of 500 that can be used as
indicators in a strategy that is higher frequency, say 10 trades a week; test those"). Every rule, cost,
luck test and the pass rule below was fixed before any real-data run. No tuning.

DATA
  IDX30  SPY QQQ IWM DIA, 30-minute bars of the regular session (13 bars, 9:30-16:00 New York), 2016-2026,
         from Alpaca (keys are passed on the command line for --fetch and are not stored). Each day is 14
         slots: the overnight gap (yesterday's close to today's open) and the 13 bars. 1 bp a side.
         TLT (long bonds) is loaded only as an input to two signals.
  CH     Bitcoin and Ether, hourly bars (Binance, UTC), 2017-2026, 5 bp a side.
  CH8    8 large coins (BTC ETH BNB XRP ADA LTC SOL DOGE), hourly, 2021-2026, 10 bp a side.

SCORECARD (as batches 1-6, with a luck test that suits intraday rules)
  score T = Sharpe of (signal - the same things held all the time at the signal's average size).
  Luck p = share of 2,000 broken versions scoring at least as well. A broken version is the same
  positions moved by a random whole number of days (weeks for the two weekend rules), so it keeps the
  rule's hours of the day and breaks only WHICH days it is on. That tests the condition, not the clock.
  Pure time-of-day rules (531-535, 581-583) have no condition; for them the positions are rotated to
  other hours inside each day.
  KEEP = p passes a 10% false-discovery cut across EVERY signal judged in batches 1-7 (500); T > 0 in
  both halves and at double costs; own return positive at double costs; 100+ trades per member.
  Every result also prints trades a week per fund or coin and the average net return per trade.
  --check proves no rule uses later data: all prices after a random moment are scrambled and every
  position up to that moment must stay the same.

KNOWN IN ADVANCE: stocks bounce the day after a weak day (501-508 ask WHEN in the next day that bounce
arrives); coins held only in an uptrend have half the worst drop (566-575 ask whether that works on an
hourly clock). CLOSED in the ledger and not repeated: the S&P intraday trend (first half hour -> last
half hour, and range bands), opening gaps (the open-gap family, 0 for 3), the liquidation bounce (#287),
hour-of-day rules #39 / #46 / #66, Asia leads the day (#286), strong close -> overnight (#126).

SIGNALS -- US index funds, 30-minute bars ("weak" = close position under 0.2 of the day's range so far)
 When does the dip bounce arrive?
  501 weak at 15:30 -> the last half hour       502 weak close -> overnight only
  503 weak close -> next day's first hour       504 weak close -> next day 10:30 to the close
  505 three down days -> overnight              506 three down days -> next day, open to close
  507 weak close -> overnight and first hour    508 down day -> overnight
 Intraday dips
  509 down 1%+ on the day at noon -> noon to the close      510 down 1%+ at 14:00 -> to the close
  511 down 1%+ at 15:00 -> the last hour        512 first hour down 0.5%+ -> rest of the day
  513 gap down 0.5%+ and first bar down -> 10:00 to the close
  514 gap down 0.5%+ and first bar up -> 10:00 to the close
  515 a bar falls 0.4%+ -> next 2 bars          516 three falling bars -> next bar
  517 RSI(6) of 30-minute closes under 15 -> next 2 bars
  518 under the lower band of 20 bars -> next 2 bars
  519 0.5%+ under the day's volume-weighted average price at 14:00 -> to the close
  520 day's low made in the 15:00 bar -> last half hour and overnight
  521 morning reversal (day's low in the first hour, above the open at noon) -> noon to the close
  522 afternoon washout (range by 14:00 over 1.5x a normal full day, price in its bottom quarter) -> to the close
 Intraday strength
  523 first hour up 0.5%+ -> rest of the day    524 0.3%+ above the day's average price at 14:00 -> to the close
  525 day's high made in the 15:00 bar -> the last half hour
  526 three rising bars -> next bar             527 gap up 0.5%+ -> the first hour
  528 up 1%+ at noon -> noon to the close       529 afternoon thrust (as 522, price in the top quarter)
  530 a bar rises 0.4%+ -> next 2 bars
 Time of day (no condition)
  531 first half hour    532 12:00-13:00    533 last hour    534 last half hour    535 10:00-11:00
 Overnight
  536 up day -> overnight                       537 strong close -> next day's first hour
  538 last bar up 0.3%+ -> overnight            539 last bar down 0.3%+ -> overnight
  540 close above the day's average price on a down day -> overnight
  541 close under the day's average price on an up day -> overnight
 Volume (against the same half hour's 20-day average)
  542 heavy first bar (1.5x) that falls -> rest of the day   543 heavy first bar that rises -> rest of the day
  544 heavy last bar on a down day -> overnight
  545 a bar with 2x volume that falls -> next 2 bars         546 a bar with 2x volume that rises -> next 2 bars
  547 quiet morning (volume to noon under 70% of normal) -> noon to the close
 Range
  548 quiet first hour (range under half its 20-day average) -> rest of the day
  549 wild first hour (over 1.5x), price in its upper half at 10:30 -> rest of the day
  550 wild first hour, price in its lower half -> rest of the day
  551 yesterday was the narrowest day of 7 -> today, open to close
 Across funds
  552 the weakest of the four funds at noon -> noon to the close
  553 the strongest of the four at noon -> noon to the close
  554 bonds up and the fund down at noon -> noon to the close
  555 bonds down and the fund down at noon -> noon to the close
SIGNALS -- coins, hourly bars (CH unless stated; "taker-buy share" = share of volume bought at the ask)
 Dips
  556 down 4%+ over 6 hours -> next 6 hours     557 RSI(14) under 25, out above 50
  558 under the lower band of 20 hours -> next 4 hours
  559 24-hour return in the bottom tenth of the past 30 days -> next 12 hours
  560 72-hour low -> next 6 hours               561 3%+ under the 24-hour average price -> next 6 hours
  562 three falling hours -> next hour
  563 capitulation hour (3x volume, falling, taker-buy share under 45%) -> next 4 hours
  564 sellers in control (6-hour taker-buy share under 46%) -> next 6 hours
  565 an hour down 1.5%+ while above the 200-hour average -> next 4 hours
 Trend (held while true)
  566 above the 50-hour average    567 above the 200-hour average    568 20-hour average above the 100-hour
  569 above 24 hours ago           570 above 72 hours ago            571 above 168 hours ago
  572 hourly MACD above its signal line                              573 above the 24-hour average price
  574 Kaufman adaptive average rising      575 above both the 50-day (1,200-hour) and the 50-hour average
 Bursts
  576 an hour up 2%+ -> next 3 hours            577 up 3%+ over 6 hours -> next 6 hours
  578 buyers in control (6-hour taker-buy share over 54%) -> next 6 hours
  579 an hour with 3x volume that rises -> next 3 hours
  580 24-hour return in the top tenth of the past 30 days -> next 12 hours
 Sessions (UTC: Asia 0-7, Europe 8-12, US 13-20)
  581 US hours only    582 Asian hours only    583 European hours only   (time of day, no condition)
  584 US session up -> the next Asian session   585 Asian session down -> the European session
  586 European session up -> the US session
  587 weekend up -> Monday                      588 weekend down -> Monday
 Trend and dip together
  589 above the 50-day average and RSI(14) under 30 -> next 24 hours
  590 under the 50-day average and RSI(14) under 30 -> next 24 hours
  591 above the 50-day average and down 3%+ over 24 hours -> next 24 hours
  592 the stronger of Bitcoin and Ether over the last 24 hours, re-picked at 00:00 UTC
 Eight coins (CH8)
  593 the weakest of 8 over the last 24 hours, re-picked at 00:00 UTC
  594 the two strongest of 8 over the last 24 hours
  595 above the 200-hour average               596 down 6%+ over 6 hours -> next 6 hours
  597 each coin only while Bitcoin is above its 200-hour average
  598 buyers in control -> next 6 hours        599 above 168 hours ago
  600 RSI(14) under 25, out above 50

USAGE
  ALPACA_API_KEY=... ALPACA_SECRET_KEY=... python3.10 scripts/signal_bench7.py --fetch
  python3.10 scripts/signal_bench7.py --smoke | --status | --check | --run [--noise] | --report [--noise]
"""
import argparse
import json
import os
import sys
import time
import types

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "archive"))
import signal_bench as sb  # noqa: E402
from signal_bench5 import fl, latch, r_macd, rsi  # noqa: E402
from signal_bench6 import kama_up  # noqa: E402

ROOT, DATA, Missing, need = sb.ROOT, sb.DATA, sb.Missing, sb.need
D7 = os.path.join(DATA, "signal_bench7")
K_NULL = 2000
FUNDS = ["SPY", "QQQ", "IWM", "DIA"]
CH = ["BTCUSDT", "ETHUSDT"]
CH8 = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "XRPUSDT", "ADAUSDT", "LTCUSDT", "SOLUSDT", "DOGEUSDT"]
BARS = [f"{h:02d}:{m:02d}" for h in range(9, 16) for m in (0, 30)][1:]            # 09:30 ... 15:30 (13 bars)


def out_dir():
    d = os.path.join(ROOT, "out", "signal_bench7_noise" if sb.NOISE else "signal_bench7")
    os.makedirs(d, exist_ok=True)
    return d


def fetch(budget):
    """30-minute bars from Alpaca. Keys come from the environment and are never written anywhere."""
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
    if not os.environ.get("ALPACA_API_KEY"):
        sys.exit("  set ALPACA_API_KEY and ALPACA_SECRET_KEY on the command line for --fetch")
    cl = StockHistoricalDataClient(os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"])
    os.makedirs(D7, exist_ok=True)
    t0, todo = time.time(), 0
    for s in FUNDS + ["TLT"]:
        for y in range(2016, 2027):
            p = os.path.join(D7, f"m30_{s}_{y}.csv")
            if not os.path.exists(p) and time.time() - t0 < budget:
                r = cl.get_stock_bars(StockBarsRequest(symbol_or_symbols=s, timeframe=TimeFrame(30, TimeFrameUnit.Minute), adjustment="all",
                                                       start=pd.Timestamp(f"{y}-01-01", tz="America/New_York"),
                                                       end=min(pd.Timestamp(f"{y + 1}-01-01", tz="America/New_York"), pd.Timestamp("2026-11-14", tz="America/New_York")))).df
                r = r.reset_index()
                t = r.timestamp.dt.tz_convert("America/New_York")
                r = r.assign(date=t.dt.strftime("%Y-%m-%d"), bar=t.dt.strftime("%H:%M"))
                r[r.bar.isin(BARS)][["date", "bar", "open", "high", "low", "close", "volume", "vwap"]].to_csv(p, index=False)
                print(f"  {s} {y}: {int(r.bar.isin(BARS).sum())} bars", flush=True)
            todo += not os.path.exists(p)
    print("  fetch complete" if not todo else f"  {todo} file(s) still missing: rerun --fetch")


# ------------------------------------------------------------------ raw data
_RAW = {}


def raw_m30():
    """{fund: {o,h,l,c,v,vw: days x 13 bars}}, on the days every fund (and TLT) opened."""
    if "m30" in _RAW:
        return _RAW["m30"]
    fr = {}
    for s in FUNDS + ["TLT"]:
        fs = [os.path.join(D7, f"m30_{s}_{y}.csv") for y in range(2016, 2027)]
        if not all(os.path.exists(f) for f in fs):
            raise Missing(f"30-minute bars for {s} not downloaded (--fetch)")
        fr[s] = pd.concat([pd.read_csv(f) for f in fs]).drop_duplicates(["date", "bar"])
    days = None
    for s, d in fr.items():
        ok = set(d[d.bar == "09:30"].date)
        days = ok if days is None else days & ok
    days = sorted(days)
    di, bi = {d: i for i, d in enumerate(days)}, {b: i for i, b in enumerate(BARS)}
    out = {"days": pd.to_datetime(days)}
    for s, d in fr.items():
        d = d[d.date.isin(di)]
        r, c = d.date.map(di).values, d.bar.map(bi).values
        A = {}
        for k, col in (("o", "open"), ("h", "high"), ("l", "low"), ("c", "close"), ("v", "volume"), ("vw", "vwap")):
            a = np.full((len(days), 13), np.nan)
            a[r, c] = d[col].values
            A[k] = a
        out[s] = A
    _RAW["m30"] = out
    return out


def raw_h1(names):
    key = "h1" + str(len(names))
    if key in _RAW:
        return _RAW[key]
    S = {}
    for s in names:
        parts = []
        for dd in ("binance_1h_early", "binance_1h"):
            f = os.path.join(DATA, dd, s + ".npz")
            if os.path.exists(f):
                a = np.load(f)
                parts.append(pd.DataFrame({k: a[k].astype(float) for k in ("c", "qv", "tb")}, a["h"].astype(np.int64)))
        if not parts:
            raise Missing(f"no hourly file for {s}")
        d = pd.concat(parts)
        S[s] = d[~d.index.duplicated(keep="last")].sort_index()
    h0 = max(int(d.index[0]) for d in S.values())
    h0 += (-h0) % 168 + 96                                # first Monday 00:00 UTC on or after the common start
    h1 = min(int(d.index[-1]) for d in S.values())
    h1 -= (h1 + 1 - h0) % 168                             # whole weeks
    hh = np.arange(h0, h1 + 1)
    out = {"h": hh}
    for s, d in S.items():
        d = d.reindex(hh)
        out[s] = {"c": d.c.ffill().values, "qv": d.qv.fillna(0).values, "tb": d.tb.fillna(0).values}
    _RAW[key] = out
    return out


# ------------------------------------------------------------------ views
def view(A):
    """Everything a 30-minute rule may look at, as days x 13 arrays 'so far' at the end of each bar."""
    v = types.SimpleNamespace(**A)
    v.D = len(A["c"])
    v.cf = pd.DataFrame(A["c"]).ffill(axis=1).values
    v.pc = np.r_[np.nan, v.cf[:-1, 12]]
    v.gap = A["o"][:, 0] / v.pc - 1
    v.hi, v.lo = np.fmax.accumulate(A["h"], axis=1), np.fmin.accumulate(A["l"], axis=1)
    v.ret = v.cf / v.pc[:, None] - 1
    with np.errstate(invalid="ignore", divide="ignore"):
        v.cp = np.where(v.hi > v.lo, (v.cf - v.lo) / (v.hi - v.lo), 0.5)
        vv, pv = np.nan_to_num(A["v"]), np.nan_to_num(A["vw"] * A["v"])
        v.cumv = np.cumsum(vv, 1)
        v.vwap = np.cumsum(pv, 1) / np.maximum(v.cumv, 1e-9)
        v.br = np.c_[v.cf[:, 0] / A["o"][:, 0] - 1, v.cf[:, 1:] / v.cf[:, :-1] - 1]
        v.br[np.isnan(A["c"])] = np.nan
        v.rng = (v.hi - v.lo) / v.pc[:, None]
    v.dret = v.ret[:, 12]
    return v


def prev(x, n=1):
    x = np.asarray(x, float)
    return np.concatenate([np.full((n,) + x.shape[1:], np.nan), x[:-n]])


def davg(x, n=20):
    """Average over the previous n days (today excluded)."""
    return pd.DataFrame(np.asarray(x, float)).rolling(n).mean().shift(1).values.reshape(np.shape(x))


def hold(v, flag, a, b):
    """flag (one value a day, known before slot a) -> held during slots a..b-1 of that day."""
    P = np.zeros((v.D, 14))
    P[:, a:b] = np.nan_to_num(np.asarray(flag, float))[:, None]
    return P


def after(v, flag, n):
    """flag per bar (known at the bar's end) -> held for the next n bars of the same day."""
    P = np.zeros((v.D, 14))
    f = np.nan_to_num(np.asarray(flag, float))
    for j in range(1, n + 1):
        P[:, 1 + j:] = np.maximum(P[:, 1 + j:], f[:, :13 - j])
    return P


def flat(v, f):
    """A function of the continuous series of 30-minute closes -> days x 13."""
    return np.asarray(f(pd.Series(v.cf.ravel())), float).reshape(v.D, 13)


def weak(v):
    return v.cp[:, 12] < 0.2


def down3(v):
    d = v.dret < 0
    return d & (prev(v.dret) < 0) & (prev(v.dret, 2) < 0)


def lower_band(c):
    return c < c.rolling(20).mean() - 2 * c.rolling(20).std()


def M(f):
    """A per-fund rule -> the group rule."""
    return lambda G: np.stack([f(v) for v in G["views"]], axis=2)


def clock(a, b):
    return M(lambda v: hold(v, np.ones(v.D), a, b))


def x_rank(pick):
    def f(G):
        r = np.stack([v.ret[:, 4] for v in G["views"]], axis=1)
        sel = pick(r)
        return np.stack([hold(v, sel[:, j], 6, 14) for j, v in enumerate(G["views"])], axis=2)
    return f


def x_bond(up):
    def f(G):
        t = G["tlt"].ret[:, 4]
        return np.stack([hold(v, ((t > 0) if up else (t < 0)) & (v.ret[:, 4] < 0), 6, 14) for v in G["views"]], axis=2)
    return f


def fh_ret(v):
    return v.cf[:, 1] / v.o[:, 0] - 1


def wild(v):
    return v.rng[:, 1] > 1.5 * davg(v.rng[:, 1])


FUND_SPECS = {
    501: ("weak at 15:30 -> last half hour", M(lambda v: hold(v, v.cp[:, 11] < 0.2, 13, 14)), {}),
    502: ("weak close -> overnight", M(lambda v: hold(v, prev(weak(v)), 0, 1)), {}),
    503: ("weak close -> next first hour", M(lambda v: hold(v, prev(weak(v)), 1, 3)), {}),
    504: ("weak close -> next day after 10:30", M(lambda v: hold(v, prev(weak(v)), 3, 14)), {}),
    505: ("three down days -> overnight", M(lambda v: hold(v, prev(down3(v)), 0, 1)), {}),
    506: ("three down days -> next open to close", M(lambda v: hold(v, prev(down3(v)), 1, 14)), {}),
    507: ("weak close -> overnight + first hour", M(lambda v: hold(v, prev(weak(v)), 0, 3)), {}),
    508: ("down day -> overnight", M(lambda v: hold(v, prev(v.dret < 0), 0, 1)), {}),
    509: ("down 1% at noon -> to the close", M(lambda v: hold(v, v.ret[:, 4] <= -0.01, 6, 14)), {}),
    510: ("down 1% at 14:00 -> to the close", M(lambda v: hold(v, v.ret[:, 8] <= -0.01, 10, 14)), {}),
    511: ("down 1% at 15:00 -> last hour", M(lambda v: hold(v, v.ret[:, 10] <= -0.01, 12, 14)), {}),
    512: ("first hour down 0.5% -> rest of day", M(lambda v: hold(v, fh_ret(v) <= -0.005, 3, 14)), {}),
    513: ("gap down, first bar down -> rest", M(lambda v: hold(v, (v.gap <= -0.005) & (v.br[:, 0] < 0), 2, 14)), {}),
    514: ("gap down, first bar up -> rest", M(lambda v: hold(v, (v.gap <= -0.005) & (v.br[:, 0] > 0), 2, 14)), {}),
    515: ("a bar falls 0.4% -> next 2 bars", M(lambda v: after(v, v.br <= -0.004, 2)), {}),
    516: ("three falling bars -> next bar", M(lambda v: after(v, (v.br < 0) & (np.c_[np.zeros((v.D, 1)), v.br[:, :-1]] < 0)
                                                           & (np.c_[np.zeros((v.D, 2)), v.br[:, :-2]] < 0), 1)), {}),
    517: ("30-minute RSI(6) under 15 -> next 2 bars", M(lambda v: after(v, flat(v, lambda c: rsi(c, 6)) < 15, 2)), {}),
    518: ("under the 30-minute lower band -> next 2", M(lambda v: after(v, flat(v, lower_band), 2)), {}),
    519: ("0.5% under average price at 14:00", M(lambda v: hold(v, v.cf[:, 8] / v.vwap[:, 8] - 1 <= -0.005, 10, 14)), {}),
    520: ("day's low in the 15:00 bar -> to next open", M(lambda v: hold(v, v.l[:, 11] <= v.lo[:, 11], 13, 14) + hold(v, prev(v.l[:, 11] <= v.lo[:, 11]), 0, 1)), {}),
    521: ("morning reversal -> noon to close", M(lambda v: hold(v, (v.lo[:, 1] <= v.lo[:, 4]) & (v.cf[:, 4] > v.o[:, 0]), 6, 14)), {}),
    522: ("afternoon washout -> to the close", M(lambda v: hold(v, (v.rng[:, 8] > 1.5 * davg(v.rng[:, 12])) & (v.cp[:, 8] < 0.25), 10, 14)), {}),
    523: ("first hour up 0.5% -> rest of day", M(lambda v: hold(v, fh_ret(v) >= 0.005, 3, 14)), {}),
    524: ("0.3% above average price at 14:00", M(lambda v: hold(v, v.cf[:, 8] / v.vwap[:, 8] - 1 >= 0.003, 10, 14)), {}),
    525: ("day's high in the 15:00 bar -> last half hour", M(lambda v: hold(v, v.h[:, 11] >= v.hi[:, 11], 13, 14)), {}),
    526: ("three rising bars -> next bar", M(lambda v: after(v, (v.br > 0) & (np.c_[np.zeros((v.D, 1)), v.br[:, :-1]] > 0)
                                                          & (np.c_[np.zeros((v.D, 2)), v.br[:, :-2]] > 0), 1)), {}),
    527: ("gap up 0.5% -> first hour", M(lambda v: hold(v, v.gap >= 0.005, 1, 3)), {}),
    528: ("up 1% at noon -> to the close", M(lambda v: hold(v, v.ret[:, 4] >= 0.01, 6, 14)), {}),
    529: ("afternoon thrust -> to the close", M(lambda v: hold(v, (v.rng[:, 8] > 1.5 * davg(v.rng[:, 12])) & (v.cp[:, 8] > 0.75), 10, 14)), {}),
    530: ("a bar rises 0.4% -> next 2 bars", M(lambda v: after(v, v.br >= 0.004, 2)), {}),
    531: ("first half hour", clock(1, 2), {"null": "clock"}), 532: ("12:00-13:00", clock(6, 8), {"null": "clock"}),
    533: ("last hour", clock(12, 14), {"null": "clock"}), 534: ("last half hour", clock(13, 14), {"null": "clock"}),
    535: ("10:00-11:00", clock(2, 4), {"null": "clock"}),
    536: ("up day -> overnight", M(lambda v: hold(v, prev(v.dret > 0), 0, 1)), {}),
    537: ("strong close -> next first hour", M(lambda v: hold(v, prev(v.cp[:, 12] > 0.8), 1, 3)), {}),
    538: ("last bar up 0.3% -> overnight", M(lambda v: hold(v, prev(v.br[:, 12] >= 0.003), 0, 1)), {}),
    539: ("last bar down 0.3% -> overnight", M(lambda v: hold(v, prev(v.br[:, 12] <= -0.003), 0, 1)), {}),
    540: ("above average price, down day -> overnight", M(lambda v: hold(v, prev((v.cf[:, 12] > v.vwap[:, 12]) & (v.dret < 0)), 0, 1)), {}),
    541: ("under average price, up day -> overnight", M(lambda v: hold(v, prev((v.cf[:, 12] < v.vwap[:, 12]) & (v.dret > 0)), 0, 1)), {}),
    542: ("heavy first bar that falls -> rest", M(lambda v: hold(v, (v.v[:, 0] >= 1.5 * davg(v.v[:, 0])) & (v.br[:, 0] < 0), 2, 14)), {}),
    543: ("heavy first bar that rises -> rest", M(lambda v: hold(v, (v.v[:, 0] >= 1.5 * davg(v.v[:, 0])) & (v.br[:, 0] > 0), 2, 14)), {}),
    544: ("heavy last bar, down day -> overnight", M(lambda v: hold(v, prev((v.v[:, 12] >= 1.5 * davg(v.v[:, 12])) & (v.dret < 0)), 0, 1)), {}),
    545: ("2x-volume bar that falls -> next 2", M(lambda v: after(v, (v.v >= 2 * davg(v.v)) & (v.br < 0), 2)), {}),
    546: ("2x-volume bar that rises -> next 2", M(lambda v: after(v, (v.v >= 2 * davg(v.v)) & (v.br > 0), 2)), {}),
    547: ("quiet morning -> noon to close", M(lambda v: hold(v, v.cumv[:, 4] < 0.7 * davg(v.cumv[:, 4]), 6, 14)), {}),
    548: ("quiet first hour -> rest of day", M(lambda v: hold(v, v.rng[:, 1] < 0.5 * davg(v.rng[:, 1]), 3, 14)), {}),
    549: ("wild first hour, upper half -> rest", M(lambda v: hold(v, wild(v) & (v.cp[:, 1] > 0.5), 3, 14)), {}),
    550: ("wild first hour, lower half -> rest", M(lambda v: hold(v, wild(v) & (v.cp[:, 1] <= 0.5), 3, 14)), {}),
    551: ("after the narrowest day of 7 -> open to close", M(lambda v: hold(v, prev(pd.Series(v.hi[:, 12] - v.lo[:, 12]).pipe(lambda r: r <= r.rolling(7).min()).values), 1, 14)), {}),
    552: ("weakest fund at noon -> to the close", x_rank(lambda r: r <= r.min(1, keepdims=True)), {}),
    553: ("strongest fund at noon -> to the close", x_rank(lambda r: r >= r.max(1, keepdims=True)), {}),
    554: ("bonds up, fund down at noon -> to close", x_bond(True), {}),
    555: ("bonds down, fund down at noon -> to close", x_bond(False), {}),
}


# ------------------------------------------------------------------ coins, hourly
def cview(A, h):
    v = types.SimpleNamespace(c=pd.Series(A["c"]), qv=pd.Series(A["qv"]), tb=pd.Series(A["tb"]), h=h)
    v.r = v.c.pct_change()
    return v


def nxt(f, n=1):
    return (f.rolling(n, min_periods=n).max() if n > 1 else f).shift(1)


def sma(c, n):
    return c.rolling(n).mean()


def chg(v, n):
    return v.c / v.c.shift(n) - 1


def vwap24(v):
    return v.qv.rolling(24).sum() / (v.qv / v.c).rolling(24).sum().replace(0, np.nan)


def share6(v):
    return v.tb.rolling(6).sum() / v.qv.rolling(6).sum().replace(0, np.nan)


def r24q(v, q):
    r = chg(v, 24)
    return r, r.rolling(720).quantile(q).shift(1)


def hod(v):
    return v.h % 24


def sess(v, a, b, flag_by_day):
    """Held during hours a..b (UTC) of each day whose flag is true; flag_by_day is indexed by day number."""
    day, hr = v.h // 24, v.h % 24
    f = pd.Series(flag_by_day).reindex(day).values.astype(float)
    return pd.Series(np.where((hr >= a) & (hr <= b), f, 0.0)).where(pd.Series(f).notna())


def close_at(v, hour):
    """Close of the given UTC hour, by day number."""
    m = (v.h % 24) == hour
    return pd.Series(v.c.values[m], (v.h // 24)[m])


def s_us_asia(v):
    us = close_at(v, 20) / close_at(v, 12) - 1
    f = (us > 0).astype(float).where(us.notna())
    f.index = f.index + 1
    return sess(v, 0, 7, f)


def s_asia_eu(v):
    a = close_at(v, 7) / close_at(v, 23).shift(1).reindex(close_at(v, 7).index) - 1
    return sess(v, 8, 12, (a < 0).astype(float).where(a.notna()))


def s_eu_us(v):
    e = close_at(v, 12) / close_at(v, 7) - 1
    return sess(v, 13, 20, (e > 0).astype(float).where(e.notna()))


def s_weekend(up):
    def f(v):
        day = v.h // 24
        wd = (day + 3) % 7                                    # Monday = 0
        c23 = close_at(v, 23)
        we = c23 / c23.shift(2) - 1                           # Sunday's close against Friday's
        sun = we[((we.index + 3) % 7) == 6]
        fl_ = ((sun > 0) if up else (sun < 0)).astype(float).where(sun.notna())
        fl_.index = fl_.index + 1                             # applies to the Monday after
        p = pd.Series(fl_).reindex(day).values.astype(float)
        return pd.Series(np.where(wd == 0, np.nan_to_num(p), 0.0)).where(pd.Series(day >= c23.index[3]))
    return f


def C(f):
    return lambda G: pd.DataFrame({i: f(v) for i, v in enumerate(G["views"])}).values


def x_daily_pick(k, strongest):
    def f(G):
        R = pd.DataFrame({i: chg(v, 24) for i, v in enumerate(G["views"])})
        h = G["views"][0].h
        at = R.shift(1)[(h % 24) == 0]                         # the 24 hours ending at 23:59 UTC, read at 00:00
        rk = at.rank(axis=1, ascending=not strongest, method="first")
        pick = (rk <= k).astype(float).where(at.notna().all(1))
        return pick.reindex(range(len(h))).ffill(limit=23).values
    return f


def x_btc_gate(G):
    b = G["views"][0]
    g = fl(b.c > sma(b.c, 200), sma(b.c, 200)).shift(1)
    return np.repeat(g.values[:, None], len(G["views"]), axis=1)


def c_dipvol(v):
    av = v.qv.rolling(168).mean().shift(1)
    return nxt(fl((v.qv >= 3 * av) & (v.r < 0) & (v.tb / v.qv.replace(0, np.nan) < 0.45), av), 4)


def c_upvol(v):
    av = v.qv.rolling(168).mean().shift(1)
    return nxt(fl((v.qv >= 3 * av) & (v.r > 0), av), 3)


def c_rsi_swing(v):
    r = rsi(v.c, 14)
    return latch(fl(r < 25, r), fl(r > 50, r)).shift(1)


def c_trend_dip(up, cond):
    def f(v):
        m = sma(v.c, 1200)
        return nxt(fl(((v.c > m) if up else (v.c < m)) & cond(v), m), 24)
    return f


COIN_SPECS = {
    556: ("down 4% over 6 hours -> next 6", "CH", C(lambda v: nxt(fl(chg(v, 6) <= -0.04, chg(v, 6)), 6)), {}),
    557: ("hourly RSI(14) under 25, out above 50", "CH", C(c_rsi_swing), {}),
    558: ("under the 20-hour lower band -> next 4", "CH", C(lambda v: nxt(fl(v.c < sma(v.c, 20) - 2 * v.c.rolling(20).std(), sma(v.c, 20)), 4)), {}),
    559: ("24-hour return in bottom tenth -> next 12", "CH", C(lambda v: nxt(fl(r24q(v, 0.1)[0] < r24q(v, 0.1)[1], r24q(v, 0.1)[1]), 12)), {}),
    560: ("72-hour low -> next 6", "CH", C(lambda v: nxt(fl(v.c <= v.c.rolling(72).min(), v.c.rolling(72).min()), 6)), {}),
    561: ("3% under the 24-hour average price -> next 6", "CH", C(lambda v: nxt(fl(v.c < 0.97 * vwap24(v), vwap24(v)), 6)), {}),
    562: ("three falling hours -> next hour", "CH", C(lambda v: nxt(fl((v.r < 0) & (v.r.shift(1) < 0) & (v.r.shift(2) < 0), v.r.shift(2)))), {}),
    563: ("capitulation hour -> next 4", "CH", C(c_dipvol), {}),
    564: ("sellers in control -> next 6", "CH", C(lambda v: nxt(fl(share6(v) < 0.46, share6(v)), 6)), {}),
    565: ("1.5% down hour in an uptrend -> next 4", "CH", C(lambda v: nxt(fl((v.r <= -0.015) & (v.c > sma(v.c, 200)), sma(v.c, 200)), 4)), {}),
    566: ("above the 50-hour average", "CH", C(lambda v: nxt(fl(v.c > sma(v.c, 50), sma(v.c, 50)))), {}),
    567: ("above the 200-hour average", "CH", C(lambda v: nxt(fl(v.c > sma(v.c, 200), sma(v.c, 200)))), {}),
    568: ("20-hour above 100-hour average", "CH", C(lambda v: nxt(fl(sma(v.c, 20) > sma(v.c, 100), sma(v.c, 100)))), {}),
    569: ("above 24 hours ago", "CH", C(lambda v: nxt(fl(chg(v, 24) > 0, chg(v, 24)))), {}),
    570: ("above 72 hours ago", "CH", C(lambda v: nxt(fl(chg(v, 72) > 0, chg(v, 72)))), {}),
    571: ("above 168 hours ago", "CH", C(lambda v: nxt(fl(chg(v, 168) > 0, chg(v, 168)))), {}),
    572: ("hourly MACD", "CH", C(lambda v: r_macd(v)), {}),
    573: ("above the 24-hour average price", "CH", C(lambda v: nxt(fl(v.c > vwap24(v), vwap24(v)))), {}),
    574: ("Kaufman average rising, hourly", "CH", C(lambda v: nxt(kama_up(pd.DataFrame({"c": v.c})))), {}),
    575: ("above the 50-day and 50-hour averages", "CH", C(lambda v: nxt(fl((v.c > sma(v.c, 1200)) & (v.c > sma(v.c, 50)), sma(v.c, 1200)))), {}),
    576: ("2% up hour -> next 3", "CH", C(lambda v: nxt(fl(v.r >= 0.02, v.r), 3)), {}),
    577: ("up 3% over 6 hours -> next 6", "CH", C(lambda v: nxt(fl(chg(v, 6) >= 0.03, chg(v, 6)), 6)), {}),
    578: ("buyers in control -> next 6", "CH", C(lambda v: nxt(fl(share6(v) > 0.54, share6(v)), 6)), {}),
    579: ("3x-volume up hour -> next 3", "CH", C(c_upvol), {}),
    580: ("24-hour return in top tenth -> next 12", "CH", C(lambda v: nxt(fl(r24q(v, 0.9)[0] > r24q(v, 0.9)[1], r24q(v, 0.9)[1]), 12)), {}),
    581: ("US hours only", "CH", C(lambda v: pd.Series(((hod(v) >= 13) & (hod(v) <= 20)).astype(float))), {"null": "clock"}),
    582: ("Asian hours only", "CH", C(lambda v: pd.Series((hod(v) <= 7).astype(float))), {"null": "clock"}),
    583: ("European hours only", "CH", C(lambda v: pd.Series(((hod(v) >= 8) & (hod(v) <= 12)).astype(float))), {"null": "clock"}),
    584: ("US session up -> next Asian session", "CH", C(s_us_asia), {}),
    585: ("Asian session down -> European session", "CH", C(s_asia_eu), {}),
    586: ("European session up -> US session", "CH", C(s_eu_us), {}),
    587: ("weekend up -> Monday", "CH", C(s_weekend(True)), {"period": 168}),
    588: ("weekend down -> Monday", "CH", C(s_weekend(False)), {"period": 168}),
    589: ("uptrend and hourly RSI under 30 -> next 24", "CH", C(c_trend_dip(True, lambda v: rsi(v.c, 14) < 30)), {}),
    590: ("downtrend and hourly RSI under 30 -> next 24", "CH", C(c_trend_dip(False, lambda v: rsi(v.c, 14) < 30)), {}),
    591: ("uptrend and down 3% in 24 hours -> next 24", "CH", C(c_trend_dip(True, lambda v: chg(v, 24) <= -0.03)), {}),
    592: ("stronger of Bitcoin and Ether, daily", "CH", x_daily_pick(1, True), {}),
    593: ("weakest of 8 coins, daily", "CH8", x_daily_pick(1, False), {}),
    594: ("two strongest of 8 coins, daily", "CH8", x_daily_pick(2, True), {}),
    595: ("above the 200-hour average, 8 coins", "CH8", C(lambda v: nxt(fl(v.c > sma(v.c, 200), sma(v.c, 200)))), {}),
    596: ("down 6% over 6 hours -> next 6, 8 coins", "CH8", C(lambda v: nxt(fl(chg(v, 6) <= -0.06, chg(v, 6)), 6)), {}),
    597: ("coins while Bitcoin is above its 200-hour", "CH8", x_btc_gate, {}),
    598: ("buyers in control -> next 6, 8 coins", "CH8", C(lambda v: nxt(fl(share6(v) > 0.54, share6(v)), 6)), {}),
    599: ("above 168 hours ago, 8 coins", "CH8", C(lambda v: nxt(fl(chg(v, 168) > 0, chg(v, 168)))), {}),
    600: ("hourly RSI swing, 8 coins", "CH8", C(c_rsi_swing), {}),
}
SPECS = {i: (n, "IDX30", f, kw) for i, (n, f, kw) in FUND_SPECS.items()}
SPECS.update(COIN_SPECS)
assert sorted(SPECS) == list(range(501, 601))
GINFO = {"IDX30": (FUNDS, 0.0001, 14, 14 * 252), "CH": (CH, 0.0005, 24, 8760), "CH8": (CH8, 0.001, 24, 8760)}


def build(g, raw):
    """Positions and returns live on one flat grid of slots: 14 a day for funds, 24 a day for coins."""
    names, cost, per, ann = GINFO[g]
    if g == "IDX30":
        views = [view(raw[s]) for s in names]
        R = np.stack([np.c_[v.gap, v.br] for v in views], axis=2)
        idx = np.repeat(raw["days"].values, 14)
        return dict(g=g, names=names, cost=cost, per=per, ann=ann, views=views, tlt=view(raw["TLT"]), R=np.nan_to_num(R).reshape(-1, len(names)),
                    idx=pd.DatetimeIndex(idx), warm=30 * 14)
    views = [cview(raw[s], raw["h"]) for s in names]
    R = np.stack([v.r.fillna(0).values for v in views], axis=1)
    return dict(g=g, names=names, cost=cost, per=per, ann=ann, views=views, R=R, idx=pd.to_datetime(raw["h"] * 3600, unit="s"), warm=1344)


_G = {}


def group(g):
    if g not in _G:
        _G[g] = build(g, raw_m30() if g == "IDX30" else raw_h1(GINFO[g][0]))
    return _G[g]


def positions(sid, G=None):
    G = G or group(SPECS[sid][1])
    P = np.asarray(SPECS[sid][2](G), float)
    return G, P.reshape(-1, P.shape[-1])


def gsig(sid, G=None, P=None, K=None):
    name, g, fn, kw = SPECS[sid]
    if P is None:
        G, P = positions(sid, G)
    per, cost, ann = kw.get("period", G["per"]), G["cost"], G["ann"]
    P = P.copy()
    P[:G["warm"]] = np.nan
    n = len(P) // per * per
    ok = np.isfinite(P[:n]).all(1).reshape(-1, per).all(1)                # whole days (or weeks) only
    first = int(np.argmax(ok))
    ok[first:] = True if ok[first:].all() else ok[first:]
    keep = np.repeat(ok, per)
    Pv, Rv, ix = np.nan_to_num(P[:n][keep]), sb.nz(G["R"][:n][keep], "g7" + g), G["idx"][:n][keep]
    nd = len(Pv) // per
    if nd < 300:
        raise Missing("too little history")
    pm, Mn = Pv.mean(0), Pv.shape[1]
    base = np.arange(per)[None, :]

    def net(p, cm):
        return (p * Rv - cost * cm * np.abs(np.diff(p, axis=0, prepend=p[:1]))).mean(1)

    def run(cm=1.0, rng=None):
        if rng is None:
            p = Pv
        elif kw.get("null") == "clock":
            off = rng.integers(0, per, nd)[:, None]
            p = Pv.reshape(nd, per, Mn)[np.arange(nd)[:, None], (base + off) % per].reshape(-1, Mn)
        else:
            p = np.roll(Pv, int(rng.integers(20, nd - 20)) * per, axis=0)
        return net(p, cm), (pm * Rv).mean(1)

    entries = (np.diff(Pv, axis=0, prepend=0) > 0).sum(0)
    weeks = nd * per / (14 * 5 if g == "IDX30" else 168)

    def info():
        x = Pv * Rv - cost * np.abs(np.diff(Pv, axis=0, prepend=Pv[:1]))
        return {"trades a week, each": round(float(entries.mean() / weeks), 2), "trades a week, group": round(float(entries.sum() / weeks), 1),
                "share of time in": round(float(Pv.mean()), 3), "net return per trade, %": round(float(x.sum() / max(entries.sum(), 1) * 100), 3)}

    return dict(id=sid, name=name, kind="edge", ann=ann, index=ix, run=run, note="", info=info, n_act=int(entries.mean()))


# ------------------------------------------------------------------ run / report
def run_all(only, budget, K, force):
    t0, d = time.time(), out_dir()
    for sid in sorted(SPECS):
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
            res = sb.judge(gsig(sid), K)
        except Missing as e:
            res = dict(id=sid, name=SPECS[sid][0], missing=str(e))
        json.dump(res, open(f, "w"), indent=1, default=float)
        print(f"  #{sid:<3d} done in {time.time() - t1:4.0f}s" + (f"   NOT RUN: {res['missing']}" if "missing" in res else ""), flush=True)
    print("  all requested signals done -> --report")


def load_dir(d):
    return [json.load(open(os.path.join(d, f))) for f in sorted(os.listdir(d)) if f.endswith(".json")] if os.path.isdir(d) else []


def verdict(r, o):
    legs = [o, r["T_h1"] > 0 and r["T_h2"] > 0, r["T_2x"] > 0, r["own_sh_2x"] > 0, r["n_act"] >= 100]
    return "KEEP" if all(legs) else ("beats luck, fails " + "/".join(n for n, g in zip(["", "halves", "costs", "own return", "count"], legs) if not g) if o else "no")


def report():
    res = load_dir(out_dir())
    ran = [r for r in res if "missing" not in r]
    left = sorted(set(SPECS) - {r["id"] for r in res})
    older = [] if sb.NOISE else [r for d in ("signal_bench", "signal_bench2", "signal_bench3", "signal_bench4", "signal_bench5", "signal_bench6")
                                 for r in load_dir(os.path.join(ROOT, "out", d)) if "missing" not in r]
    print(f"\n  SIGNAL BENCH, BATCH 7 (intraday) {'-- FAKE PRICES (nothing should be kept)' if sb.NOISE else '-- real data'}: {len(ran)} signals judged"
          + (f", {len(left)} not yet run ({', '.join('#%d' % i for i in left)})" if left else ""))
    if not ran:
        return
    pool = ran + older
    ok_all = sb.bh_pass([r["p"] for r in pool])
    keeps = []
    for grp, title in (("IDX30", "US INDEX FUNDS, 30-MINUTE BARS"), ("CH", "BITCOIN AND ETHER, HOURLY"), ("CH8", "EIGHT COINS, HOURLY")):
        print(f"\n  {title}")
        print(f"  {'#':>3s} {'signal':44s} {'score':>6s} {'1st half':>8s} {'2nd half':>8s} {'2x cost':>7s} {'own Sharpe':>10s} {'luck p':>7s}"
              f" {'trades/wk':>9s} {'% a trade':>9s}  verdict")
        for r, o in sorted([z for z in zip(ran, ok_all[:len(ran)]) if SPECS[z[0]["id"]][1] == grp], key=lambda z: z[0]["p"]):
            v = verdict(r, o)
            keeps += [r["id"]] if v == "KEEP" else []
            i = r.get("info", {})
            print(f"  {r['id']:>3d} {r['name'][:44]:44s} {r['T']:>+6.2f} {r['T_h1']:>+8.2f} {r['T_h2']:>+8.2f} {r['T_2x']:>+7.2f} {r['own_sh']:>+10.2f} {r['p']:>7.4f}"
                  f" {i.get('trades a week, group', 0):>9.1f} {i.get('net return per trade, %', 0):>+9.3f}  {v}")
    print(f"\n  score = Sharpe of (signal - the same things at the signal's average size). luck p = share of {ran[0]['K']} broken versions (same hours, other"
          f" days) scoring at least as well.\n  trades/wk = entries a week across the group. % a trade = average net return per trade after costs.\n  KEEP = passes a"
          f" {sb.FDR:.0%} false-discovery cut across all {len(pool)} signals judged in batches 1-7, score > 0 in both halves and at double costs, own return"
          f" positive at double costs, 100+ trades per member.")
    print(f"  VERDICT, BATCH 7: {('KEEP ' + ', '.join('#%d' % i for i in sorted(keeps))) if keeps else 'nothing kept'}")
    for r in res:
        if "missing" in r:
            print(f"  NOT RUN #{r['id']}: {r['missing']}")


def status(only=()):
    for sid in sorted(SPECS):
        if only and sid not in only:
            continue
        try:
            s = gsig(sid)
            i = s["info"]()
            print(f"  #{sid:<3d} ready   {s['name']:44s} {SPECS[sid][1]:5s} {str(s['index'][0])[:10]} -> {str(s['index'][-1])[:10]}  trades/wk {i['trades a week, group']:6.1f}"
                  f"  in {i['share of time in']:.3f}  ({s['n_act']} trades each)", flush=True)
        except Missing as e:
            print(f"  #{sid:<3d} MISSING {e}", flush=True)


def scramble(g, raw, rng):
    """Copy of the raw data with everything after a random moment replaced by nonsense. Returns (copy, the
    last flat slot whose position may not change)."""
    out = {}
    if g == "IDX30":
        D = len(raw["days"])
        d0, k0 = int(rng.integers(300, D - 50)), int(rng.integers(0, 13))
        out["days"] = raw["days"]
        for s in FUNDS + ["TLT"]:
            A = {k: a.copy() for k, a in raw[s].items()}
            for k in A:
                f = np.exp(rng.normal(0, 0.05 if k not in ("v",) else 0.8, A[k].shape))
                kk = k0 + 1 if k == "o" else k0
                A[k][d0, kk:] *= f[d0, kk:]
                A[k][d0 + 1:] *= f[d0 + 1:]
            out[s] = A
        return out, d0 * 14 + k0 + 1
    T = len(raw["h"])
    t0 = int(rng.integers(5000, T - 500))
    out["h"] = raw["h"]
    for s in GINFO[g][0]:
        A = {k: a.copy() for k, a in raw[s].items()}
        for k in A:
            A[k][t0:] *= np.exp(rng.normal(0, 0.05 if k == "c" else 0.8, T - t0))
        out[s] = A
    return out, t0


def check(only=(), trials=3):
    bad, rng = 0, np.random.default_rng(7)
    for sid in sorted(SPECS):
        if only and sid not in only:
            continue
        g = SPECS[sid][1]
        raw = raw_m30() if g == "IDX30" else raw_h1(GINFO[g][0])
        _, P0 = positions(sid)
        diff = 0
        for _ in range(trials):
            r2, last = scramble(g, raw, rng)
            _, P1 = positions(sid, build(g, r2))
            a, b = P0[:last + 1], P1[:last + 1]
            diff += int(((np.isnan(a) != np.isnan(b)) | (np.abs(np.nan_to_num(a) - np.nan_to_num(b)) > 1e-9)).sum())
        bad += diff > 0
        if diff:
            print(f"  #{sid} {SPECS[sid][0]}: {diff} POSITIONS CHANGE -> USES LATER DATA", flush=True)
    print("  CHECK " + ("OK: none of the signals checked uses later data" if not bad else f"FAILED for {bad} signal(s)"))


def smoke():
    ok = True
    g = np.random.default_rng(11)
    D, per, Mn = 1500, 14, 4
    SPECS[900] = ("t", "IDX30", None, {})
    SPECS[901] = ("t", "IDX30", None, {"null": "clock"})

    def fake(i, plant, clock_rule, sid):
        r = np.random.default_rng(12000 + i)
        R = r.normal(0.00003, 0.002, (D * per, Mn))
        P = np.zeros((D, per, Mn))
        if clock_rule:
            P[:, 13, :] = 1
        else:
            P[:, 10:14, :] = (r.random((D, 1, Mn)) < 0.15)
        P = P.reshape(-1, Mn)
        if plant:
            R = R + 0.0012 * P / (1 if clock_rule else 1)
        G = dict(g="IDX30", names=list("abcd"), cost=0.0001, per=per, ann=per * 252, R=R, idx=pd.DatetimeIndex(np.repeat(pd.bdate_range("2015-01-01", periods=D).values, per)), warm=0)
        return gsig(sid, G=G, P=P)

    for label, clk, sid in (("conditional rules (same hours, other days)", False, 900), ("time-of-day rules (rotated inside the day)", True, 901)):
        ps = [sb.judge(fake(i, False, clk, sid), 200)["p"] for i in range(30)]
        kept, low = int(sb.bh_pass(ps).sum()), int(np.sum(np.array(ps) < 0.05))
        good = kept <= 1 and low <= 5
        ok &= good
        print(f"  30 patternless {label}: {low} with p < 0.05, {kept} kept -> {'ok' if good else 'BAD'}")
        r = sb.judge(fake(77, True, clk, sid), 300)
        got = r["p"] < 0.01 and r["T_h1"] > 0 and r["T_h2"] > 0
        ok &= got
        print(f"  planted effect, {label.split(' (')[0]}: score {r['T']:+.2f}, p {r['p']:.3f} -> {'passes (ok)' if got else 'fails (BAD)'}")
    p = sb.judge(fake(77, True, True, 900), 200)["p"]
    good = p > 0.9
    ok &= good
    print(f"  a pure time-of-day effect under the other-days test: p {p:.2f} (cannot pass: that test only asks whether the DAY matters) -> {'ok' if good else 'BAD'}")
    del SPECS[900], SPECS[901]
    # the later-data check must catch a rule that peeks
    A = {k: np.abs(g.normal(100, 1, (400, 13))) for k in ("o", "h", "l", "c", "v", "vw")}
    A["h"], A["l"] = np.maximum(A["h"], A["c"]) + 0.5, np.minimum(A["l"], A["c"]) - 0.5
    raw = {"days": pd.bdate_range("2020-01-01", periods=400), **{s: {k: a.copy() for k, a in A.items()} for s in FUNDS + ["TLT"]}}
    peek = M(lambda v: hold(v, v.cp[:, 12] < 0.2, 13, 14))            # uses the close of the bar it is holding
    fine = M(lambda v: hold(v, v.cp[:, 11] < 0.2, 13, 14))
    res = []
    for rule in (peek, fine):
        diff = 0
        for _ in range(20):
            r2, last = scramble("IDX30", raw, g)
            a = rule(build("IDX30", raw)).reshape(-1, 4)[:last + 1]
            b = rule(build("IDX30", r2)).reshape(-1, 4)[:last + 1]
            diff += int((np.abs(a - b) > 1e-9).sum())
        res.append(diff)
    good = res[0] > 0 and res[1] == 0
    ok &= good
    print(f"  the later-data check catches a rule that peeks and clears one that does not -> {'ok' if good else 'BAD'}")
    v = view({k: a[:5] for k, a in A.items()})
    good = np.allclose(after(v, np.eye(5, 13, 3), 2)[3], np.r_[np.zeros(8), 1, 1, np.zeros(4)])
    ok &= bool(good)
    print(f"  a signal seen at the end of a bar is held in the next two bars only -> {'ok' if good else 'BAD'}")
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
