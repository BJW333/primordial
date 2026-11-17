"""
signal_bench3.py -- BATCH 3 of the signal scorecard: 50 more signals (101-150), none a repeat of the 73
ideas in batches 1 and 2, every one testable from data on disk or free downloads (--fetch).
Same judge as scripts/signal_bench.py; builders from scripts/signal_bench2.py.

PRE-REGISTERED 2026-11-17 (Blake, 00:06 ET: "another 50 signal ideas completely different then write a
script to test them"). Every rule, cost, window, luck test and the pass rule below was fixed before any
real-data run. No tuning after.

SCORECARD
  edge: score T = Sharpe of (signal - comparison). dial: T = Sharpe(signal) - Sharpe(fixed size).
  Luck p = share of 2,000 broken versions (signal moved in time, or random stocks / coins in its place)
  scoring at least as well.
  KEEP = all of: (1) p passes a 10% false-discovery cut across EVERY signal judged in batches 1, 2 and
  3 (100 signals); (2) T > 0 in both halves; (3) T > 0 at double costs; (4) edge signals: own return
  after double costs positive; (5) >= 100 active periods. A KEEP is a candidate, not a strategy.
  Costs per side: funds 1 bp, large stocks 5 bp, Bitcoin 5 bp (Bitcoin dials 10 bp, as in batch 2), other
  coins 10 bp, unless stated.
  Stock universe (EL): $50M+ median 63-day trading and unadjusted price $10+. EL5: $5M+ a day.
  Earnings dates: the approximation built in batch 2 (8-K with the largest volume jump).

SIGNALS (position always uses data known before the period it is held)
 Bond and stock funds: flows, calendar, events
  101 mid-month Treasury coupons   long-bond fund (TLT) on the 2 trading days ending on the 15th (or the
        last trading day before it), when coupons and new notes settle.
  102 corporate-bond month-end     investment-grade bond fund (LQD) on the last 4 trading days of the
        month. RELATIVE of batch 2's #55 (same mechanism, another fund, same years).
  103 quarter-end window dressing  the top-momentum tenth of US stocks (Ken French file, 1926-2026) on
        the last 3 trading days of each quarter.
  104 earnings-heavy days          S&P fund on days when the share of large stocks announcing is in the
        top quarter of the past year's days.
  105 earnings-reaction breadth    S&P fund on days after at least 55% of the prior 10 days' announcers
        (30 or more) beat the universe over their 3 announcement days.
  106 IPO heat dial                half size after the 63-day count of IPO pricings (SEC form 424B4, no
        blank-check companies) is above its 80th percentile of the prior 3 years. dial.
  107 late-filer stress dial       half size after the 63-day count of late-filing notices (NT 10-K,
        NT 10-Q) is above its 80th percentile of the prior 3 years. dial.
  108 stock-split drift            stocks trading $5M+ a day that split 1.5-for-1 or more: bought at the
        close the day after the split takes effect, held 60 days [10 bp]. Luck: random stocks, same dates.
  109 early announcers             universe stocks reporting 4+ trading days earlier than the same
        quarter a year before: bought at the close the day after, held 20 days.
  110 the week before earnings     universe stocks for the 5 trading days before their expected
        announcement (last year's date plus 252 trading days).
 Macro and sentiment
  111 policy-uncertainty spike     S&P fund for 21 days after the 7-day news-based uncertainty index is
        above its 90th percentile of the prior year (used a day late).
  112 financial-conditions dial    half size when the Chicago Fed index is higher than 4 weeks ago
        (used 6 days after the week it describes). dial.
  113 credit-spread dial           half size when the Baa-minus-Treasury spread has widened 0.25 points
        in 21 days (2 days late). dial.
  114 consumer gloom               S&P fund in the month two after Michigan sentiment is below its
        median of the prior 60 months.
  115 dollar down -> emerging      emerging-market fund this month if the broad dollar fell last month.
  116 mortgage rates -> builders   homebuilder fund (ITB) when the 30-year mortgage rate is lower than
        4 weeks ago (from the day after the weekly release).
  117 real yields -> gold          gold fund when the 10-year real yield is lower than 20 days ago.
  118 inflation pricing -> commodities   commodity fund (DBC) when the 10-year breakeven rate is higher
        than 20 days ago.
  119 yen carry-unwind dial        half size for 5 days after dollar-yen fell 2%+ in 5 days. dial.
  123 fear stretch                 S&P fund for 5 days after the VIX closes 20%+ above its 10-day average.
  124 crowded volatility shorts    half size when fast-money net shorts in VIX futures (share of open
        interest, weekly CFTC report, used from the Monday after) are above their 80th percentile of
        the prior 3 years. dial.
  125 asset managers adding        S&P fund when asset managers' net long S&P futures (share of open
        interest) is higher than 4 weeks ago (same report).
  126 strong close -> overnight    S&P fund from the close to the next open, only after the last 30
        minutes were up [round trip each time].
  127 small caps the day after     small-cap fund for one day after the S&P fund rises 1%+ [round trip].
  128 short sellers stepping back  each month the 20 universe stocks whose short-sale share of volume
        fell most (last 21 days against the 63 before); held a month.
  129 chip stocks lead             S&P fund this month if the chip fund (SOXX) beat it last month.
 Bitcoin
  120 money supply, lagged         Bitcoin when US M2's 13-week growth, as of 13 weeks ago, is above its
        median of the prior 2 years.
  121 dollar down -> Bitcoin       Bitcoin when the broad dollar is lower than 20 days ago (2 days late).
  122 extreme fear                 Bitcoin for 7 days after the crypto fear-and-greed index is under 25.
  130 Monday Bitcoin               Bitcoin on Mondays (UTC) only.
  131 Bitcoin turn of the month    Bitcoin on the last day and first 3 days of each month.
  132 after monthly expiry         Bitcoin for the 3 days after the last Friday of each month.
  133 Nasdaq day -> Bitcoin night  Bitcoin from 21:00 UTC to 13:00 UTC the next day, only after the
        Nasdaq-100 fund rose that day (Monday-Thursday) [round trip].
  141 crowd positioning            Bitcoin on days after the share of Binance futures accounts that are
        long is below its median of the prior year.
  142 leverage build-up dial       half size after Binance futures open interest rose 10%+ in 7 days. dial.
  143 coins leaving exchanges      Bitcoin when more Bitcoin left exchanges than arrived over the past
        7 days (2 days late).
  144 network activity             Bitcoin when 30-day average active addresses are above the 90-day.
  145 fee-pressure dial            half size when 7-day average network fees are above their 90th
        percentile of the prior year. dial.
  146 gold leads Bitcoin           Bitcoin this month if gold rose over the prior 3 months.
  147 weekend Bitcoin              Bitcoin on Saturdays and Sundays (UTC) only.
  150 listing-wave dial            half size when the number of new Binance listings in the last 30 days
        is above its 80th percentile of the prior year. dial.
 Other coins (10 most-traded on Binance unless stated; Mondays 00:00 UTC, held a week; 3 of 10; compared
 with all 10; luck: 3 random)
  134 rising trade size            the 3 whose average trade size (dollars per trade, 7 days against the
        28 before) rose most.
  135 calm coins                   the 3 with the smallest hourly swings over 30 days.
  136 lottery coins                the 3 with the largest single-day gain in the past 30 days.
  149 out of the spotlight         the 3 whose share of the group's volume fell most (7 days against 28).
  148 Asian-hours persistence      the 3 that rose most during 00:00-08:00 UTC over the past 28 days,
        held only during those hours. No costs (an execution-timing claim).
  137 old coins                    monthly: of the 30 most-traded coins, the 10 listed longest; compared
        with all 30; luck: 10 random [10 bp on coins changed].
  138 second and third month       coins in days 31-90 on Binance ($1M+ a day), held; compared with coins
        listed 91+ days. Luck: random such coins over the same days.
  139 funding carry, best coins    weekly: of Bitcoin and 12 large coins, hold-and-sell-the-future on the
        3 with the highest 7-day funding, only when their average is over 10% a year. Return = funding
        minus T-bills [20 bp per coin changed]. Compared with carrying all 13. Luck: 3 random.
  140 uncrowded coins              weekly: of those 13, hold the 3 with the LOWEST 7-day funding (spot).
        Compared with all 13; luck: 3 random [10 bp on coins changed].

USAGE  (as signal_bench2.py)
    python3.10 scripts/signal_bench3.py --smoke | --fetch [--budget N] | --status [--only ..]
    python3.10 scripts/signal_bench3.py --run --noise ; --report --noise      # fake prices: keep nothing
    python3.10 scripts/signal_bench3.py --run [--only ..] ; --report | tee logs/signal_bench3.txt
"""
import argparse
import contextlib
import glob
import io
import json
import os
import re
import subprocess
import sys
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "archive"))
import signal_bench as sb  # noqa: E402
import signal_bench2 as b2  # noqa: E402

