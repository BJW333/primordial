"""
play_orb.py -- PLAY_ORB: opening-range breakout on the day's 20 busiest stocks ("stocks in play"),
flat by the close. PRE-REGISTERED 2026-11-16, before any of this data was downloaded. No tuning after.

Source: Zarattini, Barbon, Aziz, "A Profitable Day Trading Strategy for the U.S. Equity Market"
(SFI paper 24-98): 2016-2023, Sharpe 2.81 claimed, long AND short. Their S&P paper scored 0.37 here
against a claimed 1.33, and Blake does not short stocks, so the JUDGED row is the long-only half with
slippage added. The paper's sample ends 2023: only 2024-03 onward is after publication.

Rules (the paper's, except where marked *)
  Universe, known before the open: yesterday's close > $5, 14-day average volume >= 1,000,000 shares,
    14-day ATR > $0.50 (all on raw prices), * no split in the last 15 days, * then the 1,000 with the
    highest 14-day average dollar volume (the paper uses every stock; 1,000 keeps the download sane).
  In play: relative volume = volume in the first 5 minutes / its average over the prior 14 days
    (10+ days needed); must be >= 1; take the 20 highest.
  Setup: first 5-minute bar closed above its open -> LONG setup; below -> SHORT setup; equal -> none.
  Entry: stop order at the 5-minute high (long) / low (short), live from 9:35; filled at that price,
    or at the bar's open if the 1-minute bar opens beyond it.
  Stop: 10% of the 14-day ATR from the fill. Otherwise out at the close of the last bar of the day.
  Size: risk 1% of equity per trade, capped at 20% of equity per stock (= the paper's 4x for 20 names).
  Costs per side: $0.0035 a share commission (the paper's) + * slippage 3 bp ("2x" = 6 bp).
  Entry-bar problem: 1-minute bars cannot say whether the low came before or after the fill.
    * CLOSE rule (judged): stopped on the entry bar only if that bar CLOSES at or below the stop
      (always stopped if the fill was at the bar's open and the low reaches the stop).
    * STRICT rule: stopped whenever the entry bar's low reaches the stop (counts every doubt as a loss).
JUDGED ROW (one): LONG, CLOSE rule, 3 bp slippage.
PASS (all): Sharpe >= 0.5 in 2017-02 -> 2021-10; >= 0.7 in 2021-11 -> 2026-05; 50/50 equal-risk
  monthly blend with CHIMERA > 1.42; whole Sharpe > 0 at 6 bp slippage; whole Sharpe > 0 under STRICT.
Control (must NOT pass): RANDOM_TIME -- same long setups, bought at the close of a random 1-minute bar
  between 9:35 and 15:00 instead of at the breakout; same stop, exit and costs.
Info rows: paper costs (commission only), long+short (the paper's strategy), after publication.
Data: Alpaca SIP (raw prices): daily bars, first 5-minute bars, 1-minute bars for the picks.
  Symbols come from data/us_universe (5,618 active + 930 delisted names; reused tickers skipped).

Run (repo root; needs ALPACA_API_KEY / ALPACA_SECRET_KEY for the fetch only):
    python3.10 scripts/archive/play_orb.py --smoke
    python3.10 scripts/archive/play_orb.py fetch          # resumable; ~35 minutes at Alpaca's free rate limit
    python3.10 scripts/archive/play_orb.py | tee logs/archive/play_orb.txt
"""
import argparse
import glob
import os
import re
import sys
import threading
import time
import warnings
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import structural_screen as ss  # noqa: E402

DIR = os.path.join(ROOT, "data", "play_orb")
UNI = os.path.join(ROOT, "data", "us_universe")
START, END = "2016-01-04", "2026-05-29"
N_FETCH, N_TRADE, N_PICK, LOOK = 1300, 1000, 20, 14
STOP_ATR, RISK, CAP, COMM = 0.10, 0.01, 0.20, 0.0035
SLIP = 0.0003
WINS = (ss.S_EARLY, ss.S_RECENT)
PUB = "2024-03-01"
URL = "https://data.alpaca.markets/v2/stocks/bars"
NY = "America/New_York"


