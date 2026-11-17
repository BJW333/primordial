"""
signal_bench10.py -- BATCH 10 of the signal scorecard: 50 structural patterns (701-750), none of them
built on scheduled fund buying or selling. "Structural" here means a relation that holds because of how
the things are built: two wrappers of the same asset, a fund and the things inside it, who is paid to
hold, prices that cannot update at the same time, and where orders and holders' cost sit.

PRE-REGISTERED 2026-11-17 (Blake, 13:41 ET: "create 50 new signals that are structural, completely new
and creative, and are not based on any scheduled fund selling, and test them"). Every rule, cost, luck
test and the pass rule below was fixed before any real-data run. No tuning.

FAMILIES
  1. TWINS AND BASKETS (701-710, 748, 749). Two share classes of one company, two funds on one index, a
     fund and its parts. When one leg is cheap against the other it should come back. Long only: hold
     the cheap leg; the comparison is the same legs held at their average size.
  2. CARRY: WHO IS PAID TO HOLD (711-718, 745). An oil or gas fund earns or loses the "roll" between
     futures months; a currency fund earns its country's interest rate; a short-volatility fund earns
     the slope of the VIX curve; junk bonds earn their spread (Koijen, Moskowitz, Pedersen, Vrugt 2018).
  3. STALE PRICES AND VENUES (719-725, 750). Funds of bonds that rarely trade move a day behind their
     liquid cousins; crypto stocks and index funds are shut while Bitcoin trades; a coin an hour behind.
  4. ANCHORS (726-733). Orders cluster at round numbers (Osler 2003); holders' average cost and the
     supply of coins bought higher up; last year's close.
  5. COIN MARKET STRUCTURE (734-739, 746). The price of one dollar coin in another, how spread out
     funding is, the futures share of volume, how tied coins are to Bitcoin, how liquid a coin is.
  6. CAPITAL STRUCTURE AND PARITY (740-744, 747). Debt against equity of the same companies; oil
     stocks against oil; property, utilities and inflation bonds against Treasuries.
STATED ODDS BEFORE THE RUN: share-class twins about 40% (and if it passes, suspect the closing prints of
the thin class); stale bond funds about 40%; "above volume-weighted cost" about 50% as a relative of the
coin trend; carry about 25%; everything else 5-15%. Expect 3 to 8 passes.

SCORECARD (as before): edge score T = Sharpe of (signal - the same things held at the signal's average
size). Luck p = share of 2,000 broken versions (positions moved in time; for the hourly rule the same
hours on other days) scoring at least as well. KEEP = p passes a 10% false-discovery cut across EVERY
signal judged in batches 1-10 (650); T > 0 in both halves and at double costs; own return positive at
double costs; 100+ active periods. Costs per side: funds 1 bp; single stocks, SVXY and crypto stocks 5 bp;
coins 10 bp. "z" below = how far the log price ratio of two legs is from its 60-day average, in 60-day
standard deviations. Every position uses data up to the prior close only; --check proves it by cutting
the last 300 days off every price file (and every outside series at 2025-05-30) and comparing.

SIGNALS
 Twins and baskets
  701 share-class twins     GOOG/GOOGL, BRK-A/BRK-B, NWS/NWSA, UA/UAA, Z/ZG, LBTYA/LBTYK (CCL/CUK was planned;
                            Yahoo has no CUK history): hold a
                            class from z < -2 (it is cheap) until z is back to 0; the other class likewise
  702 junk-fund twins (HYG/JNK)   703 gold-fund twins (GLD/IAU)   704 Treasury-fund twins (TLT/VGLT): same rule
  748 country twins (EWA/EWC, EWY/EWT, EWG/EWU)   749 industry twins (JPM/GS, AAPL/MSFT, AMZN/WMT): same rule
  705 S&P fund cheap to its sectors     the fund's return less its sectors' (weights re-fitted every 20
      days on the prior 250), summed over 3 days, in the bottom tenth of its past year -> hold next day
  706 EFA cheap to EWJ EWU EWG EWA      707 EEM cheap to FXI EWY EWT EWZ      708 dollar fund (UUP) cheap
      to FXE FXY FXB      709 aggregate bond fund (AGG) cheap to IEF LQD SHY TLT: same rule
  710 sector cheap to its biggest stocks   XLK/AAPL MSFT IBM, XLE/XOM, XLF/JPM GS, XLP/WMT, XLV/JNJ, XLY/AMZN
 Carry
  711 oil fund in backwardation   USO while its 60-day return is at or above spot oil's (both read 5
                                  trading days late: the spot price is published late)
  712 oil fund in contango        USO while it is below
  713 gas fund in backwardation   UNG against the Henry Hub spot price, same rule
  714 currency carry, best two    of FXA FXB FXE FXY, the two whose 3-month interest rate is highest
                                  (monthly rates, used from 2 months after the month they describe)
  715 currency carry, each fund   each fund while its rate is above the US rate
  716 short volatility in contango      SVXY while VIX closed under 3-month VIX
  717 short volatility in backwardation SVXY while VIX closed at or above it
  745 short volatility, near end calm   SVXY while 9-day VIX closed under VIX
  718 junk bonds when paid more   HYG, JNK while the Baa corporate spread over Treasuries (read 2 days
                                  late) is above its 1-year median (the high-yield spread was planned;
                                  FRED now serves only 3 years of it)
 Stale prices and venues   (8 slow bond funds: LQD MUB HYD -> cousin TLT; HYG JNK PFF BKLN EMB -> cousin SPY)
  719 slow bond funds after their cousin rose   the day after the cousin's return is in the top fifth of its past year
  720 after their cousin fell: out              always in, but out the day after a bottom-fifth day
  721 slow bond funds after their own up day    722 the same rule on fast funds (TLT IEF SPY GLD): a control
  723 crypto stocks after Bitcoin rose overnight   MSTR, MARA, RIOT from the open to the close when Bitcoin
      rose 3%+ from the prior 16:00 New York bar to the 07:00 bar      724 after it fell 3%+
  750 index funds after Bitcoin fell on a weeknight   SPY QQQ IWM DIA open to close, Tuesday to Friday, when
      Bitcoin fell 2%+ over the same hours
  725 coins an hour behind Bitcoin   any of 7 large coins for 2 hours when Bitcoin rose 2%+ in the last 2
      hours and the coin rose less than half as much
 Anchors (8 large coins unless said)
  726 fresh close above a round number   a close above a 1-2-5 price level (1, 2, 5, 10, 20, 50...) that no
                                         close of the prior 30 days was above -> hold 5 days
  727 just under a round number: out     always in, but out the day after a close within 5% under such a level
  728 above the holders' cost            close above the 180-day volume-weighted average price
  729 back above the holders' cost       first close above it after 30+ days below -> hold 10 days
  730 far under the holders' cost        close under 70% of the 365-day volume-weighted average price
  731 little supply overhead             under 10% of the past 180 days' volume traded on days that closed
                                         above today's close
  732 above last year's close, index funds     733 above last year's close, 8 coins
 Coin market structure (8 large coins)
  734 dollar coins: USDT in demand   the 7-day average USDC/USDT price is under its 90-day median
  735 dollar coins off their peg: out   always in, but out the day after USDC/USDT closes 0.1%+ from 1
  736 funding evenly spread          the spread of 7-day funding across 13 coins is under its 1-year median
  737 futures share low              futures over spot volume, 13 coins, 7 days, under its 1-year median
  738 coins moving on their own      average 30-day correlation of 7 coins with Bitcoin under its 1-year median
  739 coins moving as one            the same above it
  746 coins while liquid             each coin while its 30-day price move per dollar traded is under its
                                     1-year median
 Capital structure and parity
  740 credit calm, stocks weak       S&P fund the day after HYG's 5-day return is in the top 40% of its
                                     past year and the S&P fund's is in the bottom 40%
  741 credit weak, stocks calm: out  S&P fund always, but out the day after the opposite
  742 oil stocks cheap to oil        XLE the day after its 20-day return less USO's is in the bottom tenth
                                     of its past year      743 property cheap to bonds (VNQ, TLT)
  744 utilities cheap to bonds (XLU, TLT)      747 inflation bonds cheap to Treasuries (TIP, IEF)

USAGE
  python3.10 scripts/signal_bench10.py --smoke | --fetch | --status | --check | --run [--noise] | --report [--noise]
"""
import argparse
import contextlib
import io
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
import signal_bench3 as b3  # noqa: E402
import signal_bench4 as b4  # noqa: E402
import signal_bench5 as b5  # noqa: E402
import signal_bench6 as b6  # noqa: E402
import signal_bench7 as b7  # noqa: E402
import signal_bench8 as b8  # noqa: E402
import signal_bench9 as b9  # noqa: E402
from signal_bench5 import fl  # noqa: E402

