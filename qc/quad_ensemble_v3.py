from AlgorithmImports import *
from datetime import datetime
import numpy as np
import pandas as pd


class QuadLogic:
    """
    Pure signal logic (no QuantConnect calls) so it can be tested outside QC.

    closes / opens: DataFrames, index = bar dates (ascending), columns = tickers,
    prices adjusted for splits and dividends. A ticker with no data yet is simply
    missing or NaN and its indicators read "not ready", as in v1.
    """

    L3 = ("TQQQ", "TECL", "SOXL", "SPXL", "LABU")
    SVIX_LIVE = pd.Timestamp(2022, 3, 30)
    UVIX_LIVE = pd.Timestamp(2022, 3, 30)
    SLEEVES = ("T10", "T11", "S2", "S3")

    def __init__(self, closes: pd.DataFrame, opens: pd.DataFrame):
        self.C = closes.sort_index()
        self.O = opens.reindex(self.C.index)
        self.dates = self.C.index
        self.n = len(self.C)
        self._rsi, self._sma = {}, {}

    # ── indicators (arrays over the whole frame) ─────────────────────────────
    def px(self, t):
        return self.C[t].values if t in self.C else np.full(self.n, np.nan)

    def rsi(self, t, n):
        """Wilder RSI as LEAN computes it (seed = mean of the first n changes); NaN until n+1 closes."""
        if (t, n) not in self._rsi:
            out = np.full(self.n, np.nan)
            if t in self.C:
                c = self.C[t].values
                idx = np.where(~np.isnan(c))[0]
                if len(idx) > n:
                    d = np.diff(c[idx])
                    g = np.where(d > 0, d, 0.0)
                    l = np.where(d < 0, -d, 0.0)
                    ag, al = g[:n].mean(), l[:n].mean()
                    out[idx[n]] = 100.0 if al == 0 else 100.0 - 100.0 / (1.0 + ag / al)
                    for m in range(n, len(d)):
                        ag = (ag * (n - 1) + g[m]) / n
                        al = (al * (n - 1) + l[m]) / n
                        out[idx[m + 1]] = 100.0 if al == 0 else 100.0 - 100.0 / (1.0 + ag / al)
            self._rsi[(t, n)] = out
        return self._rsi[(t, n)]

    def sma(self, t, n):
        if (t, n) not in self._sma:
            self._sma[(t, n)] = (self.C[t].rolling(n).mean().values if t in self.C
                                 else np.full(self.n, np.nan))
        return self._sma[(t, n)]

    # ── the four sleeves: {ticker: share of the sleeve} at bar i ─────────────
    def t10(self, i):
        r = lambda t: self.rsi(t, 10)[i]
        g = lambda t, d: d if np.isnan(r(t)) else r(t)
        core = ["VTV", "VOX", "TECL", "XLP", "TQQQ", "XLY", "FAS", "SPY", "SOXL", "SPXL", "XLK"]
        if any(np.isnan(r(t)) for t in core):
            return {}
        if (g("QQQE", 0) > 79 or g("VTV", 0) > 79 or g("VOX", 0) > 79 or g("TECL", 0) > 79
                or g("VOOG", 0) > 79 or g("VOOV", 0) > 79 or g("XLP", 0) > 75 or g("TQQQ", 0) > 79
                or g("XLY", 0) > 80 or g("FAS", 0) > 80 or g("SPY", 0) > 80):
            return {"UVXY": 1.0}
        if g("TQQQ", 50) < 30: return {"TECL": 1.0}
        if g("SOXL", 50) < 30: return {"SOXL": 1.0}
        if g("SPXL", 50) < 30: return {"SPXL": 1.0}
        if not np.isnan(r("LABU")) and r("LABU") < 25: return {"LABU": 1.0}
        vs = "SVIX" if self.dates[i] >= self.SVIX_LIVE else "SVXY"
        if np.isnan(r("KMLM")) or r("XLK") > r("KMLM"):
            return {"TECL": 1 / 3, "SOXL": 1 / 3, vs: 1 / 3}
        return {"SQQQ": 0.5, "TLT": 0.5}

    def _bear_leg(self, i, r10, r20, rsh, tq, tqs, feaver):
        if feaver:
            q = self.px("QQQ")
            q60 = (q[i] / q[i - 60] - 1) * 100 if i >= 60 and not np.isnan(q[i - 60]) else 0.0
            if q60 < -12:
                return "QLD" if r10("BND") > r10("QQQ") else "BTAL"
        elif r20("TLT") > r20("PSQ"):
            return "QQQ"
        if tq > tqs:
            if r10("PSQ") < 35: return "PSQ"
            if r20("AGG") > rsh: return "TQQQ"
            return "PSQ"
        return "PSQ" if r10("IEF") > r20("PSQ") else "SQQQ"

    def t11(self, i):
        r10 = lambda t: self.rsi(t, 10)[i]
        r20 = lambda t: self.rsi(t, 20)[i]
        rsh = self.rsi("SH", 60)[i]
        sp, tq = self.px("SPY")[i], self.px("TQQQ")[i]
        sps, tqs = self.sma("SPY", 200)[i], self.sma("TQQQ", 20)[i]
        need = ([r10(t) for t in ["SPY", "IOO", "TQQQ", "VTV", "XLF", "XLK", "PSQ", "BND", "QQQ", "IEF"]]
                + [r20(t) for t in ["TLT", "PSQ", "AGG"]] + [rsh, sps, tqs])
        if any(np.isnan(x) for x in need):
            return {}
        five = ["SPY", "IOO", "TQQQ", "VTV", "XLF"]
        if any(r10(t) > 79 for t in five):
            if any(r10(t) > 81 for t in five):
                return {"UVXY": 1.0}
            return {"UVXY": 1 / 3, "BIL": 1 / 3, "BTAL": 1 / 3}
        if r10("TQQQ") < 30: return {"TQQQ": 1.0}
        if r10("SPY") < 30: return {"SPXL": 1.0}
        if sp > sps:
            kr, ks = r10("KMLM"), self.sma("KMLM", 20)[i]
            bull = {"TECL": 1 / 3, "SOXL": 1 / 3, "TQQQ": 1 / 3}
            if np.isnan(kr) or np.isnan(ks) or r10("XLK") > kr: return bull
            if self.px("KMLM")[i] < ks: return bull
            return {"TECS": 1 / 3, "SOXS": 1 / 3, "SQQQ": 1 / 3}
        w = {}
        for s in (self._bear_leg(i, r10, r20, rsh, tq, tqs, False),
                  self._bear_leg(i, r10, r20, rsh, tq, tqs, True)):
            w[s] = w.get(s, 0.0) + 0.5
        return w

    def s2(self, i):
        tq = self.px("TQQQ")[i]
        tr, sr = self.rsi("TQQQ", 10)[i], self.rsi("SOXL", 10)[i]
        qr, br = self.rsi("SQQQ", 10)[i], self.rsi("BSV", 10)[i]
        s200, s20 = self.sma("TQQQ", 200)[i], self.sma("TQQQ", 20)[i]
        if any(np.isnan(x) for x in [tr, sr, qr, br, s200, s20]):
            return {}
        if tq > s200: return {"UVXY": 1.0} if tr > 79 else {"TQQQ": 1.0}
        if tr < 31: return {"TECL": 1.0}
        if sr < 30: return {"SOXL": 1.0}
        if tq < s20: return {"SQQQ": 1.0} if qr > br else {"BSV": 1.0}
        return {"TQQQ": 1.0}

    def s3(self, i):
        names = ["SPY", "QQQ", "SMH", "SOXL"]
        sm = [self.sma(t, 202)[i] for t in names]
        r15 = [self.rsi(t, 15)[i] for t in names]
        r8q, r8s = self.rsi("QQQ", 8)[i], self.rsi("SMH", 8)[i]
        if any(np.isnan(x) for x in sm + r15 + [r8q, r8s]):
            return {}
        bull = sum(self.px(t)[i] > s for t, s in zip(names, sm)) >= 3
        if bull:
            if any(x > 72 for x in r15):
                uv = self.px("UVIX")[i]
                ok = self.dates[i] >= self.UVIX_LIVE and not np.isnan(uv) and uv > 0
                return {"UVIX": 1.0} if ok else {"UVXY": 1.0}
            return {"TQQQ": 0.5, "SOXL": 0.5}
        if r8q < 29 or r8s < 31: return {"SOXL": 1.0}
        return {}

    def ensemble(self, i) -> dict:
        """v1's book: 25% in each sleeve, overlapping tickers summed."""
        out = {}
        for d in (self.t10(i), self.t11(i), self.s2(i), self.s3(i)):
            for s, x in d.items():
                out[s] = out.get(s, 0.0) + 0.25 * x
        return out

    # ── overlays ─────────────────────────────────────────────────────────────
    def shadow_returns(self, days: int) -> list:
        """
        Daily returns of the UNSCALED ensemble over the last `days` bars, rebuilt from
        prices. Weights decided at a close are bought at the next open: day j earns the
        overnight gap on the book from two closes back and open-to-close on yesterday's.
        """
        first = max(2, self.n - days)
        W = [self.ensemble(j) for j in range(first - 2, self.n - 1)]
        Ov = {s: self.O[s].values for s in self.O.columns}
        Cv = {s: self.C[s].values for s in self.C.columns}
        out = []
        for j in range(first, self.n):
            old, new = W[j - first], W[j - first + 1]
            r = 0.0
            for s, w in old.items():
                if s not in Ov or s not in Cv: continue        # no prices for it in this window
                o, c0 = Ov[s][j], Cv[s][j - 1]
                if not (np.isnan(o) or np.isnan(c0) or c0 <= 0): r += w * (o / c0 - 1)
            for s, w in new.items():
                if s not in Ov or s not in Cv: continue
                o, c1 = Ov[s][j], Cv[s][j]
                if not (np.isnan(o) or np.isnan(c1) or o <= 0): r += w * (c1 / o - 1)
            out.append(r)
        return out

    @staticmethod
    def drawdown(returns) -> float:
        eq = np.cumprod(1.0 + np.asarray(returns, dtype=float))
        return float(eq[-1] / max(1.0, eq.max()) - 1) if len(eq) else 0.0

    @staticmethod
    def throttle_scale(dd: float) -> float:
        return 0.25 if dd < -0.30 else (0.5 if dd < -0.15 else 1.0)

    @staticmethod
    def regime_scale(spy_close: pd.Series, month_end_today: bool) -> float:
        """
        REGIME dial, read at month-end and held for the next month: SPY 21-day volatility
        against its last 60 month-end readings. Calm (lowest fifth and SPY up over 12 months)
        1.0; stressed (highest fifth, or SPY down over 12 months) 0.35; otherwise 0.7.
        """
        c = spy_close.dropna()
        v21 = c.pct_change().rolling(21).std()
        mom = c / c.shift(252) - 1
        ym = c.index.year * 100 + c.index.month
        last = pd.Series(np.arange(len(c)), index=c.index).groupby(ym).last().values  # last bar of each month
        if not month_end_today:
            last = last[:-1]                       # the current month is not finished
        if len(last) == 0:
            return 0.7
        v = v21.values[last]; v = v[~np.isnan(v)]
        if len(v) < 24 or np.isnan(mom.values[last[-1]]):
            return 0.7
        v = v[-60:]
        pct = float((v <= v[-1]).mean())
        m = float(mom.values[last[-1]])
        if pct >= 0.80 or m < 0: return 0.35
        if pct <= 0.20 and m > 0: return 1.0
        return 0.7

    @staticmethod
    def scaled(w: dict, k: float, park) -> dict:
        """Hold k of every position; what that frees goes to `park` (or stays cash)."""
        out = {s: x * k for s, x in w.items() if x * k > 1e-9}
        left = sum(w.values()) * (1 - k)
        if park and left > 1e-9:
            out[park] = out.get(park, 0.0) + left
        return out


