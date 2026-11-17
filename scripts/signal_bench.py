"""
signal_bench.py -- ONE scorecard for the 50 signal ideas in docs/SIGNAL_IDEAS.md.

PRE-REGISTERED 2026-11-16 (Blake, 22:49 ET: "write a script to test all 50"). Every rule, cost,
window, luck test and the pass rule below was fixed before any real-data run. No tuning after.

WHAT IT DOES
  Each signal is turned into a daily (or monthly) return series x and a comparison series b:
    timing / selection signals ("edge"): b = the same asset or universe at the same average size.
        Score T = yearly mean of (x - b) divided by its yearly swing. "Does the signal earn more
        than simply being in the market that much of the time?"
    size dials ("dial"): b = the asset at the dial's average size. Score T = Sharpe(x) - Sharpe(b).
        "Does sizing by the signal give more return per unit of risk than a fixed size?"
  Luck test: the same score for 500 versions with the signal broken (moved to the wrong dates, or
  random stocks / coins / signs in its place). p = share of broken versions scoring at least as
  well. Each signal states which.
  KEEP = all of: (1) p passes a 10% false-discovery cut ACROSS EVERY SIGNAL RUN (Benjamini-Hochberg);
  (2) T > 0 in both halves of its history; (3) T > 0 at double costs; (4) for "edge" signals the
  signal's own return after double costs is positive; (5) at least 100 active days / trades (60
  for monthly series).
  A KEEP is a candidate for a strategy test, not a strategy.

HOW MANY OF THE 50 RUN HERE: 23 (22 as written + #50 in a substitute form). The other 27 are listed
with the reason at the bottom of the report: paid data, option prices (QuantConnect), calendars or
filings not yet pulled, or no history to test on. Nothing is silently dropped.

SIGNALS RUN (id as in docs/SIGNAL_IDEAS.md; one judged row each; position always uses data known
before the day it is held; costs per side in brackets)
   1 overnight-persistence picker  month-end: 20 stocks with the highest average overnight return
       over the last 63 nights (>= 50 nights, price >= $5); held overnight only next month [1 bp].
       b = every eligible stock held overnight. Luck: 20 random eligible stocks. Universe = the
       1,631 stocks with opens on disk (ever a momentum pick or random draw: flatters levels, not
       the comparison).
   2 VIX-curve dial                half size on days after VIX closed above VIX3M; S&P fund [1 bp].
   3 pension rebalancing           S&P minus 7-10y Treasury fund. Half: every day, position =
       -(21-day relative return / 5%), capped at 1. Half: last 5 trading days of the month,
       -(month-to-date relative return / 5%). [2 bp for the pair]
   5 buy at the close              each monthly rebalance: first-night return of the stocks added
       minus that of the stocks dropped, over 20. Luck: random signs. Monthly series.
   6 dividend month                stocks with a dividend 3, 6, 9 or 12 months ago, equal weight,
       this month [10 bp a month]. b = other dividend payers. Luck: random payers. Needs --fetch.
   8 dealer-positioning dial       half size after the dealer gamma estimate closed below its
       252-day median; S&P fund [1 bp].
  15 activist filings              buy at the close of the day after a 13D filing, hold 60 trading
       days [20 bp]. b = small-cap fund on the same days. Luck: random stocks, same dates.
  27 turn of the month             S&P fund on the last trading day and first three of each month.
  28 option expiry week            S&P fund in the week of the third Friday.
  29 Fed and jobs days             S&P fund on Fed decision days and first Fridays (jobs report;
       an approximation of the release calendar). Inflation days not included (no free calendar).
  31 total insider buying          S&P fund next month when this month's count of insider purchase
       filings is over 1.25x its median of the prior 24 months.
  32 expected minus actual swings  S&P fund next month when (VIX^2/12 - last 21 days' variance) is
       above its median of the prior 60 months.
  33 off-exchange buying           S&P fund on days after the 5-day dark-pool index is above its
       252-day median.
  34 bonds lead stocks             S&P fund this month if the Treasury fund rose last month.
  36 buyback blackout              S&P fund except from the 15th of a quarter's last month to the
       25th of the next month (an approximation of blackout windows).
  37 Fed liquidity                 S&P fund when Fed assets minus Treasury cash minus reverse repo
       rose over 4 weeks (usable from the Monday after). Needs --fetch (FRED).
  38 volatility cap on picks       momentum picks; a pick's weight is cut to 50% / its yearly swing
       when that swing is over 50%. b = equal weight at the same average size. Luck: the same cuts
       given to random picks.
  39 late-evening crypto           Bitcoin 21:00-23:00 UTC, no costs (an execution-timing claim),
       2017-08 -> 2021-05 only (years the earlier clock test never used). Luck: random signs.
  42 stablecoin supply             Bitcoin on days after 30-day supply growth (lagged 2 days) is
       above its 365-day median [10 bp]. Needs --fetch.
  43 Coinbase price gap            Bitcoin on days after the 7-day average of Coinbase / Binance - 1
       is positive [10 bp].
  45 weekend futures gap           Bitcoin: if Sunday 18:00 New York is >= 1% from Friday 17:00,
       bet on the gap closing; out at the first hourly close through Friday's price or the next
       Friday 17:00 [5 bp]. Luck: the same positions moved by whole weeks.
  48 weekly winners, big coins     Mondays 00:00 UTC: the 3 best 7-day performers among the 10
       most-traded coins, held a week, traded an hour later [10 bp]. b = all 10. Luck: 3 random.
  50 Bitcoin protection price      SUBSTITUTE: no free history of crash-protection prices, so the
       dial uses Deribit's expected-swing index: half size after it closed above its 365-day median.

USAGE
    python3.10 scripts/signal_bench.py --smoke            # engine on fake data: noise fails, planted passes
    python3.10 scripts/signal_bench.py --fetch [--budget 150]   # free downloads; rerun until done
    python3.10 scripts/signal_bench.py --status [--only 1,2]   # which signals have their data (no returns)
    python3.10 scripts/signal_bench.py --run --noise [--budget 150]   # every signal on FAKE prices
    python3.10 scripts/signal_bench.py --report --noise   # ... must keep nothing
    python3.10 scripts/signal_bench.py --run [--budget 150] [--only 1,2,3]   # real; resumable
    python3.10 scripts/signal_bench.py --report | tee logs/signal_bench.txt
"""
import argparse
import contextlib
import io
import json
import os
import subprocess
import sys
import time
import warnings
import zlib

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "archive"))
NOISE = False
SALT = ""          # --salt: a different set of fake prices, to re-check the fake-price run
SEED = 20261116
FDR = 0.10
K_NULL = 500