ROOT, DATA, Missing, need = sb.ROOT, sb.DATA, sb.Missing, sb.need
D10 = os.path.join(DATA, "signal_bench10")
K_NULL = 2000
AUX_END = pd.Timestamp("2025-05-30")                               # --check: outside series are cut here
TW = [("GOOG", "GOOGL"), ("BRK-A", "BRK-B"), ("NWS", "NWSA"), ("UA", "UAA"), ("Z", "ZG"), ("LBTYA", "LBTYK")]
NEW = ["GOOGL", "BRK-A", "BRK-B", "NWS", "NWSA", "UA", "UAA", "Z", "ZG", "LBTYA", "LBTYK", "IAU", "VGLT", "HYD", "BKLN", "PFF", "MSTR", "MARA", "RIOT"]
FRED = ["DCOILWTICO", "DHHNGSP", "BAMLH0A0HYM2", "IR3TIB01AUM156N", "IR3TIB01GBM156N", "IR3TIB01EZM156N", "IR3TIB01JPM156N", "IR3TIB01USM156N"]
SLOW = {"LQD": "TLT", "MUB": "TLT", "HYD": "TLT", "HYG": "SPY", "JNK": "SPY", "PFF": "SPY", "BKLN": "SPY", "EMB": "SPY"}
ALT = b5.GROUPS["ALT"][0]
_bars9 = b5.bars


def bars(sym):
    if (sym, b5.CUT) not in b5._B and sym in NEW:
        d = pd.read_csv(need(os.path.join(D10, f"daily_{sym}.csv"), f"no daily bars for {sym} (--fetch)"), index_col=0, parse_dates=True)
        d = d[["open", "high", "low", "close"]].rename(columns={"open": "o", "high": "h", "low": "l", "close": "c"})
        d = d[~d.index.duplicated()].sort_index().dropna()
        d = d[d.index <= "2026-11-13"]                              # the download day's unfinished bar is left out
        b5._B[(sym, b5.CUT)] = d.iloc[:len(d) - b5.CUT] if b5.CUT else d
    return _bars9(sym)


