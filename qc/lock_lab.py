# region imports
from AlgorithmImports import *
# endregion
import numpy as np
import pandas as pd

"""
LOCK LAB -- research-only QC backtest (places no trades). Run it once and
send back the logs. Takes ~1 minute.

QUESTION 1 (lock basket): after CHIMERA locks +30% for the year, what should
the account hold until Dec 31?  Today: the 11 SPDR sector ETFs, equal weight,
bought once and held.

  Candidates (picked from research BEFORE testing):
    EW11   11 sectors equal weight, buy and hold          (today's rule)
    SPY    S&P 500, buy and hold
    CASH   T-bills (BIL; 0% before BIL exists in 2007)
    HALF   50% EW11 + 50% T-bills
    DEF3   defensive sectors XLP/XLV/XLU equal weight     (low-vol research:
           low-vol stocks fell ~50-75% as much as the market in sell-offs)
    MOM3   top 3 sectors by 12-month return, re-picked monthly
           (Faber "Relative Strength Strategies", 1928-2009: ~+4%/yr over
           the market, smaller worst drop; Moskowitz-Grinblatt industry mom.)
    MOM3F  MOM3, but a pick is held only while above its 10-month average,
           otherwise T-bills (Faber's trend filter: cut drawdowns)
    EWF    every sector above its 10-month average, equal weight, rest
           T-bills, re-checked monthly
    SPYF   SPY while above its 10-month average, else T-bills

  Test: every year 2000-2025 x every lock month Mar..Nov (lock at end of the
  month before) -> hold to Dec 31. 234 windows. 0.10% cost per switch.
  PRE-STATED RULE: a candidate replaces EW11 only if, over all windows,
    (a) average window return is higher,
    (b) average worst drop inside the window is no deeper,
    (c) the single worst window is no worse,
    and (a)+(b) also hold in BOTH halves (2000-2012, 2013-2025).
  If several pass: highest average return / average worst drop. If none: keep EW11.

QUESTION 2 (stressed sleeve fallback): GUARD holds KMLM when stressed if KMLM's
12m beats T-bills, else T-bills. KMLM only exists from Dec 2020, so test what
else could be the fallback, on a long sample, using the same stress rule on
SPY (21-day swings in top 20% of last 5 years OR SPY down over 12 months).
  Candidates: CASH, GLD, IEF, TLT, GLD+IEF 50/50, TRENDBEST (best of
  GLD/IEF/TLT by 12m if above T-bills, else T-bills), and from 2021 KMLM,
  DBMF, GUARD's rule.
  PRE-STATED RULE: replace T-bills as GUARD's fallback only if the candidate
  beats T-bills on average stressed-month return in BOTH halves
  (2006-2015, 2016-2026) AND its worst stressed month is no worse than -6%.
"""

SECT = ["XLK", "XLF", "XLV", "XLY", "XLP", "XLE", "XLI", "XLB", "XLU", "XLRE", "XLC"]
DEF = ["XLP", "XLV", "XLU"]
OTHER = ["SPY", "BIL", "GLD", "IEF", "TLT", "KMLM", "DBMF"]
COST = 0.001
STATIC = ("EW11", "SPY", "CASH", "HALF", "DEF3")
CANDS = ("EW11", "SPY", "CASH", "HALF", "DEF3", "MOM3", "MOM3F", "EWF", "SPYF")
# actual lock days in CHIMERA-REGIME-GUARD (QC logs) -- sanity check only
LOCKS = ["2017-09-19", "2019-12-17", "2020-11-30", "2021-02-04", "2024-05-15",
         "2025-09-19", "2026-04-07"]


def month_ends(idx):
    return idx[np.r_[idx.month[1:] != idx.month[:-1], True]]