class Missing(Exception):
    pass


# ------------------------------------------------------------------ small helpers
def out_dir():
    d = os.path.join(ROOT, "out", ("signal_bench_noise" + SALT) if NOISE else "signal_bench")
    os.makedirs(d, exist_ok=True)
    return d


def need(path, why):
    if not os.path.exists(path) or os.path.getsize(path) < 50:
        raise Missing(why)
    return path


def nz(r, key):
    """In --noise mode, replace returns with patternless ones of the same size (gaps kept)."""
    if not NOISE:
        return r
    rng = np.random.default_rng(zlib.crc32((key + SALT).encode()))
    v = rng.normal(0.0, float(np.nanstd(np.asarray(r, float))), np.shape(r))
    if isinstance(r, pd.DataFrame):
        return pd.DataFrame(v, r.index, r.columns).where(r.notna())
    if isinstance(r, pd.Series):
        return pd.Series(v, r.index).where(r.notna())
    return np.where(np.isfinite(r), v, np.nan)


def sh(a, ann):
    a = np.asarray(a, float)
    a = a[np.isfinite(a)]
    if len(a) < 3:
        return 0.0
    s = a.std(ddof=1)
    return float(a.mean() / s * np.sqrt(ann)) if s > 0 else 0.0


def score(kind, x, b, ann):
    return sh(x, ann) - sh(b, ann) if kind == "dial" else sh(np.asarray(x) - np.asarray(b), ann)


def bh_pass(ps, q=FDR):
    """Benjamini-Hochberg: which p-values survive a false-discovery rate of q."""
    ps = np.asarray(ps, float)
    order = np.argsort(ps)
    m = len(ps)
    ok = np.zeros(m, bool)
    thresh = q * (np.arange(1, m + 1)) / m
    hit = np.flatnonzero(ps[order] <= thresh)
    if len(hit):
        ok[order[:hit[-1] + 1]] = True
    return ok


# ------------------------------------------------------------------ loaders
def px_ret(sym):
    d = pd.read_csv(need(os.path.join(DATA, "pivot_x", sym + ".csv"), f"no daily file for {sym}"),
                    index_col=0, parse_dates=True)
    return nz(d["close"].pct_change().dropna(), "px" + sym)


def cboe(name):
    p = need(os.path.join(DATA, "volidx", name + ".csv"), f"{name} not downloaded (--fetch)")
    d = pd.read_csv(p)
    s = pd.Series(pd.to_numeric(d["CLOSE"], errors="coerce").values, pd.to_datetime(d["DATE"])).dropna()
    return s[~s.index.duplicated()].sort_index()


def dix():
    return pd.read_csv(need(os.path.join(DATA, "floor_x", "DIX.csv"), "no DIX.csv"), index_col=0,
                       parse_dates=True)


def steady_daily():
    p = os.path.join(DATA, "momentum_cap_daily.csv")
    if not os.path.exists(p):
        return None
    return nz(pd.read_csv(p, index_col=0, parse_dates=True)["STEADY"], "steady")


_NIGHT = {}


def load_night():
    if not _NIGHT:
        O = pd.read_parquet(need(os.path.join(DATA, "structural", "night_open.parquet"), "no opens on disk"))
        C = pd.read_parquet(os.path.join(DATA, "structural", "night_close.parquet"))
        on, idr = O / C.shift(1) - 1, C / O - 1
        on, idr = on.where(on.abs() < 0.5), idr.where(idr.abs() < 0.5)
        on, idr = nz(on, "on"), nz(idr, "idr")
        _NIGHT.update(on=on, idr=idr, cc=(1 + on) * (1 + idr) - 1, C=C)
    return _NIGHT["on"], _NIGHT["idr"], _NIGHT["cc"], _NIGHT["C"]


def windows():
    """CHIMERA's monthly stock picks (momentum_v2 STEADY top 20), as in structural_screen.run_night."""
    p = os.path.join(ROOT, "out", "signal_bench_windows.json")
    if os.path.exists(p):
        return [(pd.Timestamp(a), pd.Timestamp(b), c) for a, b, c in json.load(open(p))]
    import blowup_scan as B
    import blowup_us as U
    import momentum_v2 as M
    with contextlib.redirect_stdout(io.StringIO()):
        px, vol, spy, feed = U.load()
        U.MIN_PX = M.MIN_PX
        sets, ever = U.liquid_members(px, vol, M.MIN_DV)
        px = px[ever]
        spy = spy.reindex(px.index).ffill()
        days = sorted(sets)
        members = lambda t: sets[max(d for d in days if d <= t)]  # noqa: E731
        B.PICKLOG.clear()
        M.run(px, spy, members)
    log = pd.DataFrame([r for r in B.PICKLOG if r[1] == "STEADY"], columns=["t2", "v", "s", "r"])
    idx, W = px.index, []
    for t2 in sorted(log.t2.unique()):
        t2 = pd.Timestamp(t2)
        prior = idx[idx < t2.to_period("M").start_time]
        if len(prior):
            W.append((prior[-1], t2, list(log[log.t2 == t2].s)))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump([(str(a.date()), str(b.date()), c) for a, b, c in W], open(p, "w"))
    return W


def btc_hourly():
    """Bitcoin hourly closes; index = hours since 1970 (bar start, UTC)."""
    parts = []
    for d in ("binance_1h_early", "binance_1h"):
        f = os.path.join(DATA, d, "BTCUSDT.npz")
        if os.path.exists(f):
            a = np.load(f)
            parts.append(pd.Series(a["c"].astype(float), a["h"].astype(np.int64)))
    if not parts:
        raise Missing("no Bitcoin hourly file")
    s = pd.concat(parts)
    s = s[~s.index.duplicated(keep="last")].sort_index()
    return s.reindex(range(int(s.index[0]), int(s.index[-1]) + 1)).ffill()