b5.bars = bars


def aux(s):
    """An outside series (not a price file): in --check it is cut at AUX_END."""
    return s[s.index <= AUX_END] if b5.CUT else s


def out_dir():
    d = os.path.join(ROOT, "out", "signal_bench10_noise" if sb.NOISE else "signal_bench10")
    os.makedirs(d, exist_ok=True)
    return d


def fetch(budget):
    t0 = time.time()
    left = lambda: budget - (time.time() - t0)  # noqa: E731
    os.makedirs(D10, exist_ok=True)
    miss = [s for s in NEW if not os.path.exists(os.path.join(D10, f"daily_{s}.csv"))]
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
                x.to_csv(os.path.join(D10, f"daily_{s}.csv"))
    print(f"  Yahoo: {sum(os.path.exists(os.path.join(D10, f'daily_{s}.csv')) for s in NEW)}/{len(NEW)}", flush=True)
    for s in FRED:
        if left() > 50:
            b3.get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}", os.path.join(D10, f"fred_{s}.csv"), 45, "curl/8.5.0")
    print(f"  FRED: {sum(os.path.exists(os.path.join(D10, f'fred_{s}.csv')) for s in FRED)}/{len(FRED)}", flush=True)
    p = os.path.join(D10, "usdc_usdt.csv")
    if not os.path.exists(p) and left() > 40:
        months = [str(m) for m in pd.period_range("2018-12", "2026-10", freq="M")]
        jobs = [(f"https://data.binance.vision/data/spot/monthly/klines/USDCUSDT/1d/USDCUSDT-1d-{m}.zip", os.path.join("/tmp/sb10", "usdc", f"{m}.zip")) for m in months]
        b3.pool_get(jobs, left)
        if all(os.path.exists(f) or os.path.exists(f + ".none") for _, f in jobs):
            rows = []
            for _, f in jobs:
                if os.path.exists(f):
                    with zipfile.ZipFile(f) as zf:
                        x = pd.read_csv(zf.open(zf.namelist()[0]), header=None)
                    x = x[pd.to_numeric(x[0], errors="coerce").notna()]
                    for ts, c in zip(x[0], x[4]):
                        ts = float(ts)
                        rows.append((str(pd.to_datetime(int(ts / 1000 if ts > 1e14 else ts), unit="ms"))[:10], float(c)))
            pd.DataFrame(rows, columns=["date", "close"]).drop_duplicates("date").sort_values("date").to_csv(p, index=False)
    print(f"  USDC/USDT daily: {'ok' if os.path.exists(p) else 'rerun'}", flush=True)


# ------------------------------------------------------------------ data
def C(sym):
    return bars(sym).c


def R(sym):
    return bars(sym).c.pct_change()


def fred(name):
    d = pd.read_csv(need(os.path.join(D10, f"fred_{name}.csv"), f"{name} not downloaded (--fetch)"))
    s = pd.Series(pd.to_numeric(d.iloc[:, 1], errors="coerce").values, pd.to_datetime(d.iloc[:, 0])).dropna()
    return aux(s)


def vol(name):
    return aux(b4.vol(name))


def coin_vol():
    """Daily dollar volume of the 8 coins, from the hourly files."""
    raw = b7.raw_h1(b7.GINFO["CH8"][0])
    day = pd.to_datetime(raw["h"] * 3600, unit="s").floor("D")
    return aux(pd.DataFrame({s: pd.Series(raw[s]["qv"]).groupby(day.values).sum() for s in b7.GINFO["CH8"][0]}))


def btc_hours():
    raw = b7.raw_h1(b7.GINFO["CH"][0])
    return aux(pd.Series(raw["BTCUSDT"]["c"], pd.to_datetime(raw["h"] * 3600, unit="s")))


def btc_overnight(idx):
    """Bitcoin's move from the prior trading day's 16:00 New York bar to today's 07:00 bar, per trading day."""
    b = btc_hours()
    to = lambda d, h: (pd.DatetimeIndex(d) + pd.Timedelta(hours=h)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)  # noqa: E731
    a = b.reindex(to(idx[:-1], 16)).values
    z = b.reindex(to(idx[1:], 7)).values
    return pd.Series(np.r_[np.nan, z / a - 1], idx), pd.Series(np.r_[False, (idx[1:] - idx[:-1]).days == 1], idx)


# ------------------------------------------------------------------ judging
def panel_sig(sid, name, P, Rm, cost, ann=252, rt=False, key=None):
    """P = positions (already lagged), Rm = returns, one column per thing. Luck: positions moved in time."""
    P, Rm = P.astype(float), Rm.reindex(index=P.index, columns=P.columns)
    Rm = sb.nz(Rm, key or f"p10{sid}")
    ok = (P.notna().all(1) & Rm.notna().all(1)).values
    Pv, Rv, ix = P.values[ok], Rm.values[ok], P.index[ok]
    if len(ix) < 500:
        raise Missing("too little history")
    pm = Pv.mean(0)
    mode = np.array([pd.Series(Pv[:, j]).round(6).mode().iloc[0] for j in range(Pv.shape[1])])

    def net(p, cm):
        return (p * (Rv - 2 * cost * cm)).mean(1) if rt else (p * Rv - cost * cm * np.abs(np.diff(p, axis=0, prepend=p[:1]))).mean(1)

    def run(cm=1.0, rng=None):
        return net(Pv if rng is None else np.roll(Pv, int(rng.integers(60, len(Pv) - 60)), axis=0), cm), (pm * Rv).mean(1)

    def info():
        inn = np.abs(Pv - mode) > 1e-9
        return {"share of days in": round(float(Pv.mean()), 2),
                "next-period % on its days / other days": f"{Rv[inn].mean() * 100:+.3f} / {Rv[~inn].mean() * 100:+.3f}" if inn.any() and (~inn).any() else ""}

    return dict(id=sid, name=name, kind="edge", ann=ann, index=ix, run=run, note="", info=info, n_act=int((np.abs(Pv - mode) > 1e-9).any(1).sum()))


