"""
signal_audit.py -- an audit of every signal in the scorecard (batches 1-10, 650 signals), 2026-11-17.
Asked by Blake: "review every single signal we have created; make sure they are valid and there are no
issues and you haven't made any mistakes".

  --files      every result file: present, complete, sane; duplicates; the pass rule re-applied to all 650 at once
  --data       every price file: duplicate or unsorted dates, non-positive prices, high/low that contradict open/close,
               one-day moves over 25%, gaps
  --build full|cut   rebuild every signal and save its daily result. In "cut" mode every data file is cut at
               2024-06-28 as it is loaded (csv, parquet and array files), so nothing later can be seen.
  --compare    a signal that uses only past data must give the same daily results before the cut in both builds
  --recompute  the main passes worked out again from the raw price files with separate, plain code

Nothing here changes a verdict. Findings go in the ledger.
"""
import argparse
import json
import os
import re
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "archive"))
CUT = pd.Timestamp("2024-06-28")
TMP = "/tmp/audit"
_savez, _load, _rcsv, _rpq = np.savez, np.load, pd.read_csv, pd.read_parquet
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}")


def cut_df(df):
    try:
        if isinstance(df.index, pd.DatetimeIndex):
            ix = df.index.tz_localize(None) if df.index.tz is not None else df.index
            return df[ix <= CUT]
        if df.index.dtype == object and len(df) and DATE.match(str(df.index[0])):
            t = pd.to_datetime(pd.Series(df.index), errors="coerce", utc=True).dt.tz_localize(None).values
            return df[(t <= CUT.to_datetime64()) | pd.isna(t)]
        for col in list(df.columns[:3]):
            s = df[col]
            if np.issubdtype(s.dtype, np.datetime64):
                return df[s <= CUT]
            if s.dtype == object and len(s) and DATE.match(str(s.iloc[0])):
                t = pd.to_datetime(s, errors="coerce", utc=True).dt.tz_localize(None)
                return df[(t <= CUT) | t.isna()]
    except Exception:
        pass
    return df


class Npz:
    def __init__(self, d):
        self.d, self.files = d, list(d)

    def __getitem__(self, k):
        return self.d[k]

    def __contains__(self, k):
        return k in self.d

    def keys(self):
        return self.d.keys()


def cut_npz(f, *a, **k):
    z = _load(f, *a, **k)
    if not hasattr(z, "files"):
        return z
    d = {key: z[key] for key in z.files}
    t = None
    if "h" in d and d["h"].ndim == 1:
        t = d["h"].astype("int64") * 3600 * 10 ** 9
    else:
        for key in ("dates", "date", "days", "idx", "index", "t"):
            if key in d and d[key].ndim == 1:
                try:
                    t = pd.to_datetime(d[key]).values.astype("datetime64[ns]").astype("int64")
                    break
                except Exception:
                    pass
    if t is None:
        return z
    keep, n = t <= CUT.value, len(t)
    return Npz({key: (v[keep] if v.ndim >= 1 and v.shape[0] == n else v) for key, v in d.items()})


def blocked(*a, **k):
    raise RuntimeError("a signal tried to write a data file during the audit")


def arm_cut():
    pd.read_csv = lambda *a, **k: cut_df(_rcsv(*a, **k))
    pd.read_parquet = lambda *a, **k: cut_df(_rpq(*a, **k))
    np.load = cut_npz
    np.savez = np.savez_compressed = blocked
    pd.DataFrame.to_parquet = blocked
    import combo_binance as cb                                      # coins listed after the cut have no rows left: leave them out of the coin panel
    _cache = cb.cache

    def cache():
        syms, load = _cache()
        return [s for s in syms if len(load(s)["h"])], load
    cb.cache = cache


def batches():
    import signal_bench as sb
    import signal_bench2 as b2
    import signal_bench3 as b3
    import signal_bench4 as b4
    import signal_bench5 as b5
    import signal_bench6 as b6
    import signal_bench7 as b7
    import signal_bench8 as b8
    import signal_bench9 as b9
    import signal_bench10 as b10
    out = {}
    for m in (sb, b2, b3, b4):
        out.update({i: f for i, f in m.SIGS.items()})
    out.update({i: (lambda i=i: b5.gsig(i)) for i in b5.SPECS if 301 <= i <= 350})
    out.update({i: (lambda i=i: b6.gsig(i)) for i in b6.SPECS if 351 <= i <= 500})
    out.update({i: (lambda i=i: b7.gsig(i)) for i in b7.SPECS if 501 <= i <= 600})
    for m in (b8, b9, b10):
        out.update({i: (lambda i=i, m=m: m.make(i)) for i in m.NAMES})
    return sb, out