# ================================================================== fetch
class Api:
    def __init__(self, per_min=185):
        k, s = os.environ.get("ALPACA_API_KEY"), os.environ.get("ALPACA_SECRET_KEY")
        if not k or not s:
            sys.exit("  export ALPACA_API_KEY and ALPACA_SECRET_KEY first")
        self.h = {"APCA-API-KEY-ID": k, "APCA-API-SECRET-KEY": s}
        self.gap, self.lock, self.next, self.n = 60.0 / per_min, threading.Lock(), 0.0, 0

    def get(self, prm):
        import requests
        prm = dict(prm, limit=10000, adjustment="raw", feed="sip")
        for k in range(8):
            with self.lock:
                wait = self.next - time.time()
                self.next = max(self.next, time.time()) + self.gap
                self.n += 1
            if wait > 0:
                time.sleep(wait)
            try:
                r = requests.get(URL, headers=self.h, params=prm, timeout=60)
            except Exception:  # noqa: BLE001
                time.sleep(2 + 2 * k)
                continue
            if r.status_code == 200:
                return r.json()
            if r.status_code == 429:
                time.sleep(4 + 3 * k)
                continue
            m = re.search(r"invalid symbol: (\S+)", r.text)
            if m:
                bad = m.group(1).strip('"}')
                prm["symbols"] = ",".join(s for s in prm["symbols"].split(",") if s != bad)
                continue
            time.sleep(2 + 2 * k)
        raise RuntimeError(f"Alpaca kept failing: {r.status_code} {r.text[:200]}")

    def all_pages(self, prm):
        out, tok = {}, None
        while True:
            j = self.get(dict(prm, page_token=tok) if tok else prm)
            for s, b in (j.get("bars") or {}).items():
                out.setdefault(s, []).extend(b)
            tok = j.get("next_page_token")
            if not tok:
                return out


def clean(s):
    return re.fullmatch(r"[A-Z]+(\.[A-Z])?", s) is not None


def candidates():
    """Symbols that were ever among the 1,500 most traded (by 14-day dollar volume) -- split-proof."""
    c = pd.read_parquet(os.path.join(UNI, "close.parquet"))
    v = pd.read_parquet(os.path.join(UNI, "volume.parquet"))
    dv = (c * v).rolling(LOOK, min_periods=10).mean()
    top = dv.rank(axis=1, ascending=False) <= 1500
    return sorted(s for s in top.columns[top.any()] if clean(s))


def fetch_daily(api, deadline):
    os.makedirs(os.path.join(DIR, "daily"), exist_ok=True)
    syms = candidates()
    chunks = [syms[i:i + 40] for i in range(0, len(syms), 40)]
    todo = [(i, ch) for i, ch in enumerate(chunks)
            if not os.path.exists(os.path.join(DIR, "daily", f"{i:04d}.parquet"))]

    def one(job):
        i, ch = job
        if time.time() > deadline:
            return 0
        b = api.all_pages({"symbols": ",".join(ch), "timeframe": "1Day", "start": "2015-12-01",
                           "end": "2026-06-02"})
        rows = [(s, x["t"][:10], x["o"], x["h"], x["l"], x["c"], x["v"]) for s, bb in b.items() for x in bb]
        pd.DataFrame(rows, columns=["sym", "day", "o", "h", "l", "c", "v"]).to_parquet(
            os.path.join(DIR, "daily", f"{i:04d}.parquet"))
        return 1
    with ThreadPoolExecutor(6) as ex:
        done = sum(ex.map(one, todo))
    left = len(todo) - done
    print(f"  daily bars: {len(chunks) - left}/{len(chunks)} symbol chunks ({len(syms)} symbols)")
    return left == 0


def daily():
    p = os.path.join(DIR, "daily.parquet")
    if os.path.exists(p):
        return pd.read_parquet(p)
    d = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(os.path.join(DIR, "daily", "*.parquet")))])
    d["day"] = pd.to_datetime(d["day"])
    d = d.drop_duplicates(["sym", "day"])
    d.to_parquet(p)
    return d


def universe():
    """-> dict of frames (days x symbols), everything known before that day's open."""
    p = os.path.join(DIR, "universe.parquet")
    if os.path.exists(p):
        return pd.read_parquet(p)
    d = daily()
    P = {k: d.pivot(index="day", columns="sym", values=k).astype("float32") for k in ("h", "l", "c", "v")}
    C, H, L, V = P["c"], P["h"], P["l"], P["v"]
    pc = C.shift(1)
    tr = np.maximum(H - L, np.maximum((H - pc).abs(), (L - pc).abs()))
    atr = tr.rolling(LOOK, min_periods=LOOK).mean().shift(1)
    avol = V.rolling(LOOK, min_periods=LOOK).mean().shift(1)
    adv = (C * V).rolling(LOOK, min_periods=LOOK).mean().shift(1)
    adj = pd.read_parquet(os.path.join(UNI, "close.parquet")).reindex(index=C.index, columns=C.columns)
    ratio = C / adj
    split = ((ratio / ratio.shift(1) - 1).abs() > 0.2).rolling(LOOK + 1, min_periods=1).max() > 0
    ok = (pc > 5) & (avol >= 1e6) & (atr > 0.5) & ~split
    rank = adv.where(ok).rank(axis=1, ascending=False)
    out = pd.concat([rank.stack().rename("rank"), atr.stack().rename("atr"), pc.stack().rename("pc")],
                    axis=1, join="inner").reset_index()
    out = out[(out["rank"] <= N_FETCH) & (out["day"] >= START) & (out["day"] <= END)]
    out.to_parquet(p)
    return out