# ------------------------------------------------------------------ rules (each returns positions P and returns Rm)
def latch(enter, leave):
    out, on = np.zeros(len(enter)), False
    for i, (a, b) in enumerate(zip(enter.values, leave.values)):
        on = (on or bool(a)) and not bool(b)
        out[i] = on
    return pd.Series(out, enter.index)


def twins(pairs):
    P, Rm = {}, {}
    for a, b in pairs:
        ca, cb = C(a), C(b)
        ix = ca.index.intersection(cb.index)
        l = np.log(ca.reindex(ix) / cb.reindex(ix))
        z = (l - l.rolling(60).mean()) / l.rolling(60).std()
        P[a] = latch(z < -2, z >= 0).where(z.notna()).shift(1)
        P[b] = latch(z > 2, z <= 0).where(z.notna()).shift(1)
        Rm[a], Rm[b] = R(a), R(b)
    P = pd.DataFrame(P).dropna()
    return P, pd.DataFrame(Rm)


def resid(f, comps):
    """A fund's daily return less what its parts imply (weights fitted every 20 days on the prior 250)."""
    d = pd.concat([R(f).rename("f")] + [R(c).rename(c) for c in comps], axis=1).dropna()
    y, X, e = d.f.values, d[comps].values, np.full(len(d), np.nan)
    for t in range(250, len(d), 20):
        w = np.linalg.lstsq(X[t - 250:t], y[t - 250:t], rcond=None)[0]
        e[t:t + 20] = y[t:t + 20] - X[t:t + 20] @ w
    return pd.Series(e, d.index)


def cheap3(f, comps):
    s = resid(f, comps).rolling(3).sum()
    q = s.rolling(252).quantile(0.1)
    return fl(s < q, q).shift(1)


def one(f, pos):
    return pos.rename(f).to_frame(), R(f).rename(f).to_frame()


def gap_low(a, b, n=20):
    g = C(a).pct_change(n) - C(b).pct_change(n).reindex(C(a).index)
    q = g.rolling(252).quantile(0.1)
    return one(a, fl(g < q, q).shift(1))


def roll_yield(fund, spot):
    s = fred(spot)
    s = s.where(s > 1).reindex(C(fund).index).ffill(limit=5)
    return (C(fund).pct_change(60) - s.pct_change(60)).shift(5)


def rates():
    m = {"FXA": "AU", "FXB": "GB", "FXE": "EZ", "FXY": "JP", "US": "US"}
    out = {}
    for k, c in m.items():
        s = fred(f"IR3TIB01{c}M156N")
        s.index = s.index + pd.DateOffset(months=2)                 # a month's rate is used from 2 months after that month began
        out[k] = s
    return pd.DataFrame(out).ffill(limit=6)                         # a late series keeps its last value for up to 6 months


def fx(pick):
    F = ["FXA", "FXB", "FXE", "FXY"]
    Rm = pd.DataFrame({f: R(f) for f in F}).dropna()
    r = rates().reindex(Rm.index, method="ffill")
    if pick:
        P = (r[F].rank(axis=1, ascending=False, method="first") <= 2).astype(float).where(r[F].notna().all(1))
    else:
        P = pd.DataFrame({f: fl(r[f] > r["US"], r[f], r["US"]) for f in F})
    return P.shift(1), Rm


def svxy(a, b, under=True):
    x, y = vol(a), vol(b).reindex(vol(a).index)
    return one("SVXY", fl((x < y) if under else (x >= y), x, y).shift(1))


def junk_carry():
    d = pd.read_csv(need(os.path.join(DATA, "fred", "BAA10Y.csv"), "no Baa spread file"))
    s = aux(pd.Series(pd.to_numeric(d.iloc[:, 1], errors="coerce").values, pd.to_datetime(d.iloc[:, 0])).dropna())
    Rm = pd.DataFrame({f: R(f) for f in ("HYG", "JNK")}).dropna()
    s = s.reindex(Rm.index, method="ffill").shift(2)
    f = fl(s > s.rolling(252).median(), s.rolling(252).median()).shift(1)
    return pd.DataFrame({k: f for k in Rm}), Rm


def slow(kind):
    Rm = pd.DataFrame({f: R(f) for f in SLOW}).dropna()
    P = {}
    for f, c in SLOW.items():
        rc = R(c).reindex(Rm.index)
        if kind == "up":
            P[f] = fl(rc > rc.rolling(252).quantile(0.8), rc.rolling(252).quantile(0.8)).shift(1)
        elif kind == "down":
            P[f] = (1 - fl(rc < rc.rolling(252).quantile(0.2), rc.rolling(252).quantile(0.2))).shift(1)
        else:
            P[f] = fl(Rm[f] > 0, Rm[f]).shift(1)
    return pd.DataFrame(P), Rm


