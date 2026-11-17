# region imports
from AlgorithmImports import *
# endregion

# =====================================================================
# DIVERSIFIER PROBE -- paste this whole cell into research.ipynb in the
# CHIMERA project (QuantConnect Research) and run it. It pulls daily closes
# for every candidate asset 2016-12 -> 2026-06 and saves them as one CSV
# in your Object Store ("diversifier_probe.csv"). Download that file
# (Object Store panel, left side bar) and send it back.
# =====================================================================

TICKERS = {
    # gold / precious metals
    "GLD": "gold", "SLV": "silver",
    # government bonds
    "TLT": "Treasuries 20y+", "IEF": "Treasuries 7-10y", "SHY": "Treasuries 1-3y",
    "TIP": "inflation-linked Treasuries",
    # trend / managed futures
    "DBMF": "managed futures (2019+)", "KMLM": "managed futures (2020+)",
    "WTMF": "managed futures (WisdomTree)", "CTA": "managed futures (2022+)",
    # market neutral / alternatives
    "BTAL": "anti-beta: long low-beta, short high-beta", "MNA": "merger arbitrage",
    "QAI": "hedge fund replication", "RPAR": "risk parity (2019+)",
    # defensive stocks / value (the classic momentum offsets)
    "USMV": "low volatility stocks", "SPLV": "low volatility S&P",
    "XLU": "utilities", "XLP": "consumer staples", "XLV": "health care",
    "VTV": "value stocks", "RPV": "deep value stocks", "QUAL": "quality stocks",
    # commodities / currencies
    "DBC": "commodities", "PDBC": "commodities (no K-1)", "UUP": "US dollar",
    "FXY": "Japanese yen", "FXF": "Swiss franc",
    # tail hedges / volatility (reference -- usually lose money)
    "TAIL": "tail-risk puts (2017+)", "SH": "short S&P 500", "SVXY": "short volatility",
    # other equity for reference
    "BIL": "T-bills (risk-free)", "SPY": "S&P 500", "EFA": "developed ex-US stocks", "EEM": "emerging markets",
    "VNQ": "real estate", "MTUM": "US momentum ETF",
}

qb = QuantBook()
syms = {}
for t in TICKERS:
    try:
        syms[qb.add_equity(t, Resolution.DAILY).symbol] = t
    except Exception as e:
        print("skip", t, e)
for c in ("BTCUSD", "ETHUSD"):
    try:
        syms[qb.add_crypto(c, Resolution.DAILY, Market.COINBASE).symbol] = c
    except Exception as e:
        print("skip", c, e)

h = qb.history(list(syms), datetime(2016, 12, 1), datetime(2026, 6, 2), Resolution.DAILY)
px = h["close"].unstack(level=0)
px.columns = [syms.get(s, str(s)) for s in px.columns]
px.index = pd.to_datetime(px.index).normalize()
px = px.groupby(level=0).last().sort_index()
print(px.shape, px.index[0], px.index[-1])
print(px.notna().sum().sort_values().to_string())
qb.object_store.save("diversifier_probe.csv", px.to_csv())
print("saved diversifier_probe.csv to the Object Store")
