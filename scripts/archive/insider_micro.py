"""
insider_micro.py -- INSIDER_MICRO: buy SMALL companies after an officer or director buys the stock
with their own money. PRE-REGISTERED 2026-11-16, before this was run. No tuning after results.

Already tested and FAILED here (2026-10-25): insider clusters in liquid stocks (>= $5M traded a day)
and insider buys after a dip in S&P names. The only untested corner is the one the research points
to: stocks too small for funds (arXiv 2602.06198, 2018-2024, $30-500M companies: +2% to +6% above
the market over 30 days). This test covers that corner only.

KILL-ONLY, stated up front: (1) a third of insider tickers have no price history here (mostly
delisted), which flatters any small-stock result; (2) stocks this small cannot take the $10M+ Blake
wants. A FAIL closes insider buying for good. A PASS would only earn a re-test on delisting-clean data.

Rules
  Event   an open-market purchase (>= $25,000, officer or director) becomes public (SEC filing date).
  Stock   30-day average traded value between $200,000 and $5,000,000 a day; price >= $1.
  Trade   buy at the close of the first trading day AFTER the filing date; sell 30 trading days later.
          30 slots of 1/30 each; one position per stock; if full, new events are skipped
          (same-day ties: biggest purchase first). Empty slots earn nothing.
  Costs   1.5% per side (3% a round trip, the paper's own guess); "2x" = 3% per side.
JUDGED ROW (one): MICRO (long-only).
PASS (all): Sharpe >= 0.5 in 2017-02 -> 2021-10; >= 0.7 in 2021-11 -> 2026-05; 50/50 equal-risk
  monthly blend with CHIMERA > 1.42; whole Sharpe > 0 at 2x costs; AND Sharpe above the RANDOM
  control in both windows (a long book of small stocks can look fine in a rising market).
Control RANDOM: same entry days and counts, stocks drawn at random from the same size band.
Info: the book hedged with IWM; average 30-day return minus IWM after every event (before costs),
  also split by whether the price had already risen 10% between the purchase and the filing.

Run (repo root):
    python3.10 scripts/archive/insider_micro.py --smoke
    python3.10 scripts/archive/insider_micro.py | tee logs/archive/insider_micro.txt
"""
import argparse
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

HOLD, SLOTS, COST = 30, 30, 0.015
LO, HI = 2e5, 5e6
WINS = (ss.S_EARLY, ss.S_RECENT)


def band(C, V):
    dv = (C * V).rolling(30, min_periods=20).mean()
    return (dv >= LO) & (dv < HI) & (C >= 1)


def events(buys, C, ok):
    """-> DataFrame(i = entry day number, sym, value, runup)."""
    idx = C.index
    b = buys[buys["ticker"].isin(C.columns)]
    g = b.groupby(["ticker", "filing_date"]).agg(value=("value", "sum"), trans=("trans_date", "min")).reset_index()
    fi = idx.searchsorted(g["filing_date"].values, side="right") - 1        # last trading day <= filing date
    g = g[(fi >= 30) & (fi + 1 < len(idx))].copy()
    fi = fi[(fi >= 30) & (fi + 1 < len(idx))]
    col = C.columns.get_indexer(g["ticker"])
    g["i"] = fi + 1
    g = g[ok.values[fi, col]].copy()
    fi2, col2 = g["i"].values - 1, C.columns.get_indexer(g["ticker"])
    ti = np.clip(idx.searchsorted(g["trans"].values, side="right") - 1, 0, len(idx) - 1)
    g["runup"] = C.values[fi2, col2] / C.values[ti, col2] - 1
    return g.rename(columns={"ticker": "sym"})[["i", "sym", "value", "runup"]].sort_values(["i", "value"],
                                                                                         ascending=[True, False])


def engine(ev, C, cost=COST, random_ok=None, seed=0):
    Rv = C.pct_change().values
    cols = {s: k for k, s in enumerate(C.columns)}
    rng = np.random.default_rng(seed)
    by = {i: list(g["sym"]) for i, g in ev.groupby("i")}
    T, w = len(C), 1.0 / SLOTS
    ret, pos, n = np.zeros(T), {}, 0
    for i in range(T):
        for s in list(pos):
            r = Rv[i, cols[s]]
            dead = not np.isfinite(r)
            ret[i] += 0.0 if dead else w * r
            if dead or i >= pos[s]:
                ret[i] -= w * cost
                del pos[s]
        new = by.get(i, [])
        if random_ok is not None and new:
            pool = random_ok.columns[random_ok.values[i - 1]]
            new = list(rng.choice(pool, size=min(len(new), len(pool)), replace=False)) if len(pool) else []
        for s in new:
            if s not in pos and len(pos) < SLOTS and np.isfinite(C.values[i, cols[s]]):
                pos[s] = i + HOLD
                ret[i] -= w * cost
                n += 1
    return pd.Series(ret, C.index), n