def ts(day, hm):
    return pd.Timestamp(f"{pd.Timestamp(day).date()} {hm}", tz=NY).isoformat()


def fetch_first(api, deadline):
    os.makedirs(os.path.join(DIR, "first"), exist_ok=True)
    U = universe()
    by = {d: list(g["sym"]) for d, g in U.groupby("day")}
    months = sorted({str(d)[:7] for d in by})
    todo = [m for m in months if not os.path.exists(os.path.join(DIR, "first", m + ".parquet"))]

    def day_rows(d):
        b = api.all_pages({"symbols": ",".join(by[d]), "timeframe": "5Min", "start": ts(d, "09:30:00"),
                           "end": ts(d, "09:34:59")})
        return [(d, s, x[0]["o"], x[0]["h"], x[0]["l"], x[0]["c"], x[0]["v"]) for s, x in b.items() if x]
    done = 0
    with ThreadPoolExecutor(8) as ex:
        for m in todo:
            if time.time() > deadline:
                break
            rows = [r for rr in ex.map(day_rows, [d for d in by if str(d)[:7] == m]) for r in rr]
            pd.DataFrame(rows, columns=["day", "sym", "o", "h", "l", "c", "v"]).to_parquet(
                os.path.join(DIR, "first", m + ".parquet"))
            done += 1
    print(f"  first 5-minute bars: {len(months) - len(todo) + done}/{len(months)} months")
    return done == len(todo)


def picks():
    p = os.path.join(DIR, "picks.parquet")
    if os.path.exists(p):
        return pd.read_parquet(p)
    F = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(os.path.join(DIR, "first", "*.parquet")))])
    U = universe()
    vol = F.pivot(index="day", columns="sym", values="v")
    base = vol.rolling(LOOK, min_periods=10).mean().shift(1)
    rv = (vol / base).stack().rename("relvol").reset_index()
    j = F.merge(rv, on=["day", "sym"]).merge(U[U["rank"] <= N_TRADE], on=["day", "sym"])
    j = j[j["relvol"] >= 1.0]
    j["k"] = j.groupby("day")["relvol"].rank(ascending=False, method="first")
    j = j[j["k"] <= N_PICK].sort_values(["day", "k"]).reset_index(drop=True)
    j.to_parquet(p)
    return j


def fetch_minutes(api, deadline):
    os.makedirs(os.path.join(DIR, "minute"), exist_ok=True)
    P = picks()
    by = {d: list(g["sym"]) for d, g in P.groupby("day")}
    months = sorted({str(d)[:7] for d in by})
    todo = [m for m in months if not os.path.exists(os.path.join(DIR, "minute", m + ".parquet"))]

    def day_rows(d):
        b = api.all_pages({"symbols": ",".join(by[d]), "timeframe": "1Min", "start": ts(d, "09:35:00"),
                           "end": ts(d, "15:59:59")})
        return [(d, s, i, x["o"], x["h"], x["l"], x["c"]) for s, bb in b.items() for i, x in enumerate(bb)]
    done = 0
    with ThreadPoolExecutor(8) as ex:
        for m in todo:
            if time.time() > deadline:
                break
            rows = [r for rr in ex.map(day_rows, [d for d in by if str(d)[:7] == m]) for r in rr]
            df = pd.DataFrame(rows, columns=["day", "sym", "i", "o", "h", "l", "c"])
            df[["o", "h", "l", "c"]] = df[["o", "h", "l", "c"]].astype("float32")
            df["i"] = df["i"].astype("int16")
            df.to_parquet(os.path.join(DIR, "minute", m + ".parquet"))
            done += 1
    print(f"  1-minute bars for the picks: {len(months) - len(todo) + done}/{len(months)} months")
    return done == len(todo)


