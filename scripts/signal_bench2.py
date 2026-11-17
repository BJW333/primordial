"""
signal_bench2.py -- BATCH 2 of the signal scorecard: 28 more signals, every one testable from free
data that is on disk or downloads with --fetch. Same scorecard and judge as scripts/signal_bench.py.

PRE-REGISTERED 2026-11-17 (Blake, 2026-11-16 23:27 ET: "50 signal ideas ... testable with data that
is accessible to you ... write a script to test all 50"). Batch 1 (another chat, same evening) judged
22 of its 50 ideas; 27 needed data it did not have. This batch brings the count judged to 50: 23 new
ideas (51-73) and 5 of batch 1's untested ones made testable (4, 12, 19, 37, 46). Every rule, cost,
window, luck test and the pass rule below was fixed before any real-data run. No tuning after.

SCORECARD (unchanged from batch 1; see signal_bench.py)
  edge signals: score T = Sharpe of (signal - comparison). dial signals: T = Sharpe(signal) - Sharpe(
  fixed size). Luck p = share of 1,000 broken versions (signal moved in time, or random stocks /
  coins / funds in its place) scoring at least as well.
  KEEP = all of: (1) p passes a 10% false-discovery cut across EVERY signal judged in BOTH batches
  (stricter than batch 1, which cut across its own 22); (2) T > 0 in both halves; (3) T > 0 at double
  costs; (4) edge signals: own return after double costs positive; (5) >= 100 active periods.
  A KEEP is a candidate for a strategy test, not a strategy.

STOCK UNIVERSE for 4, 12, 70, 71, 72: US stocks with a 63-day median of $50M+ traded a day AND an
  unadjusted price of $10+ (this is the fix for batch 1's #1, whose picks were former penny stocks).
  Prices: data/us_universe (includes delisted names, 2016-2026); opens and unadjusted prices:
  data/play_orb/daily.parquet. Costs 5 bp a side.
EARNINGS DATES (4, 12, 72): approximated from the SEC form index on disk. For each 10-Q / 10-K, the
  8-K filed in the 35 days up to it with the largest volume jump (that day or the next, against the
  prior 20 days) is taken as the announcement; if there is none, the 10-Q / 10-K date. Known flaw:
  some dates will be wrong, which weakens real effects. It is the only free source without an e-mail.

SIGNALS (position always uses data known before the period it is held; costs per side in brackets)
 S&P fund / bonds / gold
  51 volatility-managed S&P       size = (median 21-day variance of the prior 3 years) / (variance
       of the last 21 days), capped at 1.5; S&P fund 1993-2026 [1 bp]. dial.
  53 Fed-cycle even weeks         S&P fund on trading days -1..3, 9..13, 19..23, 29..33 counted from
       each scheduled Fed decision (weeks 0, 2, 4, 6 of the cycle), 2003-2026 [1 bp].
  54 day before a holiday         S&P fund on the last trading day before a weekday market holiday.
  55 Treasury month-end, on a fund   long-bond fund (TLT) on the last 4 trading days of each month.
       RELATIVE ALREADY SEEN: flows_screen MONTH_END (0.75 / 0.67) on the same years.
  56 Bitcoin weekend -> Monday    S&P fund from Monday's open to Monday's close, only if Bitcoin rose
       from Friday 21:00 UTC to Monday 13:00 UTC. Mondays only [1 bp; a round trip each time].
  57 oil leads stocks             S&P fund this month only if crude oil fell last month.
  58 copper / gold leads bonds    long-bond fund this month only if copper/gold fell over 3 months.
  59 utilities-led defensive dial half size on days after utilities beat the S&P over 20 days. dial.
  60 gold / platinum              S&P fund this month only if log(gold / platinum) is above its
       median of the prior 60 months.
  37 Fed liquidity                batch 1's rule, unchanged (its download had failed).
  73 Wikipedia fear spike         S&P fund for the 5 days after the combined daily views of the
       pages Recession, Stock market crash, Bear market, Unemployment and Great Depression are
       above the 90th percentile of the prior 180 days (views used one day late).
 Bitcoin
  52 volatility-managed Bitcoin   as 51 with a 30-day variance against its median of the prior 2
       years [10 bp]. dial.
  61 valuation dial (MVRV)        half size when market value / what holders paid (2 days late) is
       above its 80th percentile of the prior 2 years. dial.
  62 miner-stress dial            half size when the 30-day average hash rate is below the 60-day
       (2 days late). dial.
  63 Korean premium dial          half size when the 7-day average premium of Bitcoin in Korea
       (Upbit, won) over Binance is above its 80th percentile of the prior year. dial.
  64 funding froth dial           half size when the 7-day average futures funding rate is above its
       80th percentile of the prior year. dial.
  65 funding carry with a switch  hold Bitcoin and sell the perpetual future against it on days
       after the 7-day funding rate, annualised, is over 10%. Return = funding received minus
       T-bills [20 bp per switch, four legs]. Compared with holding the trade all the time at the
       same average size. Price gaps between the two legs are NOT modelled.
  46 funding clock                Bitcoin for the 2 hours after an 8-hourly funding payment of
       0.03% or more [2.5 bp a side].
  66 hour-of-day persistence      Bitcoin in the 6 hours of the day that did best at the same hour
       over the previous 20 days. No costs (an execution-timing claim, like batch 1's #39).
 Other coins
  67 new-listing sag              short every coin in its 2nd-30th day on Binance ($1M+ a day),
       Bitcoin held against it [10 bp a side on the coin]. Compared with the same trade on coins
       listed 60+ days. Luck: random seasoned coins over the same days.
  68 weekly buying-pressure picker   Mondays 00:00 UTC: of the 10 most-traded coins, the 3 with the
       highest share of volume from aggressive buyers over the past 7 days, held a week [10 bp].
       Compared with all 10. Luck: 3 random.
 Stocks and funds
  69 overnight persistence, funds each month the 5 funds (of ~48 sector, country, bond, commodity
       and currency funds) with the highest average overnight return over the last 63 nights; held
       overnight only [1 bp a side]. Compared with all the funds overnight. Luck: 5 random.
  70 day-night tug of war         each month the 20 universe stocks with the most days in the last
       21 that rose overnight and fell during the day; held a month. Compared with the universe.
  71 volume shock                 each month the 20 universe stocks whose last-5-day volume is
       highest against their prior 60 days; held a month.
  72 earnings-day jump drift      universe stocks that beat the universe by 5%+ over the 3 days
       around their announcement; bought at the close 2 days after, held 40 days. Compared with the
       universe on the same days. Luck: random universe stocks on the same dates.
   4 winners around earnings      CHIMERA's monthly picks, stepping out of a pick for trading days
       2-6 after its announcement [2 bp a side]. Compared with holding the picks throughout at the
       same average size. Luck: the same step-outs moved in time.
  12 expected announcers          each month the universe stocks whose announcement a year earlier
       fell in that calendar month; held the month. Luck: the same number of random stocks.
  19 new-listing quiet period     IPOs (SEC form 424B4, no blank-check companies): bought at the
       close of trading day 12, sold at the close of day 18 [10 bp a side]. Compared with all stocks
       trading $5M+ a day. Luck: random such stocks on the same dates.

USAGE
    python3.10 scripts/signal_bench2.py --smoke
    python3.10 scripts/signal_bench2.py --fetch [--budget 150]     # rerun until it says complete
    python3.10 scripts/signal_bench2.py --status
    python3.10 scripts/signal_bench2.py --run --noise [--budget 150]   # fake prices: must keep nothing
    python3.10 scripts/signal_bench2.py --report --noise
    python3.10 scripts/signal_bench2.py --run [--budget 150] [--only 51,52]
    python3.10 scripts/signal_bench2.py --report | tee logs/signal_bench2.txt
"""
import argparse
import contextlib
import io
import json
import os
import re
import subprocess
import sys
import time
import zipfile

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "archive"))
import signal_bench as sb  # noqa: E402