def drift(ev, C, bench):
    Cv, idx = C.values, C.index
    col = C.columns.get_indexer(ev["sym"])
    i0 = ev["i"].values
    i1 = np.minimum(i0 + HOLD, len(idx) - 1)
    r = Cv[i1, col] / Cv[i0, col] - 1 - (bench.values[i1] / bench.values[i0] - 1)
    d = pd.DataFrame({"r": r, "day": idx[i0], "run": ev["runup"].values}).dropna(subset=["r"])
    d = d[d["day"] <= idx[-1 - HOLD]]
    print("\n  30-day return minus IWM after each event, before costs")
    for name, win in (("2017-02 -> 2021-10", WINS[0]), ("2021-11 -> 2026-05", WINS[1])):
        x = d[(d["day"] >= win[0]) & (d["day"] < win[1])]
        for lab, y in (("all events", x), ("price already up 10%+", x[x["run"] >= 0.10]), ("the rest", x[x["run"] < 0.10])):
            if len(y) > 20:
                print(f"    {name}  {lab:<22} n {len(y):5d}  mean {y.r.mean()*100:+5.1f}%  median {y.r.median()*100:+5.1f}%"
                      f"  t {y.r.mean()/y.r.std()*np.sqrt(len(y)):+.1f}")


def passed(d, x2, dc):
    return bool(d["s0"] >= 0.5 and d["s1"] >= 0.7 and d["blend"] > ss.CHIM_SH and ss.sh_d(x2) > 0
                and d["s0"] > dc["s0"] and d["s1"] > dc["s1"])


def report(buys, C, V, bench):
    ok = band(C, V)
    ev = events(buys, C, ok)
    start = C.index.searchsorted(pd.Timestamp("2017-01-03"))
    ev = ev[ev["i"] >= start]
    M, n = engine(ev, C)
    M2, _ = engine(ev, C, cost=2 * COST)
    R, nr = engine(ev, C, random_ok=ok)
    R2, _ = engine(ev, C, cost=2 * COST, random_ok=ok)
    M, M2, R, R2 = (x.iloc[start:] for x in (M, M2, R, R2))
    br = bench.pct_change().reindex(M.index).fillna(0)
    beta = M.rolling(126, min_periods=60).cov(br).shift(1) / br.rolling(126, min_periods=60).var().shift(1)
    H = M - beta.fillna(0.7) * br
    print(f"  {len(ev):,} events in the size band, {n:,} trades taken ({n / (len(M) / 252):.0f} a year);"
          f" {int(ok.iloc[start:].sum(axis=1).median())} stocks in the band on a typical day")
    print(ss.HDR)
    d = ss.line("MICRO (judged)", M, WINS)
    ss.line("MICRO 2x cost", M2, WINS)
    dc = ss.line("ctl RANDOM", R, WINS)
    dc2 = ss.line("ctl RANDOM 2x", R2, WINS)
    ss.line("MICRO - IWM hedge", H, WINS, "(info)")
    ss.line("IWM", br, WINS, "(reference)")
    drift(ev, C, bench.reindex(C.index).ffill())
    ok1, okc = passed(d, M2, dc), passed(dc, R2, dc2)
    print("\n  pass = MICRO Sharpe >= 0.5 (2017-02 -> 2021-10) AND >= 0.7 (2021-11 -> 2026-05) AND blend with CHIMERA"
          " > 1.42\n         AND whole Sharpe > 0 at 2x costs AND Sharpe above RANDOM in both windows")
    print(f"  VERDICT: MICRO {'PASS (kill-only ground: owes a delisting-clean re-test)' if ok1 else 'FAIL -> insider buying closed'}"
          f" | control RANDOM {'PASSED (bad!)' if okc else 'fails (good)'}")


def smoke():
    days = pd.bdate_range("2016-06-01", "2026-05-29")
    n, k = len(days), 400
    for label, mu in (("NOISE (everything should FAIL)", 0.0), ("PLANTED (+9% over the 30 days after an event: MICRO should PASS)", 0.09)):
        rng = np.random.default_rng(5)
        r = rng.normal(0.0002, 0.03, (n, k)) + rng.normal(0, 0.008, (n, 1))
        ei = rng.integers(40, n - 40, 6000)
        es = rng.integers(0, k, 6000)
        for a, b in zip(ei, es):
            r[a + 2:a + 2 + HOLD, b] += mu / HOLD
        C = pd.DataFrame(20 * np.exp(np.cumsum(r, 0)), index=days, columns=[f"S{j}" for j in range(k)])
        V = pd.DataFrame(50000.0, index=days, columns=C.columns)
        buys = pd.DataFrame({"ticker": [f"S{j}" for j in es], "filing_date": days[ei], "trans_date": days[ei - 2],
                             "value": rng.uniform(3e4, 5e5, 6000)})
        bench = pd.Series(100 * np.exp(np.cumsum(r.mean(1))), days)
        print(f"\n===== SMOKE {label}")
        report(buys, C, V, bench)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    if a.smoke:
        return smoke()
    C = pd.read_parquet(os.path.join(ROOT, "data", "us_universe", "close.parquet"))
    V = pd.read_parquet(os.path.join(ROOT, "data", "us_universe", "volume.parquet"))
    buys = pd.read_csv(os.path.join(ROOT, "data", "insider_buys.csv.gz"), parse_dates=["filing_date", "trans_date"])
    p = os.path.join(ROOT, "data", "structural", "iwm.csv")
    if not os.path.exists(p):
        import yfinance as yf
        yf.download("IWM", start="2016-01-01", auto_adjust=True, progress=False)["Close"].to_csv(p)
    bench = pd.read_csv(p, index_col=0, parse_dates=True).iloc[:, 0]
    print(f"  insider purchases {buys.filing_date.min().date()} -> {buys.filing_date.max().date()}: {len(buys):,};"
          f" {buys.ticker.isin(C.columns).mean()*100:.0f}% of rows have a price history here")
    report(buys, C, V, bench)


if __name__ == "__main__":
    main()