def build(mode, budget, only):
    if mode == "cut":
        arm_cut()
    sb, sigs = batches()
    d = os.path.join(TMP, mode)
    os.makedirs(d, exist_ok=True)
    t0, done = time.time(), 0
    for sid in sorted(sigs):
        f = os.path.join(d, f"{sid}.npz")
        if (only and sid not in only) or os.path.exists(f) or os.path.exists(f + ".err"):
            continue
        if time.time() - t0 > budget:
            print(f"  budget used at #{sid}; rerun")
            break
        try:
            s = sigs[sid]()
            x, _ = s["run"](1.0, None)
            ix = pd.DatetimeIndex(pd.to_datetime(np.asarray(s["index"])))
            _savez(f, idx=ix.values.astype("datetime64[ns]").astype("int64"), x=np.asarray(x, float))
            done += 1
        except Exception as e:                                       # noqa: BLE001
            open(f + ".err", "w").write(f"{type(e).__name__}: {e}"[:300])
    n = len([x for x in os.listdir(d) if x.endswith(".npz")])
    e = len([x for x in os.listdir(d) if x.endswith(".err")])
    print(f"  {mode}: {n} signals built, {e} could not be built, {len(sigs) - n - e} to go")


def compare(margin=45):
    lim = (CUT - pd.Timedelta(days=margin)).value
    rows = []
    for f in sorted(os.listdir(os.path.join(TMP, "full")), key=lambda s: int(s.split(".")[0])):
        sid = int(f.split(".")[0])
        pf, pc_ = os.path.join(TMP, "full", f), os.path.join(TMP, "cut", f)
        if f.endswith(".err"):
            rows.append((sid, "not built", open(pf).read()[:90]))
            continue
        if not os.path.exists(pc_):
            e = pc_ + ".err"
            rows.append((sid, "cut build failed", open(e).read()[:90] if os.path.exists(e) else "missing"))
            continue
        a, b = _load(pf), _load(pc_)
        covered = b["idx"].max() <= CUT.value + 5 * 86400 * 10 ** 9
        ia, ib = a["idx"] <= lim, b["idx"] <= lim
        xa, xb = a["x"][ia], b["x"][ib]
        if len(xa) != len(xb) or not np.array_equal(a["idx"][ia], b["idx"][ib]):
            sa, sb_ = pd.Series(xa, a["idx"][ia]), pd.Series(xb, b["idx"][ib])
            if sa.index.has_duplicates or sb_.index.has_duplicates:
                rows.append((sid, "DIFFERENT", f"{len(xa)} against {len(xb)} periods before the cut"))
                continue
            j = sa.index.intersection(sb_.index)
            extra = len(sa) + len(sb_) - 2 * len(j)
            xa, xb = sa.reindex(j).values, sb_.reindex(j).values
        else:
            extra = 0
        nd = int((np.abs(np.nan_to_num(xa) - np.nan_to_num(xb)) > 1e-9).sum())
        if nd or extra:
            first = ""
            if nd:
                k = int(np.flatnonzero(np.abs(np.nan_to_num(xa) - np.nan_to_num(xb)) > 1e-9)[0])
                first = f"; first at period {k} of {len(xa)}; largest gap {np.nanmax(np.abs(np.nan_to_num(xa) - np.nan_to_num(xb))) * 100:.3f}%"
            rows.append((sid, "DIFFERENT", f"{nd} of {len(xa)} periods differ, {extra} periods exist in only one build{first}"))
        else:
            rows.append((sid, "same" if covered else "same (returns not cut)", ""))
    df = pd.DataFrame(rows, columns=["id", "res", "note"])
    print(f"  LOOK-AHEAD TEST BY CUTTING THE DATA AT {str(CUT)[:10]}: {len(df)} signals; daily results compared up to {margin} days before the cut")
    for k, v in df.res.value_counts().items():
        print(f"    {k}: {v}")
    for _, r in df[~df.res.str.startswith("same")].iterrows():
        print(f"    #{r.id} {r.res}: {r.note}")
    u = df[df.res == "same (returns not cut)"].id.tolist()
    if u:
        print(f"    returns not cut (their data comes from a file type the test does not cut; the positions' inputs may still have been): {u}")


