#!/usr/bin/env python3
"""
combo_binance.py -- the 298-rule combo screen on Binance's free history:
can any COMBINATION of simple conditions spot a small coin BEFORE it jumps?
(Same engine and shuffle test as combo_screen.py; no recorder needed.)

DATA (free, no key, not rate-limited): Binance's public file archive,
data.binance.vision, hourly bars for every USDT pair incl. DELISTED coins.
Each bar has price, dollars traded, NUMBER of trades, and how much of the
volume came from buyers hitting the ask.

UNIVERSE (decided each day from the past only): a USDT coin that is not a
stablecoin, leveraged token, wrapped Bitcoin/Ether/gold, or one of Binance's
tokenized stocks (AAPLB, NVDAB, ...), traded at least $1M a day (median of the
prior 30 days), and is NOT one of the 20 most-traded coins that day
(drops Bitcoin, Ether and the other majors -- we want the small movers).

THE TRADE (same for every rule, frozen):
  A rule fires at the close of an hour. Buy at the next hour's open. Sell at
  +10% if the price touches it within 4 hours, otherwise sell at the close
  4 hours after buying. One trade per coin per 5-hour block.
  Cost 0.35% each way (0.70% round trip); also shown at double cost.

THE 12 CONDITIONS (all known at the hour's close; thresholds frozen).
"pace" = the coin's own typical hour over the prior 7 days (median).
   1 dip_count      third or later lower low in a row (hourly closes, 48h)
   2 small_buyers   number of trades >= 1.5x pace AND up more than dollars
                    traded (many small orders)
   3 hidden_buying  buyers were 55%+ of volume over 3 hours while the price
                    moved less than 1%
   4 not_pumped     up less than 15% over 24h and less than 5% this hour
   5 rotation       another universe coin jumped 10%+ this hour, this one
                    moved less than 2%
   6 volume_waking  3-hour volume >= 2x pace, price moved less than 1%
   7 us_daytime     13:00-21:00 UTC
   8 quiet_climb    up 2% to 8% over 3 hours on volume <= 1.5x pace
   9 quiet_dip      down 4%+ over 3 hours on below-pace volume
  10 leader_moved   Bitcoin or Ether up 1%+ this hour, this coin up < 0.3%
  11 repeat_jumper  had a +20% day in the last 30 days, up < 10% over 24h now
  12 down_on_week   down 10%+ over 7 days
RULES = every single, pair and triple: 298.

VERDICT (pre-stated; see prereg/COMBO_BINANCE_PREREG.md):
  EXPLORE = 2021-06-01 .. 2025-10-31. Score = average daily total profit
  divided by its day-to-day wobble (a day with no trade counts as zero). Winner = best score among rules with >= 1,000
  trades on >= 250 days. SHUFFLE TEST: slide each coin's conditions to
  random times (at least 750 hours away, so no slid condition was computed
  from the prices its trade earns), re-run all 298 rules, keep the best
  score; 300 times.
  EXPLORE PASS = winner beats 95% of the shuffled winners AND average trade
  > 0 after costs AND > 0 at double costs.
  HOLDOUT = 2025-11-01 .. 2026-10-31, winner only, ONE look:
  FINAL PASS = >= 100 trades, average trade > 0 after costs, score >= 2.

RUN (repo root):
    python3.10 scripts/combo_binance.py --smoke          # fake-data self-test
    python3.10 scripts/combo_binance.py --fetch          # ~1 GB, resumable
    python3.10 scripts/combo_binance.py --status         # coverage only
    python3.10 scripts/combo_binance.py --explore | tee logs/combo_binance_explore.txt
    python3.10 scripts/combo_binance.py --final   | tee logs/combo_binance_final.txt
"""
import argparse
import io
import json
import os
import re
import sys
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import combo_screen as cs                                    # shared engine

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, "data", "binance_1h")
OUT = os.path.join(ROOT, "out")
EXPLORE_JSON = os.path.join(OUT, "combo_binance_explore.json")
FINAL_JSON = os.path.join(OUT, "combo_binance_final.json")
CKPT = os.path.join(OUT, "combo_binance_explore.ckpt.json")
S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
WEB = "https://data.binance.vision"
BAD = re.compile(r"(UP|DOWN|BULL|BEAR)USDT$|^(USDC|BUSD|TUSD|FDUSD|USDP|"
                 r"DAI|PAX|EUR|GBP|AUD|BRL|TRY|UST|USDS|SUSD|AEUR|EURI|"
                 r"XUSD|USD1|BFUSD|RLUSD|PYUSD|USDE|USDSB|WBTC|WBETH|BNSOL|PAXG)USDT$")
