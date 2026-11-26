#!/usr/bin/env python3
"""KPERP forward paper test. Standalone: python3 forward.py   (needs pandas, numpy; public endpoints only)

Rules frozen in PREREG2.md (sha256 6b58f583...) on 2026-11-24. Only trades entered after FREEZE count.
It replays Kalshi's recorded 1-minute bid/ask, so running it on any later date gives the same ledger.
  Crash bounce: 15 coin perps, hourly. Long for 6 hours after any hour whose 6-hour mid return is -6% or worse
                (later falls extend). Buy at the next usable ask, sell at the next usable bid, 4 bp a side.
                Account: 1/40 of its value per trade, marked every hour.
  S&P bounce  : SPY daily bar shows three down closes in a row, or a close in the bottom fifth of the day's range
                -> buy the US500 perp at its 16:00 New York ask, sell at the next trading day's 16:00 bid;
                0.24 bp a side + 1 bp funding. No leverage.
H2 and H3 found no size or leverage that keeps the worst drop within 10%, so the smallest tested size (1/40) and 1x
are used here; that replaces "w*" and "L*" in PREREG2 and is recorded as a deviation.
First read after 50 crash-bounce trades or 2027-05-24. Continue only if crash-bounce mean net > 0 with a worst marked
drop of 10% or less, and S&P mean net > 0.

Added 2026-11-25 (PREREG5, frozen separately; the two bots above are unchanged):
  Crowd fade  : Binance futures long/short ACCOUNT ratio (BTC ETH SOL) enters its lowest 5% of 30 days -> long 24h;
                highest 5% -> short 24h. Filled at the Kalshi perp quote two minutes after the stamp, 4 bp a side,
                10% of the account per trade per coin. Counting from 2026-11-25 07:00 UTC. First read after 100 trades
                or 2027-05-25. Continue only if mean net > 0 and worst marked drop is 10% or less.
"""
import json, time, datetime as dt, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd

FREEZE = pd.Timestamp("2026-11-24 22:30", tz="UTC")
COINS = "BTC ETH SOL XRP DOGE ADA LTC BNB LINK BCH NEAR AAVE UNI ZEC SUI".split()
KB = "https://external-api.kalshi.com/trade-api/v2/margin"
W, FEE, IDX_FEE, FUND = 1 / 40, 4.0, 0.24, 1.0


def http(url, tries=6):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 kperp"}), timeout=40) as r:
                return json.loads(r.read())
        except Exception:
            time.sleep(1 + i)
    raise RuntimeError("failed " + url)


def candles(ticker, start):
    s, now = int(start.timestamp()), int(time.time()) // 60 * 60
    chunks = [(a, min(a + 4999 * 60, now)) for a in range(s, now, 5000 * 60)]
    get = lambda c: http(f"{KB}/markets/{ticker}/candlesticks?start_ts={c[0]}&end_ts={c[1]}&period_interval=1").get("candlesticks", [])
    with ThreadPoolExecutor(3) as ex:
        res = [x for r in ex.map(get, chunks) for x in r]
    f = lambda v: float(v) if v not in (None, "") else np.nan
    d = pd.DataFrame([(x["end_period_ts"], f((x.get("bid") or {}).get("close")), f((x.get("ask") or {}).get("close"))) for x in res], columns=["ts", "bc", "ac"])
    d["t"] = pd.to_datetime(d.ts, unit="s", utc=True)
    d = d.drop_duplicates("t").set_index("t").sort_index()
    d = d.reindex(pd.date_range(d.index[0], d.index[-1], freq="1min"))
    bad = d.bc.isna() | d.ac.isna() | (d.bc <= 0) | (d.ac <= 0) | (d.ac < d.bc) | ((d.ac / d.bc - 1) > 0.01)
    d.loc[bad, ["bc", "ac"]] = np.nan
    d["bid"], d["ask"] = d.bc.bfill(), d.ac.bfill()               # fills happen at the next usable quote
    d["mid"] = (d.bc.ffill() + d.ac.ffill()) / 2
    return d


