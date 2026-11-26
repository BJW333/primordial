# SMCFibEngine as Blake brought it on 2026-11-25 (comments translated to English, code unchanged).
# Kept as the record of the two order-handling faults described in docs/STRUCTFLIP.md. Do not run this one: use structflip_v4.py.
from AlgorithmImports import *
from collections import deque
import math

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
        
        # dynamic risk engine
        self.use_dynamic_risk = self._parse_bool(self.GetParameter("UseDynamicRisk"), False)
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

        crypto_tickers = ["BTCUSD", "ETHUSD"]
        for ticker in crypto_tickers:
            symbol = self.AddCrypto(ticker, Resolution.Hour, Market.Coinbase).Symbol
            self.symbol_data[symbol] = SymbolData(self, symbol, is_crypto=True)

        self.SetWarmUp(timedelta(days=60))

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
        pass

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
    def __init__(self, algo, symbol, is_crypto=False):
        self.algo = algo
        self.symbol = symbol
        self.is_crypto = is_crypto

        self.enable_partial_tp = algo.enable_partial_tp
        self.enable_market_regime_filter = algo.enable_market_regime_filter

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

        if long_fail:
            if is_long:
                self.cancel_all_exit_orders()
                self.algo.Liquidate(self.symbol, "CHOCH - Bull Structure Failed")
                self.reset_trade_state()
            self.trend, self.zone_active = -1, False
            sl, risk_dist = current_bar.High + (atr_val * self.sl_atr), (current_bar.High + (atr_val * self.sl_atr)) - current_bar.Close
            if allow_new_trades and risk_dist > 0: self.execute_trade(-1, sl, risk_dist, current_bar.Close)

        elif short_fail:
            if is_short:
                self.cancel_all_exit_orders()
                self.algo.Liquidate(self.symbol, "CHOCH - Bear Structure Failed")
                self.reset_trade_state()
            self.trend, self.zone_active = 1, False
            sl, risk_dist = current_bar.Low - (atr_val * self.sl_atr), current_bar.Close - (current_bar.Low - (atr_val * self.sl_atr))
            if allow_new_trades and risk_dist > 0: self.execute_trade(1, sl, risk_dist, current_bar.Close)

        elif long_entry and allow_new_trades:
            sl, risk_dist = self.bull_zone_bottom - (atr_val * self.sl_atr), current_bar.Close - (self.bull_zone_bottom - (atr_val * self.sl_atr))
            if risk_dist > 0: self.execute_trade(1, sl, risk_dist, current_bar.Close)

        elif short_entry and allow_new_trades:
            sl, risk_dist = self.bear_zone_top + (atr_val * self.sl_atr), (self.bear_zone_top + (atr_val * self.sl_atr)) - current_bar.Close
            if risk_dist > 0: self.execute_trade(-1, sl, risk_dist, current_bar.Close)

    # ============================================================
    # Execution & Sizing
    # ============================================================
    def execute_trade(self, direction, sl, risk_dist, reference_price):
        equity = float(self.algo.Portfolio.TotalPortfolioValue)
        current_risk_pct = self.algo.risk_manager.get_risk() if self.algo.use_dynamic_risk else self.risk_percent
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
        self.entry_ticket = self.algo.MarketOrder(self.symbol, entry_qty)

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
        if self.entry_ticket is not None and orderEvent.OrderId == self.entry_ticket.OrderId:
            self.entry_fill_price = float(orderEvent.FillPrice)
            fill_qty = float(orderEvent.FillQuantity)

            if abs(fill_qty) <= 1e-12: return
            self.current_direction = 1 if fill_qty > 0 else -1
            self.open_qty = abs(fill_qty)

            self.cancel_all_exit_orders()
            if self.enable_partial_tp:
                self.place_partial_tp_brackets(fill_qty, self.stop_price)
            else:
                self.place_single_bracket(fill_qty, self.stop_price)
            self.entry_ticket = None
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