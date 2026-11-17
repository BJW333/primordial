# region imports
from AlgorithmImports import *
# endregion


class DbmfAlone(QCAlgorithm):
    """
    DBMF ALONE -- buy and hold one managed-futures ETF, nothing else.
    Purpose: measure it by itself (return, Sharpe, worst drop, year by year)
    before deciding whether it belongs next to CHIMERA. Combining is done
    offline from this backtest's results JSON + CHIMERA-REGIME's.

    DBMF = iMGP DBi Managed Futures Strategy ETF (copies the big trend-following
    hedge funds: long/short futures on stocks, bonds, currencies, commodities).
    First trading day 2019-05-08, so the test starts 2019-06.
    Switch TICKER to "KMLM" (from Dec 2020) to test another managed-futures ETF.
    """

    TICKER = "DBMF"

    def initialize(self):
        self.set_start_date(2019, 6, 1)
        self.set_end_date(2026, 6, 1)          # same end as CHIMERA backtests
        self.set_cash(1_000_000)
        self.set_brokerage_model(BrokerageName.INTERACTIVE_BROKERS_BROKERAGE,
                                 AccountType.MARGIN)
        self.fund = self.add_equity(self.TICKER, Resolution.DAILY).symbol
        self.spy = self.add_equity("SPY", Resolution.DAILY).symbol
        self.set_benchmark(self.spy)
        self.cur_year, self.year_start = None, None

    def on_data(self, data):
        tpv = self.portfolio.total_portfolio_value
        if self.time.year != self.cur_year:
            if self.cur_year is not None:
                self.log(f"YEAR {self.cur_year}: {tpv / self.year_start - 1:+.1%}")
            self.cur_year, self.year_start = self.time.year, tpv
        if not self.portfolio[self.fund].invested and data.contains_key(self.fund) \
                and data[self.fund] is not None:
            self.set_holdings(self.fund, 1.0)
            self.log(f"{self.time.date()}: bought {self.TICKER}, holding to the end")

    def on_end_of_algorithm(self):
        tpv = self.portfolio.total_portfolio_value
        self.log(f"YEAR {self.cur_year} (to date): {tpv / self.year_start - 1:+.1%}")