def crash_bounce():
    frames = {}
    for c in COINS:
        k = candles(f"KX{c}PERP", FREEZE - pd.Timedelta(hours=7))
        frames[c] = k[k.index.minute == 0][["mid", "bid", "ask"]].dropna()
    idx = pd.DatetimeIndex(sorted(set().union(*[f.index for f in frames.values()])))
    rows, cash, eq = [], 1.0, []
    units = {c: 0.0 for c in COINS}; open_ = {}
    until = {c: None for c in COINS}
    for t in idx:
        for c in COINS:
            f = frames[c]
            if t not in f.index: continue
            i = f.index.get_loc(t)
            trig = i >= 6 and f.mid.iloc[i] / f.mid.iloc[i - 6] - 1 <= -0.06
            if c in open_ and not trig and t >= until[c]:          # hold over: sell at the bid
                e = open_.pop(c); px = f.bid.iloc[i]
                cash += units[c] * px * (1 - FEE / 1e4); units[c] = 0.0
                rows.append(dict(bot="crash", what=c, t_in=e[0], t_out=t, px_in=e[1], px_out=px, net_bp=(px / e[1] - 1) * 1e4 - 2 * FEE))
            if trig and t > FREEZE:
                until[c] = t + pd.Timedelta(hours=6)
                if c not in open_ and (len(open_) + 1) * W <= 1:
                    val = cash + sum(units[k] * frames[k].mid.asof(t) for k in open_)
                    px = f.ask.iloc[i]; units[c] = W * val / (px * (1 + FEE / 1e4)); cash -= W * val; open_[c] = (t, px)
        eq.append(cash + sum(units[k] * frames[k].mid.asof(t) for k in open_))
    eq = pd.Series(eq, index=idx)
    for c, e in open_.items():
        rows.append(dict(bot="crash", what=c, t_in=e[0], t_out=pd.NaT, px_in=e[1], px_out=np.nan, net_bp=np.nan))
    return rows, eq