def files():
    import signal_bench as sb
    import signal_bench6 as b6
    import signal_catalog as cat
    res = []
    for k, d in enumerate(["signal_bench"] + [f"signal_bench{i}" for i in range(2, 11)], 1):
        p = os.path.join(sb.ROOT, "out", d)
        rs = [json.load(open(os.path.join(p, f))) for f in sorted(os.listdir(p)) if f.endswith(".json")]
        miss = [r for r in rs if "missing" in r]
        res += [dict(r, batch=k) for r in rs if "missing" not in r]
        print(f"  batch {k}: {len(rs)} result files, {len(miss)} not run" + (f" ({[r['id'] for r in miss]})" if miss else ""))
    df = pd.DataFrame(res)
    num = ["T", "T_h1", "T_h2", "T_2x", "own_sh", "own_sh_2x", "p", "n", "n_act"]
    bad = df[~np.isfinite(df[num].astype(float)).all(1)]
    print(f"  {len(df)} judged signals; ids unique: {df.id.is_unique}; non-finite numbers: {len(bad)} {bad.id.tolist()}")
    print(f"  fewer than 2,000 broken versions: {df[df.K < 2000].id.tolist()}; fewer than 300 periods: {df[df.n < 300].id.tolist()}; luck p outside (0, 1]: {df[(df.p <= 0) | (df.p > 1)].id.tolist()}")
    dup = df[df.duplicated(["T", "p", "n"], keep=False)].sort_values("T")
    print(f"  identical results under two ids (same score, luck p and length): {dup.id.tolist()}")
    print(f"  own Sharpe above 3 or score above 2.5 (too good to be true?): {df[(df.own_sh > 3) | (df['T'] > 2.5)][['id', 'name', 'T', 'own_sh']].values.tolist()}")
    ok = sb.bh_pass(df.p.values)
    df["now"] = [b6.verdict(r, o) == "KEEP" for r, o in zip(df.to_dict("records"), ok)]
    keep_now, keep_cat = set(df[df.now].id), set(cat.KEEP)
    print(f"  the pass rule re-applied to all {len(df)} at once: {len(keep_now)} pass; the catalog lists {len(keep_cat)}")
    print(f"    in the catalog but not passing now: {sorted(keep_cat - keep_now)}")
    print(f"    passing now but not in the catalog: {sorted(keep_now - keep_cat)}")
    cutp = df.p[ok].max() if ok.any() else np.nan
    print(f"    the luck-p cut at 650 signals: p <= {cutp:.4f}")
    for i in sorted((keep_cat - keep_now) | (keep_now - keep_cat)):
        r = df[df.id == i].iloc[0]
        print(f"      #{i} {r['name']}: p {r.p:.4f}, score {r['T']:+.2f}, halves {r.T_h1:+.2f} / {r.T_h2:+.2f}, 2x {r.T_2x:+.2f}, active {r.n_act}, kind {r.kind}")


def data():
    import signal_bench as sb
    dirs = [("pivot_x", os.path.join(sb.DATA, "pivot_x")), ("signal_bench5", os.path.join(sb.DATA, "signal_bench5")),
            ("signal_bench9", os.path.join(sb.DATA, "signal_bench9")), ("signal_bench10", os.path.join(sb.DATA, "signal_bench10"))]
    tot, prob = 0, []
    for lab, d in dirs:
        for f in sorted(os.listdir(d)):
            if not f.endswith(".csv") or f.startswith("fred_") or f.startswith("usdc"):
                continue
            x = _rcsv(os.path.join(d, f), index_col=0, parse_dates=True)
            if not {"open", "high", "low", "close"} <= set(x.columns):
                continue
            tot += 1
            x = x[["open", "high", "low", "close"]]
            coin = f.startswith("daily_") and f.endswith("USDT.csv")
            r = x.close.pct_change()
            gap = pd.Series(x.index[1:] - x.index[:-1]).dt.days
            hl = ((x.high < x[["open", "close"]].max(axis=1) * (1 - 1e-6)) | (x.low > x[["open", "close"]].min(axis=1) * (1 + 1e-6))).sum()
            v = dict(dup=int(x.index.duplicated().sum()), unsorted=int(not x.index.is_monotonic_increasing), nonpos=int((x <= 0).any(axis=1).sum()), nan=int(x.isna().any(axis=1).sum()),
                     hl=int(hl), flat=int((x.high == x.low).sum()), big=int((r.abs() > (0.5 if coin else 0.25)).sum()), gaps=int((gap > (1 if coin else 6)).sum()))
            if any(v[k] for k in ("dup", "unsorted", "nonpos", "nan")) or v["hl"] > 5 or v["big"] > 3 or v["gaps"] > (0 if coin else 3) or v["flat"] > 20:
                prob.append(f"    {lab}/{f[:-4]} ({len(x)} rows to {str(x.index[-1])[:10]}): " + ", ".join(f"{k} {n}" for k, n in v.items() if n))
    print(f"  {tot} daily price files checked. Columns: dup = repeated dates, nonpos = zero or negative prices, hl = high or low contradicts open or close,"
          f" flat = high equals low, big = one-day move over 25% (50% for coins), gaps = missing stretches over 6 days (1 for coins).")
    print(f"  files with something to look at: {len(prob)}")
    print("\n".join(prob))