def own_up(funds):
    Rm = pd.DataFrame({f: R(f) for f in funds}).dropna()
    return pd.DataFrame({f: fl(Rm[f] > 0, Rm[f]).shift(1) for f in funds}), Rm


def after_btc(funds, thr, weeknight=False):
    Rm = pd.DataFrame({f: bars(f).c / bars(f).o - 1 for f in funds}).dropna()
    m, wn = btc_overnight(Rm.index)
    f = fl(((m >= thr) if thr > 0 else (m <= thr)) & (wn if weeknight else True), m)
    return pd.DataFrame({k: f for k in funds}), Rm


def level(x, up=False):
    k = np.floor(np.log10(x))
    m = x / 10 ** k
    lo = np.where(m >= 5, 5, np.where(m >= 2, 2, 1)) * 10 ** k
    hi = np.where(m >= 5, 10, np.where(m >= 2, 5, 2)) * 10 ** k
    return pd.Series(hi if up else lo, x.index)


def coins(f):
    """f(bars, dollar volume) -> position (already lagged), for each of the 8 coins."""
    V = coin_vol()
    P = pd.DataFrame({s: f(bars(s), V[s].reindex(bars(s).index)) for s in ALT})
    return P, pd.DataFrame({s: R(s) for s in ALT})


def vwap(d, v, n):
    return (d.c * v).rolling(n, min_periods=n).sum() / v.rolling(n, min_periods=n).sum()


def r_round(d, v):
    mx = d.c.shift(1).rolling(30).max()
    return fl(level(d.c) > level(mx.fillna(d.c)), mx).rolling(5).max().shift(1)


def r_under(d, v):
    mx = d.c.shift(1).rolling(30).max()
    return (1 - fl((d.c >= 0.95 * level(d.c, True)) & (mx < level(d.c, True)), mx)).shift(1)


def r_reclaim(d, v):
    w = vwap(d, v, 180)
    below = fl(d.c < w, w)
    return fl((d.c > w) & (below.shift(1).rolling(30).sum() == 30), w, below.shift(1).rolling(30).sum()).rolling(10).max().shift(1)


def r_overhead(d, v):
    c, vv, out = d.c.values, v.values, np.full(len(d), np.nan)
    for t in range(180, len(d)):
        w = vv[t - 180:t]
        if np.isfinite(w).all() and w.sum() > 0:
            out[t] = w[c[t - 180:t] > c[t]].sum() / w.sum()
    s = pd.Series(out, d.index)
    return fl(s < 0.10, s).shift(1)


def r_liquid(d, v):
    a = (d.c.pct_change().abs() / v).rolling(30).mean()
    return fl(a < a.rolling(365).median(), a.rolling(365).median()).shift(1)


def last_year_close(d):
    y = d.c.groupby(d.index.year).last()
    prev = pd.Series(d.index.year - 1, d.index).map(y)
    return fl(d.c > prev, prev).shift(1)


def group_rule(names, f):
    return pd.DataFrame({s: f(bars(s)) for s in names}), pd.DataFrame({s: R(s) for s in names})


def all_coins(flag):
    """One market-wide flag (dated, known at that day's close) -> all 8 coins the next day."""
    Rm = pd.DataFrame({s: R(s) for s in ALT}).dropna()
    f = flag.reindex(Rm.index).shift(1)
    return pd.DataFrame({s: f for s in ALT}), Rm


def usdc():
    d = pd.read_csv(need(os.path.join(D10, "usdc_usdt.csv"), "USDC/USDT not downloaded (--fetch)"), index_col=0, parse_dates=True)
    return aux(d["close"])


def peg_tilt():
    u = usdc().rolling(7, min_periods=7).mean()
    return fl(u < u.rolling(90, min_periods=60).median(), u.rolling(90, min_periods=60).median())


def peg_stress():
    u = usdc()
    return 1 - fl((u - 1).abs() >= 0.001, u)


def below_median(s, low=True):
    m = s.rolling(365, min_periods=365).median()
    return fl((s < m) if low else (s >= m), m)


def fund_spread():
    return aux(b3.fund_panel().rolling(7, min_periods=7).mean().std(axis=1))


def fut_share():
    d = pd.read_csv(need(os.path.join(b4.D4, "perp_vol.csv"), "futures volume not downloaded"), parse_dates=["date"])
    V = d.pivot_table(index="date", columns="sym", values="qv", aggfunc="last")
    cp, Q = b3.coin_panel(), b4.coin_q()
    cols = [cp["col"][s] for s in V.columns if s in cp["col"]]
    spot = pd.Series(np.nansum(Q[:, cols], 1), cp["dates"])
    return aux((V.sum(1).rolling(7).sum() / spot.rolling(7).sum().reindex(V.index)).dropna())


def coin_corr():
    Rm = pd.DataFrame({s: R(s) for s in ALT}).dropna()
    return pd.concat([Rm[s].rolling(30).corr(Rm["BTCUSDT"]) for s in ALT if s != "BTCUSDT"], axis=1).mean(1)


def credit(calm):
    h, s = C("HYG").pct_change(5), C("SPY").pct_change(5).reindex(C("HYG").index)
    q = lambda x, p: x.rolling(252).quantile(p)  # noqa: E731
    if calm:
        return one("SPY", fl((h >= q(h, 0.6)) & (s <= q(s, 0.4)), q(h, 0.6), q(s, 0.4)).shift(1))
    return one("SPY", (1 - fl((h <= q(h, 0.4)) & (s >= q(s, 0.6)), q(h, 0.4), q(s, 0.6))).shift(1))