def sp_bounce():
    p1 = int((FREEZE - pd.Timedelta(days=20)).timestamp())
    r = http(f"https://query1.finance.yahoo.com/v8/finance/chart/SPY?period1={p1}&period2={int(time.time())}&interval=1d")["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    d = pd.DataFrame({k: q[k] for k in ("high", "low", "close")}, index=pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("America/New_York").normalize()).dropna()
    today = pd.Timestamp.now(tz="America/New_York")
    if len(d) and d.index[-1].date() == today.date() and today.hour < 16:
        d = d.iloc[:-1]                                            # today's bar is not finished
    dn = d.close < d.close.shift(1)
    sig = (dn & dn.shift(1) & dn.shift(2)) | (((d.close - d.low) / (d.high - d.low)) < 0.2)
    k = candles("KXUS500PERP", FREEZE - pd.Timedelta(days=1)).tz_convert("America/New_York")
    rows = []
    days = list(d.index)
    for n, day in enumerate(days):
        t_in = day + pd.Timedelta(hours=16)
        if not sig.loc[day] or t_in <= FREEZE or t_in not in k.index: continue
        px_in = k.ask.loc[t_in]
        nxt = days[n + 1] + pd.Timedelta(hours=16) if n + 1 < len(days) else None
        if nxt is None or nxt not in k.index:
            rows.append(dict(bot="S&P", what="US500", t_in=t_in, t_out=pd.NaT, px_in=px_in, px_out=np.nan, net_bp=np.nan)); continue
        px_out = k.bid.loc[nxt]
        rows.append(dict(bot="S&P", what="US500", t_in=t_in, t_out=nxt, px_in=px_in, px_out=px_out, net_bp=(px_out / px_in - 1) * 1e4 - 2 * IDX_FEE - FUND))
    return rows


CROWD_FREEZE = pd.Timestamp("2026-11-25 07:00", tz="UTC")       # PREREG5 (sha256 in logs/prereg5.sha256)
CROWD_W, CROWD_FEE = 0.10, 4.0


def crowd_ratio(sym, start):
    """Binance futures global long/short account ratio, 5-minute, from the public daily files."""
    import io, zipfile
    days = pd.date_range(start.normalize(), pd.Timestamp.now(tz="UTC").normalize(), freq="1D")
    def get(day):
        u = f"https://data.binance.vision/data/futures/um/daily/metrics/{sym}/{sym}-metrics-{day:%Y-%m-%d}.zip"
        for i in range(4):
            try:
                with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 kperp"}), timeout=40) as r:
                    z = zipfile.ZipFile(io.BytesIO(r.read())); return pd.read_csv(z.open(z.namelist()[0]), usecols=["create_time", "count_long_short_ratio"])
            except urllib.error.HTTPError as e:
                if e.code == 404: return None
            except Exception:
                time.sleep(1 + i)
        return None
    with ThreadPoolExecutor(8) as ex:
        res = [x for x in ex.map(get, days) if x is not None]
    d = pd.concat(res); d["t"] = pd.to_datetime(d.create_time, utc=True).dt.floor("5min")
    r = d.drop_duplicates("t").set_index("t").count_long_short_ratio.sort_index()
    return r.reindex(pd.date_range(r.index[0], r.index[-1], freq="5min")).ffill(limit=12)


def crowd_fade():
    import urllib.error
    rows, tot = [], None
    for c in ("BTC", "ETH", "SOL"):
        r = crowd_ratio(c + "USDT", CROWD_FREEZE - pd.Timedelta(days=34))
        lo = r.rolling(8640, min_periods=2880).quantile(.05).shift(1); hi = r.rolling(8640, min_periods=2880).quantile(.95).shift(1)
        inlo, inhi = r <= lo, r >= hi
        sig = pd.Series(0, index=r.index); sig[inlo & ~inlo.shift(1, fill_value=False)] = 1; sig[inhi & ~inhi.shift(1, fill_value=False)] = -1
        sig = sig[sig != 0]; sig = sig[sig.index > CROWD_FREEZE]
        k = candles(f"KX{c}PERP", CROWD_FREEZE - pd.Timedelta(hours=1))
        last = k.index[-1]
        for arm in ("A", "B"):
            free = CROWD_FREEZE
            pos = pd.Series(0.0, index=k.index[k.index.minute % 5 == 0])
            cost = pd.Series(0.0, index=pos.index)
            for t, s in sig.items():
                te = t + pd.Timedelta(minutes=2) if arm == "A" else t.normalize() + pd.Timedelta(days=1, hours=3)
                if te < free or te not in k.index: continue
                tx = te + pd.Timedelta(hours=24); free = tx
                px_in = k.ask[te] if s > 0 else k.bid[te]
                if tx > last or tx not in k.index:
                    rows.append(dict(bot="crowd " + arm, what=c + (" long" if s > 0 else " short"), t_in=te, t_out=pd.NaT, px_in=px_in, px_out=np.nan, net_bp=np.nan))
                else:
                    px_out = k.bid[tx] if s > 0 else k.ask[tx]
                    rows.append(dict(bot="crowd " + arm, what=c + (" long" if s > 0 else " short"), t_in=te, t_out=tx, px_in=px_in, px_out=px_out, net_bp=s * (px_out / px_in - 1) * 1e4 - 2 * CROWD_FEE))
                if arm == "A":
                    pos[(pos.index > te) & (pos.index <= tx)] = s
                    i = pos.index.searchsorted(te); cost.iloc[min(i, len(cost) - 1)] += 2 * CROWD_FEE / 1e4
            if arm == "A":
                ret = k.mid.reindex(pos.index).pct_change().fillna(0)
                pnl = CROWD_W * (pos * ret - cost)
                tot = pnl if tot is None else tot.add(pnl, fill_value=0)
    eq = (1 + tot[tot.index > CROWD_FREEZE]).cumprod() if tot is not None else pd.Series(dtype=float)
    return rows, eq


if __name__ == "__main__":
    cr, eq = crash_bounce()
    sp = sp_bounce()
    led = pd.DataFrame(cr + sp, columns=["bot", "what", "t_in", "t_out", "px_in", "px_out", "net_bp"])
    print(f"KPERP forward paper test, run {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%M} UTC; counting from {FREEZE:%Y-%m-%d %H:%M} UTC ({max(0, (pd.Timestamp.now(tz='UTC') - FREEZE).days)} days)")
    for b in ("crash", "S&P"):
        x = led[led.bot == b]; done = x.dropna(subset=["net_bp"])
        line = f"  {b}: closed trades {len(done)}, open {len(x) - len(done)}"
        if len(done):
            line += f", mean net {done.net_bp.mean():+.1f} bp, win {(done.net_bp > 0).mean():.2f}, worst {done.net_bp.min():+.0f} bp"
        print(line)
    if len(eq):
        print(f"  crash-bounce account at 1/40 a trade: {eq.iloc[-1] - 1:+.2%}, worst marked drop {(eq / eq.cummax() - 1).min():.2%}")
    print(led.to_string(index=False) if len(led) else "  no trades yet")
    cw, ceq = crowd_fade()
    cl = pd.DataFrame(cw, columns=["bot", "what", "t_in", "t_out", "px_in", "px_out", "net_bp"])
    print(f"\nCrowd fade (PREREG5), counting from {CROWD_FREEZE:%Y-%m-%d %H:%M} UTC. Arm A = as registered; arm B = entered 03:00 UTC next day (what a US bot reading Binance's daily file could do)")
    for b in ("crowd A", "crowd B"):
        x = cl[cl.bot == b]; done = x.dropna(subset=["net_bp"])
        line = f"  {b}: closed trades {len(done)}, open {len(x) - len(done)}"
        if len(done):
            line += f", mean net {done.net_bp.mean():+.1f} bp, win {(done.net_bp > 0).mean():.2f}, worst {done.net_bp.min():+.0f} bp"
        print(line)
    if len(ceq):
        print(f"  crowd-fade account (arm A, 10% a trade per coin): {ceq.iloc[-1] - 1:+.2%}, worst marked drop {(ceq / ceq.cummax() - 1).min():.2%}")
    print(cl.to_string(index=False) if len(cl) else "  no crowd trades yet")
