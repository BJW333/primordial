from AlgorithmImports import *
from collections import deque
from datetime import timedelta
import math

# ============================================================
# SMCFibEngine v4 (2026-11-25) -- v2 changes vs the original:
#  1. Entry-fill race fixed: in a backtest a market order fills INSIDE MarketOrder(), so OnOrderEvent ran
#     before entry_ticket was assigned and the stop / targets were never placed (every crypto entry and
#     every equity entry sent while the market was open). Entry fills are now handled after the call returns.
#  2. No adding to an open position on a structure flip (the old code added a lot and left the earlier lot with no stop).
#  3. UseProfitTargets (default False): stop + structure exit only. True = the original 3R / 12R targets.
#  4. AllowEquityShorts / AllowCryptoShorts (default False). Coinbase spot cannot short.
#  5. Crypto pays a fee (CryptoFeeRate, default 0.35% a side). The default brokerage model charged 0.
#
# v3 (2026-11-25, round-3 tests) -- each has its own parameter so it can be switched off:
#  6. CryptoZoneEntries (default False): BTC/ETH take structure-flip entries only, no fib-zone pullback entries.
#  7. CryptoStructureTrail (default True): on a new break of structure in the trade's direction the crypto stop
#     moves to 2 ATR beyond the last swing low/high (never loosened).
#  8. RiskDialTarget (default 0.10, 0 = off): each NEW trade's risk is 0.5% x (target / the book's own 21-day
#     realized vol, annualized), clipped to 0.5x-1.5x. Open positions are not resized.
#  9. UseDipSleeve (default True): IVV and QQQM (stand-ins for SPY and QQQ, so the sleeve never mixes with the
#     SMC positions in SPY/QQQ) are held at DipWeight (0.30 each) for one day after a close in the bottom fifth
#     of the day's range. Read and traded 2 minutes before the close. These two are subscribed at minute resolution.
# v4 (2026-11-25, round-6 tests):
# 10. ExtraTickers (default empty = off): comma-separated extra stock/fund tickers traded with the stock rules at
#     ExtraRiskScale (default 0.5) x the normal per-trade risk. Tested set: GDX,GDXJ,SIL,XME,COPX,URA (miners).
#     Python test 2024-03..2026-11 only (2.7 years): v3 22.3%/yr, drop -11.0% -> with miners at half risk 31.2%/yr,
#     drop -14.5%. Moves with the gold and silver legs (weekly correlation 0.72); 2026 was worse with it.
#  Not in this file: interest on idle cash (about +1.5%/yr in the Python test). QC backtests pay none.
#  Python-test expectation 2021-01..2026-11, defaults (long only): ~22.6%/yr, worst drop ~-17.5%.
#  With AllowEquityShorts=true: ~23.3%/yr, worst drop ~-13%.  Not yet run on LEAN.
# ============================================================
class PercentFeeModel(FeeModel):
    def __init__(self, rate):
        super().__init__()
        self.rate = float(rate)

    def GetOrderFee(self, parameters):
        fee = float(parameters.Security.Price) * float(parameters.Order.AbsoluteQuantity) * self.rate
        return OrderFee(CashAmount(fee, "USD"))

    get_order_fee = GetOrderFee

# ============================================================
# Dynamic Risk Management Engine (Anti-Martingale)
# ============================================================
class DynamicRiskManager:
    def __init__(self, base_risk=0.005):
        self.base_risk = base_risk
        self.current_risk = base_risk
        self.state = 'MOMENTUM'  # states: 'NORMAL', 'DRAWDOWN', 'MOMENTUM'
        self.consecutive_losses = 0
        self.consecutive_wins = 0

    def get_risk(self):
        return self.current_risk

    def record_trade(self, is_win, algo):
        if is_win:
            if self.state in ['DRAWDOWN', 'MOMENTUM']:
                self.state = 'MOMENTUM'
                self.consecutive_wins += 1
                self.consecutive_losses = 0
                if self.consecutive_wins <= 3:
                    self.current_risk = self.current_risk * 1.30
            else:
                self.current_risk = self.base_risk
                self.consecutive_wins = 0
                self.consecutive_losses = 0
        else:
            if self.state == 'MOMENTUM':
                self.state = 'NORMAL'
                self.current_risk = self.base_risk
                self.consecutive_wins = 0
                self.consecutive_losses = 0
            else:
                self.state = 'DRAWDOWN'
                self.consecutive_losses += 1
                self.consecutive_wins = 0
                if self.consecutive_losses == 1:
                    self.current_risk = self.base_risk * 0.80
                elif self.consecutive_losses == 2:
                    self.current_risk = self.base_risk * 0.60
                elif self.consecutive_losses >= 3:
                    self.current_risk = self.base_risk * 0.50