def fetch(budget):
    api, deadline = Api(), time.time() + budget
    for step in (fetch_daily, fetch_first, fetch_minutes):
        if not step(api, deadline) or time.time() > deadline:
            print(f"  stopped for now ({api.n} requests); run the same command again to continue")
            return
    print(f"  all data in place ({api.n} requests)")


# ================================================================== engine
def sim(side, level, atr, o, h, l, c, strict=False, at=None):
    """One pick-day on 1-minute bars from 9:35. side +1: buy a break above level; -1: sell a break
    below. at = bar number for the RANDOM_TIME control (enter at that bar's close). -> (entry, exit)."""
    if side < 0:
        o, h, l, c, level = -o, -l, -h, -c, -level
    if at is not None:
        if at >= len(c) - 1:
            return None
        i, entry, gap = at, c[at], False
        stop = entry - STOP_ATR * atr
        hit = False
    else:
        trig = np.flatnonzero(h > level)
        if not len(trig):
            return None
        i = trig[0]
        gap = o[i] > level
        entry = o[i] if gap else level
        stop = entry - STOP_ATR * atr
        hit = (l[i] <= stop) if (gap or strict) else (c[i] <= stop)
    if hit:
        ex = stop
    else:
        later = np.flatnonzero(l[i + 1:] <= stop)
        if len(later):
            j = i + 1 + later[0]
            ex = min(stop, o[j])
        else:
            ex = c[-1]
    return (-entry, -ex) if side < 0 else (entry, ex)


def trades(P, minute_iter, seed=4):
    """P: picks (day, sym, o, h, l, c of the first bar, atr). minute_iter yields (day, sym, o, h, l, c)."""
    key = {(r.day, r.sym): r for r in P.itertuples()}
    rng = np.random.default_rng(seed)
    rows = []
    for day, sym, o, h, l, c in minute_iter:
        r = key.get((day, sym))
        if r is None or len(c) < 30 or r.c == r.o or not np.isfinite(r.atr):
            continue
        side = 1 if r.c > r.o else -1
        level = r.h if side > 0 else r.l
        a = sim(side, level, r.atr, o, h, l, c)
        b = sim(side, level, r.atr, o, h, l, c, strict=True)
        z = sim(1, 0.0, r.atr, o, h, l, c, at=int(rng.integers(0, min(len(c) - 1, 325)))) if side > 0 else None
        rows.append((day, sym, side, r.atr) + (a or (np.nan, np.nan)) + (b or (np.nan, np.nan))
                    + (z or (np.nan, np.nan)))
    return pd.DataFrame(rows, columns=["day", "sym", "side", "atr", "e_close", "x_close", "e_strict",
                                       "x_strict", "e_rand", "x_rand"])


def daily_ret(T, days, rule="close", sides=(1,), slip=SLIP, comm=COMM):
    t = T[T["side"].isin(sides) & T["e_" + rule].notna()]
    e, x = t["e_" + rule], t["x_" + rule]
    side = t["side"] if rule != "rand" else 1
    net = side * (x / e - 1) - 2 * slip - 2 * comm / e
    wgt = np.minimum(RISK / (STOP_ATR * t["atr"] / e), CAP)
    d = (wgt * net).groupby(t["day"]).sum().reindex(days).fillna(0.0)
    return d, net


def passed(d, x2, xs):
    return bool(d["s0"] >= 0.5 and d["s1"] >= 0.7 and d["blend"] > ss.CHIM_SH and ss.sh_d(x2) > 0
                and ss.sh_d(xs) > 0)