STOCKS_FROM = "2026-06-01"       # Binance's tokenized stocks (AAPLB, NVDAB, ...) start here


def stock_token(sym, first_hour):
    """Tokenized stocks/ETFs: name ends in B and first traded on/after June 2026."""
    return sym.endswith("BUSDT") and first_hour >= hour_of(STOCKS_FROM)
hour_of = lambda s: int(pd.Timestamp(s, tz="UTC").timestamp()) // 3600

CFG = dict(
    h_first=hour_of("2021-01-01"),      # first bar kept (warm-up before judging)
    h_judge=hour_of("2021-06-01"),      # explore starts
    h_hold=hour_of("2025-11-01"),       # holdout starts
    h_end=hour_of("2026-11-01"),        # end (exclusive)
    target=0.10, hold_bars=4, cost_side=0.0035,
    min_dollar_day=1_000_000, drop_top=20,
    min_trades=1000, min_days=250, perms=300, alpha=0.05,
    final_min_trades=100, final_min_score=2.0,
    shuffle_guard=750)       # 30-day look-back (720h) + 24h + the trade, in bars

CONDS = ["dip_count", "small_buyers", "hidden_buying", "not_pumped", "rotation",
         "volume_waking", "us_daytime", "quiet_climb", "quiet_dip",
         "leader_moved", "repeat_jumper", "down_on_week"]
cs.CONDS[:] = CONDS                      # the engine prints rule names from this


# ------------------------------------------------------------------ fetch
def s3_list(session, prefix):
    out, marker = [], ""
    while True:
        r = session.get(S3, params={"prefix": prefix, "delimiter": "/",
                                    "marker": marker}, timeout=60)
        r.raise_for_status()
        out += re.findall(r"<Prefix>([^<]+)</Prefix>", r.text)[1:]
        out += re.findall(r"<Key>([^<]+)</Key>", r.text)
        if "<IsTruncated>true</IsTruncated>" not in r.text:
            return out
        nm = re.findall(r"<NextMarker>([^<]+)</NextMarker>", r.text)
        marker = nm[0] if nm else out[-1]