class Tetrad(QCAlgorithm):
    """
    TETRAD v3: four leveraged-fund timing strategies (T11 FeaverFrontrunner, T10 SimonsKMLM,
    S3 DailyRegimeRotation, S2 HolyGrail) at 25% each, run on a fixed share of the account
    with two risk dials. Signals are v1's, unchanged.

    Changes from v1:
      1. Prices are RAW for trading; indicators come from adjusted history. In v1 (adjusted
         prices, $10k) one share of UVXY "cost" $30,000 in 2020, SOXS $4M: the order rounded
         to zero shares and the sleeve sat in cash. Live it would have bought.
      2. SIZE: the share of the account run through the ensemble; the rest sits in T-bills.
      3. REGIME dial (monthly) and a drawdown throttle scale the whole book down.

    Change from v2 (for live trading): the decision is made 30 minutes BEFORE the open on
    the bars that closed the day before, instead of at the close. Same closes, same fill at
    the open. At the close a live daily bar can be missing or not yet final; by the next
    morning it is settled. A second try runs 10 minutes before the open if the data was late.
    """

    SIZE         = 0.35      # 1.0 = all of the account, as v1
    USE_REGIME   = True
    USE_THROTTLE = True
    PARK         = "BIL"     # where the unused part sits; None = cash
    LOOKBACK     = 420       # bars of history the indicators see
    SHADOW_DAYS  = 504       # the throttle measures drawdown from the high of the last 504 days

    TICKERS = [
        "TQQQ", "TECL", "SOXL", "SQQQ", "UVXY", "SVIX", "SVXY", "XLK", "KMLM", "TLT",
        "QQQE", "VTV", "VOX", "VOOG", "VOOV", "XLP", "XLY", "FAS", "SPXL", "LABU",
        "SPY", "IOO", "XLF", "TECS", "SOXS", "QQQ", "PSQ", "QLD", "BTAL", "BIL",
        "AGG", "SH", "BND", "IEF", "BSV", "SMH", "UVIX",
    ]

    def initialize(self) -> None:
        self.set_start_date(2020, 1, 1)
        self.set_end_date(2026, 12, 31)
        self.set_cash(10_000)
        self.set_brokerage_model(BrokerageName.INTERACTIVE_BROKERS_BROKERAGE, AccountType.MARGIN)
        self.set_benchmark("SPY")
        self.settings.minimum_order_margin_portfolio_percentage = 0.0
        # give every fund its last known price as soon as it is added (as CHIMERA's live file does),
        # so the first morning after a deployment can size its orders
        self.set_security_initializer(BrokerageModelSecurityInitializer(
            self.brokerage_model, FuncSecuritySeeder(self.get_last_known_prices)))

        tickers = list(self.TICKERS)
        if self.PARK and self.PARK not in tickers:
            tickers.append(self.PARK)
        self._syms = {
            t: self.add_equity(t, Resolution.DAILY,
                               data_normalization_mode=DataNormalizationMode.RAW).symbol
            for t in tickers
        }
        self._last_label = None
        self._done_for = None        # the open already decided for
        self._shadow = None          # the throttle's record of the unscaled ensemble's daily returns
        self._shadow_day = None      # last bar in that record
        self._trade_count = 0
        self._checks = 0

        spy = self._syms["SPY"]
        self.schedule.on(self.date_rules.every_day(spy), self.time_rules.before_market_open(spy, 30), self._morning)
        self.schedule.on(self.date_rules.every_day(spy), self.time_rules.before_market_open(spy, 10), self._morning)

    # ── data ─────────────────────────────────────────────────────────────────
    @staticmethod
    def _bar_dates(index) -> pd.DatetimeIndex:
        """Daily bars are stamped with their END time (16:00, or midnight in older LEAN)."""
        return (pd.DatetimeIndex(index) - pd.Timedelta(minutes=1)).normalize()

    def _frames(self, bars: int):
        """Adjusted daily opens and closes, one column per ticker, indexed by bar date."""
        hist = self.history(list(self._syms.values()), bars, Resolution.DAILY,
                            data_normalization_mode=DataNormalizationMode.ADJUSTED)
        closes, opens = {}, {}
        if hist is None or hist.empty:
            return pd.DataFrame(), pd.DataFrame()
        for t, sym in self._syms.items():
            try:
                df = hist.loc[sym]
            except KeyError:
                continue                      # not listed yet
            idx = self._bar_dates(df.index)
            closes[t] = pd.Series(df["close"].values, index=idx)
            opens[t] = pd.Series(df["open"].values, index=idx)
        C = pd.DataFrame(closes).sort_index()
        C = C[~C.index.duplicated(keep="last")]
        O = pd.DataFrame(opens).sort_index()
        O = O[~O.index.duplicated(keep="last")].reindex(C.index)
        C = C.ffill()                         # a fund with no bar on a day keeps its last close
        O = O.fillna(C)                       # (leading gaps, before a listing, stay empty)
        return C, O

    def _next_session(self, day):
        """Date of the first market open after the close of `day`."""
        hours = self.securities[self._syms["SPY"]].exchange.hours
        return hours.get_next_market_open(datetime(day.year, day.month, day.day, 16, 0), False).date()

    def _raw_price(self, sym) -> float:
        """Price for sizing an order: the security's last price, else its last raw daily close."""
        p = self.securities[sym].price
        if p > 0:
            return float(p)
        h = self.history(sym, 1, Resolution.DAILY, data_normalization_mode=DataNormalizationMode.RAW)
        if h is None or h.empty:
            return 0.0
        return float(h["close"].iloc[-1])

    # ── targets ──────────────────────────────────────────────────────────────
    def _targets(self, today):
        # the throttle's drawdown record is rebuilt from prices on the first call (so a
        # restart loses nothing) and extended by one day after that
        rebuild = self.USE_THROTTLE and self._shadow is None
        C, O = self._frames(self.LOOKBACK + (self.SHADOW_DAYS if rebuild else 0) + 3)
        if C.empty or "SPY" not in C:
            return None, None
        logic = QuadLogic(C, O)
        day = logic.dates[logic.n - 1]

        # the newest history bar must be the session just before today's open
        if self._next_session(day) != today:
            msg = f"history ends {day.date()}, not at the session before {today}: decisions would be stale"
            if not self.live_mode:
                raise Exception(msg)
            self.log("SKIPPED: " + msg)
            return None, None
        # a missed session (outage, restart) leaves a hole in the throttle's record: rebuild it
        if self.USE_THROTTLE and not rebuild and self._next_session(self._shadow_day) != day.date():
            rebuild = True
            C, O = self._frames(self.LOOKBACK + self.SHADOW_DAYS + 3)
            logic = QuadLogic(C, O)
        i = logic.n - 1
        if self._checks < 5:
            self._checks += 1
            self.log(f"[CHECK] deciding {today} on bars to {day.date()} | history rows {logic.n}"
                     f" | tickers with data {C.iloc[-1].notna().sum()}"
                     f" | SPY price {self._raw_price(self._syms['SPY']):.2f}")

        w = logic.ensemble(i)
        k = self.SIZE
        note = f"size={self.SIZE:.2f}"
        if self.USE_REGIME:
            spy = self.history(self._syms["SPY"], 1600, Resolution.DAILY,
                               data_normalization_mode=DataNormalizationMode.ADJUSTED)
            reg = 0.7
            if spy is not None and not spy.empty:
                s = spy["close"]
                if isinstance(s.index, pd.MultiIndex):
                    s = s.droplevel(0)
                s = pd.Series(s.values, index=self._bar_dates(s.index)).sort_index()
                s = s[~s.index.duplicated(keep="last")]
                reg = QuadLogic.regime_scale(s, self._next_session(day).month != day.month)
            k *= reg
            note += f" regime={reg:.2f}"
        if self.USE_THROTTLE:
            if rebuild:
                self._shadow = logic.shadow_returns(self.SHADOW_DAYS)
            else:
                self._shadow = (self._shadow + logic.shadow_returns(1))[-self.SHADOW_DAYS:]
            self._shadow_day = day
            dd = QuadLogic.drawdown(self._shadow)
            th = QuadLogic.throttle_scale(dd)
            k *= th
            note += f" throttle={th:.2f} (ensemble dd {dd * 100:.0f}%)"
        return QuadLogic.scaled(w, round(k, 4), self.PARK), (day, note)

    # ── orders (v1's mechanics: full re-set only when the target book changes) ─
    def _rebalance(self, today) -> bool:
        """True once today's decision is made (whether or not it needed orders)."""
        target, info = self._targets(today)
        if target is None:
            return False
        day, note = info
        label = tuple(sorted((t, round(w, 4)) for t, w in target.items()))
        if label == self._last_label:
            return True

        combined = {self._syms[t]: w for t, w in target.items()}
        orders = {}
        for h in list(self.portfolio.values()):
            if h.invested and h.symbol not in combined:
                orders[h.symbol] = -h.quantity
        pv = self.portfolio.total_portfolio_value
        for sym, wt in combined.items():
            price = self._raw_price(sym)
            if price <= 0:
                continue                      # no data yet (a fund on its first day)
            delta = int(pv * wt / price) - int(self.portfolio[sym].quantity)
            if delta != 0:
                orders[sym] = delta
        for sym, qty in sorted(orders.items(), key=lambda x: x[1] > 0):   # sells first, then buys
            self.market_on_open_order(sym, qty)

        self._trade_count += 1
        net = "+".join(f"{round(w * 100):.0f}%{t}" for t, w in sorted(target.items(), key=lambda x: -x[1]))
        self.log(f"[{self._trade_count:04d}] {today} on close of {day.date()} | {note} | net={net}")
        self._last_label = label
        return True

    def _morning(self) -> None:
        if self.is_warming_up:
            return
        today = self.time.date()
        if today == self._done_for:
            return                            # the first try already decided for this open
        if self._rebalance(today):
            self._done_for = today

    def on_end_of_algorithm(self) -> None:
        self.log(f"Final NAV: ${self.portfolio.total_portfolio_value:,.2f} | "
                 f"state changes: {self._trade_count}")