ROOT, DATA, Missing, need = sb.ROOT, sb.DATA, sb.Missing, sb.need
D3 = os.path.join(DATA, "signal_bench3")
TMP = "/tmp/sb3"
K_NULL = 2000
FRED = ["USEPUINDXD", "NFCI", "BAA10Y", "UMCSENT", "DTWEXBGS", "MORTGAGE30US", "DFII10", "T10YIE", "WM2NS"]
ALTS = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT", "DOGEUSDT", "ADAUSDT", "AVAXUSDT", "LINKUSDT", "LTCUSDT",
        "DOTUSDT", "BCHUSDT", "TRXUSDT"]


def out_dir():
    d = os.path.join(ROOT, "out", "signal_bench3_noise" if sb.NOISE else "signal_bench3")
    os.makedirs(d, exist_ok=True)
    return d


# ------------------------------------------------------------------ downloads
def get(url, path, t=25, ua="curl/8.5.0"):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return True
    os.makedirs(os.path.dirname(path), exist_ok=True)
    r = subprocess.run(["curl", "-sL", "-m", str(t), "-A", ua, "-o", path + ".part", "-w", "%{http_code}", url], capture_output=True, text=True)
    if r.stdout.strip() == "200" and os.path.exists(path + ".part") and os.path.getsize(path + ".part") > 0:
        os.replace(path + ".part", path)
        return True
    if os.path.exists(path + ".part"):
        os.remove(path + ".part")
    if r.stdout.strip() == "404":
        open(path + ".none", "w").write("404")
    return False


def pool_get(jobs, left, n=12):
    jobs = [(u, p) for u, p in jobs if not os.path.exists(p) and not os.path.exists(p + ".none")]
    done = 0
    for k in range(0, len(jobs), 240):
        if left() < 35:
            break
        with ThreadPoolExecutor(n) as ex:
            done += sum(ex.map(lambda a: get(*a), jobs[k:k + 240]))
    return len(jobs), done