def recompute():
    import signal_bench as sb
    px = lambda s: _rcsv(os.path.join(sb.DATA, "pivot_x", s + ".csv"), index_col=0, parse_dates=True)  # noqa: E731
    pc = lambda v: f"{np.nanmean(v) * 100:+.2f}%"  # noqa: E731
    print("  THE MAIN PASSES WORKED OUT AGAIN FROM THE RAW FILES (plain code, none of the scorecard's helpers); logged figure in brackets")
    w, n = [], []
    for s in ("SPY", "QQQ", "IWM", "DIA"):
        d = px(s)["2000-06-01":]
        weak = (d.close - d.low) / (d.high - d.low) < 0.2
        nx = d.close.shift(-1) / d.close - 1
        w.append(nx[weak])
        n.append(nx[~weak])
    print(f"    #302 index funds the day after a close in the bottom fifth of the day's range: {pc(pd.concat(w))} against {pc(pd.concat(n))} [+0.19% against +0.01%]")
    d = px("SPY")
    r = d.close.pct_change()
    d3 = (r < 0) & (r.shift(1) < 0) & (r.shift(2) < 0)
    nx = r.shift(-1)
    print(f"    #211 S&P fund the day after three down days: {pc(nx[d3])} against {pc(nx[~d3])} [+0.26% against +0.03%]")
    w, n = [], []
    for s in ("EWA", "EWC", "EWG", "EWJ", "EWT", "EWU", "EWY", "EWZ", "FXI", "EFA", "EEM"):
        d = px(s)["2004-11-01":]
        weak = (d.close - d.low) / (d.high - d.low) < 0.2
        nx = d.close.shift(-1) / d.close - 1
        w.append(nx[weak])
        n.append(nx[~weak])
    print(f"    #385 foreign stock funds the day after a weak close: {pc(pd.concat(w))} against {pc(pd.concat(n))} [+0.22% against 0.00%]")

    def month_end(s, k=4):
        r = px(s).close.pct_change().dropna()
        g = r.groupby([r.index.year, r.index.month])
        v = g.apply(lambda q: q.iloc[-k:].sum())
        return v.iloc[1:-1]
    for s, lg in (("TLT", "+0.34%"), ("IEF", "+0.23%"), ("LQD", "+0.23%")):
        print(f"    #55 / #102 / #658 {s} over the last 4 trading days of a month: {pc(month_end(s))} [{lg}]")
    t, s = px("TLT").close, px("SPY").close.reindex(px("TLT").index)
    gap = s.pct_change(5) - t.pct_change(5)
    f = (gap > gap.rolling(252).quantile(0.9)) & gap.rolling(252).quantile(0.9).notna()
    nx = t.pct_change().shift(-1)
    ok = gap.rolling(252).quantile(0.9).notna()
    print(f"    #667 TLT the day after stocks outran bonds over 5 days by a top-tenth margin: {pc(nx[f & ok])} against {pc(nx[~f & ok])} [+0.12% against +0.01%]")
    a = _rcsv(os.path.join(sb.DATA, "signal_bench4", "auctions.csv"), parse_dates=["date"])
    tr = t.pct_change()
    pre = []
    for dte in a.date:
        k = int(t.index.searchsorted(dte, side="right"))
        if 3 <= k <= len(t) - 5 and dte >= t.index[0]:
            pre.append(tr.iloc[k - 3:k].sum())
    print(f"    #671 TLT over the 3 days ending on a 10- or 30-year auction: {pc(pre)} over {len(pre)} auctions [-0.18%, 486]")
    sr = px("SPY").close.pct_change()
    S, T = px("SPY").close.reindex(t.index), t
    led, lag, last = [], [], None
    for (y, m), q in pd.Series(np.arange(len(t)), t.index).groupby([t.index.year, t.index.month]):
        ix = q.values
        if last is not None and len(ix) >= 12 and (y, m) != (t.index[-1].year, t.index[-1].month):
            j = ix[-5]
            v = sr.reindex(t.index).iloc[ix[-4:]].sum()
            (led if S.iloc[j] / S.iloc[last] > T.iloc[j] / T.iloc[last] else lag).append(v)
        last = ix[-1]
    print(f"    #665 S&P fund over the last 4 days of a month: after stocks trailed bonds {pc(lag)} ({len(lag)} months), after they led {pc(led)} ({len(led)}) [+1.02% (111), -0.05% (180)]")
    xs = []
    for c in ("BTCUSDT", "ETHUSDT"):
        d = _rcsv(os.path.join(sb.DATA, "signal_bench5", f"daily_{c}.csv"), index_col=0, parse_dates=True)
        r = d.close.pct_change()
        pos = (d.close > d.close.rolling(50).mean()).shift(1).fillna(False).astype(float)
        xs.append(pd.DataFrame({"x": pos * r - 0.0005 * pos.diff().abs().fillna(0), "h": r}))
    x = (xs[0] + xs[1]).dropna() / 2
    x = x[x.index >= "2017-10-07"]
    sh = lambda v: v.mean() / v.std() * np.sqrt(365)  # noqa: E731
    dd = lambda v: ((1 + v).cumprod() / (1 + v).cumprod().cummax() - 1).min() * 100  # noqa: E731
    print(f"    #407 Bitcoin and Ether only while above the 50-day average: Sharpe {sh(x.x):.2f} against {sh(x.h):.2f} holding; worst drop {dd(x.x):.0f}% against {dd(x.h):.0f}% [1.33 against 0.79; -55% against -88%]")
    tr, n = [], 0
    for c in ("BTCUSDT", "ETHUSDT", "BNBUSDT", "XRPUSDT", "ADAUSDT", "LTCUSDT", "SOLUSDT", "DOGEUSDT"):
        parts = []
        for dd_ in ("binance_1h_early", "binance_1h"):
            f = os.path.join(sb.DATA, dd_, c + ".npz")
            if os.path.exists(f):
                z = _load(f)
                parts.append(pd.Series(z["c"].astype(float), z["h"].astype("int64")))
        s = pd.concat(parts)
        s = s[~s.index.duplicated(keep="last")].sort_index()
        s = s.reindex(np.arange(s.index[0], s.index[-1] + 1)).ffill()
        s = s[s.index >= (pd.Timestamp("2020-10-12").value // (3600 * 10 ** 9)) + 1344]
        v, i = s.values, 6
        while i < len(v) - 6:
            if v[i] / v[i - 6] - 1 <= -0.06:
                j = i
                while j < len(v) - 6 and v[j] / v[j - 6] - 1 <= -0.06:        # the hold is renewed while the fall condition holds
                    j += 1
                end = j - 1 + 6
                tr.append(v[min(end, len(v) - 1)] / v[i] - 1 - 0.002)
                i = end + 1
            else:
                i += 1
    print(f"    #596 a large coin for 6 hours after it falls 6%+ in 6 hours: {pc(tr)} a trade after 10 bp a side, {len(tr)} trades, {np.mean(np.array(tr) > 0):.0%} gain [+0.74%, 1,683, 61%]")


def extra():
    import signal_bench as sb
    px = lambda s: _rcsv(os.path.join(sb.DATA, "pivot_x", s + ".csv"), index_col=0, parse_dates=True)  # noqa: E731
    pc = lambda v: f"{np.nanmean(v) * 100:+.2f}%"  # noqa: E731
    print("  MORE CHECKS")
    tot, ent, wins, n = 0.0, 0, 0, 0
    for c in ("BTCUSDT", "ETHUSDT", "BNBUSDT", "XRPUSDT", "ADAUSDT", "LTCUSDT", "SOLUSDT", "DOGEUSDT"):
        parts = []
        for dd_ in ("binance_1h_early", "binance_1h"):
            f = os.path.join(sb.DATA, dd_, c + ".npz")
            if os.path.exists(f):
                z = _load(f)
                parts.append(pd.Series(z["c"].astype(float), z["h"].astype("int64")))
        v = pd.concat(parts)
        v = v[~v.index.duplicated(keep="last")].sort_index()
        v = v.reindex(np.arange(v.index[0], v.index[-1] + 1)).ffill()
        fall = (v / v.shift(6) - 1 <= -0.06).astype(float)
        pos = fall.rolling(6).max().shift(1).fillna(0)               # in for the 6 hours after any hour that showed the fall
        r = v.pct_change().fillna(0)
        x = pos * r - 0.001 * pos.diff().abs().fillna(0)
        start = (pd.Timestamp("2020-10-12").value // (3600 * 10 ** 9)) + 1344
        x, pos = x[x.index >= start], pos[pos.index >= start]
        e = (pos.diff() > 0)
        trade = e.cumsum().where(pos > 0)
        pt = x.groupby(trade).sum()
        tot, ent, wins, n = tot + x.sum(), ent + int(e.sum()), wins + int((pt > 0).sum()), n + len(pt)
    print(f"    #596 again, written as the rule is defined (in for the 6 hours after every hour that showed a 6% fall in 6 hours; a hold in progress is extended):"
          f" {tot / ent * 100:+.2f}% a trade after 10 bp a side, {ent} trades, {wins / n:.0%} gain [+0.74%, 1,683, 61%]."
          f" The first plain version above ended a hold 6 hours after the first run of falling hours and ignored later ones inside the hold; that is a different rule.")
    for s in ("EWA", "EWC", "EWG", "EWU", "EWZ"):
        d = px(s)
        fl = d.high == d.low
        print(f"    {s}: days with no range (high = low): {int(fl.sum())}, of which since November 2004 (when the foreign-fund tests start) {int(fl['2004-11-01':].sum())}; last one {str(d.index[fl][-1])[:10] if fl.any() else '-'}")
    t, sp = px("TLT"), px("SPY")
    gap = sp.close.reindex(t.index).pct_change(5) - t.close.pct_change(5)
    q = gap.rolling(252).quantile(0.9)
    f = (gap > q) & q.notna()
    oo = t.open.shift(-2) / t.open.shift(-1) - 1
    print(f"    #667 bought at the next open and held to the open after (instead of close to close): TLT {pc(oo[f])} against {pc(oo[~f & q.notna()])} on other days [close to close +0.12% against +0.01%]")
    oo2 = sp.open.shift(-2) / sp.open.shift(-1) - 1
    sr = sp.close.pct_change()
    S, T = sp.close.reindex(t.index), t.close
    lag, last = [], None
    for (y, m), qq in pd.Series(np.arange(len(t)), t.index).groupby([t.index.year, t.index.month]):
        ix = qq.values
        if last is not None and len(ix) >= 12 and (y, m) != (t.index[-1].year, t.index[-1].month):
            j = ix[-5]
            if not S.iloc[j] / S.iloc[last] > T.iloc[j] / T.iloc[last]:
                lag.append(S.iloc[ix[-1]] / sp.open.reindex(t.index).iloc[ix[-4]] - 1)
        last = ix[-1]
    print(f"    #665 bought at the open of the 4th-last day (instead of the close before it) and held to the month's last close: {pc(lag)} [+1.02% from the close before]")


def rejudge(budget):
    import signal_bench as sb
    import signal_bench2 as b2
    t0 = time.time()
    print("  BATCHES 1 AND 2 USED 500 AND 1,000 BROKEN VERSIONS, NOT 2,000. The signals whose luck p was under 0.06, judged again with 2,000 (pass needs p <= 0.0255 today):")
    for m, d in ((sb, "signal_bench"), (b2, "signal_bench2")):
        for f in sorted(os.listdir(os.path.join(sb.ROOT, "out", d))):
            r = json.load(open(os.path.join(sb.ROOT, "out", d, f)))
            if "missing" in r or r["p"] >= 0.06:
                continue
            out = os.path.join(TMP, f"rejudge_{r['id']}.json")
            if not os.path.exists(out):
                if time.time() - t0 > budget:
                    print("    budget used; rerun")
                    return
                json.dump(sb.judge(m.SIGS[r["id"]](), 2000), open(out, "w"), default=float)
            n = json.load(open(out))
            print(f"    #{r['id']} {r['name']}: p {r['p']:.4f} with {r['K']} -> {n['p']:.4f} with 2,000; score {r['T']:+.2f} -> {n['T']:+.2f}")


def newly():
    import signal_bench as sb
    _, sigs = batches()
    print("  THE 8 EARLIER SIGNALS THAT PASS NOW THAT THE CUT IS TAKEN OVER ALL 650 (never second-looked): score by third and since 2022")
    for sid in (113, 212, 240, 278, 305, 340, 358, 362):
        s = sigs[sid]()
        x, b = s["run"](1.0, None)
        x, b = np.asarray(x, float), np.asarray(b, float)
        ix = pd.DatetimeIndex(pd.to_datetime(np.asarray(s["index"])))
        k = np.array_split(np.arange(len(x)), 3)
        late = ix >= "2022-01-01"
        print(f"    #{sid} {s['name']} ({s['kind']}, {str(ix[0])[:4]}-{str(ix[-1])[:4]}): " + " / ".join(f"{sb.score(s['kind'], x[i], b[i], s['ann']):+.2f}" for i in k)
              + (f"; since 2022 {sb.score(s['kind'], x[late], b[late], s['ann']):+.2f}" if late.sum() > 200 else "")
              + f"; own return {np.nanmean(x) * s['ann'] * 100:+.1f}% a year against {np.nanmean(b) * s['ann'] * 100:+.1f}% for the comparison")


def final():
    """The one consistent list: every result, batches 1-2 at 2,000 broken versions where they were judged again, one cut over all 650."""
    import signal_bench as sb
    import signal_bench6 as b6
    import signal_catalog as cat
    res = []
    for d in ["signal_bench"] + [f"signal_bench{i}" for i in range(2, 11)]:
        pth = os.path.join(sb.ROOT, "out", d)
        for f in sorted(os.listdir(pth)):
            r = json.load(open(os.path.join(pth, f)))
            if "missing" in r:
                continue
            rj = os.path.join(sb.ROOT, "out", "signal_audit", f"rejudge_{r['id']}.json")
            if os.path.exists(rj):
                n = json.load(open(rj))
                n["name"] = r["name"]
                r = n
            res.append(r)
    ok = sb.bh_pass([r["p"] for r in res])
    keep = sorted(r["id"] for r, o in zip(res, ok) if b6.verdict(r, o) == "KEEP")
    cutp = max(r["p"] for r, o in zip(res, ok) if o)
    print(f"  FINAL LIST: {len(res)} judged, {len(keep)} pass the rule with one cut over all of them (luck p <= {cutp:.4f})")
    print(f"    {keep}")
    print(f"    in the catalog but not passing: {sorted(set(cat.KEEP) - set(keep))}; passing but not in the catalog: {sorted(set(keep) - set(cat.KEEP))}")
    by = {r["id"]: r for r in res}
    for i in (29, 668):
        r = by[i]
        print(f"    #{i} {r['name']}: p {r['p']:.4f}, score {r['T']:+.2f}, halves {r['T_h1']:+.2f} / {r['T_h2']:+.2f}, 2x {r['T_2x']:+.2f}, own Sharpe at 2x {r['own_sh_2x']:+.2f}, active {r['n_act']}")
    return keep


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for f in ("files", "data", "compare", "recompute", "extra", "rejudge", "newly", "final"):
        ap.add_argument("--" + f, action="store_true")
    ap.add_argument("--build", default="")
    ap.add_argument("--budget", type=float, default=150)
    ap.add_argument("--only", default="")
    ap.add_argument("--margin", type=int, default=45)
    a = ap.parse_args()
    if a.files:
        files()
    if a.data:
        data()
    if a.build:
        build(a.build, a.budget, {int(x) for x in a.only.split(",") if x})
    if a.compare:
        compare(a.margin)
    if a.recompute:
        recompute()
    if a.extra:
        extra()
    if a.rejudge:
        rejudge(a.budget)
    if a.newly:
        newly()
    if a.final:
        final()
