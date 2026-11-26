#!/usr/bin/env python3
"""
tranche_bt.py — backtest a basket ("tranche") of stocks/ETFs over N years.

Uses dividend-adjusted prices (total return, dividends reinvested).

Examples
  python tranche_bt.py --preset div_etfs --years 10
  python tranche_bt.py --preset aristocrats --years 10 --rebal yearly
  python tranche_bt.py --tickers SCHD:0.5 VIG:0.3 O:0.2 --years 5 --monthly 500
  python tranche_bt.py --file mylist.txt --compare div_etfs --bench SPY QQQ
  python tranche_bt.py --preset aristocrats --preset div_etfs   # combine presets

Ticker syntax: SYM or SYM:weight (weights renormalized; missing = equal).
"""
import argparse, sys
import numpy as np
import pandas as pd

# ---------------------------------------------------------------- presets
PRESETS = {
    # Approximate S&P 500 Dividend Aristocrats (25+ yrs of raises). This is the
    # CURRENT list, so backtesting it is survivorship-biased (see notes in output).
    "aristocrats": """ABBV ABT ADM ADP AFL AMCR AOS APD ATO BDX BEN BF-B BRO CAH CAT CB CHD
        CHRW CINF CL CLX CTAS CVX DOV ECL ED EMR ERIE ES ESS EXPD FAST FDS FRT GD GPC
        GWW HRL IBM ITW JNJ KMB KO LIN LOW MCD MDT MKC NDSN NEE NUE O PEP PG PNR PPG
        SHW SJM SPGI SWK SYY TGT TROW WMT WST XOM""",
    "div_etfs":    "SCHD VYM DGRO VIG NOBL HDV SDY DVY",
    "high_yield":  "SPYD HDV VYM DVY SDIV JEPI",
    "div_growth":  "VIG DGRO SCHD NOBL",
    "reits":       "VNQ O PLD SPG PSA",
    "core":        "SPY QQQ IWM EFA AGG",
}

# ---------------------------------------------------------------- parsing
def parse_basket(tokens):
    """['SCHD:0.5','VIG'] -> {'SCHD':0.5,'VIG':None}"""
    out = {}
    for t in tokens:
        sym, _, w = t.upper().partition(":")
        out[sym] = float(w) if w else None
    return out

def build_basket(args):
    toks = []
    for p in args.preset or []:
        if p not in PRESETS:
            sys.exit(f"unknown preset '{p}'. options: {', '.join(PRESETS)}")
        toks += PRESETS[p].split()
    toks += args.tickers or []
    if args.file:
        with open(args.file) as f:
            toks += [x for line in f for x in line.split("#")[0].replace(",", " ").split()]
    if not toks:
        sys.exit("give --preset, --tickers, or --file")
    return parse_basket(toks)

# ---------------------------------------------------------------- data
def fetch(symbols, start, end=None):
    import yfinance as yf
    df = yf.download(sorted(set(symbols)), start=start, end=end,
                     auto_adjust=True, progress=False, group_by="column")
    px = df["Close"] if isinstance(df.columns, pd.MultiIndex) else df[["Close"]].rename(columns={"Close": symbols[0]})
    px = px.dropna(how="all")
    missing = [s for s in symbols if s not in px or px[s].dropna().empty]
    if missing:
        print(f"[warn] no data for: {' '.join(missing)}")
    return px.drop(columns=[m for m in missing if m in px])

# ---------------------------------------------------------------- sim
def rebal_mask(idx, freq):
    if freq == "none":
        return pd.Series(False, index=idx)
    key = {"monthly": idx.to_period("M"), "quarterly": idx.to_period("Q"),
           "yearly": idx.to_period("Y")}[freq]
    s = pd.Series(key, index=idx)
    return s != s.shift()          # first trading day of each period