# ============================================================
# Core Strategy Algorithm
# ============================================================
class SMCFibEngine(QCAlgorithm):
    def Initialize(self):
        self.SetStartDate(2015, 1, 1)
        self.SetCash(100000)

        # =========================
        # switches
        # =========================
        self.enable_market_regime_filter = self._parse_bool(self.GetParameter("EnableMarketRegimeFilter"), False)
        self.regime_mode = (self.GetParameter("MarketRegimeMode") or "Balanced").strip().title()
        self.enable_partial_tp = self._parse_bool(self.GetParameter("EnablePartialTP"), True)
        self.use_profit_targets = self._parse_bool(self.GetParameter("UseProfitTargets"), False)
        self.allow_equity_shorts = self._parse_bool(self.GetParameter("AllowEquityShorts"), False)
        self.allow_crypto_shorts = self._parse_bool(self.GetParameter("AllowCryptoShorts"), False)
        try:
            self.crypto_fee_rate = float(self.GetParameter("CryptoFeeRate") or 0.0035)
        except Exception:
            self.crypto_fee_rate = 0.0035
        
        # dynamic risk engine (off by default)
        self.use_dynamic_risk = self._parse_bool(self.GetParameter("UseDynamicRisk"), False)

        # ---- v3 switches ----
        self.crypto_zone_entries = self._parse_bool(self.GetParameter("CryptoZoneEntries"), False)
        self.crypto_structure_trail = self._parse_bool(self.GetParameter("CryptoStructureTrail"), True)
        self.use_dip_sleeve = self._parse_bool(self.GetParameter("UseDipSleeve"), True)
        self.risk_dial_target = self._parse_float(self.GetParameter("RiskDialTarget"), 0.10)
        self.dip_weight = self._parse_float(self.GetParameter("DipWeight"), 0.30)
        self.extra_risk_scale = self._parse_float(self.GetParameter("ExtraRiskScale"), 0.5)
        self.risk_mult = 1.0
        self._snap_day = None
        self._eq_hist = deque(maxlen=30)
        self.dip_symbols = []
        self.dip_state = {}
        self.risk_manager = DynamicRiskManager(base_risk=0.005)  # 0.5% base risk

        self.regime_thresholds = {
            "Conservative": 52,
            "Balanced": 42,
            "Aggressive": 34
        }
        if self.regime_mode not in self.regime_thresholds:
            self.regime_mode = "Balanced"

        self.symbol_data = {}

        equities_and_etfs = ["SPY", "QQQ", "AAPL", "GLD", "SLV"]
        for ticker in equities_and_etfs:
            symbol = self.AddEquity(ticker, Resolution.Hour).Symbol
            self.symbol_data[symbol] = SymbolData(self, symbol, is_crypto=False)

        extra = (self.GetParameter("ExtraTickers") or "").replace(" ", "").upper()
        for ticker in [t for t in extra.split(",") if t]:
            if ticker in equities_and_etfs:
                continue
            symbol = self.AddEquity(ticker, Resolution.Hour).Symbol
            self.symbol_data[symbol] = SymbolData(self, symbol, is_crypto=False, risk_scale=self.extra_risk_scale)

        crypto_tickers = ["BTCUSD", "ETHUSD"]
        for ticker in crypto_tickers:
            crypto = self.AddCrypto(ticker, Resolution.Hour, Market.Coinbase)
            crypto.SetFeeModel(PercentFeeModel(self.crypto_fee_rate))
            symbol = crypto.Symbol
            self.symbol_data[symbol] = SymbolData(self, symbol, is_crypto=True)

        if self.use_dip_sleeve:
            for ticker in ["IVV", "QQQM"]:
                sym = self.AddEquity(ticker, Resolution.Minute).Symbol
                self.dip_symbols.append(sym)
                self.dip_state[sym] = {"day": None, "hi": 0.0, "lo": 0.0, "px": 0.0}
            ref = self.dip_symbols[0]
            self.Schedule.On(self.DateRules.EveryDay(ref), self.TimeRules.BeforeMarketClose(ref, 2), self.dip_sleeve_trade)

        self.SetWarmUp(timedelta(days=60))

    def _parse_float(self, value, default):
        try:
            return float(value) if value is not None and str(value).strip() != "" else default
        except Exception:
            return default

    def _parse_bool(self, value, default=False):
        if value is None:
            return default
        value = str(value).strip().lower()
        if value in ["1", "true", "yes", "y", "on"]:
            return True
        if value in ["0", "false", "no", "n", "off"]:
            return False
        return default

    def OnData(self, data):
        # daily equity snapshot at the UTC day change -> risk dial for new trades
        d = self.UtcTime.date()
        if self._snap_day is None:
            self._snap_day = d
        elif d != self._snap_day:
            self._snap_day = d
            self._eq_hist.append(float(self.Portfolio.TotalPortfolioValue))
            self.update_risk_dial()

        # running day range of the dip-sleeve funds (minute bars)
        if self.use_dip_sleeve:
            today = self.Time.date()
            for sym in self.dip_symbols:
                if not data.Bars.ContainsKey(sym):
                    continue
                bar = data.Bars[sym]
                st = self.dip_state[sym]
                if st["day"] != today:
                    st["day"], st["hi"], st["lo"] = today, float(bar.High), float(bar.Low)
                else:
                    st["hi"] = max(st["hi"], float(bar.High))
                    st["lo"] = min(st["lo"], float(bar.Low))
                st["px"] = float(bar.Close)

    def update_risk_dial(self):
        if self.risk_dial_target <= 0:
            self.risk_mult = 1.0
            return
        if len(self._eq_hist) < 22:
            return
        a = list(self._eq_hist)[-22:]
        rets = [a[i + 1] / a[i] - 1.0 for i in range(21) if a[i] > 0]
        if len(rets) < 21:
            return
        m = sum(rets) / len(rets)
        var = sum((x - m) ** 2 for x in rets) / (len(rets) - 1)
        rv = math.sqrt(var) * math.sqrt(365.0)
        self.risk_mult = max(0.5, min(1.5, self.risk_dial_target / rv)) if rv > 0 else 1.5

    def dip_sleeve_trade(self):
        if self.IsWarmingUp or not self.use_dip_sleeve:
            return
        today = self.Time.date()
        for sym in self.dip_symbols:
            st = self.dip_state[sym]
            held = self.Portfolio[sym].Invested
            if st["day"] != today or st["hi"] <= st["lo"]:
                continue   # no data today (e.g. QQQM before Oct 2020): do nothing
            weak = (st["px"] - st["lo"]) / (st["hi"] - st["lo"]) < 0.2
            if weak and not held:
                self.SetHoldings(sym, self.dip_weight)
            elif (not weak) and held:
                self.Liquidate(sym, "dip sleeve exit")

    def OnOrderEvent(self, orderEvent):
        if orderEvent.Status != OrderStatus.Filled:
            return

        order = self.Transactions.GetOrderById(orderEvent.OrderId)
        if order is None:
            return

        symbol = order.Symbol
        if symbol not in self.symbol_data:
            return

        self.symbol_data[symbol].handle_order_event(orderEvent, order)

    def get_regime_threshold(self):
        return self.regime_thresholds.get(self.regime_mode, 42)