def report(T, days):
    def row(name, extra="", **kw):
        x, net = daily_ret(T, days, **kw)
        d = ss.line(name, x, WINS, f"{len(net):6d} {(net > 0).mean()*100:4.0f}% {net.mean()*1e4:+6.1f}  {extra}")
        return d, x
    print(ss.HDR + "trades  win  bp/trade net")
    d, L = row("LONG (judged)")
    _, L2 = row("LONG 6bp slip", slip=2 * SLIP)
    _, LS = row("LONG strict", rule="strict")
    row("LONG paper costs", "(info)", slip=0.0)
    row("LONG+SHORT", "(info: the paper's strategy, 3 bp)", sides=(1, -1))
    _, B0 = row("L+S paper costs", "(info)", sides=(1, -1), slip=0.0)
    dc, R = row("ctl RANDOM_TIME", rule="rand")
    _, R2 = row("ctl RANDOM 6bp", rule="rand", slip=2 * SLIP)
    ok, okc = passed(d, L2, LS), passed(dc, R2, R)
    pub = lambda x: ss.sh_d(x[x.index >= PUB])  # noqa: E731
    print(f"  after publication ({PUB} ->): LONG Sharpe {pub(L):+.2f}; LONG+SHORT at paper costs {pub(B0):+.2f}"
          f" (paper, 2016-2023: 2.81)")
    print("\n  by year, %:   LONG   L+S paper costs")
    for y in sorted(set(days.year)):
        print(f"    {y}      {((1 + L[L.index.year == y]).prod() - 1)*100:+7.1f}   "
              f"{((1 + B0[B0.index.year == y]).prod() - 1)*100:+8.1f}")
    print("\n  pass = LONG Sharpe >= 0.5 (2017-02 -> 2021-10) AND >= 0.7 (2021-11 -> 2026-05) AND blend with CHIMERA"
          " > 1.42\n         AND whole Sharpe > 0 at 6 bp slippage AND whole Sharpe > 0 under the STRICT entry-bar rule")
    print(f"  VERDICT: LONG {'PASS -> QuantConnect confirmation with real fills' if ok else 'FAIL -> closed'}"
          f" | control RANDOM_TIME {'PASSED (bad!)' if okc else 'fails (good)'}")
    return ok, okc


def real_minutes():
    for f in sorted(glob.glob(os.path.join(DIR, "minute", "*.parquet"))):
        m = pd.read_parquet(f).sort_values(["day", "sym", "i"])
        for (day, sym), g in m.groupby(["day", "sym"], sort=False):
            yield day, sym, g["o"].values.astype(float), g["h"].values.astype(float), \
                g["l"].values.astype(float), g["c"].values.astype(float)


def run():
    P = picks()
    tp = os.path.join(DIR, "trades.parquet")
    T = pd.read_parquet(tp) if os.path.exists(tp) else trades(P, real_minutes())
    if not os.path.exists(tp):
        T.to_parquet(tp)
    days = pd.DatetimeIndex(sorted(universe()["day"].unique()))
    days = days[days >= P["day"].min()]
    per = P.groupby("day").size()
    print(f"  {len(days):,} days {days[0].date()} -> {days[-1].date()}; {len(P):,} picks "
          f"({per.mean():.1f} a day, median relative volume {P['relvol'].median():.1f}); "
          f"{T['e_close'].notna().sum():,} breakouts ({(T['side'] > 0).mean()*100:.0f}% of setups long)")
    report(T, days)


# ================================================================== smoke
def smoke():
    days = pd.bdate_range("2017-01-03", "2026-05-29")
    for label, k in (("NOISE (everything should FAIL)", 0.0),
                     ("PLANTED (breakouts keep going for 30 minutes: LONG should PASS, RANDOM_TIME fail)", 1.0)):
        rng = np.random.default_rng(6)
        prow, mins = [], []
        for d in days:
            for j in range(N_PICK):
                px, atr = 40.0, 1.6
                sd = atr / px / np.sqrt(390) * 1.6
                f = px * np.exp(np.cumsum(rng.normal(0, sd, 5)))
                fo, fc, fh, fl = px, f[-1], max(px, f.max()) * 1.0005, min(px, f.min()) * 0.9995
                r = rng.normal(0, sd, 385)
                if k:                                             # drift only after the first break
                    path = fc * np.exp(np.cumsum(r))
                    up, dn = np.flatnonzero(path > fh), np.flatnonzero(path < fl)
                    side = 1 if fc > fo else -1
                    t0 = (up[0] if len(up) else None) if side > 0 else (dn[0] if len(dn) else None)
                    if t0 is not None:
                        r[t0 + 1:t0 + 31] += side * k * 0.00035
                c = fc * np.exp(np.cumsum(r))
                o = np.concatenate([[fc], c[:-1]])
                w_ = np.abs(rng.normal(0, sd * 0.5, 385))
                h, l = np.maximum(o, c) * (1 + w_), np.minimum(o, c) * (1 - w_)
                prow.append((d, f"S{j}", fo, fh, fl, fc, atr))
                mins.append((d, f"S{j}", o, h, l, c))
        P = pd.DataFrame(prow, columns=["day", "sym", "o", "h", "l", "c", "atr"])
        print(f"\n===== SMOKE {label}")
        report(trades(P, iter(mins)), days)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", default="run", choices=["run", "fetch"])
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--budget", type=float, default=1e9, help="seconds to spend fetching before stopping")
    a = ap.parse_args()
    if a.smoke:
        return smoke()
    if a.cmd == "fetch":
        return fetch(a.budget)
    run()


if __name__ == "__main__":
    main()