def btc_daily_ret():
    c = btc_hourly()
    d = c[c.index % 24 == 23]
    d.index = pd.to_datetime((d.index // 24) * 86400, unit="s")
    return d, nz(d.pct_change().dropna(), "btcd")


# ------------------------------------------------------------------ signal builders
def timing(sid, name, r, pos, cost, kind="edge", ann=252, note="", info_r=None):
    """pos[t] = size held during day t (already lagged). Luck test: pos moved in time."""
    df = pd.concat([r.rename("r"), pos.rename("p").astype(float)], axis=1).dropna()
    if len(df) < 300:
        raise Missing("too little overlapping history")
    rv, pv = df.r.values, df.p.values

    def run(cm=1.0, rng=None):
        p = pv if rng is None else np.roll(pv, int(rng.integers(60, len(pv) - 60)))
        return p * rv - cost * cm * np.abs(np.diff(p, prepend=p[:1])), pv.mean() * rv

    def info():
        if info_r is None:
            return {}
        d2 = pd.concat([info_r.rename("r"), pos.rename("p").astype(float)], axis=1).dropna()
        if len(d2) < 300:
            return {}
        x = d2.p.values * d2.r.values
        return {"same dial on CHIMERA's stock picker": round(score(kind, x, d2.p.mean() * d2.r.values, ann), 2)}

    mode = pd.Series(pv).round(6).mode().iloc[0]
    return dict(id=sid, name=name, kind=kind, ann=ann, index=df.index, run=run, note=note, info=info,
                n_act=int((np.abs(pv - mode) > 1e-9).sum()))


def month_pos(idx, flag_by_month):
    """Daily size from a True/False per month that applies to the FOLLOWING month."""
    per = idx.to_period("M")
    f = flag_by_month.copy()
    f.index = f.index + 1
    return pd.Series(f.reindex(per).values, idx)


def spy():
    return px_ret("SPY")


def sig_27():
    r = spy()
    per = r.index.to_period("M")
    g = pd.Series(1, r.index).groupby(per)
    pos = ((g.cumcount(ascending=False) == 0) | (g.cumcount() < 3)).astype(float)
    return timing(27, "turn of the month", r, pos, 0.0001)


def sig_28():
    r = spy()
    fri = r.index + pd.to_timedelta(4 - r.index.weekday, "D")
    return timing(28, "option expiry week", r, pd.Series(((fri.day >= 15) & (fri.day <= 21)).astype(float), r.index), 0.0001)


def sig_29():
    r = spy()
    r = r[r.index >= "2003-01-01"]
    f = pd.to_datetime(pd.read_csv(need(os.path.join(DATA, "fomc_dates.csv"), "no Fed dates"))["date"])
    pos = r.index.isin(f) | ((r.index.weekday == 4) & (r.index.day <= 7))
    return timing(29, "Fed and jobs days", r, pd.Series(pos.astype(float), r.index), 0.0001,
                  note="jobs day = first Friday (approximation); inflation days not included")


def sig_3():
    df = pd.concat([spy().rename("s"), px_ret("IEF").rename("b")], axis=1).dropna()
    l = np.log1p(df.s) - np.log1p(df.b)
    thr = -(l.rolling(21).sum().shift(1) / 0.05).clip(-1, 1)
    per = df.index.to_period("M")
    mtd = l.groupby(per).cumsum().shift(1)
    last5 = pd.Series(1, df.index).groupby(per).cumcount(ascending=False) < 5
    cal = (-(mtd / 0.05).clip(-1, 1)).where(last5, 0.0)
    return timing(3, "pension rebalancing", df.s - df.b, 0.5 * thr + 0.5 * cal, 0.0002,
                  note="a simplified form of the paper's two signals")


def sig_34():
    df = pd.concat([spy().rename("s"), px_ret("IEF").rename("b")], axis=1).dropna()
    m = (1 + df.b).groupby(df.index.to_period("M")).prod() - 1
    return timing(34, "bonds lead stocks", df.s, month_pos(df.index, m > 0).astype(float), 0.0001)


def sig_32():
    r = spy()
    v = cboe("VIX").reindex(r.index).ffill()
    per = r.index.to_period("M")
    vrp = (v.groupby(per).last() / 100) ** 2 / 12 - (r ** 2).rolling(21).sum().groupby(per).last()
    flag = vrp > vrp.shift(1).rolling(60, min_periods=24).median()
    flag = flag.where(vrp.shift(1).rolling(60, min_periods=24).count() >= 24)
    return timing(32, "expected minus actual swings", r, month_pos(r.index, flag).astype(float), 0.0001)


def sig_2():
    r = spy()
    ratio = (cboe("VIX") / cboe("VIX3M")).dropna().reindex(r.index).shift(1)
    size = pd.Series(np.where(ratio > 1, 0.5, 1.0), r.index).where(ratio.notna())
    return timing(2, "VIX-curve dial", r, size, 0.0001, kind="dial", info_r=steady_daily())


def sig_8():
    r = spy()
    g = dix()["gex"]
    low = (g < g.rolling(252).median()).where(g.rolling(252).count() >= 252)
    low = low.reindex(r.index).shift(1)
    size = pd.Series(np.where(low == 1, 0.5, 1.0), r.index).where(low.notna())
    return timing(8, "dealer-positioning dial", r, size, 0.0001, kind="dial", info_r=steady_daily())


def sig_33():
    r = spy()
    d5 = dix()["dix"].rolling(5).mean()
    flag = (d5 > d5.rolling(252).median()).where(d5.rolling(252).count() >= 252)
    return timing(33, "off-exchange buying", r, flag.reindex(r.index).shift(1).astype(float), 0.0001)


def sig_31():
    r = spy()
    d = pd.read_csv(need(os.path.join(DATA, "insider_buys.csv.gz"), "no insider file"),
                    usecols=["filing_date", "issuer_cik", "owner_cik"]).drop_duplicates()
    cnt = d.groupby(pd.to_datetime(d.filing_date).dt.to_period("M")).size()
    cnt = cnt.reindex(pd.period_range(cnt.index[0], cnt.index[-1], freq="M"), fill_value=0)
    med = cnt.shift(1).rolling(24, min_periods=24).median()
    flag = (cnt > 1.25 * med).where(med.notna())
    return timing(31, "total insider buying", r, month_pos(r.index, flag).astype(float), 0.0001)


def sig_36():
    r = spy()
    m, dd = r.index.month, r.index.day
    black = (np.isin(m, [3, 6, 9, 12]) & (dd >= 15)) | (np.isin(m, [1, 4, 7, 10]) & (dd <= 25))
    return timing(36, "buyback blackout", r, pd.Series((~black).astype(float), r.index), 0.0001,
                  note="fixed calendar windows stand in for real blackout dates")


def fred(name):
    p = need(os.path.join(DATA, "fred", name + ".csv"), f"FRED {name} not downloaded (--fetch)")
    d = pd.read_csv(p)
    return pd.Series(pd.to_numeric(d.iloc[:, 1], errors="coerce").values, pd.to_datetime(d.iloc[:, 0])).dropna()


def sig_37():
    r = spy()
    bn = lambda z: z / 1000.0 if z.median() > 20000 else z      # noqa: E731  (some series are in millions)
    a, t, rr = bn(fred("WALCL")), bn(fred("WTREGEN")), bn(fred("RRPONTSYD"))
    nl = (a - t.reindex(a.index, method="ffill") - rr.reindex(a.index, method="ffill").fillna(0)).dropna()
    flag = (nl.diff(4) > 0).where(nl.diff(4).notna())
    flag.index = flag.index + pd.Timedelta(days=5)
    pos = flag.reindex(r.index, method="ffill")
    return timing(37, "Fed liquidity", r[r.index >= "2010-01-01"], pos.astype(float), 0.0001)


def sig_1():
    on, idr, cc, C = load_night()
    idx, onv, cv, idv = on.index, on.values, C.values, idr.values
    per = idx.to_period("M")
    me = np.flatnonzero(np.r_[per[1:] != per[:-1], True])
    blocks = []
    for a, e in zip(me[:-1], me[1:]):
        if a < 63:
            continue
        w = onv[a - 62:a + 1]
        elig = np.flatnonzero((np.isfinite(w).sum(0) >= 50) & (np.nan_to_num(cv[a]) >= 5))
        if len(elig) < 100:
            continue
        sc = np.nanmean(w[:, elig], 0)
        blocks.append((a + 1, e + 1, elig, elig[np.argsort(sc)[-20:]]))
    ix = np.concatenate([np.arange(s, e) for s, e, _, _ in blocks])
    c = 0.0001

    def run(cm=1.0, rng=None):
        xs, bs = [], []
        for s, e, elig, top in blocks:
            H = onv[s:e]
            pk = top if rng is None else rng.choice(elig, 20, replace=False)
            xs.append(np.nan_to_num(np.nanmean(H[:, pk], 1)) - 2 * c * cm)
            bs.append(np.nan_to_num(np.nanmean(H[:, elig], 1)) - 2 * c * cm)
        return np.concatenate(xs), np.concatenate(bs)

    def info():
        d = np.concatenate([np.nan_to_num(np.nanmean(idv[s:e][:, top], 1)) for s, e, _, top in blocks])
        x, b = run()
        return {"picks overnight, % a year before costs": round((x.mean() + 2 * c) * 252 * 100, 1),
                "all stocks overnight, % a year before costs": round((b.mean() + 2 * c) * 252 * 100, 1),
                "same picks in the daytime, % a year": round(d.mean() * 252 * 100, 1)}

    return dict(id=1, name="overnight-persistence picker", kind="edge", ann=252, index=idx[ix], run=run,
                note="universe = stocks with opens on disk", info=info, n_act=len(ix))


def sig_5():
    on, idr, cc, C = load_night()
    W, idx = windows(), on.index
    g, dts, prev = [], [], None
    for t, t2, picks in W:
        days = idx[(idx > t) & (idx <= t2)]
        if len(days) and prev is not None:
            adds = [s for s in picks if s not in prev and s in on.columns]
            drops = [s for s in prev if s not in picks and s in on.columns]
            g.append((np.nansum(on.loc[days[0], adds].values) - np.nansum(on.loc[days[0], drops].values)) / 20.0)
            dts.append(days[0])
        prev = set(picks)
    gv = np.array(g, float)
    if len(gv) < 60:
        raise Missing("too few rebalances")

    def run(cm=1.0, rng=None):
        v = gv if rng is None else gv * rng.choice([-1.0, 1.0], len(gv))
        return v, np.zeros(len(v))

    return dict(id=5, name="buy at the close on rebalance day", kind="edge", ann=12, index=pd.DatetimeIndex(dts),
                run=run, note="a gain only if the live system now buys the next morning",
                info=lambda: {"gain, % a year": round(gv.mean() * 12 * 100, 2)}, n_act=len(gv))


def sig_38():
    on, idr, cc, C = load_night()
    W, idx, ccv = windows(), cc.index, cc.values
    col = {s: i for i, s in enumerate(cc.columns)}
    blocks = []
    for t, t2, picks in W:
        js = np.array([col[s] for s in picks if s in col], int)
        a, e = idx.searchsorted(t, side="right"), idx.searchsorted(t2, side="right")
        if e <= a or a < 64 or not len(js):
            continue
        vol = np.nanstd(ccv[a - 63:a][:, js], axis=0, ddof=1) * np.sqrt(252)
        blocks.append((a, e, js, np.nan_to_num(np.minimum(1.0, 0.50 / np.where(vol > 0, vol, np.nan)), nan=1.0)))
    ix = np.concatenate([np.arange(a, e) for a, e, _, _ in blocks])

    def run(cm=1.0, rng=None):
        xs, qs, es = [], [], []
        for a, e, js, mult in blocks:
            m = mult if rng is None else rng.permutation(mult)
            H = np.nan_to_num(ccv[a:e][:, js])
            xs.append(H @ (m / 20.0))
            qs.append(H.sum(1) / 20.0)
            es.append(np.full(e - a, m.sum() / 20.0))
        return np.concatenate(xs), np.concatenate(es).mean() * np.concatenate(qs)

    return dict(id=38, name="volatility cap on picks", kind="dial", ann=252, index=idx[ix], run=run, note="",
                info=lambda: {"average size after the cap": round(float(np.mean([m.sum() / 20 for *_, m in blocks])), 2)},
                n_act=len(ix))


def sig_6():
    d = pd.read_csv(need(os.path.join(DATA, "dividends_ex.csv"), "dividend dates not downloaded (--fetch)"))
    done = set(open(os.path.join(DATA, "dividends_done.txt")).read().split())
    C = pd.read_parquet(os.path.join(DATA, "us_universe", "close.parquet"))
    cols = [s for s in C.columns if s in done]
    if len(cols) < 500:
        raise Missing(f"dividend dates for only {len(cols)} stocks so far (--fetch)")
    mret = C[cols].groupby(C.index.to_period("M")).last().pct_change()
    mret = nz(mret.where(mret.abs() < 2), "div")
    d = d[d.sym.isin(cols)]
    pay = pd.crosstab(pd.to_datetime(d.date).dt.to_period("M"), d.sym).reindex(index=mret.index, columns=cols, fill_value=0) > 0
    pv, mv = pay.values, mret.values
    rows = []
    for i in range(13, len(mret)):
        pred = pv[i - 3] | pv[i - 6] | pv[i - 9] | pv[i - 12]
        allp = pv[i - 12:i].any(0)
        ok = np.isfinite(mv[i])
        P, A = np.flatnonzero(pred & ok), np.flatnonzero(allp & ~pred & ok)
        if len(P) >= 20 and len(A) >= 20:
            rows.append((i, P, A, np.flatnonzero(allp & ok)))
    if len(rows) < 60:
        raise Missing("too few months")

    def run(cm=1.0, rng=None):
        x = [mv[i, P if rng is None else rng.choice(U, len(P), replace=False)].mean() - 0.001 * cm for i, P, A, U in rows]
        return np.array(x), np.array([mv[i, A].mean() for i, P, A, U in rows])

    return dict(id=6, name="dividend month", kind="edge", ann=12, index=mret.index[[r[0] for r in rows]].to_timestamp(),
                run=run, note="surviving companies only (dividend history from Yahoo)", info=lambda: {}, n_act=len(rows))


def sig_15():
    ev = pd.read_csv(need(os.path.join(DATA, "activist_13d.csv"), "no 13D file"), parse_dates=["filed"])
    C = pd.read_parquet(os.path.join(DATA, "us_universe", "close.parquet"))
    R = C.pct_change()
    R = nz(R.where(R.abs() < 0.5), "act").values
    valid = C.notna().values
    idx, col = C.index, {s: j for j, s in enumerate(C.columns)}
    iwm = pd.read_csv(os.path.join(DATA, "structural", "iwm.csv"), index_col=0, parse_dates=True).iloc[:, 0]
    iw = nz(iwm.pct_change(), "iwm").reindex(idx).fillna(0).values
    T, H, c = len(idx), 60, 0.002
    e_i, j_i = [], []
    for tk, f in zip(ev.ticker, ev.filed):
        e = idx.searchsorted(f, side="right")          # first trading day after the filing
        if f >= idx[0] and tk in col and e + H < T and valid[e, col[tk]]:
            e_i.append(e)
            j_i.append(col[tk])
    e_i, j_i = np.array(e_i), np.array(j_i)
    if len(e_i) < 300:
        raise Missing("too few events with prices")
    rows = e_i[:, None] + 1 + np.arange(H)[None, :]

    def book(js, cm):
        v = R[rows, js[:, None]].copy()
        v[:, 0] -= c * cm
        v[:, -1] -= c * cm
        ok = np.isfinite(v)
        s = np.bincount(rows[ok], weights=v[ok], minlength=T)
        n = np.bincount(rows[ok], minlength=T)
        return np.where(n > 0, s / np.maximum(n, 1), 0.0), n > 0

    lo = int(e_i.min()) + 1

    def run(cm=1.0, rng=None):
        js = j_i
        if rng is not None:
            cand = rng.integers(0, R.shape[1], (len(e_i), 12))
            good = valid[e_i[:, None], cand]
            js = cand[np.arange(len(e_i)), good.argmax(1)]
        x, on_ = book(js, cm)
        return x[lo:], np.where(on_, iw, 0.0)[lo:]

    return dict(id=15, name="activist filings", kind="edge", ann=252, index=idx[lo:], run=run, note="",
                info=lambda: {"events": int(len(e_i))}, n_act=int(len(e_i)))


def sig_39():
    c = btc_hourly()
    r = nz(c.pct_change().dropna(), "btch")
    r = r[r.index < 450696]                       # before 2021-06-01 00:00 UTC
    hod = r.index % 24
    day = r.index // 24
    x = (r.where((hod == 21) | (hod == 22), 0.0)).groupby(day).sum()
    b = r.groupby(day).sum() * (2 / 24)
    xv, bv = x.values, b.values
    if len(xv) < 500:
        raise Missing("needs the 2017-2020 Bitcoin hourly file (data/binance_1h_early)")

    def run(cm=1.0, rng=None):
        if rng is None:
            return xv, bv
        return bv + (xv - bv) * rng.choice([-1.0, 1.0], len(xv)), bv

    return dict(id=39, name="late-evening crypto", kind="edge", ann=365, run=run, n_act=len(xv),
                index=pd.to_datetime(x.index.values * 86400, unit="s"), note="no costs: an execution-timing claim",
                info=lambda: {"the two hours, bp a day": round(xv.mean() * 1e4, 2), "a fair share of the day, bp": round(bv.mean() * 1e4, 2)})


def sig_42():
    d, r = btc_daily_ret()
    j = json.load(open(need(os.path.join(DATA, "stablecoins_total.json"), "stablecoin supply not downloaded (--fetch)")))
    s = pd.Series({pd.to_datetime(int(k["date"]), unit="s"): float(sum(k["totalCirculatingUSD"].values())) for k in j}).sort_index()
    g = s / s.shift(30) - 1
    flag = (g > g.rolling(365).median()).where(g.rolling(365).count() >= 365)
    return timing(42, "stablecoin supply", r, flag.shift(2).reindex(r.index).astype(float), 0.001, ann=365)


def sig_43():
    d, r = btc_daily_ret()
    cb = pd.read_csv(need(os.path.join(DATA, "floor_x", "CB_BTC.csv"), "no Coinbase daily file"), index_col=0, parse_dates=True)["close"]
    prem = (cb / d - 1).dropna()
    flag = (prem.rolling(7).mean() > 0).where(prem.rolling(7).count() >= 7)
    return timing(43, "Coinbase price gap", r, flag.shift(1).reindex(r.index).astype(float), 0.001, ann=365,
                  note="Binance prices are in a dollar token, Coinbase in dollars")


def sig_50():
    d, r = btc_daily_ret()
    v = pd.read_csv(need(os.path.join(DATA, "deribit_dvol_btc.csv"), "no Deribit index file"), index_col=0, parse_dates=True)["close"]
    high = (v > v.rolling(365, min_periods=180).median()).where(v.rolling(365, min_periods=180).count() >= 180).shift(1)
    high = high.reindex(r.index)
    size = pd.Series(np.where(high == 1, 0.5, 1.0), r.index).where(high.notna())
    return timing(50, "Bitcoin protection price (substitute)", r, size, 0.001, kind="dial", ann=365,
                  note="uses the expected-swing index, not crash-protection prices")


def sig_45():
    c = btc_hourly()
    c = c[c.index >= 420480]                      # 2017-12-20, after CME futures began trading
    cv = c.values
    r = nz(pd.Series(cv).pct_change().fillna(0.0), "btcw").values
    ny = pd.to_datetime(c.index.values * 3600, unit="s", utc=True).tz_convert("America/New_York")
    wd, hr = np.asarray(ny.weekday), np.asarray(ny.hour)
    fri = np.flatnonzero((wd == 4) & (hr == 16))
    sun = np.flatnonzero((wd == 6) & (hr == 17))
    pos, n_tr = np.zeros(len(cv)), 0
    for k, f in enumerate(fri[:-1]):
        s = sun[np.searchsorted(sun, f)] if np.searchsorted(sun, f) < len(sun) else None
        if s is None or s - f > 60:
            continue
        gap = cv[s] / cv[f] - 1
        if abs(gap) < 0.01:
            continue
        d, n_tr = -np.sign(gap), n_tr + 1
        for j in range(s + 1, min(fri[k + 1] + 1, len(cv))):
            pos[j] = d
            if (d < 0 and cv[j] <= cv[f]) or (d > 0 and cv[j] >= cv[f]):
                break
    day = (c.index.values // 24)
    nwk = len(cv) // 168

    def run(cm=1.0, rng=None):
        p = pos if rng is None else np.roll(pos, 168 * int(rng.integers(4, nwk - 4)))
        x = p * r - 0.0005 * cm * np.abs(np.diff(p, prepend=p[:1]))
        return (pd.Series(x).groupby(day).sum().values, pd.Series(pos.mean() * r).groupby(day).sum().values)

    return dict(id=45, name="weekend futures gap", kind="edge", ann=365, run=run, n_act=n_tr,
                index=pd.to_datetime(np.unique(day) * 86400, unit="s"), note="spot prices stand in for the future",
                info=lambda: {"weekends with a gap of 1% or more": n_tr, "all weekends": int(len(fri) - 1)})


def sig_48():
    import combo_binance as cb
    import majors_screen as mj
    with contextlib.redirect_stdout(io.StringIO()):
        syms, load = cb.cache()
        P = mj.prepare(syms, load, mj.CFG)
    C, E = P["C"], P["E"]
    N, T = C.shape
    h0, lo = mj.CFG["h_first"], mj.CFG["h_judge"] - mj.CFG["h_first"]
    R = np.zeros((N, T))
    R[:, 1:] = np.nan_to_num(C[:, 1:] / C[:, :-1] - 1)
    if NOISE:
        R = np.nan_to_num(nz(np.where(R != 0, R, np.nan), "coins"))
    weeks = []
    for t in range(max(lo, 170), T - 170):
        if (h0 + t) % 168 != 96:                  # Monday 00:00 UTC
            continue
        el = np.flatnonzero(E[:, t - 1] & np.isfinite(C[:, t - 1]) & np.isfinite(C[:, t - 169]))
        if len(el) >= 5:
            weeks.append((t, el, el[np.argsort(C[el, t - 1] / C[el, t - 169] - 1)[-3:]]))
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

    return dict(id=48, name="weekly winners, big coins", kind="edge", ann=365, run=run, n_act=len(weeks), note="",
                index=pd.to_datetime(((h0 + t0) // 24 + np.arange(nd)) * 86400, unit="s"), info=lambda: {"weeks": len(weeks)})


SIGS = {1: sig_1, 2: sig_2, 3: sig_3, 5: sig_5, 6: sig_6, 8: sig_8, 15: sig_15, 27: sig_27, 28: sig_28,
        29: sig_29, 31: sig_31, 32: sig_32, 33: sig_33, 34: sig_34, 36: sig_36, 37: sig_37, 38: sig_38,
        39: sig_39, 42: sig_42, 43: sig_43, 45: sig_45, 48: sig_48, 50: sig_50}

NOT_RUN = {
    4: ("winners around earnings", "needs earnings announcement dates: one pull from the SEC, which requires a contact e-mail"),
    7: ("token unlock calendar", "needs a history of unlock dates (calendar sites; not pulled yet)"),
    9: ("text-based peer catch-up", "the free peer lists are keyed to a paid company identifier"),
    10: ("merger premium", "needs a list of announced deals built from SEC filings"),
    11: ("earnings surprise, announcement day", "needs earnings announcement dates (as #4)"),
    12: ("expected announcers", "needs earnings announcement dates (as #4)"),
    13: ("unchanged annual reports", "needs the text of several thousand annual reports (large SEC pull)"),
    14: ("headlines scored by a language model", "needs a news pull and a model to score each headline"),
    16: ("index deletion rebound", "needs prices of delisted companies (paid)"),
    17: ("momentum-fund rebalance", "needs the fund's past holdings"),
    18: ("leveraged single-stock funds", "needs minute bars for each stock and the funds' sizes"),
    19: ("new-listing quiet period", "needs a clean list of IPO dates"),
    20: ("drug-decision run-up", "needs a history of FDA decision dates"),
    21: ("government contract awards", "needs the federal award files matched to companies"),
    22: ("congressional leaders' trades", "needs the disclosure files matched to tickers"),
    23: ("true short interest", "needs the FINRA short-interest files (free, not pulled yet)"),
    24: ("small-investor order flow", "needs trade-by-trade data for every stock"),
    25: ("call-versus-put price gap", "needs option prices (QuantConnect)"),
    26: ("pre-earnings option run-up", "needs option prices (QuantConnect)"),
    30: ("total short interest", "needs the FINRA short-interest files (as #23)"),
    35: ("survey gloom", "needs the survey history file"),
    40: ("bond-fund discount in stress", "needs the funds' daily asset values"),
    41: ("basis carry with a switch", "needs each futures contract's price and expiry; also switched off today"),
    44: ("Bitcoin fund flows", "needs the daily flow tables"),
    46: ("funding-payment clock", "needs Binance funding history (not reachable from a US connection)"),
    47: ("listing footprints", "cannot be backtested: it is a forward monitor"),
    49: ("copying large wallets", "no usable history"),
}


# ------------------------------------------------------------------ judging
def judge(sig, K):
    kind, ann = sig["kind"], sig["ann"]
    x, b = sig["run"](1.0, None)
    x2, b2 = sig["run"](2.0, None)
    x, b = np.asarray(x, float), np.asarray(b, float)
    m = len(x) // 2
    T = score(kind, x, b, ann)
    rng = np.random.default_rng([SEED, sig["id"]])
    nulls = np.array([score(kind, *sig["run"](1.0, rng), ann) for _ in range(K)])
    eq = np.cumprod(1 + np.nan_to_num(x))
    idx = sig["index"]
    return dict(id=sig["id"], name=sig["name"], kind=kind, ann=ann, start=str(idx[0])[:10], end=str(idx[-1])[:10],
                n=int(len(x)), n_act=int(sig["n_act"]), T=T, T_h1=score(kind, x[:m], b[:m], ann),
                T_h2=score(kind, x[m:], b[m:], ann), T_2x=score(kind, x2, b2, ann), own_sh=sh(x, ann),
                own_sh_2x=sh(x2, ann), bench_sh=sh(b, ann), ann_ret=float(np.nanmean(x) * ann),
                worst=float((eq / np.maximum.accumulate(eq) - 1).min()), p=float((1 + (nulls >= T).sum()) / (K + 1)),
                null_med=float(np.median(nulls)), null_95=float(np.percentile(nulls, 95)), K=K,
                note=sig.get("note", ""), info=sig["info"]() if sig.get("info") else {})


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
            res = judge(SIGS[sid](), K)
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
    print(f"\n  SIGNAL BENCH {'-- FAKE PRICES (nothing should be kept)' if NOISE else '-- real data'}: {len(ran)} signals judged"
          + (f", {len(left)} not yet run ({', '.join('#%d' % i for i in left)})" if left else ""))
    if not ran:
        return
    ok = bh_pass([r["p"] for r in ran])
    print(f"  {'#':>3s} {'signal':38s} {'from':10s} {'to':10s} {'kind':5s} {'score':>6s} {'1st half':>8s} {'2nd half':>8s}"
          f" {'2x cost':>7s} {'own Sharpe':>10s} {'luck p':>7s}  verdict")
    keeps = []
    for r, o in sorted(zip(ran, ok), key=lambda z: z[0]["p"]):
        need_n = 60 if r["ann"] == 12 else 100
        legs = [o, r["T_h1"] > 0 and r["T_h2"] > 0, r["T_2x"] > 0, r["kind"] == "dial" or r["own_sh_2x"] > 0, r["n_act"] >= need_n]
        v = "KEEP" if all(legs) else ("beats luck, fails " + "/".join(n for n, g in zip(
            ["", "halves", "costs", "own return", "count"], legs) if not g) if o else "no")
        keeps += [r["id"]] if v == "KEEP" else []
        print(f"  {r['id']:>3d} {r['name'][:38]:38s} {r['start']:10s} {r['end']:10s} {r['kind']:5s} {r['T']:>+6.2f} {r['T_h1']:>+8.2f}"
              f" {r['T_h2']:>+8.2f} {r['T_2x']:>+7.2f} {r['own_sh']:>+10.2f} {r['p']:>7.3f}  {v}")
    for r in sorted(ran, key=lambda z: z["id"]):
        extra = "; ".join(f"{k}: {v}" for k, v in r.get("info", {}).items())
        if extra or r.get("note"):
            print(f"      #{r['id']} {extra}{' | ' if extra and r.get('note') else ''}{r.get('note', '')}")
    print(f"\n  score: edge = yearly mean of (signal - comparison) / its yearly swing; dial = Sharpe(signal) - Sharpe(fixed size)."
          f"\n  luck p = share of {ran[0]['K']} broken versions scoring at least as well. KEEP = passes a {FDR:.0%} false-discovery cut"
          f" across all {len(ran)} signals, score > 0 in both halves and at double costs, own return positive at double costs, enough trades.")
    print(f"  VERDICT: {('KEEP ' + ', '.join('#%d' % i for i in keeps)) if keeps else 'nothing kept'}")
    for r in res:
        if "missing" in r:
            print(f"  NOT RUN #{r['id']}: {r['missing']}")
    if not NOISE:
        print(f"\n  NOT TESTABLE FROM THIS SCRIPT ({len(NOT_RUN)} of 50):")
        for i in sorted(NOT_RUN):
            print(f"    #{i:<2d} {NOT_RUN[i][0]}: {NOT_RUN[i][1]}")


# ------------------------------------------------------------------ fetch / status / smoke
def curl(url, path, t=120):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    txt = subprocess.run(["curl", "-sL", "-m", str(t), "-A", "Mozilla/5.0", url], capture_output=True, text=True).stdout
    if len(txt) > 200:
        open(path, "w").write(txt)
    return len(txt) > 200


def fetch(budget):
    t0 = time.time()
    jobs = [(os.path.join(DATA, "volidx", "VIX3M.csv"), "https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX3M_History.csv"),
            (os.path.join(DATA, "stablecoins_total.json"), "https://stablecoins.llama.fi/stablecoincharts/all")]
    jobs += [(os.path.join(DATA, "fred", n + ".csv"), f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={n}")
             for n in ("WALCL", "WTREGEN", "RRPONTSYD")]
    for p, url in jobs:
        if not os.path.exists(p) and time.time() - t0 < budget - 45:
            print(f"  {os.path.basename(p)}: {'ok' if curl(url, p, 40) else 'FAILED (rerun --fetch)'}", flush=True)
    import yfinance as yf
    syms = list(pd.read_parquet(os.path.join(DATA, "structural", "night_close.parquet")).columns)
    donef, outf = os.path.join(DATA, "dividends_done.txt"), os.path.join(DATA, "dividends_ex.csv")
    done = set(open(donef).read().split()) if os.path.exists(donef) else set()
    if not os.path.exists(outf):
        open(outf, "w").write("sym,date\n")
    todo = [s for s in syms if s not in done]
    for k in range(0, len(todo), 60):
        if time.time() - t0 > budget - 30:
            print(f"  dividends: {len(done)}/{len(syms)} stocks; rerun --fetch to continue")
            return
        batch = todo[k:k + 60]
        try:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                d = yf.download([s.replace(".", "-") for s in batch], start="2015-06-01", interval="1mo", actions=True,
                                group_by="ticker", auto_adjust=False, progress=False, threads=True)
        except Exception:  # noqa: BLE001
            d = None
        with open(outf, "a") as fh:
            for s in batch:
                try:
                    dv = d[s.replace(".", "-")]["Dividends"]
                    for dt in dv[dv > 0].index:
                        fh.write(f"{s},{str(dt)[:10]}\n")
                except Exception:  # noqa: BLE001
                    pass
        done |= set(batch)
        open(donef, "a").write("\n".join(batch) + "\n")
    print(f"  dividends: {len(done)}/{len(syms)} stocks -- complete")


def status(only=()):
    for sid in sorted(SIGS):
        if only and sid not in only:
            continue
        try:
            s = SIGS[sid]()
            print(f"  #{sid:<2d} ready   {s['name']:38s} {str(s['index'][0])[:10]} -> {str(s['index'][-1])[:10]}  ({len(s['index'])} periods)")
        except Missing as e:
            print(f"  #{sid:<2d} MISSING {e}")


def smoke():
    rng = np.random.default_rng(1)
    n, ok = 4000, True
    idx = pd.bdate_range("2005-01-03", periods=n)

    def blocks(g, frac=0.2):
        return pd.Series(np.repeat(g.random(n // 5 + 1) < frac, 5)[:n].astype(float), idx)

    def fake(i, planted=None):
        g = np.random.default_rng(100 + i)
        r, pos = pd.Series(g.normal(0.0003, 0.01, n), idx), blocks(g)
        if planted == "edge":
            r = r + 0.002 * pos
        return timing(i, f"fake{i}", r, pos, 0.0001)

    def fake_dial(i, planted):
        g = np.random.default_rng(500 + i)
        hi = blocks(g, 0.3)
        r = pd.Series(np.where(hi == 1, 0.0, 0.0008) + g.normal(0, 1, n) * np.where(hi == 1, 0.03, 0.007), idx)
        flag = hi.shift(1).fillna(0) if planted else blocks(np.random.default_rng(900 + i), 0.3)
        return timing(i, f"dial{i}", r, pd.Series(np.where(flag == 1, 0.5, 1.0), idx), 0.0001, kind="dial")

    ps = [judge(fake(i), 200)["p"] for i in range(40)]
    kept, low = int(bh_pass(ps).sum()), int(np.sum(np.array(ps) < 0.05))
    good = kept <= 1 and low <= 6
    ok &= good
    print(f"  40 patternless signals: {low} with p < 0.05, {kept} kept after the false-discovery cut -> {'ok' if good else 'BAD'}")
    for label, s in (("planted timing edge", fake(77, "edge")), ("planted size dial", fake_dial(78, True)),
                     ("patternless size dial", fake_dial(79, False))):
        r = judge(s, 300)
        want = label.startswith("planted")
        got = r["p"] < 0.01 and r["T_h1"] > 0 and r["T_h2"] > 0 and r["T_2x"] > 0
        ok &= got == want
        print(f"  {label}: score {r['T']:+.2f}, halves {r['T_h1']:+.2f} / {r['T_h2']:+.2f}, p {r['p']:.3f} -> "
              f"{'passes' if got else 'fails'} ({'ok' if got == want else 'BAD'})")
    b = bh_pass([0.001, 0.2, 0.5, 0.004, 0.9])
    good = list(b) == [True, False, False, True, False]
    ok &= good
    print(f"  false-discovery cut on a known example -> {'ok' if good else 'BAD'}")
    print("  SMOKE " + ("OK" if ok else "FAILED"))
    sys.exit(0 if ok else 1)


def main():
    global NOISE, SALT
    ap = argparse.ArgumentParser()
    for f in ("smoke", "fetch", "status", "run", "report", "noise", "force"):
        ap.add_argument("--" + f, action="store_true")
    ap.add_argument("--only", default="")
    ap.add_argument("--salt", default="")
    ap.add_argument("--budget", type=float, default=150)
    ap.add_argument("--k", type=int, default=K_NULL)
    a = ap.parse_args()
    NOISE, SALT = a.noise, a.salt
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