def prep(px):
    px = px.sort_index().ffill(limit=5)
    idx = px.index
    r = px.pct_change(fill_method=None)
    cash_r = r["BIL"].fillna(0.0) if "BIL" in px else pd.Series(0.0, idx)
    cash = (1 + cash_r).cumprod()
    me = month_ends(idx)
    ME = px.loc[me]
    mom = ME / ME.shift(12) - 1
    above = ME > ME.rolling(10).mean()
    above = above.where(ME.rolling(10).count() == 10)
    return px, cash, me, ME, mom, above


def weights(name, d0, ME, mom, above):
    live = [s for s in SECT if s in ME and pd.notna(ME.at[d0, s])]
    if name == "EW11":
        return {s: 1 / len(live) for s in live}
    if name == "SPY":
        return {"SPY": 1.0}
    if name == "CASH":
        return {}
    if name == "HALF":
        return {s: 0.5 / len(live) for s in live}
    if name == "DEF3":
        d = [s for s in DEF if s in live]
        return {s: 1 / len(d) for s in d}
    if name in ("MOM3", "MOM3F"):
        m = mom.loc[d0, [s for s in live if pd.notna(mom.at[d0, s])]].sort_values(ascending=False)
        top = list(m.index[:3])
        if name == "MOM3":
            return {s: 1 / 3 for s in top}
        return {s: 1 / 3 for s in top if above.at[d0, s] == 1.0}
    if name == "EWF":
        ok = [s for s in live if pd.notna(above.at[d0, s])]
        return {s: 1 / len(ok) for s in ok if above.at[d0, s] == 1.0}
    if name == "SPYF":
        return {"SPY": 1.0} if above.at[d0, "SPY"] == 1.0 else {}
    raise ValueError(name)


def window(name, d_start, d_end, px, cash, me, ME, mom, above):
    """Equity path from d_start close to d_end close (start = 1.0)."""
    if name in STATIC:
        cuts = [d_start, d_end]
    else:
        cuts = [d_start] + [d for d in me if d_start < d < d_end] + [d_end]
    eq, level, prev = [], 1.0, None
    for a, b in zip(cuts[:-1], cuts[1:]):
        dd = a if a in ME.index else me[me <= a][-1]
        w = weights(name, dd, ME, mom, above)
        if prev is not None:
            keys = set(w) | set(prev)
            level *= 1 - COST * sum(abs(w.get(k, 0) - prev.get(k, 0)) for k in keys)
        seg = px.loc[a:b]
        c = cash.loc[a:b] / cash.at[a]
        path = (1 - sum(w.values())) * c
        for s, x in w.items():
            path = path + x * (seg[s] / seg[s].iloc[0]).fillna(1.0)
        vals = (level * path).iloc[(1 if eq else 0):]
        eq.extend(vals.tolist())
        level = float(level * path.iloc[-1])
        prev = w
    e = pd.Series(eq)
    return float(e.iloc[-1] - 1), float((e / e.cummax() - 1).min())


def stats(rows):
    a = np.array(rows)
    return a[:, 0].mean(), np.median(a[:, 0]), a[:, 0].min(), a[:, 1].mean(), a[:, 1].min(), (a[:, 0] < -0.05).mean()


