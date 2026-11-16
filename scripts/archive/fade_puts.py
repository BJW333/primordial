"""
fade_puts.py -- FADE_PUTS, stage 1: the hype-fade expressed by BUYING PUTS instead of shorting.
PRE-REGISTERED 2026-11-16, before this was run. No tuning after results.

Background (2026-10-27): hyped small / mid caps with a weak 12-month trend fell 16-23% against
same-size stocks over the next year. The short book only worked with a stop added after the fact
(squeezes like FCEL +1,198%), and Blake does not short stocks. A put cannot lose more than its price.
Known risk: on 2026-08 "options on a drift edge" failed for deep_state (0 of 18 cells).

WHAT THIS IS: a paper calculation with MODEL option prices, not real ones. It can kill the idea, or
earn the real test (QuantConnect option quotes). It cannot confirm it.
  Trades   every entry in data/fade_trades.csv (1,002 entries, 2017-02 -> 2025-07: liquid half,
           weak trend, 21 days after the spike). Only the ticker and entry date are used.
  Option   a 6-month (126 trading days) put struck at the entry-day close, held to expiry
           (if the stock stops trading first, settled on its last price).
  Price    Black-Scholes, no interest or dividends, volatility = M x the stock's own volatility over
           the previous 63 days (at least 25%). M = 1.0 is generous (options priced at what the stock
           just did), M = 1.25 is the JUDGED case, M = 1.5 is "options are dear". Plus 5% of the
           price lost to the spread.
  Size     0.25% of the account spent on each put. Marked daily with the same formula.
JUDGED ROW (one): PUTS at M = 1.25.
PASS -> stage 2 (all): Sharpe >= 0.5 in 2017-02 -> 2021-10; >= 0.7 in 2021-11 -> end; 50/50
  equal-risk monthly blend with CHIMERA > 1.42; whole Sharpe > 0 at M = 1.5.
Control (must NOT pass): RANDOM -- same days, puts on random liquid stocks (>= $5, >= $5M a day).
Info: the break-even M (how dear options can be before the book makes nothing), share of puts that
  finish in the money, average payoff per $1 of premium.

Run (repo root):
    python3.10 scripts/archive/fade_puts.py --smoke
    python3.10 scripts/archive/fade_puts.py | tee logs/archive/fade_puts.txt
"""
import argparse
import math
import os
import sys
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import structural_screen as ss  # noqa: E402

LIFE, VOL_WIN, VOL_FLOOR, SPREAD, BUDGET = 126, 63, 0.25, 0.05, 0.0025
WINS = (ss.S_EARLY, ss.S_RECENT)
_erf = np.vectorize(math.erf)


def ncdf(x):
    return 0.5 * (1 + _erf(np.asarray(x, float) / math.sqrt(2)))


def put(S, K, tau, sig):
    """Black-Scholes put, zero rates. tau in years (array); at tau = 0 the payoff."""
    S, tau = np.asarray(S, float), np.asarray(tau, float)
    out = np.maximum(K - S, 0.0)
    m = tau > 0
    sd = sig * np.sqrt(tau[m])
    d1 = (np.log(S[m] / K) + 0.5 * sd ** 2) / sd
    out[m] = K * ncdf(-(d1 - sd)) - S[m] * ncdf(-d1)
    return out


def engine(entries, C, M=1.25):
    """entries: list of (day number, symbol). -> (daily return Series, per-trade table)."""
    lr = np.log(C).diff()
    vol = (lr.rolling(VOL_WIN, min_periods=40).std() * np.sqrt(252)).values
    Cv, cols, T = C.values, {s: k for k, s in enumerate(C.columns)}, len(C)
    pnl, rows = np.zeros(T), []
    for i, s in entries:
        k = cols.get(s)
        if k is None or i >= T - 1 or not np.isfinite(Cv[i, k]) or not np.isfinite(vol[i, k]):
            continue
        S0, sig = Cv[i, k], max(vol[i, k], VOL_FLOOR) * M
        e = min(i + LIFE, T - 1)
        path = pd.Series(Cv[i:e + 1, k]).ffill().values           # stock stops trading -> last price
        tau = np.maximum(LIFE - np.arange(len(path)), 0) / 252.0
        if i + LIFE > T - 1:                                       # still open at the end of the data
            v = put(path, S0, tau, sig)
        else:
            v = put(path, S0, tau, sig)
            v[-1] = max(S0 - path[-1], 0.0)
        prem = v[0] * (1 + SPREAD)
        n = BUDGET / prem
        pnl[i] += n * (v[0] - prem)
        pnl[i + 1:e + 1] += n * np.diff(v)
        rows.append((C.index[i], s, sig / M, prem / S0, v[-1] / prem, i + LIFE <= T - 1))
    return pd.Series(pnl, C.index), pd.DataFrame(rows, columns=["day", "sym", "vol", "cost", "payoff", "done"])