def sector_stocks():
    m = {"XLK": ["AAPL", "MSFT", "IBM"], "XLE": ["XOM"], "XLF": ["JPM", "GS"], "XLP": ["WMT"], "XLV": ["JNJ"], "XLY": ["AMZN"]}
    return pd.DataFrame({f: cheap3(f, c) for f, c in m.items()}), pd.DataFrame({f: R(f) for f in m})


def lagging_alt(G):
    b2h = b7.chg(G["views"][G["names"].index("BTCUSDT")], 2)
    return pd.DataFrame({i: (b7.nxt(fl((b2h >= 0.02) & (b7.chg(v, 2) < 0.5 * b2h), b2h, b7.chg(v, 2)), 2) if G["names"][i] != "BTCUSDT" else b2h * 0)
                         for i, v in enumerate(G["views"])}).values


b7.SPECS[725] = ("coins an hour behind Bitcoin", "CH8", lagging_alt, {})
F, S, CO = 0.0001, 0.0005, 0.001
# sid -> (name, family, builder -> (P, R), cost per side, periods a year, round trip each day?)
SIG = {
    701: ("share-class twins", 1, lambda: twins(TW), S, 252, False),
    702: ("junk-fund twins", 1, lambda: twins([("HYG", "JNK")]), F, 252, False),
    703: ("gold-fund twins", 1, lambda: twins([("GLD", "IAU")]), F, 252, False),
    704: ("Treasury-fund twins", 1, lambda: twins([("TLT", "VGLT")]), F, 252, False),
    705: ("S&P fund cheap to its sectors", 1, lambda: one("SPY", cheap3("SPY", b5.GROUPS["SECT"][0])), F, 252, False),
    706: ("EFA cheap to its countries", 1, lambda: one("EFA", cheap3("EFA", ["EWJ", "EWU", "EWG", "EWA"])), F, 252, False),
    707: ("EEM cheap to its countries", 1, lambda: one("EEM", cheap3("EEM", ["FXI", "EWY", "EWT", "EWZ"])), F, 252, False),
    708: ("dollar fund cheap to currency funds", 1, lambda: one("UUP", cheap3("UUP", ["FXE", "FXY", "FXB"])), F, 252, False),
    709: ("aggregate bond fund cheap to its parts", 1, lambda: one("AGG", cheap3("AGG", ["IEF", "LQD", "SHY", "TLT"])), F, 252, False),
    710: ("sector cheap to its biggest stocks", 1, sector_stocks, F, 252, False),
    748: ("country twins", 1, lambda: twins([("EWA", "EWC"), ("EWY", "EWT"), ("EWG", "EWU")]), F, 252, False),
    749: ("industry twins", 1, lambda: twins([("JPM", "GS"), ("AAPL", "MSFT"), ("AMZN", "WMT")]), S, 252, False),
    711: ("oil fund in backwardation", 2, lambda: one("USO", (lambda y: fl(y >= 0, y).shift(1))(roll_yield("USO", "DCOILWTICO"))), F, 252, False),
    712: ("oil fund in contango", 2, lambda: one("USO", (lambda y: fl(y < 0, y).shift(1))(roll_yield("USO", "DCOILWTICO"))), F, 252, False),
    713: ("gas fund in backwardation", 2, lambda: one("UNG", (lambda y: fl(y >= 0, y).shift(1))(roll_yield("UNG", "DHHNGSP"))), F, 252, False),
    714: ("currency carry, best two", 2, lambda: fx(True), F, 252, False),
    715: ("currency carry, each fund", 2, lambda: fx(False), F, 252, False),
    716: ("short volatility in contango", 2, lambda: svxy("VIX", "VIX3M"), S, 252, False),
    717: ("short volatility in backwardation", 2, lambda: svxy("VIX", "VIX3M", False), S, 252, False),
    745: ("short volatility, near end calm", 2, lambda: svxy("VIX9D", "VIX"), S, 252, False),
    718: ("junk bonds when paid more", 2, junk_carry, F, 252, False),
    719: ("slow bond funds after their cousin rose", 3, lambda: slow("up"), F, 252, False),
    720: ("slow bond funds after their cousin fell: out", 3, lambda: slow("down"), F, 252, False),
    721: ("slow bond funds after their own up day", 3, lambda: slow("own"), F, 252, False),
    722: ("fast funds after their own up day (control)", 3, lambda: own_up(["TLT", "IEF", "SPY", "GLD"]), F, 252, False),
    723: ("crypto stocks after Bitcoin rose overnight", 3, lambda: after_btc(["MSTR", "MARA", "RIOT"], 0.03), S, 252, True),
    724: ("crypto stocks after Bitcoin fell overnight", 3, lambda: after_btc(["MSTR", "MARA", "RIOT"], -0.03), S, 252, True),
    750: ("index funds after Bitcoin fell on a weeknight", 3, lambda: after_btc(b5.GROUPS["IDX"][0], -0.02, True), F, 252, True),
    726: ("fresh close above a round number", 4, lambda: coins(r_round), CO, 365, False),
    727: ("just under a round number: out", 4, lambda: coins(r_under), CO, 365, False),
    728: ("above the holders' cost", 4, lambda: coins(lambda d, v: fl(d.c > vwap(d, v, 180), vwap(d, v, 180)).shift(1)), CO, 365, False),
    729: ("back above the holders' cost", 4, lambda: coins(r_reclaim), CO, 365, False),
    730: ("far under the holders' cost", 4, lambda: coins(lambda d, v: fl(d.c < 0.7 * vwap(d, v, 365), vwap(d, v, 365)).shift(1)), CO, 365, False),
    731: ("little supply overhead", 4, lambda: coins(r_overhead), CO, 365, False),
    732: ("above last year's close, index funds", 4, lambda: group_rule(b5.GROUPS["IDX"][0], last_year_close), F, 252, False),
    733: ("above last year's close, 8 coins", 4, lambda: group_rule(ALT, last_year_close), CO, 365, False),
    734: ("dollar coins: USDT in demand", 5, lambda: all_coins(peg_tilt()), CO, 365, False),
    735: ("dollar coins off their peg: out", 5, lambda: all_coins(peg_stress()), CO, 365, False),
    736: ("funding evenly spread", 5, lambda: all_coins(below_median(fund_spread())), CO, 365, False),
    737: ("futures share low", 5, lambda: all_coins(below_median(fut_share())), CO, 365, False),
    738: ("coins moving on their own", 5, lambda: all_coins(below_median(coin_corr())), CO, 365, False),
    739: ("coins moving as one", 5, lambda: all_coins(below_median(coin_corr(), False)), CO, 365, False),
    746: ("coins while liquid", 5, lambda: coins(r_liquid), CO, 365, False),
    740: ("credit calm, stocks weak", 6, lambda: credit(True), F, 252, False),
    741: ("credit weak, stocks calm: out", 6, lambda: credit(False), F, 252, False),
    742: ("oil stocks cheap to oil", 6, lambda: gap_low("XLE", "USO"), F, 252, False),
    743: ("property cheap to bonds", 6, lambda: gap_low("VNQ", "TLT"), F, 252, False),
    744: ("utilities cheap to bonds", 6, lambda: gap_low("XLU", "TLT"), F, 252, False),
    747: ("inflation bonds cheap to Treasuries", 6, lambda: gap_low("TIP", "IEF"), F, 252, False),
}
NAMES = {**{i: v[0] for i, v in SIG.items()}, 725: "coins an hour behind Bitcoin"}
assert sorted(NAMES) == list(range(701, 751)), sorted(set(range(701, 751)) ^ set(NAMES))
FAMS = ("twins and baskets", "carry", "stale prices and venues", "anchors", "coin market structure", "capital structure and parity")
FAMILY = {**{i: FAMS[v[1] - 1] for i, v in SIG.items()}, 725: FAMS[2]}