def lab_lock(px):
    out = []
    px, cash, me, ME, mom, above = prep(px)
    res = {c: {} for c in CANDS}
    for y in range(2000, 2026):
        dec = [d for d in me if d.year == y and d.month == 12]
        if not dec:
            continue
        for m in range(3, 12):
            prior = [d for d in me if d.year == y and d.month == m - 1]
            if not prior:
                continue
            for c in CANDS:
                res[c][(y, m)] = window(c, prior[0], dec[0], px, cash, me, ME, mom, above)
    out.append("LOCK BASKET -- %d windows (2000-2025, lock months Mar-Nov), hold to Dec 31" % len(res["EW11"]))
    out.append("  basket   avg%   med%  worst%  avgDD%  worstDD%  %win<-5   | 2000-12 avg/avgDD | 2013-25 avg/avgDD")
    S = {}
    for c in CANDS:
        allr = list(res[c].values())
        h1 = [v for k, v in res[c].items() if k[0] <= 2012]
        h2 = [v for k, v in res[c].items() if k[0] >= 2013]
        S[c] = (stats(allr), stats(h1), stats(h2))
        a, h, x = S[c]
        out.append(f"  {c:<6}{a[0]*100:6.1f}{a[1]*100:7.1f}{a[2]*100:8.1f}{a[3]*100:8.1f}{a[4]*100:9.1f}{a[5]*100:8.0f}"
                   f"   | {h[0]*100:6.1f} / {h[3]*100:5.1f}     | {x[0]*100:6.1f} / {x[3]*100:5.1f}")
    b = S["EW11"]
    passed = []
    for c in CANDS:
        if c == "EW11":
            continue
        a, h, x = S[c]
        ok = (a[0] > b[0][0] and a[3] >= b[0][3] and a[2] >= b[0][2]
              and h[0] > b[1][0] and h[3] >= b[1][3] and x[0] > b[2][0] and x[3] >= b[2][3])
        if ok:
            passed.append((a[0] / abs(a[3]) if a[3] < 0 else 9e9, c))
    out.append("  PRE-STATED VERDICT: " + (f"switch to {max(passed)[1]} (passed: {', '.join(c for _, c in sorted(passed, reverse=True))})"
                                         if passed else "none passed -> keep EW11"))
    out.append("  by year (Jun lock -> Dec 31): " + "  ".join(c for c in CANDS))
    for y in range(2000, 2026):
        if (y, 6) in res["EW11"]:
            out.append(f"   {y}: " + " ".join(f"{res[c][(y, 6)][0]*100:+6.1f}" for c in CANDS))
    out.append("  ACTUAL GUARD lock days -> Dec 31 (2026: to end of data), return% / worst drop%:")
    for d in LOCKS:
        d0 = px.index[px.index.get_indexer([pd.Timestamp(d)], method="pad")[0]]
        dec = [x for x in me if x.year == d0.year and x.month == 12]
        d1 = dec[0] if dec else px.index[-1]
        out.append(f"   {d}: " + " ".join(f"{c} {window(c, d0, d1, px, cash, me, ME, mom, above)[0]*100:+.1f}/"
                                           f"{window(c, d0, d1, px, cash, me, ME, mom, above)[1]*100:.0f}" for c in CANDS))
    return out