class SymbolData:
    def __init__(self, algo, symbol, is_crypto=False, risk_scale=1.0):
        self.algo = algo
        self.risk_scale = float(risk_scale)
        self.symbol = symbol
        self.is_crypto = is_crypto

        self.enable_partial_tp = algo.enable_partial_tp
        self.enable_market_regime_filter = algo.enable_market_regime_filter
        self.use_profit_targets = algo.use_profit_targets
        self.allow_short = algo.allow_crypto_shorts if is_crypto else algo.allow_equity_shorts
        self.entry_pending = False
        self.zone_entries_ok = (not is_crypto) or algo.crypto_zone_entries
        self.structure_trail = is_crypto and algo.crypto_structure_trail

        self.consolidator = TradeBarConsolidator(timedelta(hours=4))
        self.consolidator.DataConsolidated += self.OnDataConsolidated
        algo.SubscriptionManager.AddConsolidator(symbol, self.consolidator)

        self.atr = AverageTrueRange(14, MovingAverageType.Simple)
        algo.RegisterIndicator(symbol, self.atr, self.consolidator)

        self.window = RollingWindow[TradeBar](21)

        self.swing_len = 10
        self.fib_start = 0.60
        self.fib_end = 0.70
        self.risk_percent = 0.005
        self.rr_target = 12
        self.sl_atr = 2

        self.last_high = None
        self.last_low = None
        self.trend = 0
        self.impulse_high = None
        self.impulse_low = None
        self.zone_active = False

        self.bull_zone_top = None
        self.bull_zone_bottom = None
        self.bear_zone_bottom = None
        self.bear_zone_top = None

        self.entry_ticket = None
        self.stop_ticket = None
        self.tp_tickets = []

        self.entry_fill_price = None
        self.stop_price = None
        self.open_qty = 0.0
        self.current_direction = 0

        self.pivot_highs = deque(maxlen=8)
        self.pivot_lows = deque(maxlen=8)
        self.atr_history = deque(maxlen=30)

        self.range_score = 0.0
        self.wick_score = 0.0
        self.structure_score = 0.0
        self.vol_expansion_score = 0.0
        self.market_regime_score = 0.0

    def _round_price(self, price):
        return round(float(price), 4 if self.is_crypto else 2)

    # ============================================================
    # Market Regime Methods
    # ============================================================
    def compute_market_regime_score(self):
        bars = self.get_bars_oldest_to_newest()
        if len(bars) < max(10, self.swing_len + 2) or not self.atr.IsReady:
            return 0.0, 0.0, 0.0, 0.0, 0.0

        self.atr_history.append(float(self.atr.Current.Value))

        range_score = self.compute_range_score(bars)
        wick_score = self.compute_wick_score(bars)
        structure_score = self.compute_structure_score()
        vol_expansion_score = self.compute_volatility_expansion_score(bars)

        base_quality = (
            0.42 * structure_score +
            0.30 * vol_expansion_score +
            0.16 * (1.0 - range_score) +
            0.12 * (1.0 - wick_score)
        )

        bonus = 0.0
        if vol_expansion_score >= 0.55 and structure_score >= 0.45:
            bonus += 4.0
        if range_score >= 0.55 and vol_expansion_score >= 0.50:
            bonus += 4.0
        if structure_score >= 0.65:
            bonus += 2.0

        market_regime_score = min(100.0, max(0.0, base_quality * 100.0 + bonus))
        return range_score, wick_score, structure_score, vol_expansion_score, round(market_regime_score, 2)

    def compute_range_score(self, bars):
        n = len(bars)
        if n < 5: return 0.5
        closes = [float(b.Close) for b in bars]
        highs = [float(b.High) for b in bars]
        lows = [float(b.Low) for b in bars]
        total_abs_move = sum(abs(closes[i] - closes[i - 1]) for i in range(1, n))
        net_move = abs(closes[-1] - closes[0])
        efficiency = net_move / total_abs_move if total_abs_move > 1e-12 else 0.0
        rangeiness = 1.0 - efficiency
        price_range = max(highs) - min(lows)
        atr_val = float(self.atr.Current.Value) if self.atr.IsReady else 0.0
        expected_range = max(atr_val * math.sqrt(n), 1e-12)
        compression_ratio = price_range / expected_range
        compression_score = self.clamp01(1.0 - compression_ratio)
        return self.clamp01(0.65 * rangeiness + 0.35 * compression_score)

    def compute_wick_score(self, bars):
        if len(bars) < 5: return 0.5
        wick_scores = []
        for bar in bars:
            high, low, open_, close = float(bar.High), float(bar.Low), float(bar.Open), float(bar.Close)
            bar_range = high - low
            if bar_range <= 1e-12: continue
            upper_wick = high - max(open_, close)
            lower_wick = min(open_, close) - low
            body = abs(close - open_)
            wick_ratio = (upper_wick + lower_wick) / bar_range
            wick_to_body = (upper_wick + lower_wick) / max(body, 1e-12)
            wick_body_score = wick_to_body / (1.0 + wick_to_body)
            wick_scores.append(0.60 * self.clamp01(wick_ratio) + 0.40 * self.clamp01(wick_body_score))
        return self.clamp01(sum(wick_scores) / len(wick_scores)) if wick_scores else 0.5

    def compute_structure_score(self):
        def monotonic_score(values, direction=1):
            if len(values) < 3: return 0.5
            comparisons, good = 0, 0
            for i in range(1, len(values)):
                comparisons += 1
                if direction > 0 and values[i] > values[i - 1]: good += 1
                elif direction < 0 and values[i] < values[i - 1]: good += 1
            return good / comparisons if comparisons > 0 else 0.5

        highs, lows = list(self.pivot_highs), list(self.pivot_lows)
        hh, hl = monotonic_score(highs, 1), monotonic_score(lows, 1)
        lh, ll = monotonic_score(highs, -1), monotonic_score(lows, -1)
        return self.clamp01(max(0.5 * hh + 0.5 * hl, 0.5 * lh + 0.5 * ll))

    def compute_volatility_expansion_score(self, bars):
        if len(self.atr_history) < 8: return 0.5
        atr_vals = list(self.atr_history)
        range_vals = [float(b.High - b.Low) for b in bars[-min(len(bars), 10):]]
        short_len, long_len = min(5, len(atr_vals)), min(15, len(atr_vals))
        atr_short = sum(atr_vals[-short_len:]) / short_len
        atr_long = sum(atr_vals[-long_len:]) / long_len
        current_atr = atr_vals[-1]
        prev_atr = atr_vals[-2] if len(atr_vals) >= 2 else current_atr
        range_short = sum(range_vals[-short_len:]) / min(short_len, len(range_vals))
        range_long = sum(range_vals) / len(range_vals)

        atr_ratio_score = self.clamp01(((atr_short / max(atr_long, 1e-12)) - 1.0) * 2.0)
        accel_score = self.clamp01(((current_atr / max(prev_atr, 1e-12)) - 1.0) * 2.0)
        range_ratio_score = self.clamp01(((range_short / max(range_long, 1e-12)) - 1.0) * 2.0)
        return self.clamp01(0.40 * atr_ratio_score + 0.30 * range_ratio_score + 0.30 * accel_score)

    # ============================================================
    # Core Logic
    # ============================================================
    def OnDataConsolidated(self, sender, bar):
        self.window.Add(bar)
        if not self.window.IsReady or not self.atr.IsReady:
            return

        bars = self.get_bars_oldest_to_newest()
        if len(bars) < (self.swing_len * 2 + 1):
            return

        current_bar = self.window[0]
        prev_bar = self.window[1]
        check_bar = self.window[self.swing_len]

        is_ph, is_pl = True, True
        for i in range(self.swing_len * 2 + 1):
            if self.window[i].High > check_bar.High: is_ph = False
            if self.window[i].Low < check_bar.Low: is_pl = False

        if is_ph:
            self.last_high = check_bar.High
            self.pivot_highs.append(float(check_bar.High))
        if is_pl:
            self.last_low = check_bar.Low
            self.pivot_lows.append(float(check_bar.Low))

        bull_bos = (self.last_high is not None and self.last_low is not None and
                    (prev_bar.Close <= self.last_high) and (current_bar.Close > self.last_high))
        bear_bos = (self.last_high is not None and self.last_low is not None and
                    (prev_bar.Close >= self.last_low) and (current_bar.Close < self.last_low))

        if bull_bos:
            self.trend, self.impulse_low, self.impulse_high, self.zone_active = 1, self.last_low, current_bar.High, True
        elif bear_bos:
            self.trend, self.impulse_high, self.impulse_low, self.zone_active = -1, self.last_high, current_bar.Low, True

        if self.trend == 1 and self.zone_active and self.impulse_high is not None:
            self.impulse_high = max(self.impulse_high, current_bar.High)
        elif self.trend == -1 and self.zone_active and self.impulse_low is not None:
            self.impulse_low = min(self.impulse_low, current_bar.Low)

        if self.impulse_high is not None and self.impulse_low is not None:
            dist = self.impulse_high - self.impulse_low
            if dist > 0:
                self.bull_zone_top = self.impulse_high - (dist * self.fib_start)
                self.bull_zone_bottom = self.impulse_high - (dist * self.fib_end)
                self.bear_zone_bottom = self.impulse_low + (dist * self.fib_start)
                self.bear_zone_top = self.impulse_low + (dist * self.fib_end)

        self.range_score, self.wick_score, self.structure_score, self.vol_expansion_score, self.market_regime_score = self.compute_market_regime_score()

        if self.algo.IsWarmingUp:
            return

        allow_new_trades = True
        if self.algo.enable_market_regime_filter:
            threshold = self.algo.get_regime_threshold()
            emergence_override = (self.structure_score >= 0.45 and self.vol_expansion_score >= 0.50 and self.range_score <= 0.80)
            allow_new_trades = (self.market_regime_score >= threshold or (emergence_override and self.market_regime_score >= (threshold - 8)))

        invested = self.algo.Portfolio[self.symbol].Invested
        is_long = self.algo.Portfolio[self.symbol].IsLong
        is_short = self.algo.Portfolio[self.symbol].IsShort

        long_entry = (self.trend == 1 and self.zone_active and self.bull_zone_top is not None and self.bull_zone_bottom is not None and
                      current_bar.Low <= self.bull_zone_top and current_bar.Close > self.bull_zone_bottom and not invested)
        short_entry = (self.trend == -1 and self.zone_active and self.bear_zone_bottom is not None and self.bear_zone_top is not None and
                       current_bar.High >= self.bear_zone_bottom and current_bar.Close < self.bear_zone_top and not invested)

        long_fail = (self.trend == 1 and self.bull_zone_bottom is not None and current_bar.Close < self.bull_zone_bottom)
        short_fail = (self.trend == -1 and self.bear_zone_top is not None and current_bar.Close > self.bear_zone_top)

        atr_val = float(self.atr.Current.Value)

        # v3: structure trail (crypto) -- a new break in the trade's direction lifts the stop to 2 ATR beyond the last swing
        if self.structure_trail and self.stop_ticket is not None and self.stop_price is not None and not self.entry_pending:
            if bull_bos and is_long:
                ns = self._round_price(float(self.last_low) - atr_val * self.sl_atr)
                if ns > self.stop_price and float(current_bar.Close) > ns: self.move_stop(ns)
            elif bear_bos and is_short:
                ns = self._round_price(float(self.last_high) + atr_val * self.sl_atr)
                if ns < self.stop_price and float(current_bar.Close) < ns: self.move_stop(ns)

        if long_fail:
            flat_now = not invested
            if is_long:
                self.record_structure_exit()
                self.cancel_all_exit_orders()
                self.algo.Liquidate(self.symbol, "CHOCH - Bull Structure Failed")
                self.reset_trade_state()
                flat_now = True
            self.trend, self.zone_active = -1, False
            sl, risk_dist = current_bar.High + (atr_val * self.sl_atr), (current_bar.High + (atr_val * self.sl_atr)) - current_bar.Close
            # never add to an existing position: only trade if flat (or just flattened above)
            if allow_new_trades and risk_dist > 0 and self.allow_short and flat_now: self.execute_trade(-1, sl, risk_dist, current_bar.Close)

        elif short_fail:
            flat_now = not invested
            if is_short:
                self.record_structure_exit()
                self.cancel_all_exit_orders()
                self.algo.Liquidate(self.symbol, "CHOCH - Bear Structure Failed")
                self.reset_trade_state()
                flat_now = True
            self.trend, self.zone_active = 1, False
            sl, risk_dist = current_bar.Low - (atr_val * self.sl_atr), current_bar.Close - (current_bar.Low - (atr_val * self.sl_atr))
            if allow_new_trades and risk_dist > 0 and flat_now: self.execute_trade(1, sl, risk_dist, current_bar.Close)

        elif long_entry and allow_new_trades and self.zone_entries_ok:
            sl, risk_dist = self.bull_zone_bottom - (atr_val * self.sl_atr), current_bar.Close - (self.bull_zone_bottom - (atr_val * self.sl_atr))
            if risk_dist > 0: self.execute_trade(1, sl, risk_dist, current_bar.Close)

        elif short_entry and allow_new_trades and self.allow_short and self.zone_entries_ok:
            sl, risk_dist = self.bear_zone_top + (atr_val * self.sl_atr), (self.bear_zone_top + (atr_val * self.sl_atr)) - current_bar.Close
            if risk_dist > 0: self.execute_trade(-1, sl, risk_dist, current_bar.Close)

    # ============================================================
    # Execution & Sizing
    # ============================================================
    def execute_trade(self, direction, sl, risk_dist, reference_price):
        equity = float(self.algo.Portfolio.TotalPortfolioValue)
        current_risk_pct = self.algo.risk_manager.get_risk() if self.algo.use_dynamic_risk else self.risk_percent
        current_risk_pct *= self.algo.risk_mult * self.risk_scale   # v3 risk dial (1.0 when off) x v4 per-ticker scale
        risk_amt = equity * current_risk_pct

        raw_qty = risk_amt / max(risk_dist, 1e-12)

        # cap the size so the order never exceeds free margin / buying power
        free_margin = max(0.0, float(self.algo.Portfolio.MarginRemaining))
        if free_margin > 0:
            max_qty_from_margin = (free_margin * 0.90) / max(reference_price, 1e-12)
            raw_qty = min(raw_qty, max_qty_from_margin)

        if self.is_crypto:
            qty = round(raw_qty, 4)
        else:
            qty = int(raw_qty)

        if qty <= 0:
            return

        entry_qty = qty if direction == 1 else -qty
        self.stop_price = self._round_price(sl)
        self.entry_pending = True
        ticket = self.algo.MarketOrder(self.symbol, entry_qty)
        self.entry_ticket = ticket
        # Backtest: the order usually filled inside MarketOrder(), so its fill event came before entry_ticket was set.
        # Handle that fill here. (If the market was closed the order became market-on-open and is handled in handle_order_event.)
        if self.entry_pending and ticket is not None and ticket.Status == OrderStatus.Filled:
            self.on_entry_filled(float(ticket.AverageFillPrice), float(ticket.QuantityFilled))

    def on_entry_filled(self, fill_price, fill_qty):
        self.entry_pending = False
        self.entry_ticket = None
        if abs(fill_qty) <= 1e-12: return
        self.entry_fill_price = fill_price
        self.current_direction = 1 if fill_qty > 0 else -1
        self.open_qty = abs(fill_qty)
        self.cancel_all_exit_orders()
        if not self.use_profit_targets:
            self.place_stop_only(fill_qty, self.stop_price)
        elif self.enable_partial_tp:
            self.place_partial_tp_brackets(fill_qty, self.stop_price)
        else:
            self.place_single_bracket(fill_qty, self.stop_price)

    def place_stop_only(self, entry_qty, stop_price):
        if self.current_direction == 0 or self.entry_fill_price is None or stop_price is None: return
        self.tp_tickets = []
        self.stop_ticket = self.algo.StopMarketOrder(self.symbol, -entry_qty, self._round_price(stop_price))

    def move_stop(self, new_price):
        try:
            if self.stop_ticket.Status in [OrderStatus.Filled, OrderStatus.Canceled, OrderStatus.Invalid]:
                return
            fields = UpdateOrderFields()
            fields.StopPrice = new_price
            self.stop_ticket.Update(fields)
            self.stop_price = new_price
        except Exception as e:
            self.algo.Debug(f"stop update failed {self.symbol}: {e}")

    def record_structure_exit(self):
        # with no profit targets the only "win" is a structure exit in profit; feed it to the dynamic risk engine
        if self.algo.use_dynamic_risk:
            self.algo.risk_manager.record_trade(is_win=float(self.algo.Portfolio[self.symbol].UnrealizedProfit) > 0, algo=self.algo)

    def place_single_bracket(self, entry_qty, stop_price):
        if self.current_direction == 0 or self.entry_fill_price is None: return
        risk_dist = abs(self.entry_fill_price - stop_price)
        if risk_dist <= 1e-12: return
        
        tp_price = self.entry_fill_price + (risk_dist * self.rr_target) if self.current_direction == 1 else self.entry_fill_price - (risk_dist * self.rr_target)
        stop_price = self._round_price(stop_price)
        tp_price = self._round_price(tp_price)

        self.stop_ticket = self.algo.StopMarketOrder(self.symbol, -entry_qty, stop_price)
        ticket = self.algo.LimitOrder(self.symbol, -entry_qty, tp_price)
        
        self.tp_tickets = [{
            "ticket": ticket, "qty": abs(entry_qty), "rr": self.rr_target, "price": tp_price
        }]

    def place_partial_tp_brackets(self, entry_qty, stop_price):
        if self.current_direction == 0 or self.entry_fill_price is None: return
        risk_dist = abs(self.entry_fill_price - stop_price)
        if risk_dist <= 1e-12: return

        sign = 1 if entry_qty > 0 else -1
        total_qty = abs(entry_qty)

        tranches = self.split_quantity(total_qty)
        tp_multipliers = [3.0, 12.0]

        self.tp_tickets = []
        stop_price = self._round_price(stop_price)
        self.stop_ticket = self.algo.StopMarketOrder(self.symbol, -entry_qty, stop_price)

        for tranche_qty, rr in zip(tranches, tp_multipliers):
            if tranche_qty <= 0: continue
            tp_price = self.entry_fill_price + (risk_dist * rr) if sign > 0 else self.entry_fill_price - (risk_dist * rr)
            tp_price = self._round_price(tp_price)
            exit_tranche_qty = -tranche_qty if sign > 0 else tranche_qty
            ticket = self.algo.LimitOrder(self.symbol, exit_tranche_qty, tp_price)
            self.tp_tickets.append({
                "ticket": ticket, "qty": abs(tranche_qty), "rr": rr, "price": tp_price
            })

    def split_quantity(self, total_qty):
        if self.is_crypto:
            q1 = round(total_qty * 0.30, 4)
            q2 = round(total_qty - q1, 4)
            return [q1, q2]

        q1 = int(total_qty * 0.30)
        q2 = int(total_qty - q1)
        return [q1, q2]

    # ============================================================
    # Order Management & Win/Loss Evaluation
    # ============================================================
    def handle_order_event(self, orderEvent, order):
        # 1. entry fill
        if self.entry_pending and self.entry_ticket is not None and orderEvent.OrderId == self.entry_ticket.OrderId:
            self.on_entry_filled(float(orderEvent.FillPrice), float(orderEvent.FillQuantity))
            return

        # 2. stop hit
        if self.stop_ticket is not None and orderEvent.OrderId == self.stop_ticket.OrderId:
            if self.algo.use_dynamic_risk:
                self.algo.risk_manager.record_trade(is_win=False, algo=self.algo)
            self.cancel_all_tp_orders()
            self.reset_trade_state()
            return

        # 3. profit target hit
        for i, tp in enumerate(list(self.tp_tickets)):
            ticket = tp.get("ticket") if isinstance(tp, dict) else tp
            if ticket is not None and orderEvent.OrderId == ticket.OrderId:
                fill_qty = abs(float(orderEvent.FillQuantity))
                self.open_qty = max(0.0, self.open_qty - fill_qty)

                self.tp_tickets.pop(i)

                if len(self.tp_tickets) == 0:
                    if self.algo.use_dynamic_risk:
                        self.algo.risk_manager.record_trade(is_win=True, algo=self.algo)
                    self.cancel_stop_only()
                    self.reset_trade_state()
                else:
                    if self.open_qty > 1e-12:
                        self.replace_stop_for_remaining_position()
                    else:
                        self.cancel_stop_only()
                        self.reset_trade_state()
                return

    def replace_stop_for_remaining_position(self):
        if self.entry_fill_price is None or self.stop_price is None or self.current_direction == 0: return
        self.cancel_stop_only()
        remaining_qty = self.open_qty
        if remaining_qty <= 1e-12: return
        exit_qty = -remaining_qty if self.current_direction == 1 else remaining_qty
        stop_price = self._round_price(self.stop_price)
        self.stop_ticket = self.algo.StopMarketOrder(self.symbol, exit_qty, stop_price)

    def cancel_all_exit_orders(self):
        self.cancel_stop_only()
        self.cancel_all_tp_orders()

    def cancel_stop_only(self):
        if self.stop_ticket is not None:
            try:
                if self.stop_ticket.Status not in [OrderStatus.Filled, OrderStatus.Canceled, OrderStatus.Invalid]:
                    self.stop_ticket.Cancel("Cancel stop")
            except:
                pass
            self.stop_ticket = None

    def cancel_all_tp_orders(self):
        for tp in self.tp_tickets:
            ticket = tp.get("ticket", None) if isinstance(tp, dict) else tp
            if ticket is not None:
                try:
                    if ticket.Status not in [OrderStatus.Filled, OrderStatus.Canceled, OrderStatus.Invalid]:
                        ticket.Cancel("Cancel TP")
                except:
                    pass
        self.tp_tickets = []

    def reset_trade_state(self):
        self.entry_ticket = None
        self.entry_pending = False
        self.entry_fill_price = None
        self.stop_price = None
        self.open_qty = 0.0
        self.current_direction = 0
        self.stop_ticket = None
        self.tp_tickets = []

    def get_bars_oldest_to_newest(self):
        bars = []
        for i in range(self.window.Count - 1, -1, -1): bars.append(self.window[i])
        return bars

    def clamp01(self, x):
        return max(0.0, min(1.0, float(x)))