def fetch(budget):
    t0 = time.time()
    left = lambda: budget - (time.time() - t0)  # noqa: E731
    os.makedirs(D3, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    todo = 0
    for n in FRED:
        p = os.path.join(DATA, "fred", n + ".csv")
        if not os.path.exists(p) and left() > 50:
            print(f"  FRED {n}: {'ok' if get(f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={n}', p, 45) else 'FAILED'}", flush=True)
        todo += not os.path.exists(p)
    import yfinance as yf
    for s in ("ITB", "SOXX"):
        p = os.path.join(D3, f"yf_{s}.csv")
        if not os.path.exists(p) and left() > 40:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                d = yf.download(s, start="2000-01-01", interval="1d", auto_adjust=True, progress=False)
            if d is not None and len(d) > 1000:
                c = d["Close"]
                (c.iloc[:, 0] if isinstance(c, pd.DataFrame) else c).rename("close").to_csv(p)
            print(f"  {s}: {'ok' if os.path.exists(p) else 'FAILED'}", flush=True)
        todo += not os.path.exists(p)
    for name, url, ua in (("fng.json", "https://api.alternative.me/fng/?limit=0&format=json", "Mozilla/5.0"),
                          ("cm_btc.json", "https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc&metrics=AdrActCnt,FeeTotNtv,FlowInExNtv,FlowOutExNtv&frequency=1d&page_size=10000&start_time=2015-01-01", "curl/8.5.0")):
        p = os.path.join(D3, name)
        if not os.path.exists(p) and left() > 50:
            print(f"  {name}: {'ok' if get(url, p, 45, ua) else 'FAILED'}", flush=True)
        todo += not os.path.exists(p)
    p = os.path.join(D3, "tff.csv")
    if not os.path.exists(p) and left() > 90:
        urls = [("https://www.cftc.gov/files/dea/history/fin_fut_txt_2006_2016.zip", os.path.join(TMP, "tff_hist.zip"))]
        urls += [(f"https://www.cftc.gov/files/dea/history/fut_fin_txt_{y}.zip", os.path.join(TMP, f"tff_{y}.zip")) for y in range(2017, 2027)]
        ok = all(get(u, f, 60, "Mozilla/5.0") for u, f in urls)
        if ok:
            parts = []
            for _, f in urls:
                with zipfile.ZipFile(f) as zf:
                    d = pd.read_csv(zf.open(zf.namelist()[0]), low_memory=False)
                d = d[d["CFTC_Contract_Market_Code"].astype(str).str.strip().isin(("13874A", "1170E1"))]
                parts.append(d[["CFTC_Contract_Market_Code", "Report_Date_as_YYYY-MM-DD", "Open_Interest_All", "Asset_Mgr_Positions_Long_All",
                                "Asset_Mgr_Positions_Short_All", "Lev_Money_Positions_Long_All", "Lev_Money_Positions_Short_All"]])
            d = pd.concat(parts)
            d.columns = ["code", "date", "oi", "am_l", "am_s", "lev_l", "lev_s"]
            d["code"] = d["code"].astype(str).str.strip()
            d.drop_duplicates(["code", "date"]).sort_values(["code", "date"]).to_csv(p, index=False)
        print(f"  CFTC financial futures: {'ok' if os.path.exists(p) else 'FAILED'}", flush=True)
    todo += not os.path.exists(p)
    p = os.path.join(D3, "funding_alts.csv")
    if not os.path.exists(p) and left() > 60:
        months = [str(m) for m in pd.period_range("2019-09", "2026-10", freq="M")]
        jobs = [(f"https://data.binance.vision/data/futures/um/monthly/fundingRate/{s}/{s}-fundingRate-{m}.zip",
                 os.path.join(TMP, "fund", f"{s}-{m}.zip")) for s in ALTS for m in months]
        n, d_ = pool_get(jobs, left)
        if all(os.path.exists(f) or os.path.exists(f + ".none") for _, f in jobs):
            rows = []
            for s in ALTS:
                for m in months:
                    f = os.path.join(TMP, "fund", f"{s}-{m}.zip")
                    if os.path.exists(f):
                        try:
                            with zipfile.ZipFile(f) as zf:
                                x = pd.read_csv(zf.open(zf.namelist()[0]))
                            x.columns = [c.strip() for c in x.columns]
                            day = pd.to_datetime(x["calc_time"] // 86400000 * 86400, unit="s")
                            g = x["last_funding_rate"].astype(float).groupby(day.values).sum()
                            rows += [(s, str(k)[:10], v) for k, v in g.items()]
                        except zipfile.BadZipFile:
                            pass
            pd.DataFrame(rows, columns=["sym", "date", "f"]).to_csv(p, index=False)
        print(f"  funding, 13 coins: {d_}/{n} files this pass {'-> ok' if os.path.exists(p) else '(rerun)'}", flush=True)
    todo += not os.path.exists(p)
    p = os.path.join(D3, "metrics_btc.csv")
    if not os.path.exists(p) and left() > 60:
        days = [str(d)[:10] for d in pd.date_range("2020-09-01", "2026-10-31")]
        jobs = [(f"https://data.binance.vision/data/futures/um/daily/metrics/BTCUSDT/BTCUSDT-metrics-{d}.zip", os.path.join(TMP, "met", d + ".zip")) for d in days]
        n, d_ = pool_get(jobs, left, 16)
        if all(os.path.exists(f) or os.path.exists(f + ".none") for _, f in jobs):
            rows = []
            for d, (_, f) in zip(days, jobs):
                if os.path.exists(f):
                    try:
                        with zipfile.ZipFile(f) as zf:
                            x = pd.read_csv(zf.open(zf.namelist()[0]))
                        rows.append((d, float(x["sum_open_interest"].iloc[-1]), float(x["count_long_short_ratio"].iloc[-1])))
                    except Exception:  # noqa: BLE001
                        pass
            if len(rows) > 1800:
                pd.DataFrame(rows, columns=["date", "oi", "ls"]).to_csv(p, index=False)
        print(f"  Binance futures metrics: {d_}/{n} files this pass {'-> ok' if os.path.exists(p) else '(rerun)'}", flush=True)
    todo += not os.path.exists(p)
    p = os.path.join(D3, "nt.csv")
    if not os.path.exists(p) and left() > 80:
        d = os.path.join(DATA, "edgar_form_idx")
        rx = re.compile(r"^NT 10-[KQ]\s{2,}.*?\s{2,}\d+\s+(\d{4}-\d{2}-\d{2})\s")
        dates = []
        for f in sorted(os.listdir(d)):
            txt = subprocess.run(["grep", "-a", "-E", "^NT 10-[KQ] ", os.path.join(d, f)], capture_output=True).stdout.decode("latin-1")
            dates += [m.group(1) for m in map(rx.match, txt.splitlines()) if m]
        pd.Series(dates).value_counts().sort_index().rename("n").to_csv(p, index_label="date")
        print(f"  late-filing notices: {len(dates):,}", flush=True)
    todo += not os.path.exists(p)
    print("  fetch complete" if not todo else f"  {todo} item(s) still missing: rerun --fetch")


# ------------------------------------------------------------------ loaders and helpers
def fred(name):
    return sb.fred(name)


def fund_ret(sym):
    p = need(os.path.join(D3, f"yf_{sym}.csv"), f"{sym} not downloaded (--fetch)")
    c = pd.read_csv(p, index_col=0, parse_dates=True).iloc[:, 0].dropna()
    return sb.nz(c[~c.index.duplicated()].sort_index().pct_change().dropna(), "yf" + sym)


def avail(flag, idx, lag_days):
    """A True/False series stamped with the day it describes -> the value usable on each day of idx,
    `lag_days` calendar days after its stamp (NaN where unknown)."""
    f = flag.astype(float).where(flag.notna())
    f = f.copy()
    f.index = f.index + pd.Timedelta(days=lag_days)
    return f[~f.index.duplicated()].sort_index().reindex(idx, method="ffill")


def drop_last(pos, freq):
    """Blank the last (possibly unfinished) month or quarter, so a partial period is never read as its end."""
    per = pos.index.to_period(freq)
    return pos.where(per != per[-1])


def cm(metric):
    js = json.load(open(need(os.path.join(D3, "cm_btc.json"), "CoinMetrics file not downloaded (--fetch)")))["data"]
    s = pd.Series([float(j[metric]) if j.get(metric) not in (None, "") else np.nan for j in js], pd.to_datetime([j["time"][:10] for j in js]))
    return s.dropna()


def btc_edge(sid, name, flag_by_date, late, note=""):
    d, r = sb.btc_daily_ret()
    f = flag_by_date.astype(float).where(flag_by_date.notna())
    f = f.reindex(pd.date_range(f.index[0], r.index[-1])).ffill(limit=6).shift(late).reindex(r.index)
    return sb.timing(sid, name, r, f, 0.0005, ann=365, note=note)


def btc_cal(sid, name, fn):
    d, r = sb.btc_daily_ret()
    return sb.timing(sid, name, r, pd.Series(fn(r.index).astype(float), r.index), 0.0005, ann=365)


def stock_npz():
    return np.load(need(os.path.join(DATA, "signal_bench2", "stocks.npz"), "stock panel not built (run signal_bench2 --status)"))


def tff(code):
    d = pd.read_csv(need(os.path.join(D3, "tff.csv"), "CFTC file not downloaded (--fetch)"), parse_dates=["date"])
    d = d[d.code == code].set_index("date").sort_index()
    return d[~d.index.duplicated()]


_CP = {}


def coin_panel():
    """Daily closes of every Binance USDT coin (first unbroken stretch), 2021-01 -> 2026-10."""
    if _CP:
        return _CP
    import combo_binance as cb
    syms, load = cb.cache()
    syms = [s for s in syms if not cb.BAD.search(s) and not cb.stock_token(s, int(load(s)["h"][0]))]
    hmin = min(int(load(s)["h"][0]) for s in syms)
    hmax = max(int(load(s)["h"][-1]) for s in syms)
    D0, T = hmin // 24 + 1, hmax // 24 - hmin // 24 - 1
    P, Q = np.full((T, len(syms)), np.nan), np.zeros((T, len(syms)))
    listed = np.full(len(syms), np.nan)                 # listing day (may be before the panel); NaN = unknown
    early = os.path.join(DATA, "binance_1h_early")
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
        f = os.path.join(early, s + ".npz")
        if h[0] > hmin + 48:
            listed[j] = h[0] // 24 - D0
        elif os.path.exists(f):
            he = np.load(f)["h"]
            if len(he) and int(he[0]) > 417000 + 48:           # after the early archive's own first days
                listed[j] = int(he[0]) // 24 - D0
            else:
                listed[j] = -2000                                # there from the start of Binance's archive
    with np.errstate(invalid="ignore", divide="ignore"):
        Rc = np.full_like(P, np.nan)
        Rc[1:] = P[1:] / P[:-1] - 1
    Rc[np.abs(Rc) > 3] = np.nan
    Rc = sb.nz(Rc, "coinsd")
    medq = np.nan_to_num(pd.DataFrame(np.where(np.isfinite(P), Q, np.nan)).rolling(30, min_periods=1).median().shift(1).values)
    _CP.update(syms=syms, P=P, Rc=Rc, medq=medq, listed=listed, D0=D0, T=T, col={s: k for k, s in enumerate(syms)},
               dates=pd.to_datetime((D0 + np.arange(T)) * 86400, unit="s"))
    return _CP


def tpicker(sid, name, R, idx, blocks, cost, ann=365, note="", info=None):
    """As signal_bench2.picker, but the cost is charged only on the picks that changed."""
    if len(blocks) < 24:
        raise Missing("too few periods")
    ix = np.concatenate([np.arange(s, e) for s, e, _, _ in blocks])

    def run(cm_=1.0, rng=None):
        xs, bs, prev = [], [], set()
        for s, e, elig, top in blocks:
            pk = top if rng is None else rng.choice(elig, len(top), replace=False)
            H = R[s:e]
            x, b = np.nan_to_num(np.nanmean(H[:, pk], 1)), np.nan_to_num(np.nanmean(H[:, elig], 1))
            now = set(int(v) for v in pk)
            x[0] -= 2 * cost * cm_ * len(now - prev) / len(now)
            prev = now
            xs.append(x)
            bs.append(b)
        return np.concatenate(xs), np.concatenate(bs)

    return dict(id=sid, name=name, kind="edge", ann=ann, index=idx[ix], run=run, note=note, info=info or (lambda: {}), n_act=len(ix))


_WK = {}


def wk_ctx():
    if _WK:
        return _WK
    import combo_binance as cb
    import majors_screen as mj
    with contextlib.redirect_stdout(io.StringIO()):
        syms, load = cb.cache()
        P = mj.prepare(syms, load, mj.CFG)
    C, E, names = P["C"], P["E"], P["syms"]
    N, T = C.shape
    h0, lo = mj.CFG["h_first"], mj.CFG["h_judge"] - mj.CFG["h_first"]
    QV, NT = np.zeros((N, T)), np.zeros((N, T))
    for i, nm in enumerate(names):
        a = load(nm.split("#")[0])
        gi = a["h"].astype(np.int64) - h0
        m = (gi >= 0) & (gi < T)
        QV[i, gi[m]], NT[i, gi[m]] = np.nan_to_num(a["qv"][m].astype(float)), np.nan_to_num(a["n"][m].astype(float))
    R = np.zeros((N, T))
    R[:, 1:] = np.nan_to_num(C[:, 1:] / C[:, :-1] - 1)
    if sb.NOISE:
        R = np.nan_to_num(sb.nz(np.where(R != 0, R, np.nan), "coins"))
    asia = ((h0 + np.arange(T)) % 24) < 8
    _WK.update(C=C, E=E, N=N, T=T, h0=h0, lo=lo, R=R, cQ=np.cumsum(QV, 1), cN=np.cumsum(NT, 1), cR=np.cumsum(R, 1),
               cR2=np.cumsum(R * R, 1), cA=np.cumsum(R * asia, 1), asia=asia)
    return _WK


def weekly(sid, name, score_fn, cost=0.001, asia_only=False, note=""):
    """Mondays 00:00 UTC: 3 of the 10 most-traded coins by score_fn (higher = picked); held a week, traded an
    hour later. Compared with all eligible coins. Luck: 3 random."""
    k = wk_ctx()
    C, E, T, h0, R = k["C"], k["E"], k["T"], k["h0"], k["R"]
    weeks = []
    for t in range(max(k["lo"], 900), T - 170):
        if (h0 + t) % 168 != 96:
            continue
        el = np.flatnonzero(E[:, t - 1] & np.isfinite(C[:, t - 1]) & np.isfinite(C[:, t - 841]))
        if len(el) >= 5:
            with np.errstate(invalid="ignore", divide="ignore"):
                sc = np.asarray(score_fn(k, t, el), float)
            weeks.append((t, el, el[np.argsort(np.where(np.isfinite(sc), sc, -1e18), kind="stable")[-3:]]))
    if len(weeks) < 100:
        raise Missing("too few weeks")
    t0 = weeks[0][0]
    t0 += (-(h0 + t0)) % 24
    nd = (T - t0) // 24
    mask = k["asia"] if asia_only else np.ones(T, bool)

    def run(cm_=1.0, rng=None):
        x, b, prev = np.zeros(T), np.zeros(T), set()
        for t, el, top in weeks:
            pk = top if rng is None else rng.choice(el, 3, replace=False)
            seg = slice(t + 1, min(t + 169, T))
            x[seg] = R[pk, seg].mean(0) * mask[seg]
            b[seg] = R[el, seg].mean(0) * mask[seg]
            now = set(int(v) for v in pk)
            x[t + 1] -= len(now - prev) / 3.0 * 2 * cost * cm_
            prev = now
        return x[t0:t0 + nd * 24].reshape(nd, 24).sum(1), b[t0:t0 + nd * 24].reshape(nd, 24).sum(1)

    return dict(id=sid, name=name, kind="edge", ann=365, run=run, n_act=len(weeks), note=note,
                index=pd.to_datetime(((h0 + t0) // 24 + np.arange(nd)) * 86400, unit="s"), info=lambda: {"weeks": len(weeks)})


def pair_last_year(ta, ja):
    """For each announcement, the gap (trading days) to 252 days after the same stock's announcement a year
    earlier, if there is one within 25 days of that. Returns (t, j, gap, t_prev)."""
    o = np.lexsort((ta, ja))
    ta, ja = ta[o], ja[o]
    out = []
    lo = 0
    for hi in range(1, len(ta) + 1):
        if hi == len(ta) or ja[hi] != ja[lo]:
            ts = ta[lo:hi]
            for t in ts:
                k = np.searchsorted(ts, t - 252)
                best = None
                for q in (k - 1, k):
                    if 0 <= q < len(ts) and abs(ts[q] + 252 - t) <= 25 and (best is None or abs(ts[q] + 252 - t) < abs(best + 252 - t)):
                        best = int(ts[q])
                if best is not None:
                    out.append((int(t), int(ja[lo]), int(t - best - 252), best))
            lo = hi
    return np.array(out, int).reshape(-1, 4)


# ------------------------------------------------------------------ funds: flows, calendar, events
def sig_101():
    r = sb.px_ret("TLT")
    idx = r.index
    pos = np.zeros(len(idx))
    per = idx.to_period("M")
    k = np.flatnonzero(idx.day <= 15)
    lastk = pd.Series(k, per[k]).groupby(level=0).max().values
    lastk = lastk[lastk >= 1]
    pos[lastk] = 1
    pos[lastk - 1] = 1
    return sb.timing(101, "mid-month Treasury coupons", r, pd.Series(pos, idx), 0.0001)


def sig_102():
    r = sb.px_ret("LQD")
    return sb.timing(102, "corporate-bond month-end", r, drop_last(b2.last_n_of_month(r.index, 4), "M"), 0.0001,
                     note="a relative of batch 2's #55 (same mechanism and years, another fund)")


def sig_103():
    z = zipfile.ZipFile(need(os.path.join(DATA, "french", "10_Portfolios_Prior_12_2_Daily_CSV.zip"), "no French momentum file"))
    rows = []
    started = False
    for ln in z.read(z.namelist()[0]).decode("latin-1").splitlines():
        p = [x.strip() for x in ln.split(",")]
        if len(p) == 11 and p[0].isdigit() and len(p[0]) == 8:
            started = True
            rows.append((p[0], float(p[10])))
        elif started:
            break                                        # end of the first (value-weighted) table
    r = pd.Series([v / 100 for _, v in rows], pd.to_datetime([d for d, _ in rows]))
    r = sb.nz(r[r > -0.9], "frwin")
    q = pd.Series(1, r.index).groupby(r.index.to_period("Q")).cumcount(ascending=False) < 3
    return sb.timing(103, "quarter-end window dressing", r, drop_last(pd.Series(q.values.astype(float), r.index), "Q"), 0.0001)


def ann_daily():
    S = b2.stocks()
    ta, ja = b2.announcements()
    T, EL = len(S["idx"]), S["EL"]
    ok = (ta >= 1) & (ta + 2 < T)
    ta, ja = ta[ok], ja[ok]
    ok = EL[ta, ja]
    ta, ja = ta[ok], ja[ok]
    Rn, n_el = np.nan_to_num(S["R"]), EL.sum(1)
    ub = np.where(n_el > 0, (Rn * EL).sum(1) / np.maximum(n_el, 1), 0.0)
    ar = sum(Rn[ta + k, ja] - ub[ta + k] for k in (-1, 0, 1))
    n = np.bincount(ta, minlength=T).astype(float)
    pos = np.bincount(ta, weights=(ar > 0).astype(float), minlength=T)
    return S, n, pos, n_el


def spy_on(idx):
    return sb.spy().reindex(idx).dropna()


def sig_104():
    S, n, _, n_el = ann_daily()
    share = pd.Series(n / np.maximum(n_el, 1), S["idx"])
    thr = share.rolling(252).quantile(0.75).shift(1)
    return sb.timing(104, "earnings-heavy days", spy_on(S["idx"]), (share >= thr).astype(float).where(thr.notna()), 0.0001,
                     note="announcement dates approximated")


def sig_105():
    S, n, pos, _ = ann_daily()
    N = pd.Series(n, S["idx"]).rolling(11).sum().shift(2)
    Pp = pd.Series(pos, S["idx"]).rolling(11).sum().shift(2)
    f = ((N >= 30) & (Pp / N >= 0.55)).astype(float).where(N.notna())
    return sb.timing(105, "earnings-reaction breadth", spy_on(S["idx"]), f, 0.0001, note="announcement dates approximated")


def count_dial(sid, name, counts):
    r = sb.spy()
    c = counts.reindex(pd.date_range(counts.index[0], counts.index[-1]), fill_value=0)
    c63 = c.rolling(91).sum().reindex(r.index)
    thr = c63.rolling(756).quantile(0.8).shift(1)
    return sb.timing(sid, name, r, b2.dial_from_flag((c63 > thr).where(thr.notna()), 1), 0.0001, kind="dial", info_r=sb.steady_daily())


def sig_106():
    F = pd.read_parquet(need(os.path.join(DATA, "signal_bench2", "forms.parquet"), "SEC form index not parsed (signal_bench2 --fetch)"))
    F = F[(F.form == "424B4") & ~F.name.str.contains(r"acquisition|blank check|spac\b", case=False, regex=True)]
    return count_dial(106, "IPO heat dial", pd.to_datetime(F.date).value_counts().sort_index())


def sig_107():
    d = pd.read_csv(need(os.path.join(D3, "nt.csv"), "late-filing notices not parsed (--fetch)"), index_col=0, parse_dates=True)["n"]
    return count_dial(107, "late-filer stress dial", d)


def sig_108():
    S, z = b2.stocks(), stock_npz()
    with np.errstate(invalid="ignore", divide="ignore"):
        q = z["RC"].astype(float) / z["C"].astype(float)
        ratio = q[:-1] / q[1:]                                   # row t-1 over row t
        calm = np.abs(q[1:] / q[:-1] - 1) < 0.05
    T = q.shape[0]
    te, je = [], []
    tt, jj = np.nonzero((ratio[1:-1] >= 1.5) & (ratio[1:-1] <= 50) & calm[:-2] & calm[2:])
    for t_, j in zip(tt + 2, jj):                                # split takes effect on day t_
        te.append(t_ + 1)
        je.append(j)
    return b2.events(108, "stock-split drift", S["R"], S["EL5"], S["idx"], np.array(te, int), np.array(je, int), 60, 0.001)


def sig_109():
    S = b2.stocks()
    pr = pair_last_year(*b2.announcements())
    early = pr[(pr[:, 2] <= -4) & (pr[:, 0] + 1 < len(S["idx"]))]
    early = early[S["EL"][early[:, 0], early[:, 1]]]
    return b2.events(109, "early announcers", S["R"], S["EL"], S["idx"], early[:, 0] + 1, early[:, 1], 20, 0.0005,
                     note="announcement dates approximated")


def sig_110():
    S = b2.stocks()
    T = len(S["idx"])
    ta, ja = b2.announcements()
    te = ta + 252 - 6
    ok = (te >= 1) & (te + 6 < T)
    te, ja = te[ok], ja[ok]
    ok = S["EL"][te, ja]
    return b2.events(110, "the week before earnings", S["R"], S["EL"], S["idx"], te[ok], ja[ok], 5, 0.0005,
                     note="expected date = last year's approximated date + 252 trading days")


# ------------------------------------------------------------------ macro and sentiment
def sig_111():
    r = sb.spy()
    e7 = fred("USEPUINDXD").asfreq("D").ffill().rolling(7).mean()
    thr = e7.rolling(365).quantile(0.9).shift(1)
    td = avail((e7 > thr).where(thr.notna()), r.index, 1)
    return sb.timing(111, "policy-uncertainty spike", r, td.rolling(21, min_periods=21).max(), 0.0001)


def sig_112():
    r, n = sb.spy(), fred("NFCI")
    return sb.timing(112, "financial-conditions dial", r, 1 - 0.5 * avail((n > n.shift(4)).where(n.shift(4).notna()), r.index, 6),
                     0.0001, kind="dial", info_r=sb.steady_daily())


def sig_113():
    r, s = sb.spy(), fred("BAA10Y")
    ch = s - s.shift(21)
    return sb.timing(113, "credit-spread dial", r, 1 - 0.5 * avail((ch > 0.25).where(ch.notna()), r.index, 2), 0.0001,
                     kind="dial", info_r=sb.steady_daily())


def sig_114():
    r, u = sb.spy(), fred("UMCSENT")
    u.index = u.index.to_period("M")
    med = u.rolling(60).median().shift(1)
    f = (u < med).where(med.notna())
    f.index = f.index + 1
    return sb.timing(114, "consumer gloom", r, sb.month_pos(r.index, f), 0.0001)


def sig_115():
    r = sb.px_ret("EEM")
    m = b2.monthly_flag(fred("DTWEXBGS"))
    return sb.timing(115, "dollar down -> emerging", r, sb.month_pos(r.index, (m.pct_change() < 0).where(m.pct_change().notna())), 0.0001)


def sig_116():
    r, m = fund_ret("ITB"), fred("MORTGAGE30US")
    return sb.timing(116, "mortgage rates -> builders", r, avail((m < m.shift(4)).where(m.shift(4).notna()), r.index, 1), 0.0001)


def sig_117():
    r, y = sb.px_ret("GLD"), fred("DFII10")
    return sb.timing(117, "real yields -> gold", r, avail((y < y.shift(20)).where(y.shift(20).notna()), r.index, 2), 0.0001)


def sig_118():
    r, y = sb.px_ret("DBC"), fred("T10YIE")
    return sb.timing(118, "inflation pricing -> commodities", r, avail((y > y.shift(20)).where(y.shift(20).notna()), r.index, 2), 0.0001)


def sig_119():
    r = sb.spy()
    d = pd.read_csv(need(os.path.join(DATA, "fx_1h", "JPY.csv"), "no dollar-yen file"), index_col=0, parse_dates=True)["close"]
    c = d.groupby(d.index.normalize()).last()
    ch = c / c.shift(5) - 1
    td = avail((ch <= -0.02).where(ch.notna()), r.index, 1)
    return sb.timing(119, "yen carry-unwind dial", r[r.index >= "2004-02-01"], 1 - 0.5 * td.rolling(5, min_periods=5).max(), 0.0001,
                     kind="dial", info_r=sb.steady_daily())


def sig_123():
    r, v = sb.spy(), sb.cboe("VIX")
    f = (v >= 1.2 * v.rolling(10).mean().shift(1)).where(v.rolling(10).mean().shift(1).notna())
    return sb.timing(123, "fear stretch", r, f.astype(float).reindex(r.index).shift(1).rolling(5, min_periods=5).max(), 0.0001)


def sig_124():
    r, d = sb.spy(), tff("1170E1")
    net = (d.lev_s - d.lev_l) / d.oi
    thr = net.rolling(156).quantile(0.8).shift(1)
    return sb.timing(124, "crowded volatility shorts", r, 1 - 0.5 * avail((net > thr).where(thr.notna()), r.index, 6), 0.0001,
                     kind="dial", info_r=sb.steady_daily())


def sig_125():
    r, d = sb.spy(), tff("13874A")
    net = (d.am_l - d.am_s) / d.oi
    return sb.timing(125, "asset managers adding", r, avail((net > net.shift(4)).where(net.shift(4).notna()), r.index, 6), 0.0001)


def sig_126():
    import late_trend as lt
    with contextlib.redirect_stdout(io.StringIO()):
        T = lt.load_days()
    d = pd.read_csv(os.path.join(DATA, "pivot_x", "SPY.csv"), index_col=0, parse_dates=True)
    night = (d["open"].shift(-1) / d["close"] - 1).dropna()
    last30 = (T["p3"] / T["p2"] - 1)
    last30.index = last30.index.normalize()
    return b2.timing_rt(126, "strong close -> overnight", sb.nz(night, "spynight"), (last30 > 0).astype(float), 0.0001, 252)


def sig_127():
    s, i = sb.spy(), sb.px_ret("IWM")
    nxt = i.shift(-1).dropna()
    return b2.timing_rt(127, "small caps the day after", nxt, (s.reindex(nxt.index) >= 0.01).astype(float).where(s.reindex(nxt.index).notna()), 0.0001, 252)


def sig_128():
    p = os.path.join(D3, "short_ratio.npz")
    S = b2.stocks()
    if not os.path.exists(p):
        d = pd.read_parquet(need(os.path.join(DATA, "short", "short_volume_all.parquet"), "no short-volume file"))
        d = d[d.ticker.isin(set(S["syms"])) & (d.total > 0)]
        d["sr"] = d.short / d.total
        SR = d.pivot_table(index="date", columns="ticker", values="sr", aggfunc="last").reindex(index=S["idx"], columns=S["syms"])
        np.savez_compressed(p, SR=SR.values.astype(np.float32))
    SR = np.load(p)["SR"].astype(float)

    def sc(S_, a):
        if a < 90:
            return np.full(SR.shape[1], np.nan)
        w1, w0 = SR[a - 20:a + 1], SR[a - 83:a - 20]
        ok = (np.isfinite(w1).sum(0) >= 15) & (np.isfinite(w0).sum(0) >= 40)
        return np.where(ok, np.nanmean(w0, 0) - np.nanmean(w1, 0), np.nan)
    S, blocks = b2.stock_blocks(sc)
    return b2.picker(128, "short sellers stepping back", S["R"], S["idx"], blocks, 0.0005, info=b2.pick_info(S, blocks))


def sig_129():
    r = sb.spy()
    d = pd.read_csv(os.path.join(DATA, "pivot_x", "SPY.csv"), index_col=0, parse_dates=True)["close"]
    x = pd.read_csv(need(os.path.join(D3, "yf_SOXX.csv"), "SOXX not downloaded (--fetch)"), index_col=0, parse_dates=True).iloc[:, 0]
    a, b = b2.monthly_flag(x).pct_change(), b2.monthly_flag(d).pct_change()
    f = (a > b.reindex(a.index)).where(a.notna())
    return sb.timing(129, "chip stocks lead", r[r.index >= "2001-09-01"], sb.month_pos(r.index, f), 0.0001)


# ------------------------------------------------------------------ Bitcoin
def sig_120():
    m = fred("WM2NS")
    g = m.pct_change(13).shift(13)
    med = g.rolling(104).median().shift(1)
    return btc_edge(120, "money supply, lagged", (g > med).where(med.notna()), 1)


def sig_121():
    d = fred("DTWEXBGS")
    return btc_edge(121, "dollar down -> Bitcoin", (d < d.shift(20)).where(d.shift(20).notna()), 2)


def sig_122():
    js = json.load(open(need(os.path.join(D3, "fng.json"), "fear-and-greed file not downloaded (--fetch)")))["data"]
    v = pd.Series([float(j["value"]) for j in js], pd.to_datetime([int(j["timestamp"]) for j in js], unit="s").normalize()).sort_index()
    v = v[~v.index.duplicated()].asfreq("D").ffill()
    return btc_edge(122, "extreme fear", (v < 25).astype(float).rolling(7, min_periods=7).max() > 0, 1)


def sig_130():
    return btc_cal(130, "Monday Bitcoin", lambda ix: ix.weekday == 0)


def sig_131():
    def f(ix):
        g = pd.Series(1, ix).groupby(ix.to_period("M"))
        return ((g.cumcount(ascending=False) == 0) | (g.cumcount() < 3)).values
    return btc_cal(131, "Bitcoin turn of the month", f)


def sig_132():
    def f(ix):
        fri = pd.Series(ix.weekday == 4, ix)
        lastfri = fri & (fri.groupby(ix.to_period("M")).transform(lambda z: z[::-1].cumsum()[::-1]) == 1)
        return (lastfri.shift(1, fill_value=False) | lastfri.shift(2, fill_value=False) | lastfri.shift(3, fill_value=False)).values
    return btc_cal(132, "after monthly expiry", f)


def sig_133():
    q = sb.px_ret("QQQ")
    c = sb.btc_hourly()
    q = q[q.index.weekday <= 3]
    D = q.index.values.astype("datetime64[D]").astype(np.int64)
    a, b = c.reindex(D * 24 + 20).values, c.reindex((D + 1) * 24 + 12).values
    w = pd.Series(b / a - 1, q.index).dropna()
    return b2.timing_rt(133, "Nasdaq day -> Bitcoin night", sb.nz(w, "btcnight"), (q.reindex(w.index) > 0).astype(float), 0.0005, 201)


def metrics():
    return pd.read_csv(need(os.path.join(D3, "metrics_btc.csv"), "Binance futures metrics not downloaded (--fetch)"), index_col=0, parse_dates=True)


def sig_141():
    ls = metrics()["ls"]
    med = ls.rolling(365).median().shift(1)
    return btc_edge(141, "crowd positioning", (ls < med).where(med.notna()), 1)


def sig_142():
    oi = metrics()["oi"]
    ch = oi / oi.shift(7) - 1
    return b2.btc_dial(142, "leverage build-up dial", (ch > 0.10).where(ch.notna()), 1)


def sig_143():
    net = (cm("FlowOutExNtv") - cm("FlowInExNtv")).dropna().rolling(7).sum()
    return btc_edge(143, "coins leaving exchanges", (net > 0).where(net.notna()), 2)


def sig_144():
    a = cm("AdrActCnt")
    return btc_edge(144, "network activity", (a.rolling(30).mean() > a.rolling(90).mean()).where(a.rolling(90).mean().notna()), 2)


def sig_145():
    f7 = cm("FeeTotNtv").rolling(7).mean()
    thr = f7.rolling(365).quantile(0.9).shift(1)
    return b2.btc_dial(145, "fee-pressure dial", (f7 > thr).where(thr.notna()), 2)


def sig_146():
    d, r = sb.btc_daily_ret()
    g = b2.monthly_flag(b2.yfs("GC=F")).pct_change(3)
    return sb.timing(146, "gold leads Bitcoin", r, sb.month_pos(r.index, (g > 0).where(g.notna())), 0.0005, ann=365)


def sig_147():
    return btc_cal(147, "weekend Bitcoin", lambda ix: ix.weekday >= 5)


def sig_150():
    cp = coin_panel()
    ld = cp["listed"]
    ld = ld[np.isfinite(ld) & (ld > -1900)]
    days = pd.to_datetime((cp["D0"] + ld.astype(np.int64)) * 86400, unit="s")
    c = pd.Series(1, days).groupby(level=0).sum()
    c = c.reindex(pd.date_range(c.index[0], cp["dates"][-1]), fill_value=0).rolling(30).sum()
    thr = c.rolling(365).quantile(0.8).shift(1)
    return b2.btc_dial(150, "listing-wave dial", (c > thr).where(thr.notna()), 1)


# ------------------------------------------------------------------ other coins
def sig_134():
    def sc(k, t, el):
        a7 = (k["cQ"][el, t - 1] - k["cQ"][el, t - 169]) / (k["cN"][el, t - 1] - k["cN"][el, t - 169])
        a28 = (k["cQ"][el, t - 169] - k["cQ"][el, t - 841]) / (k["cN"][el, t - 169] - k["cN"][el, t - 841])
        return a7 / a28
    return weekly(134, "rising trade size", sc)


def sig_135():
    def sc(k, t, el):
        m1 = (k["cR"][el, t - 1] - k["cR"][el, t - 721]) / 720
        m2 = (k["cR2"][el, t - 1] - k["cR2"][el, t - 721]) / 720
        return -(m2 - m1 ** 2)
    return weekly(135, "calm coins", sc)


def sig_136():
    def sc(k, t, el):
        ix = t - 1 - 24 * np.arange(31)
        Cs = k["C"][np.ix_(el, ix)]
        return np.nanmax(Cs[:, :-1] / Cs[:, 1:] - 1, 1)
    return weekly(136, "lottery coins", sc)


def sig_149():
    def sc(k, t, el):
        q7 = k["cQ"][el, t - 1] - k["cQ"][el, t - 169]
        q28 = k["cQ"][el, t - 169] - k["cQ"][el, t - 841]
        return -((q7 / q7.sum()) / (q28 / q28.sum()))
    return weekly(149, "out of the spotlight", sc)


def sig_148():
    def sc(k, t, el):
        return k["cA"][el, t - 1] - k["cA"][el, t - 673]
    return weekly(148, "Asian-hours persistence", sc, cost=0.0, asia_only=True, note="no costs: an execution-timing claim")


def sig_137():
    cp = coin_panel()
    P, medq, listed, dates = cp["P"], cp["medq"], cp["listed"], cp["dates"]
    me, blocks = b2.month_ends(dates), []
    for a, e in zip(me[:-1], me[1:]):
        ok = np.flatnonzero(np.isfinite(P[a]) & (medq[a] >= 1e6) & np.isfinite(listed))
        if a < 35 or len(ok) < 30:
            continue
        top30 = ok[np.argsort(medq[a, ok])[-30:]]
        age = a - listed[top30]
        order = np.lexsort((medq[a, top30], age))                  # by age, ties by volume
        blocks.append((a + 1, e + 1, top30, top30[order[-10:]]))
    return tpicker(137, "old coins", cp["Rc"], dates, blocks, 0.001,
                   info=lambda: {"most picked": " ".join(pd.Series([cp["syms"][j] for _, _, _, top in blocks for j in top]).value_counts().head(8).index)})


def sig_138():
    cp = coin_panel()
    Rc, medq, listed, T = cp["Rc"], cp["medq"], cp["listed"], cp["T"]
    age = np.arange(T)[:, None] - np.where(np.isfinite(listed), listed, 10 ** 6)[None, :]
    seas = (age >= 91) & (medq >= 1e6) & np.isfinite(Rc)
    eps = []
    for j in np.flatnonzero(np.isfinite(listed) & (listed >= 0)):
        a, e = int(listed[j]) + 31, min(int(listed[j]) + 90, T - 1)
        if a >= T or not np.isfinite(Rc[a:e + 1, j]).any() or medq[a, j] < 1e6:
            continue
        cand = np.flatnonzero(seas[a])
        if len(cand) >= 20:
            eps.append((j, a, e, cand))
    if len(eps) < 100:
        raise Missing(f"only {len(eps)} coins")
    act = np.zeros(T, bool)
    for _, a, e, _ in eps:
        act[a:e + 1] = True
    ns = seas.sum(1)
    sm = np.where(ns > 0, (np.nan_to_num(Rc) * seas).sum(1) / np.maximum(ns, 1), 0.0)
    t0, t1 = int(np.flatnonzero(act)[0]), int(np.flatnonzero(act)[-1]) + 1

    def run(cm_=1.0, rng=None):
        S_, N = np.zeros(T), np.zeros(T)
        for j, a, e, cand in eps:
            jj = j if rng is None else cand[int(rng.integers(len(cand)))]
            v = Rc[a:e + 1, jj]
            f = np.isfinite(v)
            S_[a:e + 1] += np.where(f, v, 0.0)
            N[a:e + 1] += f
        on = act & (N > 0)
        return np.where(on, S_ / np.maximum(N, 1) - cm_ * 0.002 / 60, 0.0)[t0:t1], np.where(act, sm, 0.0)[t0:t1]

    return dict(id=138, name="second and third month", kind="edge", ann=365, run=run, n_act=len(eps), note="",
                index=cp["dates"][t0:t1], info=lambda: {"coins": len(eps)})


def fund_panel():
    d = pd.read_csv(need(os.path.join(D3, "funding_alts.csv"), "funding files not downloaded (--fetch)"), parse_dates=["date"])
    F = d.pivot(index="date", columns="sym", values="f").reindex(columns=ALTS)
    return F.reindex(pd.date_range(F.index[0], F.index[-1]))


def sig_139():
    F = fund_panel()
    tb = sb.fred("TB3MS")
    tbd = (tb.reindex(pd.date_range(tb.index[0], F.index[-1])).ffill() / 100 / 365).reindex(F.index).values
    Fv = sb.nz(F, "fundalts").values
    a7 = pd.DataFrame(Fv).rolling(7, min_periods=7).mean().shift(1).values
    mondays = np.flatnonzero(F.index.weekday == 0)
    blocks = []
    for a in mondays:
        el = np.flatnonzero(np.isfinite(a7[a]))
        if len(el) >= 6 and a + 7 <= len(F):
            top = el[np.argsort(a7[a, el])[-3:]]
            blocks.append((a, a + 7, el, top, bool(a7[a, top].mean() * 365 > 0.10)))
    ix = np.concatenate([np.arange(s, e) for s, e, _, _, _ in blocks])

    def run(cm_=1.0, rng=None):
        xs, bs, prev = [], [], set()
        for s, e, el, top, on in blocks:
            if not on:
                xs.append(np.zeros(e - s))
                bs.append(np.zeros(e - s))
                prev = set()
                continue
            pk = top if rng is None else rng.choice(el, 3, replace=False)
            x = np.nan_to_num(np.nanmean(Fv[s:e][:, pk], 1)) - tbd[s:e]
            now = set(int(v) for v in pk)
            x[0] -= 0.002 * cm_ * len(now - prev) / 3
            prev = now
            xs.append(x)
            bs.append(np.nan_to_num(np.nanmean(Fv[s:e][:, el], 1)) - tbd[s:e])
        return np.concatenate(xs), np.concatenate(bs)

    def info():
        on = np.array([o for *_, o in blocks])
        return {"weeks on": int(on.sum()), "weeks": len(blocks),
                "most carried": " ".join(pd.Series([ALTS[j][:-4] for *_, top, o in blocks if o for j in top]).value_counts().head(5).index)}

    return dict(id=139, name="funding carry, best coins", kind="edge", ann=365, index=F.index[ix], run=run, info=info,
                n_act=int(sum(o for *_, o in blocks)), note="price gaps between the spot and futures legs are not modelled")


def sig_140():
    cp, F = coin_panel(), fund_panel()
    cols = np.array([cp["col"].get(s, -1) for s in ALTS])
    a7 = F.rolling(7, min_periods=7).mean().shift(1).reindex(cp["dates"]).values
    mondays = np.flatnonzero(cp["dates"].weekday == 0)
    blocks = []
    for a in mondays:
        if a < 1 or a + 7 > cp["T"]:
            continue
        ok = np.flatnonzero(np.isfinite(a7[a]) & (cols >= 0))
        ok = ok[np.isfinite(cp["P"][a - 1, cols[ok]])]
        if len(ok) >= 6:
            blocks.append((a, a + 7, cols[ok], cols[ok[np.argsort(a7[a, ok])[:3]]]))
    return tpicker(140, "uncrowded coins", cp["Rc"], cp["dates"], blocks, 0.001)


SIGS = {i: globals()[f"sig_{i}"] for i in range(101, 151)}


# ------------------------------------------------------------------ run / report
def run_all(only, budget, K, force):
    t0, d = time.time(), out_dir()
    for sid in sorted(SIGS):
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
            res = sb.judge(SIGS[sid](), K)
        except Missing as e:
            res = dict(id=sid, name=f"signal {sid}", missing=str(e))
        json.dump(res, open(f, "w"), indent=1, default=float)
        print(f"  #{sid:<3d} done in {time.time() - t1:4.0f}s" + (f"   NOT RUN: {res['missing']}" if "missing" in res else ""), flush=True)
    print("  all requested signals done -> --report")


def load_dir(d):
    return [json.load(open(os.path.join(d, f))) for f in sorted(os.listdir(d)) if f.endswith(".json")] if os.path.isdir(d) else []


def report():
    res = load_dir(out_dir())
    ran = [r for r in res if "missing" not in r]
    left = sorted(set(SIGS) - {r["id"] for r in res})
    older = [] if sb.NOISE else [r for d in ("signal_bench", "signal_bench2") for r in load_dir(os.path.join(ROOT, "out", d)) if "missing" not in r]
    print(f"\n  SIGNAL BENCH, BATCH 3 {'-- FAKE PRICES (nothing should be kept)' if sb.NOISE else '-- real data'}: {len(ran)} signals judged"
          + (f", {len(left)} not yet run ({', '.join('#%d' % i for i in left)})" if left else ""))
    if not ran:
        return
    pool = ran + older
    ok_all = sb.bh_pass([r["p"] for r in pool])
    print(f"  {'#':>3s} {'signal':34s} {'from':10s} {'to':10s} {'kind':5s} {'score':>6s} {'1st half':>8s} {'2nd half':>8s}"
          f" {'2x cost':>7s} {'own Sharpe':>10s} {'luck p':>7s}  verdict")
    keeps = []
    for r, o in sorted(zip(ran, ok_all[:len(ran)]), key=lambda z: z[0]["p"]):
        legs = [o, r["T_h1"] > 0 and r["T_h2"] > 0, r["T_2x"] > 0, r["kind"] == "dial" or r["own_sh_2x"] > 0, r["n_act"] >= 100]
        v = "KEEP" if all(legs) else ("beats luck, fails " + "/".join(n for n, g in zip(
            ["", "halves", "costs", "own return", "count"], legs) if not g) if o else "no")
        keeps += [r["id"]] if v == "KEEP" else []
        print(f"  {r['id']:>3d} {r['name'][:34]:34s} {r['start']:10s} {r['end']:10s} {r['kind']:5s} {r['T']:>+6.2f} {r['T_h1']:>+8.2f}"
              f" {r['T_h2']:>+8.2f} {r['T_2x']:>+7.2f} {r['own_sh']:>+10.2f} {r['p']:>7.4f}  {v}")
    for r in sorted(ran, key=lambda z: z["id"]):
        extra = "; ".join(f"{k}: {v}" for k, v in r.get("info", {}).items())
        if extra or r.get("note"):
            print(f"      #{r['id']} {extra}{' | ' if extra and r.get('note') else ''}{r.get('note', '')}")
    print(f"\n  score: edge = Sharpe of (signal - comparison); dial = Sharpe(signal) - Sharpe(fixed size). own Sharpe = the signal's own."
          f"\n  luck p = share of {ran[0]['K']} broken versions scoring at least as well. KEEP = passes a {sb.FDR:.0%} false-discovery cut"
          f" across all {len(pool)} signals judged in batches 1-3, score > 0 in both halves and at double costs, own return positive"
          f" at double costs, 100+ active periods.")
    print(f"  VERDICT, BATCH 3: {('KEEP ' + ', '.join('#%d' % i for i in keeps)) if keeps else 'nothing kept'}")
    for r in res:
        if "missing" in r:
            print(f"  NOT RUN #{r['id']}: {r['missing']}")
    if older:
        surv = [r["id"] for r, o in zip(older, ok_all[len(ran):]) if o]
        print(f"  INFO (not a verdict): earlier signals whose luck p still passes the cut across all {len(pool)}: "
              + (", ".join('#%d' % i for i in surv) if surv else "none"))


def status(only=()):
    for sid in sorted(SIGS):
        if only and sid not in only:
            continue
        try:
            s = SIGS[sid]()
            print(f"  #{sid:<3d} ready   {s['name']:34s} {str(s['index'][0])[:10]} -> {str(s['index'][-1])[:10]}  ({len(s['index'])} periods, {s['n_act']} active)", flush=True)
        except Missing as e:
            print(f"  #{sid:<3d} MISSING {e}", flush=True)


def smoke():
    ok = True
    T, N = 1500, 40
    idx = pd.date_range("2021-01-01", periods=T)

    def fake(i, plant):
        g = np.random.default_rng(6000 + i)
        R = g.normal(0.0005, 0.04, (T, N))
        blocks = []
        for a in range(40, T - 8, 7):
            elig = np.arange(N)
            top = g.choice(elig, 5, replace=False)
            if plant:
                R[a:a + 7, top] += 0.004
            blocks.append((a, a + 7, elig, top))
        return tpicker(i, f"tp{i}", R, idx, blocks, 0.001)

    ps = [sb.judge(fake(i, False), 200)["p"] for i in range(30)]
    kept, low = int(sb.bh_pass(ps).sum()), int(np.sum(np.array(ps) < 0.05))
    good = kept <= 1 and low <= 5
    ok &= good
    print(f"  30 patternless weekly pickers: {low} with p < 0.05, {kept} kept -> {'ok' if good else 'BAD'}")
    r = sb.judge(fake(99, True), 300)
    got = r["p"] < 0.01 and r["T_h1"] > 0 and r["T_h2"] > 0 and r["T_2x"] > 0
    ok &= got
    print(f"  planted weekly picker: score {r['T']:+.2f}, p {r['p']:.3f} -> {'passes (ok)' if got else 'fails (BAD)'}")
    f = pd.Series([True, False, np.nan, True], pd.to_datetime(["2024-01-02", "2024-01-09", "2024-01-16", "2024-01-23"]))
    a = avail(f, pd.bdate_range("2024-01-01", "2024-01-31"), 6)
    good = np.isnan(a["2024-01-05"]) and a["2024-01-08"] == 1 and a["2024-01-15"] == 0 and np.isnan(a["2024-01-22"]) and a["2024-01-29"] == 1
    ok &= bool(good)
    print(f"  a weekly figure is not used before it could be known -> {'ok' if good else 'BAD'}")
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