def lab_sleeve(px):
    out = []
    px, cash, me, ME, mom, above = prep(px)
    spy = px["SPY"]
    vol = spy.pct_change().rolling(21).std()
    stressed = {}
    for d in me:
        win = vol.loc[:d].dropna().iloc[-1260:]
        if len(win) < 756 or pd.isna(mom.at[d, "SPY"]):
            continue
        rank = (win <= win.iloc[-1]).mean()
        stressed[d] = bool(rank >= 0.80 or mom.at[d, "SPY"] <= 0)
    cashm = ME.index.to_series().map(lambda d: cash.at[d])
    cash_mr = (cashm / cashm.shift(1) - 1).shift(-1)
    MR = (ME.shift(-1) / ME - 1)

    def pick(d, name):
        if name == "CASH":
            return {}
        if name in ("GLD", "IEF", "TLT", "KMLM", "DBMF"):
            return {name: 1.0} if pd.notna(ME.at[d, name]) else None
        if name == "GLD+IEF":
            return {"GLD": 0.5, "IEF": 0.5} if pd.notna(ME.at[d, "GLD"]) and pd.notna(ME.at[d, "IEF"]) else None
        if name == "TRENDBEST":
            cr = cashm.at[d] / cashm.shift(12).at[d] - 1 if pd.notna(cashm.shift(12).at[d]) else 0.0
            c = {s: mom.at[d, s] for s in ("GLD", "IEF", "TLT") if pd.notna(mom.at[d, s])}
            if len(c) < 3:
                return None
            best = max(c, key=c.get)
            return {best: 1.0} if c[best] > cr else {}
        if name == "GUARD":
            if pd.isna(mom.at[d, "KMLM"]):
                return None
            cr = cashm.at[d] / cashm.shift(12).at[d] - 1
            return {"KMLM": 1.0} if mom.at[d, "KMLM"] > cr else {}
        raise ValueError(name)

    def ret(d, w):
        return (1 - sum(w.values())) * cash_mr.at[d] + sum(x * MR.at[d, s] for s, x in w.items())

    names = ["CASH", "GLD", "IEF", "TLT", "GLD+IEF", "TRENDBEST", "KMLM", "DBMF", "GUARD"]
    sd = [d for d, v in stressed.items() if v and d >= pd.Timestamp("2005-12-01") and pd.notna(MR.loc[d]).any()
          and d < ME.index[-1]]
    out.append(f"STRESSED SLEEVE -- stress rule on SPY, {len(sd)} stressed months since 2006 "
               f"(of {sum(1 for d in stressed if d >= pd.Timestamp('2005-12-01'))})")
    out.append("  sleeve      n   avg%/mo  %up  worst%  total%   | 2006-15 avg | 2016-26 avg")
    base = None
    for nm in names:
        rows = [(d, ret(d, w)) for d in sd for w in [pick(d, nm)] if w is not None]
        if not rows:
            continue
        r = pd.Series(dict(rows))
        h1, h2 = r[r.index.year <= 2015], r[r.index.year >= 2016]
        if nm == "CASH":
            base = (h1.mean(), h2.mean())
        tag = ""
        if nm in ("GLD", "IEF", "TLT", "GLD+IEF", "TRENDBEST") and base:
            ok = h1.mean() > base[0] and h2.mean() > base[1] and r.min() >= -0.06
            tag = "  PASS" if ok else "  fail"
        out.append(f"  {nm:<10}{len(r):4d}{r.mean()*100:9.2f}{(r > 0).mean()*100:6.0f}{r.min()*100:8.1f}"
                   f"{((1 + r).prod() - 1)*100:8.1f}   | {h1.mean()*100 if len(h1) else float('nan'):8.2f}"
                   f"    | {h2.mean()*100 if len(h2) else float('nan'):8.2f}{tag}")
    out.append("  (KMLM/DBMF/GUARD rows cover 2021+ only -- compare them with each other, not with the long rows)")
    return out


class LockLab(QCAlgorithm):
    def initialize(self):
        self.set_start_date(2026, 5, 20)
        self.set_end_date(2026, 6, 1)
        self.set_cash(100000)
        self.syms = {t: self.add_equity(t, Resolution.DAILY).symbol for t in SECT + OTHER}

    def on_end_of_algorithm(self):
        try:
            self.run_lab()
        except Exception:
            import traceback
            for line in traceback.format_exc().splitlines():
                self.log("LAB ERROR: " + line)

    def run_lab(self):
        self.log("lock lab: downloading 1998-2026 prices ...")
        h = self.history(list(self.syms.values()), datetime(1998, 12, 1), datetime(2026, 6, 2),
                         Resolution.DAILY)
        self.log(f"history rows: {len(h)}")
        px = h["close"].unstack(level=0)
        px.columns = [self.symbol_name(c) for c in px.columns]
        px.index = pd.to_datetime(px.index).normalize()
        px = px.groupby(level=0).last()
        self.log(f"data {px.index[0].date()} -> {px.index[-1].date()}, first dates: " + ", ".join(
            f"{c} {px[c].first_valid_index().date()}" for c in px.columns if px[c].first_valid_index() is not None))
        for line in lab_lock(px) + lab_sleeve(px):
            self.log(line)

    def symbol_name(self, c):
        for t, s in self.syms.items():
            if s == c or str(s) == str(c) or getattr(s, "value", None) == str(c):
                return t
        return str(c).split()[0]
