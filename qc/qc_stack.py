# region imports
from AlgorithmImports import *
import io
import json
# endregion


class ThreeEngineStack(QCAlgorithm):
    """
    THE STACK -- three engines in one algorithm, risk-balanced weights.
    Set any weight to 0 to switch that engine off.

      MOM_W   = 0.44  steady momentum, top 20 US stocks, monthly
      TREND_W = 0.81  two-way trend on 14 markets via ETFs (long/short), monthly
      FADE_W  = 0.96  short hyped weak-trend small/mid caps, hedged, 50% stop

    BACKTEST: fade spikes come from 'fade_spikes.csv' in the Object Store
              (scripts/export_fade_spikes.py).
    LIVE:     fully self-contained. Every trading day at 7:00 ET the algorithm
              pulls yesterday's Wikipedia page views for the fade universe,
              keeps ~130 days per ticker in the Object Store, applies the same
              spike rule (views >= 3x prior-90-day median AND the stock up
              > 2% that day, first per stock per 30 days) and appends spikes
              to 'fade_spikes_live.csv'. On its FIRST live run it backfills
              the last 30 days of spikes, so nothing has to be exported before
              launch. Only 'wiki_mapping.csv' (ticker -> Wikipedia article
              candidates) must be in the Object Store. Open shorts are
              persisted so a restart doesn't lose them.

    Step 1: TREND_W = FADE_W = 0 -> compare with Primordial momentum backtest
            (~26.6%/yr, worst ~-31%, 2017-03 -> 2026-05).
    Step 2: TREND_W on.  Step 3: FADE_W on.
    Full stack expected: ~31%/yr, swings ~24%, worst ~-23% (backtest).
    """

    MOM_W, TREND_W, FADE_W = 0.0, 0.81, 0.0        # <- switches

    # ---- momentum
    TOP, MOM_MIN_PRICE, MOM_MIN_DV = 20, 10.0, 20e6
    LOOKBACK, SKIP, MIN_BARS = 252, 22, 240
    # ---- trend (the 14 ETFs trend_ls.py was validated on; long AND short)
    TREND_TARGET = 0.30
    TREND_ETFS = ["SPY", "EFA", "EEM", "TLT", "IEF", "TIP", "GLD", "SLV",
                  "DBC", "USO", "DBA", "UUP", "FXY", "FXE"]
    # ---- fade
    FADE_SLOTS, FADE_WAIT, FADE_HOLD, FADE_STOP = 60, 21, 252, 0.50
    FADE_MIN_PRICE, FADE_MIN_DV, SP_PROXY = 5.0, 5e6, 500
    SPIKE_RATIO, SPIKE_RET, SPIKE_GAP_DAYS = 3.0, 0.02, 30
    HEDGE = {"MID": "IJH", "SMALL": "IWM"}
    KEY_SPIKES, KEY_LIVE, KEY_MAP = "fade_spikes.csv", "fade_spikes_live.csv", "wiki_mapping.csv"
    KEY_STATE, KEY_OPEN = "wiki_state.json", "fade_open.json"
    WIKI = ("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/"
            "en.wikipedia/all-access/user/{a}/daily/{s}/{e}")
    WIKI_UA = {"User-Agent": "primordial-stack/1.0 (blakejweiss@gmail.com)"}

    # ============================================================ setup
    def initialize(self):
        self.set_start_date(2017, 1, 1)
        self.set_end_date(2026, 6, 1)
        self.set_cash(1_000_000)
        self.set_brokerage_model(BrokerageName.INTERACTIVE_BROKERS_BROKERAGE,
                                 AccountType.MARGIN)
        self.settings.minimum_order_margin_portfolio_percentage = 0
        self.set_security_initializer(self._init_security)
        self.universe_settings.resolution = Resolution.DAILY
        self.universe_settings.data_normalization_mode = DataNormalizationMode.ADJUSTED

        self.spy = self.add_equity("SPY", Resolution.DAILY).symbol
        self.bil = self.add_equity("BIL", Resolution.DAILY).symbol
        self.set_benchmark(self.spy)
        self.set_warm_up(timedelta(days=5))

        # one broad universe feeds momentum (strict filter) and the fade
        # universe (looser filter); only momentum's top 20 are subscribed
        self.last_month = -1
        self.mom_targets, self.mom_pending = [], False
        self.fade_universe = {}            # ticker -> "MID" / "SMALL"
        if self.MOM_W > 0 or (self.FADE_W > 0 and self.live_mode):
            self.add_universe(self.select_coarse, self.select_fine)

        # trend
        self.trend_syms = []
        if self.TREND_W > 0:
            self.trend_syms = [self.add_equity(t, Resolution.DAILY).symbol
                               for t in self.TREND_ETFS]
            self.schedule.on(self.date_rules.month_start(self.spy, 1),
                             self.time_rules.after_market_open(self.spy, 30),
                             self.rebalance_trend)

        # fade
        self.spikes = []            # pending: dict(date, ticker, group)
        self.open_shorts = {}       # symbol -> dict(entry, date, group, slot)
        self.wiki = {}              # live state: ticker -> {article, views{date: n}, last_spike}
        if self.FADE_W > 0:
            for etf in set(self.HEDGE.values()):
                self.add_equity(etf, Resolution.DAILY)
            self._load_spikes()
            if self.live_mode:
                self._load_live_state()
                self.schedule.on(self.date_rules.every_day(self.spy),
                                 self.time_rules.at(7, 0), self.update_wiki)

    def _init_security(self, security):
        if security.type == SecurityType.EQUITY:
            security.set_leverage(6.0)          # portfolio-margin-like

    def _store(self, key):
        return self.object_store.read(key) if self.object_store.contains_key(key) else None

    def trading_days_between(self, a, b):
        """Number of exchange trading days after date a up to and incl. b."""
        if b <= a:
            return 0
        return sum(1 for d in self.trading_calendar.get_trading_days(
            datetime.combine(a, datetime.min.time()) + timedelta(days=1),
            datetime.combine(b, datetime.min.time())) if d.business_day)

    # ====================================================== engine 1: MOM
    def select_coarse(self, coarse):
        if self.time.month == self.last_month:
            return Universe.UNCHANGED
        return [c.symbol for c in coarse if c.has_fundamental_data
                and c.price >= self.FADE_MIN_PRICE and c.dollar_volume >= self.FADE_MIN_DV]

    def select_fine(self, fine):
        if self.time.month == self.last_month:
            return Universe.UNCHANGED
        self.last_month = self.time.month
        common = [f for f in fine
                  if f.security_reference.security_type == "ST00000001"
                  and f.security_reference.exchange_id in ("NYS", "NAS", "ASE")]
        if not common:
            return Universe.UNCHANGED

        # ---- fade universe (live only): non-S&P proxy = outside the top 500
        # by market cap; MID/SMALL split and 'liquid half' by dollar volume
        if self.FADE_W > 0 and self.live_mode:
            by_cap = sorted(common, key=lambda f: f.market_cap or 0, reverse=True)
            non_sp = [f for f in by_cap[self.SP_PROXY:] if f.dollar_volume > 0]
            if non_sp:
                dvs = sorted(f.dollar_volume for f in non_sp)
                med = dvs[len(dvs) // 2]
                groups = {"MID": [f for f in non_sp if f.dollar_volume >= med],
                          "SMALL": [f for f in non_sp if f.dollar_volume < med]}
                self.fade_universe = {}
                for g, lst in groups.items():
                    if not lst:
                        continue
                    gd = sorted(f.dollar_volume for f in lst)
                    gmed = gd[len(gd) // 2]
                    for f in lst:
                        if f.dollar_volume >= gmed:
                            self.fade_universe[f.symbol.value] = g

        if self.MOM_W <= 0:
            return Universe.UNCHANGED
        stocks = [f.symbol for f in common
                  if f.price >= self.MOM_MIN_PRICE and f.dollar_volume >= self.MOM_MIN_DV]
        hist = self.history(stocks, self.LOOKBACK + 1, Resolution.DAILY)
        if hist.empty or "close" not in hist:
            return Universe.UNCHANGED
        closes = hist["close"].unstack(level=0)
        scores = {}
        for sym in closes.columns:
            c = closes[sym].dropna()
            if len(c) < self.MIN_BARS:
                continue
            vol = c.pct_change().dropna().std() * np.sqrt(252)
            if vol and np.isfinite(vol) and vol > 0:
                scores[sym] = (c.iloc[-self.SKIP] / c.iloc[0] - 1.0) / vol
        if len(scores) < 100:
            return Universe.UNCHANGED
        self.mom_targets = sorted(scores, key=scores.get, reverse=True)[:self.TOP]
        self.mom_pending = True
        return self.mom_targets

    def trade_momentum(self, data):
        if not self.mom_pending:
            return
        if not all(data.contains_key(s) and data[s] is not None
                   for s in self.mom_targets):
            return
        self.mom_pending = False
        wanted = set(self.mom_targets)
        protected = set(self.open_shorts) | set(self.trend_syms) | {self.spy, self.bil}
        for kvp in self.portfolio:
            sym, h = kvp.key, kvp.value
            if (h.invested and h.type == SecurityType.EQUITY and sym not in wanted
                    and sym not in protected and sym.value not in self.HEDGE.values()):
                self.liquidate(sym)
        w = self.MOM_W / len(self.mom_targets)
        self.set_holdings([PortfolioTarget(s, w) for s in self.mom_targets])

    # ==================================================== engine 2: TREND
    def _closes(self, symbol, bars):
        """Close series for one symbol, robust to QC's index layouts
        (stocks: symbol/time; futures: expiry/symbol/time)."""
        try:
            df = self.history(symbol, bars, Resolution.DAILY)
        except Exception:
            return pd.Series(dtype=float)
        if df is None or df.empty or "close" not in df:
            return pd.Series(dtype=float)
        df = df.reset_index()
        if "time" in df:
            df = df.sort_values("time")
        return pd.Series(df["close"].values, dtype=float).dropna()

    def rebalance_trend(self):
        if self.is_warming_up:
            return
        cb = self._closes(self.bil, self.LOOKBACK + 1)
        cash12 = cb.iloc[-1] / cb.iloc[0] - 1 if len(cb) > 200 else 0.0
        n = len(self.trend_syms)
        targets, book = [], []
        for sym in self.trend_syms:
            c = self._closes(sym, self.LOOKBACK + 1)
            if len(c) < 200:
                continue
            r12 = c.iloc[-1] / c.iloc[0] - 1
            vol = c.pct_change().dropna().iloc[-63:].std() * np.sqrt(252)
            if not (vol and np.isfinite(vol) and vol > 0):
                continue
            sign = 1.0 if r12 > cash12 else -1.0
            w = min(self.TREND_TARGET / vol / n, 1.0) * sign * self.TREND_W
            targets.append(PortfolioTarget(sym, w))
            book.append(f"{sym.value}{'+' if sign > 0 else '-'}")
        if targets:
            self.set_holdings(targets)
        gross = sum(abs(pt.quantity) for pt in targets)
        self.log(f"trend {self.time.date()}: {len(targets)} markets, gross "
                 f"{gross:.2f}x | {' '.join(book)}")

    # ===================================================== engine 3: FADE
    def _load_spikes(self):
        rows = []
        for key in (self.KEY_SPIKES, self.KEY_LIVE):
            text = self._store(key)
            if text:
                df = pd.read_csv(io.StringIO(text))
                if "liquid" in df:
                    df = df[df["liquid"] == 1]
                rows.append(df[["ticker", "date", "group"]])
        if not rows:
            self.error("no spike file in the Object Store -> FADE off")
            self.FADE_W = 0.0
            return
        df = pd.concat(rows).drop_duplicates()
        df["date"] = pd.to_datetime(df["date"]).dt.date
        self.spikes = [{"date": d, "ticker": t, "group": g}
                       for t, d, g in zip(df["ticker"], df["date"], df["group"])]
        self.log(f"fade: {len(self.spikes)} spikes loaded")

    def run_fade(self, data):
        today = self.time.date()
        # 1. exits: hold limit, or close >= 1.5x entry -> liquidate now, which
        #    fills at the NEXT open ("exit the day after the trigger")
        changed = False
        for sym in list(self.open_shorts):
            info = self.open_shorts[sym]
            price = self.securities[sym].price if sym in self.securities else 0
            due = self.trading_days_between(info["date"], today) >= self.FADE_HOLD
            stop = price > 0 and info["entry"] > 0 and \
                price >= info["entry"] * (1 + self.FADE_STOP)
            if due or stop:
                self.liquidate(sym)
                del self.open_shorts[sym]
                changed = True
        # 2. entries: spikes exactly FADE_WAIT trading days old
        keep = []
        for sp in self.spikes:
            age = self.trading_days_between(sp["date"], today)
            if age > self.FADE_WAIT + 3:
                continue                                   # expired
            keep.append(sp)
            if age != self.FADE_WAIT or len(self.open_shorts) >= self.FADE_SLOTS:
                continue
            try:
                sym = self.add_equity(sp["ticker"], Resolution.DAILY).symbol
            except Exception:
                continue
            if sym in self.open_shorts:
                continue
            hedge = self.symbol(self.HEDGE[sp["group"]])
            h = self.history([sym, hedge], self.LOOKBACK + 1, Resolution.DAILY)
            if h.empty or "close" not in h:
                continue
            cl = h["close"].unstack(level=0)
            if sym not in cl or hedge not in cl:
                continue
            s, b = cl[sym].dropna(), cl[hedge].dropna()
            if len(s) < self.MIN_BARS or len(b) < self.MIN_BARS:
                continue
            if s.iloc[-1] / s.iloc[0] >= b.iloc[-1] / b.iloc[0]:
                continue                                   # trend not weak
            slot = self.FADE_W / self.FADE_SLOTS
            self.set_holdings(sym, -slot)
            self.open_shorts[sym] = {"entry": 0.0, "date": today,
                                     "group": sp["group"], "slot": slot}
            changed = True
        self.spikes = keep
        # 3. hedge = same dollars long as the open shorts, per size group
        for group, etf in self.HEDGE.items():
            w = sum(v["slot"] for v in self.open_shorts.values() if v["group"] == group)
            self.set_holdings(self.symbol(etf), w)
        if changed and self.live_mode:
            self._save_open()

    def on_order_event(self, event):
        if event.status != OrderStatus.FILLED:
            return
        info = self.open_shorts.get(event.symbol)
        if info is not None and event.fill_quantity < 0 and info["entry"] == 0.0:
            info["entry"] = float(event.fill_price)
            if self.live_mode:
                self._save_open()

    # ------------------------------------------------ fade: LIVE wiki feed
    def _load_live_state(self):
        text = self._store(self.KEY_STATE)
        self.wiki = json.loads(text) if text else {}
        text = self._store(self.KEY_OPEN)
        if text:
            for r in json.loads(text):
                try:
                    sym = self.add_equity(r["ticker"], Resolution.DAILY).symbol
                except Exception:
                    continue
                self.open_shorts[sym] = {
                    "entry": r["entry"], "group": r["group"], "slot": r["slot"],
                    "date": datetime.strptime(r["date"], "%Y-%m-%d").date()}
        self.mapping = {}
        text = self._store(self.KEY_MAP)
        if text:
            df = pd.read_csv(io.StringIO(text))
            for t, g in df.groupby("ticker"):
                self.mapping[str(t).upper()] = list(g["article"])
        self.log(f"live fade: {len(self.mapping)} wiki mappings, "
                 f"{len(self.open_shorts)} open shorts restored")

    def _save_open(self):
        rows = [{"ticker": s.value, "entry": v["entry"], "group": v["group"],
                 "slot": v["slot"], "date": v["date"].strftime("%Y-%m-%d")}
                for s, v in self.open_shorts.items()]
        self.object_store.save(self.KEY_OPEN, json.dumps(rows))

    def _fetch_views(self, article, start, end):
        url = self.WIKI.format(a=article.replace(" ", "_"),
                               s=start.strftime("%Y%m%d"), e=end.strftime("%Y%m%d"))
        try:
            js = json.loads(self.download(url, self.WIKI_UA))
        except Exception:
            return {}
        return {x["timestamp"][:8]: x["views"] for x in js.get("items", [])}

    def _is_spike(self, st, day_key):
        """views on day_key >= 3x the median of the prior 90 days."""
        hist = sorted((k, v) for k, v in st["views"].items() if k < day_key)[-90:]
        if len(hist) < 60 or day_key not in st["views"]:
            return False
        base = float(np.median([v for _, v in hist]))
        return base > 0 and st["views"][day_key] >= self.SPIKE_RATIO * base

    def _backfill(self, ticker, group, st, prev_td):
        """First live run: find spikes in the last 30 days for this ticker."""
        out = []
        try:
            sym = self.add_equity(ticker, Resolution.DAILY).symbol
            h = self.history([sym], 45, Resolution.DAILY)
            c = h["close"].unstack(level=0)[sym].dropna()
        except Exception:
            return out
        rets = c.pct_change().dropna()
        last = None
        for ts, r in rets.items():
            d = ts.date() if hasattr(ts, "date") else ts
            if (prev_td - d).days > 30 or r <= self.SPIKE_RET:
                continue
            k = d.strftime("%Y%m%d")
            if not self._is_spike(st, k):
                continue
            if last and (d - last).days < self.SPIKE_GAP_DAYS:
                continue
            last = d
            st["last_spike"] = d.strftime("%Y-%m-%d")
            out.append({"date": d, "ticker": ticker, "group": group})
        return out

    def update_wiki(self):
        """7:00 ET each trading day: pull yesterday's views, detect spikes."""
        if not self.live_mode or not self.mapping:
            return
        today = self.time.date()
        prev = today - timedelta(days=1)
        # the previous TRADING day (spikes are dated on trading days)
        tds = [d.date for d in self.trading_calendar.get_trading_days(
            datetime.combine(today - timedelta(days=10), datetime.min.time()),
            datetime.combine(prev, datetime.min.time())) if d.business_day]
        if not tds:
            return
        prev_td = tds[-1].date() if hasattr(tds[-1], "date") else tds[-1]
        key = prev_td.strftime("%Y%m%d")
        new, n_fetched = [], 0
        for ticker, group in self.fade_universe.items():
            arts = self.mapping.get(ticker)
            if not arts:
                continue
            st = self.wiki.setdefault(ticker, {"article": None, "views": {}, "last_spike": None})
            first_time = st["article"] is None
            if first_time:                                  # pick the busiest article
                best, best_sum, bestv = None, -1, {}
                for a in arts:
                    v = self._fetch_views(a, prev_td - timedelta(days=130), prev_td)
                    if sum(v.values()) > best_sum:
                        best, best_sum, bestv = a, sum(v.values()), v
                if best is None:
                    continue
                st["article"], st["views"] = best, bestv
                # BACKFILL: spikes in the last 30 days, so the first three
                # weeks of live trading already have events queued
                new += self._backfill(ticker, group, st, prev_td)
            else:
                st["views"].update(self._fetch_views(st["article"],
                                                     prev_td - timedelta(days=3), prev_td))
            n_fetched += 1
            for k in sorted(st["views"])[:-130]:            # keep ~130 days
                del st["views"][k]
            if first_time or key not in st["views"]:
                continue
            if not self._is_spike(st, key):
                continue
            if st["last_spike"] and (prev_td - datetime.strptime(
                    st["last_spike"], "%Y-%m-%d").date()).days < self.SPIKE_GAP_DAYS:
                continue
            # same-day price move > +2%
            try:
                sym = self.add_equity(ticker, Resolution.DAILY).symbol
                h = self.history([sym], 3, Resolution.DAILY)
                c = h["close"].unstack(level=0)[sym].dropna()
            except Exception:
                continue
            if len(c) < 2 or c.iloc[-1] / c.iloc[-2] - 1 <= self.SPIKE_RET:
                continue
            st["last_spike"] = prev_td.strftime("%Y-%m-%d")
            new.append({"date": prev_td, "ticker": ticker, "group": group})
        self.object_store.save(self.KEY_STATE, json.dumps(self.wiki))
        if new:
            self.spikes.extend(new)
            old = self._store(self.KEY_LIVE)
            lines = [] if not old else old.strip().splitlines()
            if not lines:
                lines = ["ticker,date,group,liquid"]
            lines += [f"{s['ticker']},{s['date']:%Y-%m-%d},{s['group']},1" for s in new]
            self.object_store.save(self.KEY_LIVE, "\n".join(lines))
        self.log(f"wiki update {prev_td}: {n_fetched} tickers, {len(new)} new spikes")

    # ============================================================= daily
    def on_data(self, data):
        if self.is_warming_up:
            return
        if self.MOM_W > 0:
            self.trade_momentum(data)
        if self.FADE_W > 0:
            self.run_fade(data)

    def on_securities_changed(self, changes):
        for sec in changes.removed_securities:
            if sec.invested and sec.symbol not in self.open_shorts:
                self.liquidate(sec.symbol)