def breakeven(entries, C):
    lo, hi = 0.3, 4.0
    f = lambda m: engine(entries, C, m)[0].sum()  # noqa: E731
    if f(lo) < 0:
        return lo
    if f(hi) > 0:
        return hi
    for _ in range(18):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if f(mid) > 0 else (lo, mid)
    return 0.5 * (lo + hi)


def passed(d, x15):
    return bool(d["s0"] >= 0.5 and d["s1"] >= 0.7 and d["blend"] > ss.CHIM_SH and ss.sh_d(x15) > 0)


def report(entries, C, liquid):
    rng = np.random.default_rng(21)
    rnd = []
    for i, _ in entries:
        pool = liquid.columns[liquid.values[i]]
        if len(pool):
            rnd.append((i, rng.choice(pool)))
    first = min(i for i, _ in entries)
    cut = lambda x: x.iloc[first:]  # noqa: E731
    out = {}
    print(ss.HDR + "puts  in the money  paid (% of stock)  payoff per $1")
    for name, ent, M in (("PUTS M1.25 judged", entries, 1.25), ("PUTS M=1.0", entries, 1.0), ("PUTS M=1.5", entries, 1.5),
                         ("ctl RANDOM M=1.25", rnd, 1.25), ("ctl RANDOM M=1.5", rnd, 1.5)):
        x, t = engine(ent, C, M)
        t = t[t["done"]]
        d = ss.line(name[:17], cut(x), WINS, f"{len(t):5d}  {(t.payoff > 0).mean()*100:5.0f}%  {t.cost.mean()*100:8.1f}%"
                                              f"  {t.payoff.mean():10.2f}")
        out[name] = (d, cut(x), t)
    ok = passed(out["PUTS M1.25 judged"][0], out["PUTS M=1.5"][1])
    okc = passed(out["ctl RANDOM M=1.25"][0], out["ctl RANDOM M=1.5"][1])
    t = out["PUTS M1.25 judged"][2]
    x = out["PUTS M1.25 judged"][1]
    print(f"\n  break-even M: fade puts {breakeven(entries, C):.2f}, random puts {breakeven(rnd, C):.2f}"
          f"  (the volatility multiple at which the book earns nothing; real options usually cost 1.0-1.4)")
    print(f"  typical put: stock volatility {t.vol.median()*100:.0f}%, costs {t.cost.median()*100:.1f}% of the stock price at M = 1.25;"
          f" median stock move over the 6 months {((1 - t.payoff * t.cost).where(t.payoff > 0)).median()*100 - 100:+.0f}% when it pays")
    print("  by year, % of account (M = 1.25): " + ", ".join(
        f"{y} {((1 + x[x.index.year == y]).prod() - 1)*100:+.1f}" for y in sorted(set(x.index.year))))
    print("\n  pass = PUTS at M = 1.25: Sharpe >= 0.5 (2017-02 -> 2021-10) AND >= 0.7 (2021-11 -> end) AND blend with CHIMERA"
          " > 1.42 AND whole Sharpe > 0 at M = 1.5")
    print(f"  VERDICT: FADE_PUTS {'PASS -> stage 2: real option prices on QuantConnect' if ok else 'FAIL -> closed'}"
          f" | control RANDOM {'PASSED (bad!)' if okc else 'fails (good)'}")


def smoke():
    days = pd.bdate_range("2016-06-01", "2026-05-29")
    n, k = len(days), 300
    for label, drop in (("NOISE (everything should FAIL)", 0.0), ("PLANTED (hyped stocks lose 40% in six months: PUTS should PASS)", -0.5)):
        rng = np.random.default_rng(9)
        r = rng.normal(0.0003, 0.5 / np.sqrt(252), (n, k))
        ei, es = rng.integers(170, n - 130, 1000), rng.integers(0, k, 1000)
        for a, b in zip(ei, es):
            r[a + 1:a + 1 + LIFE, b] += drop / LIFE
        C = pd.DataFrame(30 * np.exp(np.cumsum(r, 0)), index=days, columns=[f"S{j}" for j in range(k)])
        print(f"\n===== SMOKE {label}")
        report(sorted(zip(ei.tolist(), [f"S{j}" for j in es])), C, pd.DataFrame(True, index=days, columns=C.columns))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    if a.smoke:
        return smoke()
    C = pd.read_parquet(os.path.join(ROOT, "data", "us_universe", "close.parquet"))
    V = pd.read_parquet(os.path.join(ROOT, "data", "us_universe", "volume.parquet"))
    t = pd.read_csv(os.path.join(ROOT, "data", "fade_trades.csv"), parse_dates=["entry"])
    ii = C.index.searchsorted(t["entry"].values)
    entries = sorted((int(i), s) for i, s in zip(ii, t["ticker"]) if i < len(C))
    liquid = (C >= 5) & ((C * V).rolling(63, min_periods=40).mean() >= 5e6)
    print(f"  {len(entries):,} fade entries {t.entry.min().date()} -> {t.entry.max().date()}")
    report(entries, C, liquid)


if __name__ == "__main__":
    main()