ROOT, DATA, Missing, need = sb.ROOT, sb.DATA, sb.Missing, sb.need
D2 = os.path.join(DATA, "signal_bench2")
K_NULL = 1000
FUNDS_NOT = {"AAPL", "AMZN", "GOOG", "GS", "IBM", "JNJ", "JPM", "MSFT", "WMT", "XOM"}
WIKI = ["Recession", "Stock_market_crash", "Bear_market", "Unemployment", "Great_Depression"]


def out_dir():
    d = os.path.join(ROOT, "out", "signal_bench2_noise" if sb.NOISE else "signal_bench2")
    os.makedirs(d, exist_ok=True)
    return d


# ------------------------------------------------------------------ downloads
def curl(url, path, t=60, ua="Mozilla/5.0", binary=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    r = subprocess.run(["curl", "-sL", "-m", str(t), "-A", ua, url], capture_output=True)
    if len(r.stdout) > 100:
        open(path, "wb").write(r.stdout)
        return True
    return False


def fetch(budget):
    t0 = time.time()
    left = lambda: budget - (time.time() - t0)  # noqa: E731
    os.makedirs(D2, exist_ok=True)
    todo = 0
    for n in ("WALCL", "WTREGEN", "RRPONTSYD"):
        p = os.path.join(DATA, "fred", n + ".csv")
        if not os.path.exists(p) and left() > 70:
            print(f"  FRED {n}: {'ok' if curl(f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={n}', p, 60, ua='curl/8.5.0') else 'FAILED'}", flush=True)
        todo += not os.path.exists(p)
    import yfinance as yf
    for s in ("CL=F", "HG=F", "GC=F", "PL=F", "KRW=X"):
        p = os.path.join(D2, "yf_" + s.replace("=", "_") + ".csv")
        if not os.path.exists(p) and left() > 40:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                d = yf.download(s, start="2000-01-01", interval="1d", auto_adjust=False, progress=False)
            if d is not None and len(d) > 1000:
                c = d["Close"]
                c = c.iloc[:, 0] if isinstance(c, pd.DataFrame) else c
                c.rename("close").to_csv(p)
            print(f"  {s}: {'ok' if os.path.exists(p) else 'FAILED'}", flush=True)
        todo += not os.path.exists(p)
    p = os.path.join(D2, "mvrv.json")
    if not os.path.exists(p) and left() > 50:
        print(f"  MVRV: {'ok' if curl('https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc&metrics=CapMVRVCur&frequency=1d&page_size=10000&start_time=2013-01-01', p, 45) else 'FAILED'}", flush=True)
    todo += not os.path.exists(p)
    p = os.path.join(D2, "hash.csv")
    if not os.path.exists(p) and left() > 50:
        print(f"  hash rate: {'ok' if curl('https://api.blockchain.info/charts/hash-rate?timespan=all&format=csv&sampled=false', p, 45) else 'FAILED'}", flush=True)
    todo += not os.path.exists(p)
    for a in WIKI:
        p = os.path.join(D2, f"wiki_{a}.json")
        if not os.path.exists(p) and left() > 40:
            u = f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/{a}/daily/20150701/20261115"
            print(f"  Wikipedia {a}: {'ok' if curl(u, p, 30, ua='primordial-research/0.1 (signal test)') else 'FAILED'}", flush=True)
        todo += not os.path.exists(p)
    p = os.path.join(D2, "upbit_btc.csv")
    if not os.path.exists(p) and left() > 60:
        rows, to = [], "2026-11-16T00:00:00Z"
        while left() > 20:
            r = subprocess.run(["curl", "-sL", "-m", "20", "-A", "Mozilla/5.0",
                                f"https://api.upbit.com/v1/candles/days?market=KRW-BTC&count=200&to={to}"], capture_output=True, text=True).stdout
            try:
                js = json.loads(r)
            except Exception:  # noqa: BLE001
                js = []
            if not isinstance(js, list) or not js:
                break
            rows += [(j["candle_date_time_utc"][:10], j["trade_price"]) for j in js]
            to = js[-1]["candle_date_time_utc"] + "Z"
            time.sleep(0.25)
            if len(js) < 200:
                break
        if len(rows) > 2500:
            pd.DataFrame(rows, columns=["date", "close"]).drop_duplicates("date").sort_values("date").to_csv(p, index=False)
        print(f"  Upbit: {len(rows)} days {'ok' if os.path.exists(p) else 'INCOMPLETE (rerun)'}", flush=True)
    todo += not os.path.exists(p)
    p = os.path.join(D2, "funding_btc.csv")
    if not os.path.exists(p) and left() > 60:
        tmp = os.path.join(D2, "funding_tmp")
        os.makedirs(tmp, exist_ok=True)
        months = [str(m) for m in pd.period_range("2019-09", "2026-10", freq="M")]
        for m in months:
            z = os.path.join(tmp, m + ".zip")
            if not os.path.exists(z) and left() > 15:
                curl(f"https://data.binance.vision/data/futures/um/monthly/fundingRate/BTCUSDT/BTCUSDT-fundingRate-{m}.zip", z, 20)
        have = [m for m in months if os.path.exists(os.path.join(tmp, m + ".zip"))]
        parts = []
        for m in have:
            try:
                with zipfile.ZipFile(os.path.join(tmp, m + ".zip")) as zf:
                    parts.append(pd.read_csv(zf.open(zf.namelist()[0])))
            except zipfile.BadZipFile:          # the archive has no file for that month
                pass
        if len(have) == len(months) and len(parts) >= 70:
            d = pd.concat(parts)
            d.columns = [c.strip() for c in d.columns]
            d[["calc_time", "last_funding_rate"]].to_csv(p, index=False)
        print(f"  funding: {len(parts)} months with data of {len(months)} asked {'ok' if os.path.exists(p) else '(rerun)'}", flush=True)
    todo += not os.path.exists(p)
    p = os.path.join(D2, "forms.parquet")
    if not os.path.exists(p) and left() > 100:
        d = os.path.join(DATA, "edgar_form_idx")
        rx = re.compile(r"^(8-K|10-Q|10-K|424B4)\s{2,}(.*?)\s{2,}(\d+)\s+(\d{4}-\d{2}-\d{2})\s")
        rows = []
        for f in sorted(os.listdir(d)):
            txt = subprocess.run(["grep", "-a", "-E", "^(8-K|10-Q|10-K|424B4) ", os.path.join(d, f)], capture_output=True).stdout.decode("latin-1")
            for ln in txt.splitlines():
                m = rx.match(ln)
                if m:
                    rows.append((m.group(1), m.group(2)[:60], int(m.group(3)), m.group(4)))
        pd.DataFrame(rows, columns=["form", "name", "cik", "date"]).to_parquet(p)
        print(f"  SEC form index: {len(rows):,} filings", flush=True)
    todo += not os.path.exists(p)
    print("  fetch complete" if not todo else f"  {todo} item(s) still missing: rerun --fetch")


# ------------------------------------------------------------------ loaders
def yfs(name):
    p = need(os.path.join(D2, "yf_" + name.replace("=", "_") + ".csv"), f"{name} not downloaded (--fetch)")
    s = pd.read_csv(p, index_col=0, parse_dates=True).iloc[:, 0].dropna()
    return s[~s.index.duplicated()].sort_index()


def btc_hour_ret():
    c = sb.btc_hourly()
    return c, sb.nz(c.pct_change().fillna(0.0), "btch")


def hours_to_ts(h):
    return pd.to_datetime(np.asarray(h, np.int64) * 3600, unit="s")


def funding():
    d = pd.read_csv(need(os.path.join(D2, "funding_btc.csv"), "Binance funding not downloaded (--fetch)"))
    s = pd.Series(d["last_funding_rate"].astype(float).values, pd.to_datetime((d["calc_time"] // 3600000) * 3600, unit="s"))
    return s[~s.index.duplicated()].sort_index()


_ST = {}


def stocks():
    """Panels for the liquid-stock universe. R close-to-close (adjusted), ON / ID overnight and daytime
    (unadjusted prices), V volume, EL = eligible that day ($50M+ median 63-day, unadjusted price $10+),
    EL5 = $5M+ a day (for 19)."""
    if _ST:
        return _ST
    cache = os.path.join(D2, "stocks.npz")
    if not os.path.exists(cache):
        C = pd.read_parquet(need(os.path.join(DATA, "us_universe", "close.parquet"), "no us_universe prices"))
        V = pd.read_parquet(os.path.join(DATA, "us_universe", "volume.parquet")).reindex_like(C)
        dv = (C * V).rolling(63, min_periods=5).median()
        keep = C.columns[(dv >= 5e6).any()]
        C, V, dv = C[keep], V[keep], dv[keep]
        d = pd.read_parquet(os.path.join(DATA, "play_orb", "daily.parquet"))
        d = d[d.sym.isin(set(keep))]
        d["day"] = pd.to_datetime(d["day"])
        O = d.pivot(index="day", columns="sym", values="o").reindex(index=C.index, columns=C.columns)
        RC = d.pivot(index="day", columns="sym", values="c").reindex(index=C.index, columns=C.columns)
        del d
        np.savez_compressed(cache, idx=C.index.values.astype("datetime64[D]").astype(str), syms=np.array(C.columns, str),
                            C=C.values.astype(np.float32), V=V.values.astype(np.float32), DV=dv.values.astype(np.float32),
                            O=O.values.astype(np.float32), RC=RC.values.astype(np.float32))
    z = np.load(cache)
    C, O, RC = z["C"].astype(float), z["O"].astype(float), z["RC"].astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        R = np.full_like(C, np.nan)
        R[1:] = C[1:] / C[:-1] - 1
        R[np.abs(R) > 0.8] = np.nan
        ON = np.full_like(C, np.nan)
        ON[1:] = O[1:] / RC[:-1] - 1
        ON[np.abs(ON) > 0.3] = np.nan
        ID = RC / O - 1
        ID[np.abs(ID) > 0.5] = np.nan
        EL = (z["DV"] >= 5e7) & (RC >= 10) & np.isfinite(C)
        EL5 = (z["DV"] >= 5e6) & np.isfinite(C)
    R = sb.nz(R, "stR")
    if sb.NOISE:
        ON, ID = sb.nz(ON, "stON"), sb.nz(ID, "stID")
    _ST.update(idx=pd.to_datetime(z["idx"]), syms=list(z["syms"]), R=R, ON=ON, ID=ID, V=z["V"].astype(float), EL=EL, EL5=EL5, C=C)
    return _ST


def month_ends(idx):
    per = idx.to_period("M")
    return np.flatnonzero(np.r_[per[1:] != per[:-1], True])


_AN = {}


def announcements():
    """(day index, stock column) of each approximated earnings announcement, for stocks in the panel."""
    if _AN:
        return _AN["t"], _AN["j"]
    cache = os.path.join(D2, "announce.parquet")
    S = stocks()
    idx, syms, V = S["idx"], S["syms"], S["V"]
    if not os.path.exists(cache):
        F = pd.read_parquet(need(os.path.join(D2, "forms.parquet"), "SEC form index not parsed (--fetch)"))
        F = F[F.form != "424B4"].copy()
        F["date"] = pd.to_datetime(F["date"])
        ct = pd.read_csv(os.path.join(DATA, "cik_tickers.csv.gz"))
        col = {s: k for k, s in enumerate(syms)}
        ct = ct[ct.ticker.isin(col)]
        tk = {(int(c), int(y)): t for c, y, t in zip(ct.cik, ct.year, ct.ticker)}
        F = F[F.cik.isin(set(ct.cik))]
        with np.errstate(invalid="ignore", divide="ignore"):
            med = pd.DataFrame(V).rolling(20, min_periods=10).median().shift(1).values
            v2 = np.fmax(V, np.r_[V[1:], np.full((1, V.shape[1]), np.nan)])
            VR = v2 / med
        rows = []
        for cik, g in F.groupby("cik"):
            q = g[g.form.isin(("10-Q", "10-K"))].date.values
            k8 = np.sort(g[g.form == "8-K"].date.values)
            for f in q:
                sym = tk.get((int(cik), int(pd.Timestamp(f).year)))
                if sym is None:
                    continue
                j = col[sym]
                cand = k8[(k8 >= f - np.timedelta64(35, "D")) & (k8 <= f)]
                best, bv = None, -1.0
                for dte in (cand if len(cand) else [f]):
                    t = int(idx.searchsorted(pd.Timestamp(dte)))
                    if t >= len(idx):
                        continue
                    vr = VR[t, j]
                    vr = 0.0 if not np.isfinite(vr) else float(vr)
                    if vr > bv:
                        best, bv = t, vr
                if best is not None:
                    rows.append((best, j))
        pd.DataFrame(rows, columns=["t", "j"]).drop_duplicates().to_parquet(cache)
    a = pd.read_parquet(cache)
    _AN.update(t=a.t.values.astype(int), j=a.j.values.astype(int))
    return _AN["t"], _AN["j"]


# ------------------------------------------------------------------ builders
def timing_rt(sid, name, r, pos, cost, ann, note=""):
    """Every active period is a full round trip (in at its start, out at its end)."""
    df = pd.concat([r.rename("r"), pos.rename("p").astype(float)], axis=1).dropna()
    if len(df) < 150:
        raise Missing("too little overlapping history")
    rv, pv = df.r.values, df.p.values

    def run(cm=1.0, rng=None):
        p = pv if rng is None else np.roll(pv, int(rng.integers(20, len(pv) - 20)))
        return p * (rv - 2 * cost * cm), pv.mean() * rv

    return dict(id=sid, name=name, kind="edge", ann=ann, index=df.index, run=run, note=note, info=lambda: {},
                n_act=int((pv > 0).sum()))


def timing_h(sid, name, r, pos, cost, mod, note=""):
    """Hourly timing; the luck test moves the positions by a number of hours that is NOT a multiple of
    `mod`, so a broken version never lands on the same clock hours."""
    df = pd.concat([r.rename("r"), pos.rename("p").astype(float)], axis=1).dropna()
    rv, pv = df.r.values, df.p.values

    def run(cm=1.0, rng=None):
        if rng is None:
            p = pv
        else:
            k = int(rng.integers(100, len(pv) - 100))
            p = np.roll(pv, k + (1 if k % mod == 0 else 0))
        return p * rv - cost * cm * np.abs(np.diff(p, prepend=p[:1])), pv.mean() * rv

    return dict(id=sid, name=name, kind="edge", ann=8760, index=df.index, run=run, note=note, info=lambda: {},
                n_act=int((np.diff(pv, prepend=0) > 0).sum()))


def picker(sid, name, R, idx, blocks, cost, night=False, note="", info=None):
    """blocks = [(first day, last day + 1, eligible columns, picked columns)]. Luck: random eligible columns."""
    if len(blocks) < 24:
        raise Missing("too few months")
    ix = np.concatenate([np.arange(s, e) for s, e, _, _ in blocks])

    def run(cm=1.0, rng=None):
        xs, bs = [], []
        for s, e, elig, top in blocks:
            H = R[s:e]
            pk = top if rng is None else rng.choice(elig, len(top), replace=False)
            x, b = np.nan_to_num(np.nanmean(H[:, pk], 1)), np.nan_to_num(np.nanmean(H[:, elig], 1))
            if night:
                x, b = x - 2 * cost * cm, b - 2 * cost * cm
            else:
                x[0] -= 2 * cost * cm
            xs.append(x)
            bs.append(b)
        return np.concatenate(xs), np.concatenate(bs)

    return dict(id=sid, name=name, kind="edge", ann=252, index=idx[ix], run=run, note=note, info=info or (lambda: {}),
                n_act=len(ix))


def events(sid, name, R, EL, idx, te, je, H, cost, note=""):
    """Each event: column je held for H days after day te. x = average of open positions; b = the eligible
    universe on days something is held. Luck: a random eligible column for each event, same dates."""
    T = len(idx)
    te, je = np.asarray(te, int), np.asarray(je, int)
    ok = (te >= 1) & (te + H < T)
    te, je = te[ok], je[ok]
    o = np.argsort(te, kind="stable")
    te, je = te[o], je[o]
    uniq, inv = np.unique(te, return_inverse=True)
    cands = [np.flatnonzero(EL[t]) for t in uniq]
    lens = np.array([len(c) for c in cands])
    ok = lens[inv] > 0
    te, je, inv = te[ok], je[ok], inv[ok]
    if len(te) < 100:
        raise Missing(f"only {len(te)} events")
    offs = np.r_[0, np.cumsum(lens)[:-1]]
    allc = np.concatenate(cands)
    days = te[None, :] + np.arange(1, H + 1)[:, None]
    flat = days.ravel()
    cnt = np.bincount(flat, minlength=T).astype(float)
    act = cnt > 0
    Rn = np.nan_to_num(R)
    n_el = EL.sum(1)
    ub = np.where(n_el > 0, (Rn * EL).sum(1) / np.maximum(n_el, 1), 0.0)
    t0, t1 = int(np.flatnonzero(act)[0]), int(np.flatnonzero(act)[-1]) + 1

    def run(cm=1.0, rng=None):
        j = je if rng is None else allc[offs[inv] + (rng.random(len(te)) * lens[inv]).astype(int)]
        s = np.bincount(flat, weights=Rn[days, j[None, :]].ravel(), minlength=T)
        x = np.where(act, s / np.maximum(cnt, 1) - 2 * cost * cm / H, 0.0)
        return x[t0:t1], np.where(act, ub, 0.0)[t0:t1]

    return dict(id=sid, name=name, kind="edge", ann=252, index=idx[t0:t1], run=run, note=note,
                info=lambda: {"events": int(len(te))}, n_act=int(len(te)))


def dial_from_flag(flag, late=1):
    """flag (True = risky) -> size 0.5 / 1.0, used `late` days later; NaN where the flag is unknown."""
    f = flag.astype(float).where(flag.notna()).shift(late)
    return (1.0 - 0.5 * f)


def last_n_of_month(idx, n):
    return pd.Series((pd.Series(1, idx).groupby(idx.to_period("M")).cumcount(ascending=False) < n).astype(float).values, idx)


def monthly_flag(s):
    """Month-end values with a monthly PeriodIndex."""
    return s.groupby(s.index.to_period("M")).last()


# ------------------------------------------------------------------ S&P / bonds / gold
def sig_51():
    r = sb.spy()
    v = (r ** 2).rolling(21).mean().shift(1)
    w = (v.rolling(756, min_periods=252).median() / v).clip(0, 1.5)
    return sb.timing(51, "volatility-managed S&P", r, w, 0.0001, kind="dial", info_r=sb.steady_daily())


def sig_53():
    r = sb.spy()
    r = r[r.index >= "2003-01-01"]
    f = pd.to_datetime(pd.read_csv(need(os.path.join(DATA, "fomc_dates.csv"), "no Fed dates"))["date"])
    fp = np.unique(r.index.searchsorted(f[f <= r.index[-1]]))
    i = np.arange(len(r))
    k = np.searchsorted(fp, i, side="right")
    since = np.where(k > 0, i - fp[np.maximum(k - 1, 0)], 999)
    to = np.where(k < len(fp), fp[np.minimum(k, len(fp) - 1)] - i, 999)
    on = (to == 1) | (since <= 3) | ((since >= 9) & (since <= 13)) | ((since >= 19) & (since <= 23)) | ((since >= 29) & (since <= 33))
    return sb.timing(53, "Fed-cycle even weeks", r, pd.Series(on.astype(float), r.index), 0.0001)


def sig_54():
    r = sb.spy()
    d = r.index.values.astype("datetime64[D]")
    gap = np.r_[np.busday_count(d[:-1], d[1:]) > 1, False]
    return sb.timing(54, "day before a holiday", r, pd.Series(gap.astype(float), r.index), 0.0001)


def sig_55():
    r = sb.px_ret("TLT")
    return sb.timing(55, "Treasury month-end, on a fund", r, last_n_of_month(r.index, 4), 0.0001,
                     note="a relative (flows_screen MONTH_END) was already seen on these years")


def sig_56():
    d = pd.read_csv(need(os.path.join(DATA, "pivot_x", "SPY.csv"), "no SPY file"), index_col=0, parse_dates=True)
    oc = (d["close"] / d["open"] - 1).dropna()
    mon = oc[oc.index.weekday == 0]
    c = sb.btc_hourly()
    D = (mon.index.values.astype("datetime64[D]").astype(np.int64))
    pf, pm = c.reindex((D - 3) * 24 + 20).values, c.reindex(D * 24 + 12).values
    pos = pd.Series(np.where(np.isfinite(pf) & np.isfinite(pm), (pm > pf).astype(float), np.nan), mon.index)
    return timing_rt(56, "Bitcoin weekend -> Monday", sb.nz(mon, "spyoc"), pos, 0.0001, 52)


def sig_57():
    r = sb.spy()
    r = r[r.index >= "2000-10-01"]
    m = monthly_flag(yfs("CL=F"))
    f = (m.pct_change() < 0).where(m.pct_change().notna())
    return sb.timing(57, "oil leads stocks", r, sb.month_pos(r.index, f), 0.0001)


def sig_58():
    r = sb.px_ret("TLT")
    q = monthly_flag(yfs("HG=F")) / monthly_flag(yfs("GC=F"))
    ch = q.pct_change(3)
    return sb.timing(58, "copper / gold leads bonds", r, sb.month_pos(r.index, (ch < 0).where(ch.notna())), 0.0001)


def sig_59():
    df = pd.concat([sb.spy().rename("s"), sb.px_ret("XLU").rename("u")], axis=1).dropna()
    rel = (np.log1p(df.u) - np.log1p(df.s)).rolling(20).sum()
    return sb.timing(59, "utilities-led defensive dial", df.s, dial_from_flag((rel > 0).where(rel.notna())), 0.0001,
                     kind="dial", info_r=sb.steady_daily())


def sig_60():
    r = sb.spy()
    g = np.log(monthly_flag(yfs("GC=F")) / monthly_flag(yfs("PL=F"))).dropna()
    med = g.rolling(60).median().shift(1)
    return sb.timing(60, "gold / platinum", r[r.index >= "2005-01-01"], sb.month_pos(r.index, (g > med).where(med.notna())), 0.0001)


def sig_37():
    s = sb.sig_37()
    return s


def sig_73():
    r = sb.spy()
    tot = None
    for a in WIKI:
        js = json.load(open(need(os.path.join(D2, f"wiki_{a}.json"), "Wikipedia views not downloaded (--fetch)")))["items"]
        s = pd.Series([j["views"] for j in js], pd.to_datetime([j["timestamp"][:8] for j in js]))
        tot = s if tot is None else tot.add(s, fill_value=0)
    lg = np.log(tot.asfreq("D").ffill())
    thr = lg.rolling(180).quantile(0.9).shift(1)
    spike = (lg > thr).astype(float).where(thr.notna())
    recent = spike.rolling(3, min_periods=1).max()
    td = recent.reindex(r.index).shift(1)
    pos = td.rolling(5, min_periods=5).max()
    return sb.timing(73, "Wikipedia fear spike", r[r.index >= "2016-02-01"], pos, 0.0001)


# ------------------------------------------------------------------ Bitcoin
def btc_dial(sid, name, flag_by_date, late, note=""):
    d, r = sb.btc_daily_ret()
    pos = dial_from_flag(flag_by_date.reindex(pd.date_range(flag_by_date.index[0], r.index[-1])).ffill(limit=3), late).reindex(r.index)
    return sb.timing(sid, name, r, pos, 0.001, kind="dial", ann=365, note=note)


def sig_52():
    d, r = sb.btc_daily_ret()
    v = (r ** 2).rolling(30).mean().shift(1)
    w = (v.rolling(730, min_periods=365).median() / v).clip(0, 1.5)
    return sb.timing(52, "volatility-managed Bitcoin", r, w, 0.001, kind="dial", ann=365)


def sig_61():
    js = json.load(open(need(os.path.join(D2, "mvrv.json"), "MVRV not downloaded (--fetch)")))["data"]
    m = pd.Series([float(j["CapMVRVCur"]) for j in js], pd.to_datetime([j["time"][:10] for j in js]))
    thr = m.rolling(730).quantile(0.8).shift(1)
    return btc_dial(61, "valuation dial (MVRV)", (m > thr).where(thr.notna()), 2)


def sig_62():
    h = pd.read_csv(need(os.path.join(D2, "hash.csv"), "hash rate not downloaded (--fetch)"), header=None)
    s = pd.Series(pd.to_numeric(h.iloc[:, 1], errors="coerce").values, pd.to_datetime(h.iloc[:, 0]).dt.normalize()).dropna()
    s = s[~s.index.duplicated()].asfreq("D").ffill()
    a, b = s.rolling(30).mean(), s.rolling(60).mean()
    return btc_dial(62, "miner-stress dial", (a < b).where(b.notna()), 2)


def sig_63():
    u = pd.read_csv(need(os.path.join(D2, "upbit_btc.csv"), "Upbit prices not downloaded (--fetch)"), index_col=0, parse_dates=True)["close"]
    d, _ = sb.btc_daily_ret()
    krw = yfs("KRW=X").reindex(pd.date_range("2017-01-01", d.index[-1])).ffill()
    prem = (u / (d * krw.reindex(d.index))).dropna() - 1
    p7 = prem.rolling(7).mean()
    thr = p7.rolling(365).quantile(0.8).shift(1)
    return btc_dial(63, "Korean premium dial", (p7 > thr).where(thr.notna()), 1, note="Binance prices are in a dollar token")


def fund_daily():
    f = funding()
    return f.groupby(f.index.normalize()).sum()


def sig_64():
    f7 = fund_daily().rolling(7).mean()
    thr = f7.rolling(365).quantile(0.8).shift(1)
    return btc_dial(64, "funding froth dial", (f7 > thr).where(thr.notna()), 1)


def sig_65():
    fd = fund_daily()
    tb = sb.fred("TB3MS")
    tbd = (tb.reindex(pd.date_range(tb.index[0], fd.index[-1])).ffill() / 100 / 365).reindex(fd.index)
    on = (fd.rolling(7).mean().shift(1) * 365 > 0.10).astype(float).where(fd.rolling(7).mean().shift(1).notna())
    s = sb.timing(65, "funding carry with a switch", sb.nz(fd - tbd, "fundcarry"), on, 0.002, ann=365,
                  note="price gaps between the spot and futures legs are not modelled; compared with always holding the trade")
    return s


def sig_46():
    c, r = btc_hour_ret()
    f = funding()
    hs = (f.index[f.values >= 0.0003].values.astype("datetime64[h]").astype(np.int64))
    pos = pd.Series(0.0, r.index)
    pos.loc[pos.index.intersection(np.r_[hs, hs + 1])] = 1.0
    h0 = int(f.index[0].value // 3_600_000_000_000)
    r, pos = r[r.index >= h0], pos[pos.index >= h0]
    ts = hours_to_ts(r.index)
    return timing_h(46, "funding clock", pd.Series(r.values, ts), pd.Series(pos.values, ts), 0.00025, 8)


def sig_66():
    c, r = btc_hour_ret()
    r = r[r.index >= r.index[0] + (-r.index[0]) % 24]
    n = len(r) // 24
    M = pd.DataFrame(r.values[:n * 24].reshape(n, 24))
    avg = M.rolling(20).mean().shift(1)
    pos = (avg.rank(axis=1, ascending=False) <= 6).astype(float)
    pos[~avg.notna().all(axis=1)] = np.nan
    ts = hours_to_ts(r.index[:n * 24])
    return timing_h(66, "hour-of-day persistence", pd.Series(M.values.ravel(), ts), pd.Series(pos.values.ravel(), ts), 0.0, 24,
                    note="no costs: an execution-timing claim")


# ------------------------------------------------------------------ other coins
def sig_67():
    import combo_binance as cb
    syms, load = cb.cache()
    syms = [s for s in syms if not cb.BAD.search(s) and not cb.stock_token(s, int(load(s)["h"][0]))]
    hmin = min(int(load(s)["h"][0]) for s in syms)
    hmax = max(int(load(s)["h"][-1]) for s in syms)
    D0, T = hmin // 24 + 1, hmax // 24 - hmin // 24 - 1
    P, Q, first = np.full((T, len(syms)), np.nan), np.zeros((T, len(syms))), np.full(len(syms), -1)
    for j, s in enumerate(syms):
        a = load(s)
        h, c, qv = a["h"].astype(np.int64), a["c"].astype(float), np.nan_to_num(a["qv"].astype(float))
        cut = np.flatnonzero(np.diff(h) > 24)
        e = cut[0] + 1 if len(cut) else len(h)
        h, c, qv = h[:e], c[:e], qv[:e]
        day = h // 24 - D0
        ok = (day >= 0) & (day < T)
        last = ok & (h % 24 == 23)
        P[day[last], j] = c[last]
        np.add.at(Q[:, j], day[ok], qv[ok])
        if h[0] > hmin + 48 and ok.any():
            first[j] = int(day[ok][0])
    with np.errstate(invalid="ignore", divide="ignore"):
        Rc = np.full_like(P, np.nan)
        Rc[1:] = P[1:] / P[:-1] - 1
    Rc[np.abs(Rc) > 3] = np.nan
    Rc = sb.nz(Rc, "coinsd")
    medq = pd.DataFrame(np.where(np.isfinite(P), Q, np.nan)).rolling(30, min_periods=1).median().shift(1).values
    seen0 = np.array([np.flatnonzero(np.isfinite(P[:, j]))[0] if np.isfinite(P[:, j]).any() else T for j in range(len(syms))])
    age = np.arange(T)[:, None] - seen0[None, :]
    seas = (age >= 60) & (np.nan_to_num(medq) >= 1e6) & np.isfinite(Rc)
    jb = syms.index("BTCUSDT")
    btc = np.nan_to_num(Rc[:, jb])
    seas[:, jb] = False
    eps = []
    for j in np.flatnonzero(first >= 0):
        a, e = first[j] + 2, min(first[j] + 30, T - 1)
        if a >= T or not np.isfinite(Rc[a:e + 1, j]).any() or np.nan_to_num(medq[a, j]) < 1e6:
            continue
        cand = np.flatnonzero(seas[a])
        if len(cand) >= 20:
            eps.append((j, a, e, cand))
    if len(eps) < 100:
        raise Missing(f"only {len(eps)} new listings")
    act = np.zeros(T, bool)
    for _, a, e, _ in eps:
        act[a:e + 1] = True
    ns = seas.sum(1)
    sm = np.where(ns > 0, (np.nan_to_num(Rc) * seas).sum(1) / np.maximum(ns, 1), 0.0)
    t0, t1 = int(np.flatnonzero(act)[0]), int(np.flatnonzero(act)[-1]) + 1

    def run(cm=1.0, rng=None):
        S_, N = np.zeros(T), np.zeros(T)
        for j, a, e, cand in eps:
            jj = j if rng is None else cand[int(rng.integers(len(cand)))]
            v = Rc[a:e + 1, jj]
            f = np.isfinite(v)
            S_[a:e + 1] += np.where(f, v, 0.0)
            N[a:e + 1] += f
        on = act & (N > 0)
        x = np.where(on, btc - S_ / np.maximum(N, 1) - cm * 0.002 / 29, 0.0)
        return x[t0:t1], np.where(act, btc - sm, 0.0)[t0:t1]

    def info():
        x, b = run()
        d = (x - b)[act[t0:t1]] + 0.002 / 29
        return {"new listings": len(eps), "seasoned minus new coins, % a month before costs": round(float(d.mean()) * 30 * 100, 1)}

    return dict(id=67, name="new-listing sag", kind="edge", ann=365, run=run, n_act=len(eps), info=info,
                index=pd.to_datetime((D0 + np.arange(T)[t0:t1]) * 86400, unit="s"),
                note="needs the ability to short small coins; in the US usable only as an avoid rule")


def sig_68():
    import combo_binance as cb
    import majors_screen as mj
    with contextlib.redirect_stdout(io.StringIO()):
        syms, load = cb.cache()
        P = mj.prepare(syms, load, mj.CFG)
    C, E, names = P["C"], P["E"], P["syms"]
    N, T = C.shape
    h0, lo = mj.CFG["h_first"], mj.CFG["h_judge"] - mj.CFG["h_first"]
    TB, QV = np.zeros((N, T)), np.zeros((N, T))
    for i, nm in enumerate(names):
        a = load(nm.split("#")[0])
        gi = a["h"].astype(np.int64) - h0
        m = (gi >= 0) & (gi < T)
        TB[i, gi[m]], QV[i, gi[m]] = np.nan_to_num(a["tb"][m].astype(float)), np.nan_to_num(a["qv"][m].astype(float))
    cT, cQ = np.cumsum(TB, 1), np.cumsum(QV, 1)
    R = np.zeros((N, T))
    R[:, 1:] = np.nan_to_num(C[:, 1:] / C[:, :-1] - 1)
    if sb.NOISE:
        R = np.nan_to_num(sb.nz(np.where(R != 0, R, np.nan), "coins"))
    weeks = []
    for t in range(max(lo, 170), T - 170):
        if (h0 + t) % 168 != 96:
            continue
        el = np.flatnonzero(E[:, t - 1] & np.isfinite(C[:, t - 1]) & np.isfinite(C[:, t - 169]))
        if len(el) >= 5:
            with np.errstate(invalid="ignore", divide="ignore"):
                share = (cT[el, t - 1] - cT[el, t - 169]) / (cQ[el, t - 1] - cQ[el, t - 169])
            weeks.append((t, el, el[np.argsort(np.nan_to_num(share))[-3:]]))
    if len(weeks) < 100:
        raise Missing("too few weeks")
    t0 = weeks[0][0]
    t0 += (-(h0 + t0)) % 24
    nd = (T - t0) // 24

    def run(cm=1.0, rng=None):
        x, b, prev = np.zeros(T), np.zeros(T), set()
        for t, el, top in weeks:
            pk = top if rng is None else rng.choice(el, 3, replace=False)
            seg = slice(t + 1, min(t + 169, T))
            x[seg] = R[pk, seg].mean(0)
            b[seg] = R[el, seg].mean(0)
            x[t + 1] -= len(set(pk.tolist()) - prev) / 3.0 * 2 * 0.001 * cm
            prev = set(pk.tolist())
        return x[t0:t0 + nd * 24].reshape(nd, 24).sum(1), b[t0:t0 + nd * 24].reshape(nd, 24).sum(1)

    return dict(id=68, name="weekly buying-pressure picker", kind="edge", ann=365, run=run, n_act=len(weeks), note="",
                index=pd.to_datetime(((h0 + t0) // 24 + np.arange(nd)) * 86400, unit="s"), info=lambda: {"weeks": len(weeks)})


# ------------------------------------------------------------------ stocks and funds
def sig_69():
    d = os.path.join(DATA, "pivot_x")
    names = sorted(f[:-4] for f in os.listdir(d) if f.endswith(".csv") and f[:-4] not in FUNDS_NOT)
    O, C = {}, {}
    for n in names:
        x = pd.read_csv(os.path.join(d, n + ".csv"), index_col=0, parse_dates=True)
        O[n], C[n] = x["open"], x["close"]
    O, C = pd.DataFrame(O), pd.DataFrame(C)
    on = (O / C.shift(1) - 1)
    on = on.where(on.abs() < 0.3)
    on = on[on.notna().sum(1) >= 20]
    idx, onv = on.index, sb.nz(on, "fundon").values
    me, blocks = month_ends(idx), []
    for a, e in zip(me[:-1], me[1:]):
        if a < 63:
            continue
        w = onv[a - 62:a + 1]
        elig = np.flatnonzero(np.isfinite(w).sum(0) >= 50)
        if len(elig) >= 15:
            blocks.append((a + 1, e + 1, elig, elig[np.argsort(np.nanmean(w[:, elig], 0))[-5:]]))

    def info():
        x = np.concatenate([np.nan_to_num(np.nanmean(onv[s:e][:, top], 1)) for s, e, _, top in blocks])
        b = np.concatenate([np.nan_to_num(np.nanmean(onv[s:e][:, el], 1)) for s, e, el, _ in blocks])
        return {"picks overnight, % a year before costs": round(x.mean() * 252 * 100, 1),
                "all funds overnight, % a year before costs": round(b.mean() * 252 * 100, 1)}

    return picker(69, "overnight persistence, funds", onv, idx, blocks, 0.0001, night=True, info=info, note=f"{len(names)} funds")


def stock_blocks(score_fn, k=20):
    S = stocks()
    idx, EL = S["idx"], S["EL"]
    me, blocks = month_ends(idx), []
    for a, e in zip(me[:-1], me[1:]):
        if a < 70:
            continue
        sc = score_fn(S, a)
        elig = np.flatnonzero(EL[a] & np.isfinite(sc))
        if len(elig) >= 100:
            blocks.append((a + 1, e + 1, elig, elig[np.argsort(sc[elig], kind="stable")[-k:]]))
    return S, blocks


def pick_info(S, blocks):
    def info():
        n = np.mean([len(el) for _, _, el, _ in blocks])
        tops = pd.Series([S["syms"][j] for _, _, _, top in blocks for j in top]).value_counts().head(6)
        return {"stocks in the universe, average": int(n), "most picked": " ".join(tops.index)}
    return info


def sig_70():
    def sc(S, a):
        on, idr = S["ON"][a - 20:a + 1], S["ID"][a - 20:a + 1]
        both = np.isfinite(on) & np.isfinite(idr)
        cnt = ((on > 0) & (idr < 0) & both).sum(0).astype(float)
        tie = np.clip(np.nan_to_num(np.nanmean(np.where(both, on - idr, np.nan), 0)), -0.5, 0.5)
        return np.where(both.sum(0) >= 15, cnt + tie, np.nan)
    S, blocks = stock_blocks(sc)
    return picker(70, "day-night tug of war", S["R"], S["idx"], blocks, 0.0005, info=pick_info(S, blocks))


def sig_71():
    def sc(S, a):
        V = S["V"]
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.nanmean(V[a - 4:a + 1], 0) / np.nanmean(V[a - 64:a - 4], 0)
    S, blocks = stock_blocks(sc)
    return picker(71, "volume shock", S["R"], S["idx"], blocks, 0.0005, info=pick_info(S, blocks))


def sig_72():
    S = stocks()
    R, EL, idx = S["R"], S["EL"], S["idx"]
    ta, ja = announcements()
    T = len(idx)
    ok = (ta >= 1) & (ta + 45 < T)
    ta, ja = ta[ok], ja[ok]
    ok = EL[ta, ja]
    ta, ja = ta[ok], ja[ok]
    Rn, n_el = np.nan_to_num(R), EL.sum(1)
    ub = np.where(n_el > 0, (Rn * EL).sum(1) / np.maximum(n_el, 1), 0.0)
    ar = sum(Rn[ta + k, ja] - ub[ta + k] for k in (-1, 0, 1))
    hit = ar >= 0.05
    return events(72, "earnings-day jump drift", R, EL, idx, ta[hit] + 2, ja[hit], 40, 0.0005,
                  note="announcement dates approximated from SEC filings and volume")


def sig_4():
    S = stocks()
    R, idx, syms = S["R"], S["idx"], S["syms"]
    T, col = len(idx), {s: k for k, s in enumerate(S["syms"])}
    W = sb.windows()
    picked = sorted({col[s] for _, _, c in W for s in c if s in col})
    pin = {c: i for i, c in enumerate(picked)}
    Hd, A = np.zeros((T, len(picked))), np.zeros((T, len(picked)))
    for a, b, c in W:
        s, e = int(idx.searchsorted(a)) + 1, int(idx.searchsorted(b)) + 1
        for sym in c:
            if sym in col:
                Hd[s:e, pin[col[sym]]] = 1.0 / len(c)
    ta, ja = announcements()
    n_ev = 0
    for t, j in zip(ta, ja):
        if j in pin and t + 2 < T:
            A[t + 2:t + 7, pin[j]] = 1.0
            n_ev += int(Hd[t + 2, pin[j]] > 0)
    Rn = np.nan_to_num(R[:, picked])
    base = (Hd * Rn).sum(1)
    share = float((Hd * A).sum() / max(Hd.sum(), 1e-9))
    on = np.flatnonzero(Hd.sum(1) > 0)
    lo, hi = int(on[0]), int(on[-1]) + 1
    c = 0.0002

    def run(cm=1.0, rng=None):
        Am = A if rng is None else np.roll(A, int(rng.integers(8, 56)) * (1 if rng.random() < 0.5 else -1), axis=0)
        x = (Hd * (1 - Am) * Rn).sum(1) - c * cm * (np.abs(np.diff(Am, axis=0, prepend=Am[:1])) * Hd).sum(1)
        return x[lo:hi], ((1 - share) * base)[lo:hi]

    def info():
        d = (Hd * A * Rn).sum(1)[lo:hi]
        return {"step-outs": n_ev, "share of the book stepped out": round(share, 3),
                "return given up by stepping out, % a year": round(d.mean() * 252 * 100, 2)}

    return dict(id=4, name="winners around earnings (step aside after)", kind="edge", ann=252, index=idx[lo:hi], run=run,
                note="announcement dates approximated", info=info, n_act=n_ev)


def sig_12():
    S = stocks()
    idx, EL = S["idx"], S["EL"]
    ta, ja = announcements()
    per = idx.to_period("M")
    by = {}
    for t, j in zip(ta, ja):
        by.setdefault(per[t].ordinal, set()).add(int(j))
    me, blocks = month_ends(idx), []
    for a, e in zip(me[:-1], me[1:]):
        if a + 1 >= len(idx):
            continue
        js = by.get(per[a + 1].ordinal - 12)
        if not js:
            continue
        elig = np.flatnonzero(EL[a])
        pk = np.array(sorted(set(elig.tolist()) & js), int)
        if len(elig) >= 100 and len(pk) >= 20 and len(pk) <= 0.6 * len(elig):
            blocks.append((a + 1, e + 1, elig, pk))
    return picker(12, "expected announcers", S["R"], idx, blocks, 0.0005, note="announcement dates approximated",
                  info=lambda: {"average stocks held": int(np.mean([len(p) for _, _, _, p in blocks]))})


def sig_19():
    S = stocks()
    idx, syms, C = S["idx"], S["syms"], S["C"]
    F = pd.read_parquet(need(os.path.join(D2, "forms.parquet"), "SEC form index not parsed (--fetch)"))
    F = F[(F.form == "424B4") & ~F.name.str.contains(r"acquisition|blank check|spac\b", case=False, regex=True)].copy()
    F["date"] = pd.to_datetime(F["date"])
    F = F.sort_values("date").drop_duplicates("cik")
    ct = pd.read_csv(os.path.join(DATA, "cik_tickers.csv.gz"))
    col = {s: k for k, s in enumerate(syms)}
    tk = {}
    for c, y, t in zip(ct.cik, ct.year, ct.ticker):
        if t in col:
            tk.setdefault(int(c), []).append((int(y), t))
    firstpx = np.array([np.flatnonzero(np.isfinite(C[:, j]))[0] if np.isfinite(C[:, j]).any() else -1 for j in range(len(syms))])
    te, je = [], []
    for cik, dte in zip(F.cik, F.date):
        for y, t in sorted(tk.get(int(cik), [])):
            j = col[t]
            f = firstpx[j]
            if f > 0 and pd.Timedelta(0) <= idx[f] - dte <= pd.Timedelta(days=10):
                te.append(f + 12)
                je.append(j)
                break
    return events(19, "new-listing quiet period", S["R"], S["EL5"], idx, np.array(te, int), np.array(je, int), 6, 0.001,
                  note="only IPOs that reached $5M a day of trading at some point")


SIGS = {4: sig_4, 12: sig_12, 19: sig_19, 37: sig_37, 46: sig_46, 51: sig_51, 52: sig_52, 53: sig_53, 54: sig_54, 55: sig_55,
        56: sig_56, 57: sig_57, 58: sig_58, 59: sig_59, 60: sig_60, 61: sig_61, 62: sig_62, 63: sig_63, 64: sig_64, 65: sig_65,
        66: sig_66, 67: sig_67, 68: sig_68, 69: sig_69, 70: sig_70, 71: sig_71, 72: sig_72, 73: sig_73}


# ------------------------------------------------------------------ run / report
def run_all(only, budget, K, force):
    t0, d = time.time(), out_dir()
    for sid in sorted(SIGS):
        if only and sid not in only:
            continue
        f = os.path.join(d, f"{sid:02d}.json")
        if os.path.exists(f) and not force and "missing" not in json.load(open(f)):
            continue
        if time.time() - t0 > budget:
            print(f"  time budget used; rerun to continue (next: #{sid})")
            return
        t1 = time.time()
        try:
            res = sb.judge(SIGS[sid](), K)
        except Missing as e:
            res = dict(id=sid, name=f"signal {sid}", missing=str(e))
        json.dump(res, open(f, "w"), indent=1, default=float)
        print(f"  #{sid:<2d} done in {time.time() - t1:4.0f}s" + (f"   NOT RUN: {res['missing']}" if "missing" in res else ""), flush=True)
    print("  all requested signals done -> --report")


def report():
    d = out_dir()
    res = [json.load(open(os.path.join(d, f))) for f in sorted(os.listdir(d)) if f.endswith(".json")]
    ran = [r for r in res if "missing" not in r]
    left = sorted(set(SIGS) - {r["id"] for r in res})
    b1 = []
    d1 = os.path.join(ROOT, "out", "signal_bench")
    if not sb.NOISE and os.path.isdir(d1):
        b1 = [r for r in (json.load(open(os.path.join(d1, f))) for f in sorted(os.listdir(d1)) if f.endswith(".json"))
              if "missing" not in r and r["id"] not in {x["id"] for x in ran}]
    print(f"\n  SIGNAL BENCH, BATCH 2 {'-- FAKE PRICES (nothing should be kept)' if sb.NOISE else '-- real data'}: {len(ran)} signals judged"
          + (f", {len(left)} not yet run ({', '.join('#%d' % i for i in left)})" if left else ""))
    if not ran:
        return
    pool = ran + b1
    ok_all = sb.bh_pass([r["p"] for r in pool])
    ok = ok_all[:len(ran)]
    print(f"  {'#':>3s} {'signal':42s} {'from':10s} {'to':10s} {'kind':5s} {'score':>6s} {'1st half':>8s} {'2nd half':>8s}"
          f" {'2x cost':>7s} {'own Sharpe':>10s} {'luck p':>7s}  verdict")
    keeps = []
    for r, o in sorted(zip(ran, ok), key=lambda z: z[0]["p"]):
        need_n = 60 if r["ann"] == 12 else 100
        legs = [o, r["T_h1"] > 0 and r["T_h2"] > 0, r["T_2x"] > 0, r["kind"] == "dial" or r["own_sh_2x"] > 0, r["n_act"] >= need_n]
        v = "KEEP" if all(legs) else ("beats luck, fails " + "/".join(n for n, g in zip(
            ["", "halves", "costs", "own return", "count"], legs) if not g) if o else "no")
        keeps += [r["id"]] if v == "KEEP" else []
        print(f"  {r['id']:>3d} {r['name'][:42]:42s} {r['start']:10s} {r['end']:10s} {r['kind']:5s} {r['T']:>+6.2f} {r['T_h1']:>+8.2f}"
              f" {r['T_h2']:>+8.2f} {r['T_2x']:>+7.2f} {r['own_sh']:>+10.2f} {r['p']:>7.3f}  {v}")
    for r in sorted(ran, key=lambda z: z["id"]):
        extra = "; ".join(f"{k}: {v}" for k, v in r.get("info", {}).items())
        if extra or r.get("note"):
            print(f"      #{r['id']} {extra}{' | ' if extra and r.get('note') else ''}{r.get('note', '')}")
    print(f"\n  score: edge = Sharpe of (signal - comparison); dial = Sharpe(signal) - Sharpe(fixed size). own Sharpe = the signal's own."
          f"\n  luck p = share of {ran[0]['K']} broken versions scoring at least as well. KEEP = passes a {sb.FDR:.0%} false-discovery cut"
          f" across all {len(pool)} signals judged in both batches, score > 0 in both halves and at double costs, own return positive"
          f" at double costs, enough trades.")
    print(f"  VERDICT, BATCH 2: {('KEEP ' + ', '.join('#%d' % i for i in keeps)) if keeps else 'nothing kept'}")
    for r in res:
        if "missing" in r:
            print(f"  NOT RUN #{r['id']}: {r['missing']}")
    if b1:
        surv = [r["id"] for r, o in zip(b1, ok_all[len(ran):]) if o]
        print(f"  INFO (not a verdict): batch 1 signals whose luck p still passes the cut across all {len(pool)}: "
              + (", ".join('#%d' % i for i in surv) if surv else "none") + ". Batch 1's own verdicts are in logs/signal_bench.txt.")


def status(only=()):
    for sid in sorted(SIGS):
        if only and sid not in only:
            continue
        try:
            s = SIGS[sid]()
            print(f"  #{sid:<2d} ready   {s['name']:44s} {str(s['index'][0])[:10]} -> {str(s['index'][-1])[:10]}  ({len(s['index'])} periods, {s['n_act']} active)", flush=True)
        except Missing as e:
            print(f"  #{sid:<2d} MISSING {e}", flush=True)


def smoke():
    ok = True
    T, N = 1500, 300
    idx = pd.bdate_range("2015-01-05", periods=T)
    me = month_ends(idx)

    def fake_picker(i, plant):
        g = np.random.default_rng(3000 + i)
        R = g.normal(0.0003, 0.02, (T, N))
        blocks = []
        for a, e in zip(me[:-1], me[1:]):
            if a < 30:
                continue
            elig = np.arange(N)
            top = g.choice(elig, 20, replace=False)
            if plant:
                R[a + 1:e + 1, top] += 0.0015
            blocks.append((a + 1, e + 1, elig, top))
        return picker(i, f"pick{i}", R, idx, blocks, 0.0005)

    def fake_events(i, plant):
        g = np.random.default_rng(4000 + i)
        R = g.normal(0.0003, 0.02, (T, N))
        EL = np.ones((T, N), bool)
        te, je = g.integers(5, T - 60, 400), g.integers(0, N, 400)
        if plant:
            for t, j in zip(te, je):
                R[t + 1:t + 41, j] += 0.002
        return events(i, f"ev{i}", R, EL, idx, te, je, 40, 0.0005)

    ps = [sb.judge(fake_picker(i, False), 200)["p"] for i in range(20)] + [sb.judge(fake_events(i, False), 200)["p"] for i in range(20)]
    kept, low = int(sb.bh_pass(ps).sum()), int(np.sum(np.array(ps) < 0.05))
    good = kept <= 1 and low <= 6
    ok &= good
    print(f"  40 patternless pickers / event sets: {low} with p < 0.05, {kept} kept -> {'ok' if good else 'BAD'}")
    for label, s, want in (("planted picker", fake_picker(91, True), True), ("planted events", fake_events(92, True), True)):
        r = sb.judge(s, 300)
        got = r["p"] < 0.01 and r["T_h1"] > 0 and r["T_h2"] > 0 and r["T_2x"] > 0
        ok &= got == want
        print(f"  {label}: score {r['T']:+.2f}, halves {r['T_h1']:+.2f} / {r['T_h2']:+.2f}, p {r['p']:.3f} -> {'passes' if got else 'fails'} ({'ok' if got == want else 'BAD'})")
    g = np.random.default_rng(7)
    hi = pd.date_range("2020-01-01", periods=24 * 600, freq="h")
    r = pd.Series(g.normal(0, 0.005, len(hi)), hi)
    pos = pd.Series((hi.hour == 21).astype(float), hi)
    r2 = r + 0.002 * pos
    for label, rr, want in (("hourly clock, patternless", r, False), ("hourly clock, planted", r2, True)):
        x = sb.judge(timing_h(93, "h", rr, pos, 0.0, 24), 300)
        got = x["p"] < 0.01 and x["T_h1"] > 0 and x["T_h2"] > 0
        ok &= got == want
        print(f"  {label}: score {x['T']:+.2f}, p {x['p']:.3f} -> {'passes' if got else 'fails'} ({'ok' if got == want else 'BAD'})")
    print("  SMOKE " + ("OK" if ok else "FAILED"))
    sys.exit(0 if ok else 1)


def main():
    ap = argparse.ArgumentParser()
    for f in ("smoke", "fetch", "status", "run", "report", "noise", "force"):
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
    elif a.run:
        run_all(only, a.budget, a.k, a.force)
    elif a.report:
        report()
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