def make(sid):
    if sid == 725:
        return b7.gsig(725)
    name, _, fn, cost, ann, rt = SIG[sid]
    P, Rm = fn()
    return panel_sig(sid, name, P, Rm, cost, ann, rt)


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
    older = [] if sb.NOISE else [r for d in ["signal_bench"] + [f"signal_bench{k}" for k in range(2, 10)]
                                 for r in b8.load_dir(os.path.join(ROOT, "out", d)) if "missing" not in r]
    print(f"\n  SIGNAL BENCH, BATCH 10 {'-- FAKE PRICES (nothing should be kept)' if sb.NOISE else '-- real data'}: {len(ran)} signals judged"
          + (f", {len(left)} not yet run ({', '.join('#%d' % i for i in left)})" if left else ""))
    if not ran:
        return
    pool = ran + older
    ok_all = sb.bh_pass([r["p"] for r in pool])
    keeps = []
    for fam in FAMS:
        print(f"\n  {fam.upper()}")
        print(f"  {'#':>3s} {'signal':46s} {'from':10s} {'to':10s} {'score':>6s} {'1st half':>8s} {'2nd half':>8s} {'2x cost':>7s} {'own Sharpe':>10s} {'luck p':>7s}  verdict")
        for r, o in sorted([z for z in zip(ran, ok_all[:len(ran)]) if FAMILY[z[0]["id"]] == fam], key=lambda z: z[0]["p"]):
            v = b6.verdict(r, o)
            keeps += [r["id"]] if v == "KEEP" else []
            print(f"  {r['id']:>3d} {r['name'][:46]:46s} {r['start']:10s} {r['end']:10s} {r['T']:>+6.2f} {r['T_h1']:>+8.2f} {r['T_h2']:>+8.2f} {r['T_2x']:>+7.2f}"
                  f" {r['own_sh']:>+10.2f} {r['p']:>7.4f}  {v}")
    print()
    for r in sorted(ran, key=lambda z: z["id"]):
        i = "; ".join(f"{k}: {v}" for k, v in r.get("info", {}).items() if v != "")
        if i or r.get("note"):
            print(f"      #{r['id']} {i}{' | ' if i and r.get('note') else ''}{r.get('note', '')}")
    print(f"\n  score = Sharpe of (signal - the same things at the signal's average size). luck p = share of {ran[0]['K']} broken versions scoring at least as well."
          f"\n  KEEP = passes a {sb.FDR:.0%} false-discovery cut across all {len(pool)} signals judged in batches 1-10, score > 0 in both halves and at double costs,"
          f" own return positive at double costs, 100+ active periods.")
    print(f"  VERDICT, BATCH 10: {('KEEP ' + ', '.join('#%d' % i for i in sorted(keeps))) if keeps else 'nothing kept'}")
    for r in res:
        if "missing" in r:
            print(f"  NOT RUN #{r['id']}: {r['missing']}")