def simulate(px, basket, freq="quarterly", capital=10_000, monthly=0.0, fee_bps=0.0):
    """Returns (equity series, time-weighted daily returns, contributed series)."""
    syms = [s for s in basket if s in px]
    px = px[syms]
    rets = px.pct_change().fillna(0.0).to_numpy()
    avail = px.notna().to_numpy()
    idx = px.index
    reb = rebal_mask(idx, freq).to_numpy()
    newmonth = (pd.Series(idx.to_period("M"), index=idx).ne(pd.Series(idx.to_period("M"), index=idx).shift())).to_numpy()

    raw_w = np.array([basket[s] if basket[s] is not None else np.nan for s in syms])
    if np.isnan(raw_w).all():
        raw_w = np.ones(len(syms))
    else:
        raw_w = np.where(np.isnan(raw_w), np.nanmean(raw_w), raw_w)

    def target(i):
        w = np.where(avail[i], raw_w, 0.0)
        return w / w.sum() if w.sum() > 0 else w

    hold = np.zeros(len(syms))
    eq, twr, contrib = np.empty(len(idx)), np.empty(len(idx)), np.empty(len(idx))
    total_in = 0.0
    started = False
    for i in range(len(idx)):
        prev = hold.sum()
        hold = hold * (1 + rets[i])
        twr[i] = hold.sum() / prev - 1 if prev > 0 else 0.0
        flow = 0.0
        if not started and avail[i].any():
            flow, started = capital, True
        elif started and monthly and newmonth[i]:
            flow = monthly
        total_in += flow
        if flow or (started and (reb[i] or prev == 0)):
            tot = hold.sum() + flow
            new = tot * target(i)
            if freq == "none" and prev > 0:      # buy & hold: add flows pro-rata, no rebalancing
                new = hold + flow * target(i)
            cost = np.abs(new - hold).sum() * fee_bps / 1e4
            hold = new * (1 - cost / max(tot, 1e-12))
        eq[i], contrib[i] = hold.sum(), total_in
    return (pd.Series(eq, idx), pd.Series(twr, idx), pd.Series(contrib, idx))

# ---------------------------------------------------------------- metrics
def stats(r, rf=0.0):
    r = r[r.index >= r.ne(0).idxmax()]                 # trim pre-start
    n = len(r) / 252
    growth = (1 + r).prod()
    cagr = growth ** (1 / n) - 1 if n > 0 else np.nan
    vol = r.std() * np.sqrt(252)
    ex = r - rf / 252
    sharpe = ex.mean() / r.std() * np.sqrt(252) if r.std() > 0 else np.nan
    dn = r[r < 0].std() * np.sqrt(252)
    sortino = ex.mean() * 252 / dn if dn > 0 else np.nan
    curve = (1 + r).cumprod()
    dd = curve / curve.cummax() - 1
    yearly = (1 + r).groupby(r.index.year).prod() - 1
    return {"CAGR": cagr, "Vol": vol, "Sharpe": sharpe, "Sortino": sortino,
            "MaxDD": dd.min(), "Calmar": cagr / -dd.min() if dd.min() < 0 else np.nan,
            "Best yr": yearly.max(), "Worst yr": yearly.min(), "Years": n}, yearly, dd

def fmt_table(rows):
    df = pd.DataFrame(rows).T
    pct = ["CAGR", "Vol", "MaxDD", "Best yr", "Worst yr"]
    out = df.copy().astype(object)
    for c in df.columns:
        out[c] = [f"{v:,.1%}" if c in pct else f"{v:,.2f}" for v in df[c]]
    return out.to_string()

# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--preset", action="append", help=f"one of: {', '.join(PRESETS)} (repeatable)")
    ap.add_argument("--tickers", nargs="+")
    ap.add_argument("--file", help="text file of tickers (SYM or SYM:weight)")
    ap.add_argument("--compare", action="append", default=[], help="another preset to run side-by-side")
    ap.add_argument("--bench", nargs="+", default=["SPY"])
    ap.add_argument("--years", type=float, default=10)
    ap.add_argument("--start", help="YYYY-MM-DD (overrides --years)")
    ap.add_argument("--end")
    ap.add_argument("--rebal", default="quarterly", choices=["none", "monthly", "quarterly", "yearly"])
    ap.add_argument("--capital", type=float, default=10_000)
    ap.add_argument("--monthly", type=float, default=0, help="monthly contribution $")
    ap.add_argument("--fee-bps", type=float, default=0, help="cost per $ traded, bps")
    ap.add_argument("--rf", type=float, default=0.0, help="risk-free rate for Sharpe, e.g. 0.04")
    ap.add_argument("--require-full", action="store_true", help="drop tickers without full history")
    ap.add_argument("--out", default="tranche_bt")
    ap.add_argument("--no-plot", action="store_true")
    a = ap.parse_args()

    start = a.start or (pd.Timestamp.today() - pd.DateOffset(years=a.years)).strftime("%Y-%m-%d")
    baskets = {"Tranche": build_basket(a)}
    for c in a.compare:
        baskets[c] = parse_basket(PRESETS[c].split())
    for b in a.bench:
        baskets[b.upper()] = {b.upper(): 1.0}

    all_syms = sorted({s for bk in baskets.values() for s in bk})
    print(f"fetching {len(all_syms)} symbols from {start} ...")
    px = fetch(all_syms, start, a.end)

    if a.require_full:
        late = [s for s in px if px[s].iloc[:5].isna().all()]
        if late:
            print(f"[info] dropping (no full history): {' '.join(late)}")
            px = px.drop(columns=late)
    late = [s for s in px if px[s].first_valid_index() > px.index[0] + pd.Timedelta(days=10)]
    if late:
        print(f"[info] joined late (added at first rebalance after listing): "
              + ", ".join(f"{s}@{px[s].first_valid_index():%Y-%m}" for s in late))

    rows, curves, yearlies, dds = {}, {}, {}, {}
    for name, bk in baskets.items():
        eq, r, inn = simulate(px, bk, a.rebal, a.capital, a.monthly, a.fee_bps)
        st, yr, dd = stats(r, a.rf)
        st["Final $"], st["Put in $"] = eq.iloc[-1], inn.iloc[-1]
        rows[name], curves[name], yearlies[name], dds[name] = st, eq, yr, dd

    print(f"\n{px.index[0]:%Y-%m-%d} → {px.index[-1]:%Y-%m-%d} | rebal={a.rebal} | "
          f"start ${a.capital:,.0f} + ${a.monthly:,.0f}/mo | fees {a.fee_bps}bps\n")
    print(fmt_table(rows))
    print("\nCalendar-year returns:")
    print(pd.DataFrame(yearlies).map(lambda v: f"{v:.1%}").to_string())

    # per-holding stats for the main tranche
    per = {}
    for s in baskets["Tranche"]:
        if s in px:
            st, _, _ = stats(px[s].pct_change().fillna(0))
            per[s] = st
    if per:
        pdf = pd.DataFrame(per).T[["CAGR", "Vol", "Sharpe", "MaxDD", "Years"]].sort_values("CAGR", ascending=False)
        print("\nHoldings (each since its own start):")
        print(pdf.to_string(formatters={"CAGR": "{:.1%}".format, "Vol": "{:.1%}".format,
                                         "MaxDD": "{:.1%}".format, "Sharpe": "{:.2f}".format,
                                         "Years": "{:.1f}".format}))
        pdf.to_csv(f"{a.out}_holdings.csv")

    pd.DataFrame(curves).to_csv(f"{a.out}_equity.csv")
    pd.DataFrame(rows).T.to_csv(f"{a.out}_summary.csv")
    print(f"\nsaved {a.out}_equity.csv, {a.out}_summary.csv, {a.out}_holdings.csv")
    print("note: preset lists are today's members — past winners are over-represented "
          "(survivorship bias), so stock-preset results run optimistic.")

    if not a.no_plot:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 7), sharex=True,
                                       gridspec_kw={"height_ratios": [3, 1]})
        for n, c in curves.items():
            ax1.plot(c.index, c, label=f"{n}  {rows[n]['CAGR']:.1%}/yr", lw=1.6 if n == "Tranche" else 1.1)
            ax2.plot(dds[n].index, dds[n] * 100, lw=1)
        ax1.set_yscale("log"); ax1.set_ylabel("Portfolio $ (log)"); ax1.legend(); ax1.grid(alpha=.3)
        ax2.set_ylabel("Drawdown %"); ax2.grid(alpha=.3)
        fig.suptitle(f"Tranche backtest — rebal {a.rebal}")
        fig.tight_layout(); fig.savefig(f"{a.out}.png", dpi=130)
        print(f"saved {a.out}.png")

if __name__ == "__main__":
    main()