def read_klines(content):
    z = zipfile.ZipFile(io.BytesIO(content))
    d = pd.read_csv(io.BytesIO(z.read(z.namelist()[0])), header=None,
                    usecols=[0, 1, 2, 4, 7, 8, 10])
    if not np.issubdtype(d[0].dtype, np.number):             # header row present
        d = d.iloc[1:].astype(float)
    d.columns = ["t", "o", "hi", "c", "qv", "n", "tb"]
    t = d["t"].to_numpy(float)
    ms = np.where(t > 1e14, t / 1000, t)                     # 2025+ files: microseconds
    d["h"] = (ms // 3_600_000).astype("int64")
    return d.drop(columns="t")


def fetch_one(session, sym, cfg):
    done = os.path.join(DIR, "done", sym)
    if os.path.exists(done):
        return "skip"
    parts = []
    keys = sorted(k for k in s3_list(session, f"data/spot/monthly/klines/{sym}/1h/")
                  if re.search(r"\d{4}-\d{2}\.zip$", k))
    if keys and stock_token(sym, hour_of(re.findall(r"(\d{4}-\d{2})\.zip$", keys[0])[0] + "-01")):
        open(done, "w").write("stock token, skipped")
        return "stock"
    for k in keys:
        ym = re.findall(r"(\d{4})-(\d{2})\.zip$", k)
        h = hour_of(f"{ym[0][0]}-{ym[0][1]}-01")
        if h < cfg["h_first"] or h >= cfg["h_end"]:
            continue
        for i in range(4):
            try:
                r = session.get(f"{WEB}/{k}", timeout=60)
                if r.status_code == 200:
                    parts.append(read_klines(r.content))
                    break
                if r.status_code == 404:
                    break
            except Exception:
                pass
            time.sleep(2 * (i + 1))
        else:
            return "error"                                   # retry on the next run
    if parts:
        d = pd.concat(parts).drop_duplicates("h").sort_values("h")
        np.savez_compressed(os.path.join(DIR, sym + ".npz"),
                            **{c: d[c].to_numpy() for c in d.columns})
    open(done, "w").write(str(len(parts)))
    return "ok" if parts else "empty"


def fetch(cfg, limit, workers):
    import requests
    os.makedirs(os.path.join(DIR, "done"), exist_ok=True)
    session = requests.Session()
    try:
        pre = s3_list(session, "data/spot/monthly/klines/")
    except Exception as e:
        sys.exit(f"cannot reach Binance's archive ({type(e).__name__}: {e}).\n"
                 "Paste this error -- there is no automatic fallback (see prereg).")
    syms = sorted({p.rstrip("/").split("/")[-1] for p in pre})
    syms = [s for s in syms if s.endswith("USDT") and not BAD.search(s)]
    if limit:
        keep = {"BTCUSDT", "ETHUSDT"}
        syms = [s for s in syms if s in keep] + [s for s in syms if s not in keep][:limit]
    print(f"{len(syms)} coins to check", flush=True)
    t0, tally = time.time(), {}
    with ThreadPoolExecutor(workers) as ex:
        for i, res in enumerate(ex.map(lambda s: fetch_one(session, s, cfg), syms), 1):
            tally[res] = tally.get(res, 0) + 1
            if i % 25 == 0 or i == len(syms):
                print(f"  {i}/{len(syms)}  ({(time.time() - t0) / 60:.0f} min)  {tally}", flush=True)
    if tally.get("error"):
        print("some coins failed -- run --fetch again, it picks up where it stopped")


def cache():
    done = os.path.join(DIR, "done")                      # only fully downloaded coins
    syms = sorted(f[:-4] for f in os.listdir(DIR) if f.endswith(".npz")
                  and os.path.exists(os.path.join(done, f[:-4]))) if os.path.isdir(done) else []
    if not syms:
        sys.exit("no data yet -- run: python3.10 scripts/combo_binance.py --fetch")
    return syms, lambda s: dict(np.load(os.path.join(DIR, s + ".npz")))


# ---------------------------------------------------------------- prepare
def prepare(syms, load, cfg):
    """One row per (coin, hour) in the universe: its 12 yes/no conditions and
    what the frozen trade would have returned. Nothing looks forward except
    the trade outcome itself."""
    H, T = cfg["hold_bars"], cfg["target"]
    syms = [s for s in syms if not BAD.search(s) and not stock_token(s, int(load(s)["h"][0]))]
    d0, nd = cfg["h_first"] // 24, (cfg["h_end"] - cfg["h_first"]) // 24 + 1
    nh = cfg["h_end"] - cfg["h_first"]

    # pass 1: dollars traded per day -> who is in the universe each day
    V = np.full((nd, len(syms)), np.nan, np.float32)
    for j, s in enumerate(syms):
        a = load(s)
        day = a["h"] // 24 - d0
        ok = (day >= 0) & (day < nd)
        tot = np.bincount(day[ok], np.nan_to_num(a["qv"][ok].astype(float)), minlength=nd)
        V[np.bincount(day[ok], minlength=nd) > 0, j] = 0
        V[:, j] += tot.astype(np.float32)
    med = pd.DataFrame(V).rolling(30, min_periods=20).median().shift(1)   # prior days only
    uni_day = ((med >= cfg["min_dollar_day"])
               & (med.rank(axis=1, ascending=False) > cfg["drop_top"])).to_numpy()

    def dense(a, key, h0, L):
        out = np.full(L, np.nan)
        out[a["h"] - h0] = a[key]
        return out

    lead = np.full(nh, -np.inf)                       # best of Bitcoin / Ether this hour
    for s in ("BTCUSDT", "ETHUSDT"):
        if s in syms:
            a = load(s)
            c = dense(a, "c", a["h"][0], a["h"][-1] - a["h"][0] + 1)
            r1 = np.r_[np.nan, c[1:] / c[:-1] - 1]
            i = a["h"][0] + np.arange(len(c)) - cfg["h_first"]
            ok = (i >= 0) & (i < nh) & np.isfinite(r1)
            lead[i[ok]] = np.maximum(lead[i[ok]], r1[ok])

    # pass 2: per coin -> conditions + trade outcome
    parts = []
    with np.errstate(invalid="ignore", divide="ignore"):
        for j, s in enumerate(syms):
            a = load(s)
            h0, L = int(a["h"][0]), int(a["h"][-1] - a["h"][0] + 1)
            if L < 200:
                continue
            o, hi, c, qv, n, tb = (dense(a, k, h0, L) for k in ("o", "hi", "c", "qv", "n", "tb"))
            hh = h0 + np.arange(L)
            S = pd.Series

            def ret(w):
                out = np.full(L, np.nan)
                out[w:] = c[w:] / c[:-w] - 1
                return out
            r1, r3, r24, r168 = ret(1), ret(3), ret(24), ret(168)
            pace_q = S(qv).rolling(168, min_periods=72).median().shift(1).to_numpy()
            pace_n = S(n).rolling(168, min_periods=72).median().shift(1).to_numpy()
            q3 = S(qv).rolling(3).sum().to_numpy()
            tb3 = S(tb).rolling(3).sum().to_numpy()
            C = np.zeros((12, L), bool)
            prev, nxt = np.r_[np.nan, c[:-1]], np.r_[c[1:], np.nan]
            lp = np.flatnonzero((c < prev) & (c < nxt))      # lows, known one bar later
            if len(lp) > 2:
                lower = np.r_[False, (c[lp][1:] < c[lp][:-1]) & (np.diff(lp) <= 48)]
                k = np.cumsum(lower)
                run = k - np.maximum.accumulate(np.where(~lower, k, 0))
                C[0, lp[run >= 2] + 1] = True
            C[1] = (n / pace_n >= 1.5) & (n / pace_n > qv / pace_q)
            C[2] = (tb3 / q3 >= 0.55) & (np.abs(r3) <= 0.01)
            C[3] = (r24 < 0.15) & (r1 < 0.05)
            C[5] = (q3 >= 2 * 3 * pace_q) & (np.abs(r3) <= 0.01)
            C[6] = (hh % 24 >= 13) & (hh % 24 < 21)
            C[7] = (r3 >= 0.02) & (r3 <= 0.08) & (q3 <= 1.5 * 3 * pace_q)
            C[8] = (r3 <= -0.04) & (q3 <= 3 * pace_q)
            gi = hh - cfg["h_first"]
            inside = (gi >= 0) & (gi < nh)
            ld = np.full(L, -np.inf)
            ld[inside] = lead[gi[inside]]
            C[9] = (ld >= 0.01) & (r1 < 0.003)
            big_day = S(r24).rolling(696, min_periods=24).max().shift(24).to_numpy()
            C[10] = (big_day >= 0.20) & (r24 < 0.10)
            C[11] = r168 <= -0.10

            def fwd(x, k):
                out = np.full(L, np.nan)
                out[:-k] = x[k:]
                return out
            entry = fwd(o, 1)                               # buy next hour's open
            hit, last = np.zeros(L, bool), np.full(L, np.nan)
            for k in range(1, H + 1):
                hit |= fwd(hi, k) >= entry * (1 + T)
                ck = fwd(c, k)
                last = np.where(np.isfinite(ck), ck, last)  # data ended early: last price
            gross = np.where(hit, T, last / entry - 1)

            di = hh // 24 - d0
            u = np.zeros(L, bool)
            ok = (di >= 0) & (di < nd)
            u[ok] = uni_day[di[ok], j]
            u &= np.isfinite(c) & (hh >= cfg["h_judge"]) & (hh < cfg["h_end"])
            if u.any():
                parts.append(dict(coin=np.full(u.sum(), j), h=hh[u], C=C[:, u],
                                  gross=gross[u], r1=r1[u]))
    if not parts:
        sys.exit("no coin-hours in the universe")
    cat = lambda k: np.concatenate([p[k] for p in parts], axis=-1)
    coin, h, C, gross, r1 = cat("coin"), cat("h"), cat("C"), cat("gross"), cat("r1")
    top = np.full(nh, -np.inf)                        # biggest 1-hour move in the universe
    np.maximum.at(top, h - cfg["h_first"], np.nan_to_num(r1, nan=-np.inf))
    C[4] = (top[h - cfg["h_first"]] >= 0.10) & (r1 < 0.02)
    net = lambda m: (1 + gross) * (1 - m * cfg["cost_side"]) ** 2 - 1
    keep = np.isfinite(gross)
    return dict(C=C[:, keep], net=net(1)[keep], net2=net(2)[keep],
                day=(h[keep] // 24).astype(int), seg=coin[keep], h=h[keep],
                block=coin[keep].astype(np.int64) * 10_000_000
                + (h[keep] - cfg["h_first"]) // (H + 1),
                spike=r1[keep] >= 0.10, coin=coin[keep],
                C_all=C, coin_all=coin, h_all=h)


def status(syms, load, cfg):
    ends, n = [], 0
    for s in syms:
        a = load(s)
        if BAD.search(s) or stock_token(s, int(a["h"][0])):
            continue
        ends.append((int(a["h"][0]), int(a["h"][-1])))
        n += len(a["h"])
    f = lambda h: pd.Timestamp(h * 3600, unit="s").strftime("%Y-%m-%d")
    live = sum(1 for _, e in ends if e >= cfg["h_end"] - 48)
    print(f"{len(ends)} coins on disk ({live} still trading at the end, "
          f"{len(ends) - live} delisted or ended), {n:,} hourly bars")
    print(f"first bar {f(min(s for s, _ in ends))}, last bar {f(max(e for _, e in ends))}")
    print(f"explore {f(cfg['h_judge'])} .. {f(cfg['h_hold'] - 1)}   "
          f"holdout {f(cfg['h_hold'])} .. {f(cfg['h_end'] - 1)}")


# ------------------------------------------------------------------ smoke
def synth(seed, days=200, n_coins=60, planted=False, cfg=None):
    """Fake hourly bars. planted=True: half the time, us_daytime + small_buyers
    is followed by a ~12% climb."""
    rng = np.random.default_rng(seed)
    T = days * 24
    hh = cfg["h_first"] + np.arange(T)
    coins = {}
    for i in range(n_coins + 2):
        sym = ("BTCUSDT", "ETHUSDT")[i] if i < 2 else f"C{i:03d}USDT"
        scale = 5e8 if i < 2 else rng.uniform(1e5, 6e5)      # majors trade far more
        burst = np.convolve(rng.random(T) < 0.01, np.ones(3), "same") > 0
        n = rng.poisson(2000 * np.where(burst, 2.5, 1.0)).astype(float)
        qv = n * rng.lognormal(0, 0.5, T) * scale / 2000
        tb = qv * np.clip(rng.normal(0.5, 0.05, T), 0.05, 0.95)
        ret = rng.normal(0, 0.012, T)
        if planted and i >= 2:
            pn = pd.Series(n).rolling(168, min_periods=72).median().shift(1).to_numpy()
            pq = pd.Series(qv).rolling(168, min_periods=72).median().shift(1).to_numpy()
            with np.errstate(invalid="ignore"):
                trig = ((hh % 24 >= 13) & (hh % 24 < 21) & (n / pn >= 1.5)
                        & (n / pn > qv / pq) & (rng.random(T) < 0.5))
            ret += 0.03 * (np.convolve(trig, np.r_[0, np.ones(4)], "full")[:T] > 0)
        c = np.cumprod(1 + ret)
        o = np.r_[c[0], c[:-1]]
        coins[sym] = dict(h=hh, o=o, hi=np.maximum(o, c) * 1.002, c=c, qv=qv, n=n, tb=tb)
    return coins


def smoke(seeds):
    base = dict(CFG, h_first=hour_of("2026-01-01"))
    cfg = dict(base, h_judge=base["h_first"] + 40 * 24, h_end=base["h_first"] + 200 * 24,
               min_trades=300, min_days=60, perms=100, drop_top=2)
    ok = True

    def check(name, cond):
        nonlocal ok
        ok &= bool(cond)
        print(f"  [{'ok' if cond else 'FAILED'}] {name}")

    def run(coins, c=cfg):
        syms = sorted(coins)
        return prepare(syms, lambda s: coins[s], c)
    print("1) the trade is booked correctly (hand-made prices)")
    coins = synth(0, cfg=cfg)
    sym = "C005USDT"
    t = 100 * 24 + 7                                     # the signal bar
    cost = (1 - cfg["cost_side"]) ** 2

    def trade(edit):
        d = {k: (v.copy() if k == sym else v) for k, v in coins.items()}
        d[sym] = {k: v.copy() for k, v in coins[sym].items()}
        for k in ("o", "hi", "c"):
            d[sym][k][:] = 1.0
        edit(d[sym])
        P = run(d)
        m = (P["coin"] == sorted(d).index(sym)) & (P["h"] == cfg["h_first"] + t)
        return P["net"][m][0] if m.any() else None

    def touch(a): a["hi"][t + 3] = 1.11
    def drift(a): a["c"][t + 4:] = 0.95
    def ends(a):
        for k in a:
            a[k] = a[k][:t + 3]
        a["c"][t + 2] = 0.90
    def gone(a):
        for k in a:
            a[k] = a[k][:t + 1]
    check("price touches +10% inside 4 hours: books +10% minus costs",
          abs(trade(touch) - (1.10 * cost - 1)) < 1e-9)
    check("never touches: sold at the close 4 hours after buying",
          abs(trade(drift) - (0.95 * cost - 1)) < 1e-9)
    check("coin's data ends mid-trade: sold at its last price",
          abs(trade(ends) - (0.90 * cost - 1)) < 1e-9)
    check("no next bar to buy at: trade not counted", trade(gone) is None)
    print("2) nothing looks ahead, and the majors are left out")
    A = run(coins)
    cut = cfg["h_first"] + 120 * 24
    B = run({s: {k: v[a["h"] <= cut] for k, v in a.items()} for s, a in coins.items()},
            dict(cfg, h_end=cut + 1))
    ka = pd.MultiIndex.from_arrays([A["coin_all"], A["h_all"]])
    kb = pd.MultiIndex.from_arrays([B["coin_all"], B["h_all"]])
    ia = ka.get_indexer(kb)
    check("dropping all later data leaves every earlier condition unchanged",
          len(kb) > 1000 and (ia >= 0).all() and (A["C_all"][:, ia] == B["C_all"]).all())
    names = sorted(coins)
    check("Bitcoin and Ether (the 2 biggest) never enter the universe",
          not np.isin(A["coin"], [names.index("BTCUSDT"), names.index("ETHUSDT")]).any())
    check("no row is judged before the 30-day history exists",
          A["h"].min() >= cfg["h_first"] + 20 * 24)
    print(f"3) fake data, no real rule, costs off ({seeds} runs): "
          "should pass by luck about 1 time in 20")
    free = dict(cfg, cost_side=0.0)
    passes = 0
    for s in range(seeds):
        P = run(synth(100 + s, cfg=cfg), free)
        P["net2"] = P["net"] + 1e-9
        passes += cs.explore(P, np.ones(len(P["net"]), bool), free, seed=s, quiet=True)["passed"]
    print(f"     false passes: {passes} of {seeds}")
    check("false-pass rate is not inflated", passes <= max(1, int(0.15 * seeds)))
    print("4) fake data WITH costs, no real rule: must fail")
    P = run(synth(5, cfg=cfg))
    check("noise fails", not cs.explore(P, np.ones(len(P["net"]), bool), cfg, quiet=True)["passed"])
    print("5) fake data with one planted rule (us_daytime + small_buyers): must be found")
    P = run(synth(6, planted=True, cfg=cfg))
    res = cs.explore(P, np.ones(len(P["net"]), bool), cfg)
    check("planted rule passes and the winner contains both planted conditions",
          res["passed"] and {6, 1} <= set(res["rule"]))
    print("\nSMOKE " + ("OK" if ok else "FAILED"))
    sys.exit(0 if ok else 1)


def by_year(P, mask, rule, cfg):
    sig = np.logical_and.reduce([P["C"][i][mask] for i in rule])
    tr = cs.score(np.flatnonzero(sig), P["net"][mask], P["block"][mask], P["day"][mask], cfg)[4]
    yr = pd.to_datetime(P["day"][mask][tr] * 86400, unit="s").year
    r = P["net"][mask][tr]
    print("  winner by year: " + "  ".join(
        f"{y} {100 * r[yr == y].mean():+.2f}% (n={int((yr == y).sum())})" for y in np.unique(yr)))


def main():
    ap = argparse.ArgumentParser()
    for f in ("smoke", "fetch", "status", "explore", "final", "force"):
        ap.add_argument("--" + f, action="store_true")
    ap.add_argument("--smoke-seeds", type=int, default=4)
    ap.add_argument("--limit", type=int, default=0, help="fetch only N coins (a trial)")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--budget", type=int, default=0,
                    help="explore: stop the shuffle test after N seconds; re-run to continue")
    a = ap.parse_args()
    if a.smoke:
        return smoke(a.smoke_seeds)
    if a.fetch:
        return fetch(CFG, a.limit, a.workers)
    syms, load = cache()
    status(syms, load, CFG)
    if a.explore:
        if os.path.exists(EXPLORE_JSON) and not a.force:
            sys.exit("explore already run once (out/combo_binance_explore.json). One look only.")
        P = prepare(syms, load, CFG)
        mask = P["h"] < CFG["h_hold"]
        os.makedirs(OUT, exist_ok=True)
        res = cs.explore(P, mask, CFG, ckpt=CKPT, budget=a.budget or None)
        if res.get("unfinished"):
            return
        if "rule" in res:
            by_year(P, mask, res["rule"], CFG)
        json.dump(dict(res, cfg=CFG, forced=a.force), open(EXPLORE_JSON, "w"), indent=1)
    elif a.final:
        if not os.path.exists(EXPLORE_JSON):
            sys.exit("run --explore first.")
        ex = json.load(open(EXPLORE_JSON))
        if not ex["passed"]:
            sys.exit("explore FAILED -- there is no winner to test. Closed.")
        if os.path.exists(FINAL_JSON) and not a.force:
            sys.exit("final already run once. One look only.")
        P = prepare(syms, load, CFG)
        res = cs.final(P, P["h"] >= CFG["h_hold"], ex["rule"], CFG)
        json.dump(dict(res, rule=ex["rule_name"], forced=a.force), open(FINAL_JSON, "w"), indent=1)


if __name__ == "__main__":
    main()