def status(only=()):
    for sid in sorted(NAMES):
        if only and sid not in only:
            continue
        try:
            s = make(sid)
            print(f"  #{sid:<3d} ready   {NAMES[sid]:46s} {str(s['index'][0])[:10]} -> {str(s['index'][-1])[:10]}  ({len(s['index'])} periods, {s['n_act']} active)", flush=True)
        except Missing as e:
            print(f"  #{sid:<3d} MISSING {e}", flush=True)


def check(only=()):
    """Cut the last 300 days off every price file and every outside series at AUX_END: positions up to 2025-04-15 must not change."""
    bad, n = 0, 0
    for sid in sorted(SIG):
        if only and sid not in only:
            continue
        try:
            b5.CUT = 0
            b7._RAW.clear()
            P1 = SIG[sid][2]()[0]
            b5.CUT = 300
            P2 = SIG[sid][2]()[0]
        finally:
            b5.CUT = 0
        P2 = P2[P2.index <= pd.Timestamp("2025-04-15")].iloc[:-25]
        a, b = P1.reindex(P2.index).values.astype(float), P2.values.astype(float)
        diff = int(((np.isnan(a) != np.isnan(b)) | (np.abs(np.nan_to_num(a) - np.nan_to_num(b)) > 1e-9)).sum())
        n += 1
        bad += diff > 0
        if diff:
            print(f"  #{sid} {NAMES[sid]}: {diff} POSITIONS CHANGE -> USES LATER DATA", flush=True)
    print(f"  CHECK ({n} daily rules) " + ("OK: none uses later data" if not bad else f"FAILED for {bad} signal(s)"))
    b7.check({725} if not only or 725 in only else set())


def smoke():
    ok = True
    x = pd.Series([0.9, 1.0, 1.99, 2.0, 4.99, 5.0, 37.0, 0.021, 68000.0])
    good = list(level(x)) == [0.5, 1.0, 1.0, 2.0, 2.0, 5.0, 20.0, 0.02, 50000.0] and list(level(x, True)) == [1.0, 2.0, 2.0, 5.0, 5.0, 10.0, 50.0, 0.05, 100000.0]
    ok &= bool(good)
    print(f"  round-number grid: the level under and over a price are right (37 -> 20 and 50; 68,000 -> 50,000 and 100,000) -> {'ok' if good else 'BAD'}")
    z = pd.Series([0, -2.5, -1, -0.1, 0.2, 0.5, -3, 0.1])
    good = list(latch(z < -2, z >= 0)) == [0, 1, 1, 1, 0, 0, 1, 0]
    ok &= bool(good)
    print(f"  twins: a leg is held from 'cheap' until the gap has closed, then dropped -> {'ok' if good else 'BAD'}")
    g = np.random.default_rng(4)
    idx = pd.bdate_range("2012-01-01", periods=2500)
    n = len(idx)
    base = g.normal(0, 0.01, n)
    noise = g.normal(0, 0.006, n)
    a = 100 * np.cumprod(1 + base)
    b = a * np.exp(np.cumsum(noise) - np.cumsum(np.r_[0, noise[:-1]]))                # b = a times a one-day wobble: gaps close the next day
    for nm, c in (("_ta", a), ("_tb", b)):
        b5._B[(nm, 0)] = pd.DataFrame({"o": c, "h": c, "l": c, "c": c}, idx)
    P, Rm = twins([("_ta", "_tb")])
    s = panel_sig(1, "t", P, Rm, 0.0001)
    T = sb.score("edge", *s["run"](), 252)
    nul = [sb.score("edge", *s["run"](1.0, g), 252) for _ in range(200)]
    good = T > np.percentile(nul, 99)
    ok &= bool(good)
    print(f"  twins: a planted one-day wobble between two legs is found (score {T:+.2f}, broken versions' 99th pct {np.percentile(nul, 99):+.2f}) -> {'ok' if good else 'BAD'}")
    comps = []
    for k in range(3):
        c = 100 * np.cumprod(1 + g.normal(0, 0.01, n))
        b5._B[(f"_c{k}", 0)] = pd.DataFrame({"o": c, "h": c, "l": c, "c": c}, idx)
        comps.append(pd.Series(c, idx).pct_change().fillna(0).values)
    f = 100 * np.cumprod(1 + 0.5 * comps[0] + 0.3 * comps[1] + 0.2 * comps[2] + np.r_[0, np.diff(g.normal(0, 0.001, n))])
    b5._B[("_f", 0)] = pd.DataFrame({"o": f, "h": f, "l": f, "c": f}, idx)
    e = resid("_f", ["_c0", "_c1", "_c2"]).dropna()
    good = e.std() < 0.003 and abs(e.autocorr(1)) > 0.3
    ok &= bool(good)
    print(f"  baskets: the fund's return less its parts leaves only the planted wobble (size {e.std() * 100:.2f}%, next-day link {e.autocorr(1):+.2f}) -> {'ok' if good else 'BAD'}")
    d = pd.DataFrame({"c": [10.0, 12, 11, 13, 9, 14]}, pd.to_datetime(["2020-06-30", "2020-12-31", "2021-01-04", "2021-12-31", "2022-01-03", "2022-01-04"]))
    good = list(last_year_close(d).fillna(-1)) == [-1, -1, -1, 0, 1, 0]
    ok &= bool(good)
    print(f"  last year's close: the comparison uses the prior year's final close and acts a day later -> {'ok' if good else 'BAD'}")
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
