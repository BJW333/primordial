"""
signal_bench4.py -- BATCH 4 of the signal scorecard: 100 more signals (201-300), none a repeat of the 123
ideas in batches 1-3 or of an older test in MECHANISM_MAP.md, every one testable from data on disk or
free downloads (--fetch). Same judge as scripts/signal_bench.py; builders from batches 2 and 3.

PRE-REGISTERED 2026-11-17 (Blake: "another 100 signal ideas completely different then write a script to
test them"). Every rule, cost, window, luck test and the pass rule below was fixed before any real-data
run. No tuning after.

SCORECARD
  edge: score T = Sharpe of (signal - comparison). dial: T = Sharpe(signal) - Sharpe(fixed size).
  Luck p = share of 2,000 broken versions scoring at least as well. Broken version = positions moved in
  time, or random industries / funds / stocks / coins in place of the picks.
  NEW for pure calendar rules (210, 212, 213, 221, 289): moving a calendar rule in time can land it back
  on the same calendar days, so the luck test instead rotates the positions by a random amount inside
  every lunar month / year / 4-year term (timing_unit). Batch 3's weekday signals #130 and #147 used the
  old test, whose luck p could not go below about 1 in 7; they are re-checked as INFO in the notes.
  KEEP = all of: (1) p passes a 10% false-discovery cut across EVERY signal judged in batches 1-4
  (about 200); (2) T > 0 in both halves; (3) T > 0 at double costs; (4) edge signals: own return after
  double costs positive; (5) >= 100 active periods. A KEEP is a candidate, not a strategy.
  Costs per side: funds and the market index 1 bp (country funds 3 bp), industries 5 bp, large stocks
  5 bp ($5M-a-day stocks 10 bp), Bitcoin and Ether 5 bp (Bitcoin dials 10 bp), other coins 10 bp.
  Stock universe (EL): $50M+ median 63-day trading and unadjusted price $10+. EL5: $5M+ a day.
  Earnings dates: the approximation built in batch 2 (8-K with the largest volume jump).
  "Market" = Ken French's US market return, daily from 1926 (not holdable before index funds; used only
  for rules that do not depend on yesterday's return, because old index returns are stale).

SIGNALS (position always uses data known before the period it is held, unless stated)
 Industries: 49 US industries, 1926-2026, picked monthly, top 5 against all (luck: 5 random)
  201 same-month seasonality   highest average return in the coming calendar month over the prior 10 years.
  202 five-year losers         lowest return over months -60 to -13.
  203 calm industries          lowest 63-day volatility.
  204 low-beta industries      lowest 252-day beta to the market.
  205 boring industries        lowest best-single-day return of the past 21 days.
  206 negative co-skewness     the 5 that tend to fall hardest when the market swings most (most
        negative 252-day co-skewness); theory says they should pay more.
  207 January bounce           last year's 5 worst industries (252 days), held in January only.
 The US market: calendar, weather, breadth, macro dials
  208 fresh highs              S&P fund while it made a 252-day closing high in the prior 5 days.
  209 overstretched dial       half size while the S&P fund is 10%+ above its 200-day average. dial.
  210 new-moon fortnight       market in the half of the lunar month around the new moon.
  211 after three down days    S&P fund the day after three falls in a row.
  212 winter half              market November to April.
  213 pre-election year        market in the third year of each presidential term.
  214 January barometer        market February-December only in years when January rose.
  215 industries moving together   market in the month after the 63-day average correlation between
        industries is above its median of the prior 60 month-ends.
  216 sunny New York           market on days when New York cloud cover is below its norm for that month
        (prior 5 years). Uses the day's own weather: a forecast would be needed to trade it.
  217 magnetic storms          market, but out for the 6 trading days after a storm (Kp index 6 or more).
  218 industry-dispersion dial half size when the 21-day spread between industry returns is above its
        80th percentile of the prior 3 years. dial.
  219 breadth thrust           market for 63 days after the 10-day share of rising industries goes from
        the bottom tenth to the top tenth of its prior 3 years within 10 days. (Zweig's 40% / 61.5% levels
        are for single stocks; on industries they were on 45% of all days, counted before any return was
        looked at, so the levels were restated as percentiles.)
  220 breadth washout          market for 21 days after 60%+ of industries sit at a 63-day low.
  221 small caps in January    smallest fifth of US stocks (Ken French file) in January.
  222 yield-curve dial         half size while the 10-year yield is below the 2-year (2 days late). dial.
  223 rate-shock dial          half size when the 10-year yield is 0.5 points above 63 days ago. dial.
  224 jobless-claims dial      half size when the 4-week average of new claims is 10%+ above its low of
        the prior year (6 days late; revised series, revisions are small). dial.
  225 recession-alarm dial     half size while the as-published Sahm indicator is 0.5 or more (40 days
        late). dial.
 Funds: fear gauges, flows, relative value
  226 overnight when feared    S&P fund overnight only, on nights after the VIX closed above its 1-year
        median. Compared with all nights.
  227 buy the gap down         S&P fund from the open to the close on days it opens 0.5%+ lower.
  228 narrow-breadth dial      half size when the equal-weight S&P has trailed the S&P by 3%+ in 63 days. dial.
  229 bonds-stop-hedging dial  half size while the 63-day stock-bond correlation is positive. dial.
  230 fear of fear             S&P fund when the VVIX is above its 80th percentile of the prior year.
  231 crash-insurance dial     half size when the SKEW index is above its 80th percentile of the prior
        3 years. dial.
  232 small-cap fear premium   small-cap fund when its fear gauge is high against the VIX (ratio above
        its 1-year median).
  233 tech fear premium        Nasdaq fund, same rule with the Nasdaq fear gauge.
  234 bond fear premium        long-bond fund when the bond fear gauge is above its 80th percentile of
        the prior year.
  235 most-feared assets       monthly, the 3 of 13 funds whose own fear gauge is highest against its
        own past year.
  236 insurance-dear assets    monthly, the 3 of 13 funds whose fear gauge is highest above the fund's
        actual 21-day swings.
  237 oil panic                oil fund for 10 days after the oil fear gauge closes 25% above its 10-day
        average.
  238 heavy short selling      S&P fund when the 5-day average share of large-stock volume sold short is
        above its 1-year median.
  239 put/call panic           S&P fund for 5 days after the equity put/call ratio is above its 90th
        percentile of the prior year (2006-2019 only).
  240 steep curve -> bonds     long-bond fund when the 10-year minus 3-month gap is above its 10-year
        median (2 days late).
  241 strong auction           long-bond fund for 5 days after a 10- or 30-year auction drew more bids
        per dollar than the average of the prior 8 of its kind.
  242 month-end dollar         euro fund on the last 2 days of a month in which US stocks beat foreign
        stocks (measured 3 days before the end).
  243 gold/silver stretched    silver fund when gold is dear against silver (ratio above its 80th
        percentile of the prior 3 years).
  244 miners cheap to gold     gold-miner fund when miners are low against gold (ratio below its 20th
        percentile of the prior 3 years).
  245 five-year loser countries  monthly, the 3 of ~26 country funds with the lowest return over months
        -60 to -13.
  246 calm countries           the 3 with the lowest 63-day volatility.
  247 last month's countries   the 3 with the highest 21-day return.
  249 cold snap -> gas         natural-gas fund for 7 days after a November-March day 5C+ colder than
        the norm in New York.
  250 crowded bond shorts      7-10 year Treasury fund when fast-money net shorts in 10-year futures are
        above their 80th percentile of the prior 3 years (6 days late).
 Stocks: pickers (20 of the EL universe), events, CHIMERA add-ons
  248 high-beta on Fed days    the 20 highest-beta stocks, held on Fed-decision days and the day after.
  251 last week's losers       every 5 days, the 20 with the lowest 5-day return.
  252 last month's losers      monthly, lowest 21-day return.
  253 out of step              lowest 126-day correlation with the universe.
  254 steady volume            steadiest daily volume over 63 days.
  255 down-day resilience      best average return on the universe's 10 worst days of the past 126.
  256 boring stocks            lowest best-single-day return of the past 21 days.
  257 neglected large stocks   lowest dollar volume in the universe.
  258 issuer tender offers     $5M+ stocks whose company files to buy back shares by tender (SC TO-I):
        bought at the close of the day after, held 60 days.
  259 earnings streak          third positive earnings reaction in a row: held 40 days.
  260 earnings-dip bounce      fell 10%+ against the universe on earnings: held 20 days.
  261 Friday announcers        positive reaction to earnings released on a Friday: held 40 days.
  262 loud earnings            announcement volume 4x the prior 20-day median: held 40 days.
  263 after the lock-up        IPOs bought 131 trading days after listing (a week after insiders may
        sell), held 40 days.
  264 big-drop bounce          a 10%+ one-day fall with no earnings within 3 days: bought at the next
        close, held 5 days.
  265 filing flurry            3+ company announcements (8-K) within 5 days: held 20 days.
  266 graduation               stocks that newly reach $50M a day after 126 days below: held 60 days.
  267 CHIMERA: jump pause      step out of a pick for 3 days after it rises 8%+ in a day (a day late).
  268 CHIMERA: no lottery picks  drop the 5 picks with the biggest one-day jump in the prior 21 days.
  269 CHIMERA: no hottest picks  drop the 5 picks with the highest prior 21-day return.
 Bitcoin and Ether timing
  270 top traders vs crowd     Bitcoin when Binance's largest futures accounts are more long than all
        accounts (ratio above its 1-year median).
  271 shorts piling in         for 7 days after futures open interest rose 5%+ while price fell 5%+
        over 7 days.
  272 leverage flush           for 7 days after open interest fell 10%+ in 3 days with price down.
  273 aggressive futures buyers  when the 7-day buy/sell ratio of market orders is above its 1-year median.
  274 paid to be long          for 7 days after the 3-day average funding rate is negative.
  275 exchange-inflow dial     half size for 7 days after coins sent to exchanges are 2x the prior
        30-day average (2 days late). dial.
  276 holder growth            when funded addresses grew faster over 30 days than their 1-year median
        pace (2 days late).
  277 Bitcoin's share          when Bitcoin's share of Binance trading is higher than 28 days ago.
  278 alt-season switch        Ether while Ether/Bitcoin is above its 50-day average, else Bitcoin.
        Compared with a fixed mix.
  279 busier network           Ether or Bitcoin, whichever has the faster-growing active addresses
        (30-day against 90-day). Compared with a fixed mix.
  280 CME asset managers       Bitcoin when asset managers' net long in CME futures is higher than
        4 weeks ago (6 days late).
  281 expected over actual     when option-implied swings exceed actual swings by more than the median
        gap of the prior year. A relative of batch 1's #32, on Bitcoin.
  282 Korean volume dial       half size when Korea's share of Bitcoin trading is 2x its 90-day median. dial.
  283 alt-froth dial           half size when holders of 12 other coins pay 10%+ a year more than
        Bitcoin holders to stay long. dial.
  284 coin breadth             Bitcoin when more than half of the 100 most-traded coins are above their
        50-day average.
  285 half-price Bitcoin       when Bitcoin is 50%+ below its high.
  286 Asia leads the day       Bitcoin from 08:00 to 24:00 UTC on days the first 8 hours rose.
  287 liquidation bounce       for 4 hours after an hourly fall of 3%+.
  288 extreme-greed dial       half size while the fear-and-greed index is 75+. dial. Mirror of #122.
  289 fourth quarter           Bitcoin October to December.
 Coin pickers (monthly, 10 of the 30 most-traded coins, unless stated)
  290 low beta to Bitcoin      lowest 90-day beta.
  291 out of step with Bitcoin lowest 90-day correlation.
  292 high unit price          highest price per coin.
  293 down-day resilience      best average return on Bitcoin's 10 worst days of the past 90.
  294 weekday coins            smallest share of volume on weekends (8 weeks).
  295 beaten-down coins        furthest below their 1-year high.
  296 US-hours coins           weekly, the 3 of the 10 largest with the most volume in US hours.
  297 least speculative        weekly, the 3 of 13 large coins with the least futures against spot volume.
  298 out of Korea's spotlight the 5 with the smallest Korean share of trading (coins listed in Korea).
  299 stablecoins arriving     the 3 coins whose own network gained stablecoins fastest over 30 days.
  300 smaller coins            the 10 least-traded of the 30.

USAGE (each call is kept short; rerun to continue)
  python3.10 scripts/signal_bench4.py --smoke
  python3.10 scripts/signal_bench4.py --fetch [--budget 150]
  python3.10 scripts/signal_bench4.py --status [--only 201,202]
  python3.10 scripts/signal_bench4.py --run [--noise] [--only ...] [--budget 150] [--k 2000]
  python3.10 scripts/signal_bench4.py --report [--noise]
"""
import argparse
import contextlib
import io
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse
import zipfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "archive"))
import signal_bench as sb  # noqa: E402
import signal_bench2 as b2  # noqa: E402
import signal_bench3 as b3  # noqa: E402

ROOT, DATA, Missing, need = sb.ROOT, sb.DATA, sb.Missing, sb.need
D2, D3, D4 = (os.path.join(DATA, "signal_bench" + s) for s in "234")
TMP = "/tmp/sb4"
K_NULL = 2000
get, pool_get, avail, drop_last, ALTS = b3.get, b3.pool_get, b3.avail, b3.drop_last, b3.ALTS
FRED = ["T10Y2Y", "IC4WSA", "SAHMREALTIME", "DTB3", "DGS10"]
CTRY_DISK = ["EWA", "EWC", "EWG", "EWJ", "EWT", "EWU", "EWY", "EWZ", "FXI", "INDA"]
CTRY_NEW = ["EWH", "EWS", "EWW", "EWL", "EWP", "EWQ", "EWI", "EWD", "EWN", "EZA", "TUR", "EWM", "THD", "EIDO", "EPOL", "ECH"]
FEAR = [("SPY", "VIX"), ("QQQ", "VXN"), ("IWM", "RVX"), ("DIA", "VXD"), ("GLD", "GVZ"), ("USO", "OVX"), ("EEM", "VXEEM"),
        ("EFA", "VXEFA"), ("EWZ", "VXEWZ"), ("SLV", "VXSLV"), ("TLT", "VXTLT"), ("GDX", "VXGDX"), ("FXI", "VXFXI")]
CHAINS = {"Ethereum": ["ETH"], "BSC": ["BNB"], "Tron": ["TRX"], "Solana": ["SOL"], "Avalanche": ["AVAX"], "Polygon": ["MATIC", "POL"],
          "Arbitrum": ["ARB"], "OP Mainnet": ["OP"], "Near": ["NEAR"], "Sui": ["SUI"], "Aptos": ["APT"], "TON": ["TON"],
          "Fantom": ["FTM"], "Sonic": ["S"], "Algorand": ["ALGO"], "Cardano": ["ADA"], "Stellar": ["XLM"], "Hedera": ["HBAR"],
          "Injective": ["INJ"], "Sei": ["SEI"], "Celo": ["CELO"], "Kava": ["KAVA"], "Tezos": ["XTZ"], "EOS": ["EOS"],
          "Starknet": ["STRK"], "Harmony": ["ONE"], "Moonbeam": ["GLMR"], "Klaytn": ["KLAY"], "Osmosis": ["OSMO"], "Flow": ["FLOW"],
          "Stacks": ["STX"], "Gnosis": ["GNO"], "Metis": ["METIS"], "ZKsync Era": ["ZK"], "Polkadot": ["DOT"], "Manta": ["MANTA"],
          "Waves": ["WAVES"], "NEO": ["NEO"], "Zilliqa": ["ZIL"], "IoTeX": ["IOTX"], "Thorchain": ["RUNE"], "MultiversX": ["EGLD"],
          "Conflux": ["CFX"], "Filecoin": ["FIL"], "ICP": ["ICP"], "Scroll": ["SCR"], "Berachain": ["BERA"]}


def out_dir():
    d = os.path.join(ROOT, "out", "signal_bench4_noise" if sb.NOISE else "signal_bench4")
    os.makedirs(d, exist_ok=True)
    return d


# ------------------------------------------------------------------ downloads
def curl_json(url, t=20, ua="Mozilla/5.0", tries=3):
    for k in range(tries):
        r = subprocess.run(["curl", "-sL", "-m", str(t), "-A", ua, url], capture_output=True, text=True)
        try:
            js = json.loads(r.stdout)
            if isinstance(js, dict) and js.get("name") == "too_many_requests":
                raise ValueError
            return js
        except ValueError:
            time.sleep(1.0 + k)
    return None


def upbit_days(market, since):
    """Daily candles of one Korean market back to `since` -> rows (date, close, won traded), or None."""
    rows, to = [], ""
    for _ in range(40):
        js = curl_json(f"https://api.upbit.com/v1/candles/days?market={market}&count=200{to}")
        if not isinstance(js, list):
            return None
        rows += [(j["candle_date_time_utc"][:10], j["trade_price"], j["candle_acc_trade_price"]) for j in js]
        if len(js) < 200 or js[-1]["candle_date_time_utc"][:10] <= since:
            break
        to = "&to=" + js[-1]["candle_date_time_utc"][:19].replace(":", "%3A") + "Z"
        time.sleep(0.2)
    return sorted(set(rows))


def top30_bases():
    cp = b3.coin_panel()
    P, medq = cp["P"], cp["medq"]
    out = set()
    for a in b2.month_ends(cp["dates"]):
        ok = np.flatnonzero(np.isfinite(P[a]) & (medq[a] >= 1e6))
        if len(ok) >= 30:
            out |= {cp["syms"][j][:-4] for j in ok[np.argsort(medq[a, ok])[-30:]]}
    return sorted(out)


def fetch(budget):
    t0 = time.time()
    left = lambda: budget - (time.time() - t0)  # noqa: E731
    for d in (D4, TMP, os.path.join(D4, "upbit")):
        os.makedirs(d, exist_ok=True)
    todo = 0

    def simple(label, url, path, t=45, ua="curl/8.5.0"):
        nonlocal todo
        if not os.path.exists(path) and left() > t + 5:
            print(f"  {label}: {'ok' if get(url, path, t, ua) else 'FAILED'}", flush=True)
        todo += not os.path.exists(path)

    simple("French size portfolios", "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/Portfolios_Formed_on_ME_Daily_CSV.zip",
           os.path.join(DATA, "french", "Portfolios_Formed_on_ME_Daily_CSV.zip"), 60, "Mozilla/5.0")
    for n in ("VVIX", "SKEW"):
        simple(n, f"https://cdn.cboe.com/api/global/us_indices/daily_prices/{n}_History.csv", os.path.join(DATA, "volidx", n + ".csv"), 30)
    simple("put/call ratio", "https://cdn.cboe.com/resources/options/volume_and_call_put_ratios/equitypc.csv",
           os.path.join(D4, "equitypc.csv"), 30, "Mozilla/5.0")
    for n in FRED:
        simple("FRED " + n, f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={n}", os.path.join(DATA, "fred", n + ".csv"), 45)
    simple("CoinMetrics BTC", "https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc&metrics=AdrBalCnt&frequency=1d"
           "&page_size=10000&start_time=2015-01-01", os.path.join(D4, "cm_btc2.json"), 45)
    simple("CoinMetrics ETH", "https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=eth&metrics=AdrActCnt&frequency=1d"
           "&page_size=10000&start_time=2016-01-01", os.path.join(D4, "cm_eth.json"), 45)
    # funds from Yahoo
    miss = [s for s in ["RSP"] + CTRY_NEW if not os.path.exists(os.path.join(D4, f"yf_{s}.csv"))]
    if miss and left() > 60:
        import yfinance as yf
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            d = yf.download(miss, start="1996-01-01", interval="1d", auto_adjust=True, progress=False)
        if d is not None and len(d):
            c = d["Close"]
            for s in miss:
                col = c[s].dropna() if isinstance(c, pd.DataFrame) and s in c else pd.Series(dtype=float)
                if len(col) > 500:
                    col.rename("close").to_csv(os.path.join(D4, f"yf_{s}.csv"))
        print(f"  Yahoo funds: {sum(os.path.exists(os.path.join(D4, f'yf_{s}.csv')) for s in miss)}/{len(miss)}", flush=True)
    todo += sum(not os.path.exists(os.path.join(D4, f"yf_{s}.csv")) for s in ["RSP"] + CTRY_NEW)
    # New York weather (ERA5 reanalysis)
    p = os.path.join(D4, "nyc_weather.csv")
    if not os.path.exists(p) and left() > 60:
        parts = []
        for y in range(1940, 2027, 10):
            f = os.path.join(TMP, f"meteo_{y}.json")
            end = f"{y + 9}-12-31" if y + 9 < 2026 else "2026-11-10"
            get("https://archive-api.open-meteo.com/v1/archive?latitude=40.71&longitude=-74.01&start_date=" + f"{y}-01-01&end_date={end}"
                "&daily=cloud_cover_mean,temperature_2m_mean&timezone=America%2FNew_York", f, 60)
            if os.path.exists(f):
                js = json.load(open(f))["daily"]
                parts.append(pd.DataFrame({"date": js["time"], "cloud": js["cloud_cover_mean"], "temp": js["temperature_2m_mean"]}))
        if len(parts) == 9:
            pd.concat(parts).to_csv(p, index=False)
        print(f"  New York weather: {'ok' if os.path.exists(p) else 'FAILED'}", flush=True)
    todo += not os.path.exists(p)
    # geomagnetic index
    p = os.path.join(D4, "kp_daily.csv")
    if not os.path.exists(p) and left() > 70:
        f = os.path.join(TMP, "kp.txt")
        if get("https://kp.gfz.de/app/files/Kp_ap_since_1932.txt", f, 60, "Mozilla/5.0"):
            rows = [ln.split() for ln in open(f) if ln[:1] != "#"]
            d = pd.DataFrame({"date": [f"{r[0]}-{r[1]}-{r[2]}" for r in rows], "kp": [float(r[7]) for r in rows]})
            d[d.kp >= 0].groupby("date").kp.max().to_csv(p)
        print(f"  geomagnetic index: {'ok' if os.path.exists(p) else 'FAILED'}", flush=True)
    todo += not os.path.exists(p)
    # Treasury auctions
    p = os.path.join(D4, "auctions.csv")
    if not os.path.exists(p) and left() > 80:
        rows = []
        for typ in ("Note", "Bond"):
            f = os.path.join(TMP, f"td_{typ}.json")
            if get(f"https://www.treasurydirect.gov/TA_WS/securities/search?type={typ}&format=json", f, 60, "Mozilla/5.0"):
                for j in json.load(open(f)):
                    dte = (j.get("auctionDate") or j.get("competitiveAuctionCloseDate") or "")[:10]
                    if (j.get("originalSecurityTerm") in ("10-Year", "30-Year") and j.get("inflationProtected") == "No"
                            and j.get("floatingRate") == "No" and j.get("bidToCoverRatio") and dte):
                        rows.append((dte, j["originalSecurityTerm"], float(j["bidToCoverRatio"])))
        if len(rows) > 300:
            pd.DataFrame(sorted(set(rows)), columns=["date", "term", "btc"]).to_csv(p, index=False)
        print(f"  Treasury auctions: {len(rows)} {'-> ok' if os.path.exists(p) else 'FAILED'}", flush=True)
    todo += not os.path.exists(p)
    # CFTC financial futures: 10-year note, CME Bitcoin
    p = os.path.join(D4, "tff2.csv")
    if not os.path.exists(p) and left() > 90:
        urls = [("https://www.cftc.gov/files/dea/history/fin_fut_txt_2006_2016.zip", os.path.join(b3.TMP, "tff_hist.zip"))]
        urls += [(f"https://www.cftc.gov/files/dea/history/fut_fin_txt_{y}.zip", os.path.join(b3.TMP, f"tff_{y}.zip")) for y in range(2017, 2027)]
        if all(get(u, f, 60, "Mozilla/5.0") for u, f in urls):
            parts = []
            for _, f in urls:
                with zipfile.ZipFile(f) as zf:
                    d = pd.read_csv(zf.open(zf.namelist()[0]), low_memory=False)
                d["code"] = d["CFTC_Contract_Market_Code"].astype(str).str.strip()
                d = d[d.code.isin(("043602", "133741"))]
                parts.append(d[["code", "Market_and_Exchange_Names", "Report_Date_as_YYYY-MM-DD", "Open_Interest_All", "Asset_Mgr_Positions_Long_All",
                                "Asset_Mgr_Positions_Short_All", "Lev_Money_Positions_Long_All", "Lev_Money_Positions_Short_All"]])
            d = pd.concat(parts)
            d.columns = ["code", "name", "date", "oi", "am_l", "am_s", "lev_l", "lev_s"]
            d.drop_duplicates(["code", "date"]).sort_values(["code", "date"]).to_csv(p, index=False)
        print(f"  CFTC 10-year and Bitcoin futures: {'ok' if os.path.exists(p) else 'FAILED'}", flush=True)
    todo += not os.path.exists(p)
    # Binance futures metrics, more fields
    p = os.path.join(D4, "metrics2.csv")
    if not os.path.exists(p) and left() > 60:
        days = [str(d)[:10] for d in pd.date_range("2020-09-01", "2026-10-31")]
        jobs = [(f"https://data.binance.vision/data/futures/um/daily/metrics/BTCUSDT/BTCUSDT-metrics-{d}.zip", os.path.join(b3.TMP, "met", d + ".zip")) for d in days]
        n, d_ = pool_get(jobs, left, 16)
        if all(os.path.exists(f) or os.path.exists(f + ".none") for _, f in jobs):
            rows = []
            for d, (_, f) in zip(days, jobs):
                if os.path.exists(f):
                    try:
                        with zipfile.ZipFile(f) as zf:
                            x = pd.read_csv(zf.open(zf.namelist()[0]))
                        rows.append((d, float(x["sum_open_interest"].iloc[-1]), float(x["count_long_short_ratio"].iloc[-1]),
                                     float(x["sum_toptrader_long_short_ratio"].iloc[-1]), float(x["sum_taker_long_short_vol_ratio"].mean())))
                    except Exception:  # noqa: BLE001
                        pass
            if len(rows) > 1800:
                pd.DataFrame(rows, columns=["date", "oi", "crowd", "top", "taker"]).to_csv(p, index=False)
        print(f"  Binance futures metrics: {d_}/{n} files this pass {'-> ok' if os.path.exists(p) else '(rerun)'}", flush=True)
    todo += not os.path.exists(p)
    # futures volume, 13 coins
    p = os.path.join(D4, "perp_vol.csv")
    if not os.path.exists(p) and left() > 60:
        months = [str(m) for m in pd.period_range("2020-01", "2026-10", freq="M")]
        jobs = [(f"https://data.binance.vision/data/futures/um/monthly/klines/{s}/1d/{s}-1d-{m}.zip", os.path.join(TMP, "fkl", f"{s}-{m}.zip"))
                for s in ALTS for m in months]
        n, d_ = pool_get(jobs, left)
        if all(os.path.exists(f) or os.path.exists(f + ".none") for _, f in jobs):
            rows = []
            for (_, f), (s, m) in zip(jobs, [(s, m) for s in ALTS for m in months]):
                if os.path.exists(f):
                    try:
                        with zipfile.ZipFile(f) as zf:
                            x = pd.read_csv(zf.open(zf.namelist()[0]), header=None)
                        x = x[pd.to_numeric(x[0], errors="coerce").notna()]
                        rows += [(s, str(pd.to_datetime(int(float(a)), unit="ms"))[:10], float(q)) for a, q in zip(x[0], x[7])]
                    except zipfile.BadZipFile:
                        pass
            pd.DataFrame(rows, columns=["sym", "date", "qv"]).to_csv(p, index=False)
        print(f"  futures volume, 13 coins: {d_}/{n} files this pass {'-> ok' if os.path.exists(p) else '(rerun)'}", flush=True)
    todo += not os.path.exists(p)
    # stablecoins by network
    p = os.path.join(D4, "stables.csv")
    if not os.path.exists(p) and left() > 60:
        jobs = [(f"https://stablecoins.llama.fi/stablecoincharts/{urllib.parse.quote(c)}", os.path.join(TMP, "stab", c.replace(" ", "_") + ".json")) for c in CHAINS]
        n, d_ = pool_get(jobs, left, 6)
        if all(os.path.exists(f) or os.path.exists(f + ".none") for _, f in jobs):
            rows = []
            for c, (_, f) in zip(CHAINS, jobs):
                if os.path.exists(f):
                    try:
                        for j in json.load(open(f)):
                            v = (j.get("totalCirculatingUSD") or {}).get("peggedUSD")
                            if v is not None:
                                rows.append((c, str(pd.to_datetime(int(j["date"]), unit="s"))[:10], float(v)))
                    except ValueError:
                        pass
            pd.DataFrame(rows, columns=["chain", "date", "usd"]).to_csv(p, index=False)
        print(f"  stablecoins by network: {d_}/{n} this pass {'-> ok' if os.path.exists(p) else '(rerun)'}", flush=True)
    todo += not os.path.exists(p)
    # issuer tender offers
    p = os.path.join(D4, "tender.csv")
    if not os.path.exists(p) and left() > 80:
        d = os.path.join(DATA, "edgar_form_idx")
        rx = re.compile(r"^SC TO-I\s{2,}(.*?)\s{2,}(\d+)\s+(\d{4}-\d{2}-\d{2})\s")
        rows = []
        for f in sorted(os.listdir(d)):
            txt = subprocess.run(["grep", "-a", "-E", "^SC TO-I  ", os.path.join(d, f)], capture_output=True).stdout.decode("latin-1")
            rows += [(int(m.group(2)), m.group(3), m.group(1)) for m in map(rx.match, txt.splitlines()) if m]
        pd.DataFrame(rows, columns=["cik", "date", "name"]).to_csv(p, index=False)
        print(f"  issuer tender offers: {len(rows):,}", flush=True)
    todo += not os.path.exists(p)
    # Korea: Upbit daily candles
    p = os.path.join(D4, "upbit_markets.json")
    if not os.path.exists(p) and left() > 60:
        js = curl_json("https://api.upbit.com/v1/market/all")
        if isinstance(js, list):
            krw = {j["market"][4:] for j in js if j["market"].startswith("KRW-")}
            json.dump(["BTC"] + [b for b in top30_bases() if b in krw and b != "BTC"], open(p, "w"))
    if os.path.exists(p):
        mk = json.load(open(p))
        miss = [b for b in mk if not os.path.exists(os.path.join(D4, "upbit", b + ".csv"))]

        def one(b):
            if left() < 30:
                return 0
            rows = upbit_days("KRW-" + b, "2017-09-01" if b == "BTC" else "2020-12-01")
            if rows:
                pd.DataFrame(rows, columns=["date", "close", "krw"]).to_csv(os.path.join(D4, "upbit", b + ".csv"), index=False)
            return int(bool(rows))
        if miss:
            with ThreadPoolExecutor(3) as ex:
                got = sum(ex.map(one, miss))
            print(f"  Korean candles: {got}/{len(miss)} coins this pass", flush=True)
        todo += sum(not os.path.exists(os.path.join(D4, "upbit", b + ".csv")) for b in mk)
    else:
        todo += 1
    print("  fetch complete" if not todo else f"  {todo} item(s) still missing: rerun --fetch")


# ------------------------------------------------------------------ loaders
def vol(name):
    d = pd.read_csv(need(os.path.join(DATA, "volidx", name + ".csv"), f"{name} not downloaded (--fetch)"))
    s = pd.Series(pd.to_numeric(d.iloc[:, -1], errors="coerce").values, pd.to_datetime(d.iloc[:, 0], errors="coerce"))
    s = s[s.index.notna()].dropna()
    return s[~s.index.duplicated()].sort_index()


def px(sym):
    return pd.read_csv(need(os.path.join(DATA, "pivot_x", sym + ".csv"), f"no daily file for {sym}"), index_col=0, parse_dates=True)


def yf_close(sym):
    c = pd.read_csv(need(os.path.join(D4, f"yf_{sym}.csv"), f"{sym} not downloaded (--fetch)"), index_col=0, parse_dates=True).iloc[:, 0].dropna()
    return c[~c.index.duplicated()].sort_index()


_FR = {}


def french(zipname, which=0):
    """The `which`-th daily table (0 = value-weighted) of a Ken French zip, as fractions."""
    if (zipname, which) in _FR:
        return _FR[(zipname, which)]
    z = zipfile.ZipFile(need(os.path.join(DATA, "french", zipname), f"{zipname} not downloaded (--fetch)"))
    tables, cur, hdr, seen = [], [], None, None
    for ln in z.read(z.namelist()[0]).decode("latin-1").splitlines():
        p = [x.strip() for x in ln.split(",")]
        if len(p) > 2 and p[0].isdigit() and len(p[0]) == 8:
            if not cur:
                hdr = seen
            cur.append(p)
        else:
            if cur:
                tables.append((hdr, cur))
                cur = []
            if len(p) > 2 and p[0] == "":
                seen = p[1:]
    if cur:
        tables.append((hdr, cur))
    hdr, rows = tables[which]
    df = pd.DataFrame([[float(v) for v in r[1:len(hdr) + 1]] for r in rows], index=pd.to_datetime([r[0] for r in rows]), columns=hdr)
    _FR[(zipname, which)] = df.where(df > -99) / 100
    return _FR[(zipname, which)]


def mkt():
    f = french("F-F_Research_Data_Factors_daily_CSV.zip")
    return sb.nz((f["Mkt-RF"] + f["RF"]).dropna(), "frmkt")


def inds():
    if "inds" not in _FR:
        _FR["inds"] = sb.nz(french("49_Industry_Portfolios_daily_CSV.zip"), "frind")
    return _FR["inds"]


def spy_close():
    return px("SPY")["close"]


def weather():
    w = pd.read_csv(need(os.path.join(D4, "nyc_weather.csv"), "New York weather not downloaded (--fetch)"), index_col=0, parse_dates=True)
    out = {}
    for c in ("cloud", "temp"):
        mm = w[c].groupby([w.index.year, w.index.month]).mean().unstack()          # year x month
        norm = mm.rolling(5, min_periods=5).mean().shift(1)
        out[c] = pd.Series([norm.at[y, m] if y in norm.index else np.nan for y, m in zip(w.index.year, w.index.month)], w.index)
    return w, out["cloud"], out["temp"]


def met2():
    m = pd.read_csv(need(os.path.join(D4, "metrics2.csv"), "Binance futures metrics not parsed (--fetch)"), index_col=0, parse_dates=True)
    return m.where(m > 0)


def tff2(code):
    d = pd.read_csv(need(os.path.join(D4, "tff2.csv"), "CFTC file not parsed (--fetch)"), parse_dates=["date"], dtype={"code": str})
    d = d[d.code == code].set_index("date").sort_index()
    if len(d) < 150:
        raise Missing(f"CFTC code {code}: only {len(d)} weeks")
    return d[~d.index.duplicated()]


def cm_file(name, metric):
    js = json.load(open(need(os.path.join(D4, name), "CoinMetrics file not downloaded (--fetch)")))["data"]
    return pd.Series([float(j[metric]) if j.get(metric) not in (None, "") else np.nan for j in js], pd.to_datetime([j["time"][:10] for j in js])).dropna()


def coin_daily(sym):
    parts = []
    for d in ("binance_1h_early", "binance_1h"):
        f = os.path.join(DATA, d, sym + ".npz")
        if os.path.exists(f):
            a = np.load(f)
            parts.append(pd.DataFrame({"c": a["c"].astype(float), "qv": np.nan_to_num(a["qv"].astype(float))}, a["h"].astype(np.int64)))
    if not parts:
        raise Missing(f"no hourly file for {sym}")
    s = pd.concat(parts)
    s = s[~s.index.duplicated(keep="last")].sort_index()
    c = s.c.reindex(range(int(s.index[0]), int(s.index[-1]) + 1)).ffill()
    d = c[c.index % 24 == 23]
    d.index = pd.to_datetime((d.index // 24) * 86400, unit="s")
    q = s.qv.groupby(s.index // 24).sum()
    q.index = pd.to_datetime(q.index * 86400, unit="s")
    return d, q


def upbit(base):
    d = pd.read_csv(need(os.path.join(D4, "upbit", base + ".csv"), f"no Korean candles for {base} (--fetch)"), index_col=0, parse_dates=True)
    return d[~d.index.duplicated()].sort_index()


_CQ = {}


def coin_q():
    """Daily dollar volume of every coin in batch 3's coin panel (same columns and days)."""
    if _CQ:
        return _CQ["Q"]
    import combo_binance as cb
    cp = b3.coin_panel()
    _, load = cb.cache()
    Q = np.zeros((cp["T"], len(cp["syms"])))
    for j, s in enumerate(cp["syms"]):
        a = load(s)
        h, qv = a["h"].astype(np.int64), np.nan_to_num(a["qv"].astype(float))
        cut = np.flatnonzero(np.diff(h) > 24)
        e = cut[0] + 1 if len(cut) else len(h)
        day = h[:e] // 24 - cp["D0"]
        ok = (day >= 0) & (day < cp["T"])
        np.add.at(Q[:, j], day[ok], qv[:e][ok])
    _CQ["Q"] = Q
    return Q


# ------------------------------------------------------------------ builders
def timing_unit(sid, name, r, pos, cost, unit, ann=252, note=""):
    """A pure calendar rule. Luck test: inside every unit (lunar month, year, 4-year term) the positions are
    rotated by a random amount, so a broken version keeps the rule's shape but not its calendar days."""
    df = pd.concat([r.rename("r"), pos.rename("p").astype(float), pd.Series(np.asarray(unit), pos.index).rename("u")], axis=1).dropna()
    if len(df) < 300:
        raise Missing("too little history")
    rv, pv, u = df.r.values, df.p.values, df.u.values
    start = np.r_[0, np.flatnonzero(u[1:] != u[:-1]) + 1]
    ln = np.diff(np.r_[start, len(u)])
    uid = np.repeat(np.arange(len(start)), ln)
    within = np.arange(len(u)) - start[uid]

    def run(cm=1.0, rng=None):
        p = pv if rng is None else pv[start[uid] + (within + (rng.random(len(start)) * ln).astype(int)[uid]) % ln[uid]]
        return p * rv - cost * cm * np.abs(np.diff(p, prepend=p[:1])), pv.mean() * rv

    mode = pd.Series(pv).round(6).mode().iloc[0]
    return dict(id=sid, name=name, kind="edge", ann=ann, index=df.index, run=run, note=note, info=lambda: {},
                n_act=int((np.abs(pv - mode) > 1e-9).sum()))


def fpicker(sid, name, R, idx, blocks, cost, ann=252, note="", info=None):
    """A picker with the same number of picks every period (fast). Cost is charged on the picks that changed.
    Luck: the same number of random eligible columns."""
    if len(blocks) < 24:
        raise Missing("too few periods")
    k, nb, N = len(blocks[0][3]), len(blocks), R.shape[1]
    if any(len(b[3]) != k for b in blocks):
        return b3.tpicker(sid, name, R, idx, blocks, cost, ann=ann, note=note, info=info)
    ix = np.concatenate([np.arange(s, e) for s, e, _, _ in blocks])
    blk = np.concatenate([np.full(e - s, i) for i, (s, e, _, _) in enumerate(blocks)])
    first = np.r_[0, np.cumsum([e - s for s, e, _, _ in blocks])[:-1]]
    EM = np.zeros((nb, N), bool)
    for i, (_, _, el, _) in enumerate(blocks):
        EM[i, el] = True
    Rx = R[ix]
    with np.errstate(invalid="ignore"):
        bench = np.nan_to_num(np.nanmean(np.where(EM[blk], Rx, np.nan), 1))
    top = np.array([b[3] for b in blocks])
    rows = np.arange(len(ix))[:, None]

    def run(cm=1.0, rng=None):
        pk = top if rng is None else np.argpartition(np.where(EM, rng.random((nb, N)), 2.0), k - 1, axis=1)[:, :k]
        with np.errstate(invalid="ignore"):
            x = np.nan_to_num(np.nanmean(Rx[rows, pk[blk]], 1))
        M = np.zeros((nb, N), bool)
        M[np.arange(nb)[:, None], pk] = True
        new = np.r_[k, (M[1:] & ~M[:-1]).sum(1)]
        x[first] -= 2 * cost * cm * new / k
        return x, bench

    return dict(id=sid, name=name, kind="edge", ann=ann, index=idx[ix], run=run, note=note, info=info or (lambda: {}), n_act=len(ix))


def switch(sid, name, ra, rb, pos, cost, ann=365, note=""):
    """Hold A when pos = 1, else B. Compared with a fixed mix of the two. Luck: the switch moved in time."""
    df = pd.concat([ra.rename("a"), rb.rename("b"), pos.rename("p").astype(float)], axis=1).dropna()
    if len(df) < 300:
        raise Missing("too little overlapping history")
    av, bv, pv = df.a.values, df.b.values, df.p.values

    def run(cm=1.0, rng=None):
        p = pv if rng is None else np.roll(pv, int(rng.integers(60, len(pv) - 60)))
        return p * av + (1 - p) * bv - 2 * cost * cm * np.abs(np.diff(p, prepend=p[:1])), pv.mean() * av + (1 - pv.mean()) * bv

    return dict(id=sid, name=name, kind="edge", ann=ann, index=df.index, run=run, note=note, info=lambda: {},
                n_act=int(min((pv > 0.5).sum(), (pv < 0.5).sum())))


def held(flag, n):
    """True on a day -> 1 for that day and the next n-1 (NaN where the flag is unknown at the start)."""
    return flag.astype(float).where(flag.notna()).rolling(n, min_periods=n).max()


def above_pct(s, win, q):
    thr = s.rolling(win).quantile(q).shift(1)
    return (s > thr).where(thr.notna())


def on_days(flag, idx, late=1):
    """A daily True/False series -> the value usable on each trading day of idx, `late` trading days later."""
    return flag.astype(float).where(flag.notna()).reindex(idx).shift(late)


def dial(sid, name, r, flag_pos, note=""):
    return sb.timing(sid, name, r, 1 - 0.5 * flag_pos, 0.0001, kind="dial", info_r=sb.steady_daily(), note=note)


def top_info(names, blocks, n=6):
    return lambda: {"most picked": " ".join(pd.Series([names[j] for _, _, _, top in blocks for j in top]).value_counts().head(n).index)}


# ------------------------------------------------------------------ industries (1926-2026)
_IM = {}


def ind_month():
    """Monthly returns of the industries (rows = months)."""
    if not _IM:
        I = inds()
        _IM["M"] = np.log1p(I).groupby(I.index.to_period("M")).sum(min_count=10)
    return _IM["M"]


def ind_pick(sid, name, score_fn, first=300, only_month=None):
    I = inds()
    R, idx = I.values, I.index
    me, blocks = b2.month_ends(idx), []
    for a, e in zip(me[:-1], me[1:]):
        if a < first or (only_month and idx[a + 1].month != only_month):
            continue
        with np.errstate(all="ignore"):
            sc = np.asarray(score_fn(R, a, idx), float)
        elig = np.flatnonzero(np.isfinite(R[a]) & np.isfinite(sc))
        if len(elig) >= 30:
            blocks.append((a + 1, e + 1, elig, elig[np.argsort(sc[elig], kind="stable")[-5:]]))
    return fpicker(sid, name, R, idx, blocks, 0.0005, info=top_info(list(I.columns), blocks))


def sig_201():
    M = ind_month()
    Mv, per = M.values, M.index

    def sc(R, a, idx):
        hold = idx[a + 1].to_period("M")
        k = per.get_indexer([hold])[0]
        if k < 0:
            k = len(per)
        rows = [k - 12 * j for j in range(1, 11) if k - 12 * j >= 0]
        if len(rows) < 5:
            return np.full(R.shape[1], np.nan)
        w = Mv[rows]
        return np.where(np.isfinite(w).sum(0) >= 5, np.nanmean(w, 0), np.nan)
    return ind_pick(201, "same-month seasonality", sc)


def sig_202():
    M = ind_month()
    Mv, per = M.values, M.index

    def sc(R, a, idx):
        k = per.get_indexer([idx[a].to_period("M")])[0]                 # the month that just ended
        if k < 60:
            return np.full(R.shape[1], np.nan)
        w = Mv[k - 59:k - 11]                                            # months -60 .. -13 counted from the holding month
        return np.where(np.isfinite(w).sum(0) >= 40, -np.nansum(w, 0), np.nan)
    return ind_pick(202, "five-year losers", sc)


def sig_203():
    return ind_pick(203, "calm industries", lambda R, a, idx: -np.nanstd(R[a - 62:a + 1], 0))


def _mk_on(idx):
    if "mk" not in _IM:
        _IM["mk"] = mkt().reindex(idx).values
    return _IM["mk"]


def beta_corr(W, m):
    ok = np.isfinite(W) & np.isfinite(m)[:, None]
    n = ok.sum(0).astype(float)
    Wz, mz = np.where(ok, W, 0.0), np.where(ok, m[:, None], 0.0)
    with np.errstate(all="ignore"):
        mw, mm = Wz.sum(0) / n, mz.sum(0) / n
        cov = (Wz * mz).sum(0) / n - mw * mm
        vw, vm = (Wz ** 2).sum(0) / n - mw ** 2, (mz ** 2).sum(0) / n - mm ** 2
        return cov / vm, cov / np.sqrt(vw * vm), n


def sig_204():
    def sc(R, a, idx):
        b, _, n = beta_corr(R[a - 251:a + 1], _mk_on(idx)[a - 251:a + 1])
        return np.where(n >= 200, -b, np.nan)
    return ind_pick(204, "low-beta industries", sc)


def sig_205():
    return ind_pick(205, "boring industries", lambda R, a, idx: -np.nanmax(R[a - 20:a + 1], 0))


def sig_206():
    def sc(R, a, idx):
        W, m = R[a - 251:a + 1], _mk_on(idx)[a - 251:a + 1]
        ok = np.isfinite(W) & np.isfinite(m)[:, None]
        n = ok.sum(0).astype(float)
        mc = m - np.nanmean(m)
        Wc = np.where(ok, W - np.nanmean(W, 0), 0.0)
        cosk = (Wc * (mc ** 2)[:, None]).sum(0) / n / (np.sqrt((Wc ** 2).sum(0) / n) * np.nanmean(mc ** 2))
        return np.where(n >= 200, -cosk, np.nan)
    return ind_pick(206, "negative co-skewness", sc)


def sig_207():
    return ind_pick(207, "January bounce", lambda R, a, idx: -np.nansum(np.log1p(R[a - 251:a + 1]), 0), only_month=1)


# ------------------------------------------------------------------ the US market
def sig_208():
    c = spy_close()
    hi = c >= c.rolling(252).max()
    return sb.timing(208, "fresh highs", sb.spy(), held(hi.where(c.rolling(252).max().notna()), 5).shift(1), 0.0001)


def sig_209():
    c = spy_close()
    f = (c > 1.10 * c.rolling(200).mean()).where(c.rolling(200).mean().notna())
    return dial(209, "overstretched dial", sb.spy(), f.astype(float).shift(1))


def sig_210():
    r = mkt()
    age = (r.index - pd.Timestamp("2000-01-06 18:14")) / pd.Timedelta(days=29.530588853)
    ph = np.asarray(age % 1.0, float)
    pos = pd.Series(((ph < 0.25) | (ph >= 0.75)).astype(float), r.index)
    return timing_unit(210, "new-moon fortnight", r, pos, 0.0001, np.floor(np.asarray(age, float) + 0.5))


def sig_211():
    r = sb.spy()
    d = (r < 0).astype(float)
    return sb.timing(211, "after three down days", r, (d.shift(1) * d.shift(2) * d.shift(3)), 0.0001)


def sig_212():
    r = mkt()
    return timing_unit(212, "winter half", r, pd.Series(np.isin(r.index.month, (11, 12, 1, 2, 3, 4)).astype(float), r.index), 0.0001,
                       r.index.year)


def sig_213():
    r = mkt()
    return timing_unit(213, "pre-election year", r, pd.Series((r.index.year % 4 == 3).astype(float), r.index), 0.0001,
                       (r.index.year - 1) // 4)


def sig_214():
    r = mkt()
    jan = np.log1p(r[r.index.month == 1]).groupby(r[r.index.month == 1].index.year).sum()
    up = pd.Series(r.index.year, r.index).map(jan > 0)
    pos = pd.Series(np.where(r.index.month == 1, 0.0, up.astype(float)), r.index).where(up.notna())
    return sb.timing(214, "January barometer", r, pos, 0.0001)


def sig_215():
    I, r = inds(), mkt()
    R, idx = I.values, I.index
    me = b2.month_ends(idx)
    rho = []
    for a in me:
        if a < 63:
            rho.append(np.nan)
            continue
        W = R[a - 62:a + 1]
        W = W[:, np.isfinite(W).all(0)]
        n = W.shape[1]
        C = np.corrcoef(W.T) if n >= 20 else None
        rho.append((C.sum() - n) / (n * (n - 1)) if C is not None else np.nan)
    rho = pd.Series(rho, idx[me])
    f = (rho > rho.rolling(60).median().shift(1)).where(rho.rolling(60).median().shift(1).notna()).astype(float)
    pos = pd.Series(np.nan, idx)
    for a, e, v in zip(me[:-1], me[1:], f.values[:-1]):
        pos.iloc[a + 1:e + 1] = v
    return sb.timing(215, "industries moving together", r, pos, 0.0001)


def sig_216():
    r = mkt()
    w, ncloud, _ = weather()
    return sb.timing(216, "sunny New York", r, (w.cloud < ncloud).where(ncloud.notna()).astype(float).reindex(r.index), 0.0001,
                     note="uses the day's own weather (a forecast would be needed to trade it)")


def sig_217():
    r = mkt()
    kp = pd.read_csv(need(os.path.join(D4, "kp_daily.csv"), "geomagnetic index not downloaded (--fetch)"), index_col=0, parse_dates=True)["kp"]
    c = (kp >= 6).cumsum().reindex(r.index, method="ffill")
    storm = (c.diff() > 0).where(c.notna() & c.shift(1).notna())
    return sb.timing(217, "magnetic storms", r, 1 - held(storm, 6).shift(1), 0.0001)


def sig_218():
    I, r = inds(), mkt()
    d21 = I.std(axis=1).rolling(21).mean()
    return dial(218, "industry-dispersion dial", r, on_days(above_pct(d21, 756, 0.8), r.index))


def sig_219():
    I, r = inds(), mkt()
    A = ((I > 0).sum(1) / I.notna().sum(1)).rolling(10).mean()
    lo, hi = A.rolling(756).quantile(0.1).shift(1), A.rolling(756).quantile(0.9).shift(1)
    thrust = ((A > hi) & ((A < lo).astype(float).shift(1).rolling(10).max() > 0)).where(lo.shift(10).notna())
    return sb.timing(219, "breadth thrust", r, on_days(held(thrust, 63), r.index), 0.0001)


def sig_220():
    I, r = inds(), mkt()
    L = (1 + I.fillna(0)).cumprod()
    low = (L <= L.rolling(63).min()) & I.notna()
    share = low.sum(1) / I.notna().sum(1)
    return sb.timing(220, "breadth washout", r, on_days(held((share >= 0.6).where(L.iloc[:, 0].rolling(63).min().notna()), 21), r.index), 0.0001)


def sig_221():
    f = french("Portfolios_Formed_on_ME_Daily_CSV.zip")
    r = sb.nz(f["Lo 20"].dropna(), "frsmall")
    return timing_unit(221, "small caps in January", r, pd.Series((r.index.month == 1).astype(float), r.index), 0.0001, r.index.year)


def sig_222():
    r, y = mkt(), sb.fred("T10Y2Y")
    return dial(222, "yield-curve dial", r, avail(y < 0, r.index, 2))


def sig_223():
    r, y = mkt(), sb.fred("DGS10")
    ch = y - y.shift(63)
    return dial(223, "rate-shock dial", r, avail((ch >= 0.5).where(ch.notna()), r.index, 2))


def sig_224():
    r, v = mkt(), sb.fred("IC4WSA")
    lo = v.rolling(52).min().shift(1)
    return dial(224, "jobless-claims dial", r, avail((v >= 1.10 * lo).where(lo.notna()), r.index, 6), note="revised series (revisions are small)")


def sig_225():
    r, v = mkt(), sb.fred("SAHMREALTIME")
    return dial(225, "recession-alarm dial", r, avail(v >= 0.5, r.index, 40))


# ------------------------------------------------------------------ funds
def sig_226():
    d, v = px("SPY"), vol("VIX")
    on = (d["open"] / d["close"].shift(1) - 1).dropna()
    med = v.rolling(252).median()
    return b2.timing_rt(226, "overnight when feared", sb.nz(on, "spyon"), on_days((v > med).where(med.notna()), on.index), 0.0001, 252)


def sig_227():
    d = px("SPY")
    on = (d["open"] / d["close"].shift(1) - 1).dropna()
    day = (d["close"] / d["open"] - 1).reindex(on.index)
    return b2.timing_rt(227, "buy the gap down", sb.nz(day, "spyday"), (on <= -0.005).astype(float), 0.0001, 252, note="bought at the open")


def sig_228():
    rel = (yf_close("RSP") / spy_close()).dropna()
    ch = rel / rel.shift(63) - 1
    r = sb.spy()
    return dial(228, "narrow-breadth dial", r, on_days((ch <= -0.03).where(ch.notna()), r.index))


def sig_229():
    a, b = spy_close().pct_change(), px("TLT")["close"].pct_change()
    co = a.rolling(63).corr(b)
    r = sb.spy()
    return dial(229, "bonds-stop-hedging dial", r, on_days((co > 0).where(co.notna()), r.index))


def sig_230():
    r, v = sb.spy(), vol("VVIX")
    return sb.timing(230, "fear of fear", r, on_days(above_pct(v[v.index >= "2007-01-01"], 252, 0.8), r.index), 0.0001)


def sig_231():
    r = sb.spy()
    return dial(231, "crash-insurance dial", r, on_days(above_pct(vol("SKEW"), 756, 0.8), r.index))


def _ratio_sig(sid, name, fund, gauge):
    q = (vol(gauge) / vol("VIX")).dropna()
    med = q.rolling(252).median().shift(1)
    r = sb.px_ret(fund)
    return sb.timing(sid, name, r, on_days((q > med).where(med.notna()), r.index), 0.0001)


def sig_232():
    return _ratio_sig(232, "small-cap fear premium", "IWM", "RVX")


def sig_233():
    return _ratio_sig(233, "tech fear premium", "QQQ", "VXN")


def sig_234():
    r = sb.px_ret("TLT")
    return sb.timing(234, "bond fear premium", r, on_days(above_pct(vol("VXTLT"), 252, 0.8), r.index), 0.0001)


def fear_pick(sid, name, score_fn):
    R = pd.DataFrame({f: sb.px_ret(f) for f, _ in FEAR})
    R = R[R["SPY"].notna()]
    IV = pd.DataFrame({f: vol(g) for f, g in FEAR}).reindex(R.index).ffill(limit=3)
    Rv, Iv, idx = R.values, IV.values, R.index
    me, blocks = b2.month_ends(idx), []
    for a, e in zip(me[:-1], me[1:]):
        if a < 300:
            continue
        with np.errstate(all="ignore"):
            sc = score_fn(Rv, Iv, a)
        elig = np.flatnonzero(np.isfinite(sc) & np.isfinite(Rv[a]))
        if len(elig) >= 8:
            blocks.append((a + 1, e + 1, elig, elig[np.argsort(sc[elig], kind="stable")[-3:]]))
    return fpicker(sid, name, Rv, idx, blocks, 0.0001, info=top_info(list(R.columns), blocks))


def sig_235():
    def sc(Rv, Iv, a):
        w = Iv[a - 251:a + 1]
        return np.where(np.isfinite(w).sum(0) >= 200, (Iv[a] - np.nanmean(w, 0)) / np.nanstd(w, 0), np.nan)
    return fear_pick(235, "most-feared assets", sc)


def sig_236():
    def sc(Rv, Iv, a):
        w = Rv[a - 20:a + 1]
        return np.where(np.isfinite(w).sum(0) >= 18, Iv[a] - 100 * np.sqrt(252) * np.nanstd(w, 0), np.nan)
    return fear_pick(236, "insurance-dear assets", sc)


def sig_237():
    r, o = sb.px_ret("USO"), vol("OVX")
    av = o.rolling(10).mean().shift(1)
    return sb.timing(237, "oil panic", r, on_days(held((o >= 1.25 * av).where(av.notna()), 10), r.index), 0.0001)


def sig_238():
    S = b2.stocks()
    SR = np.load(need(os.path.join(D3, "short_ratio.npz"), "no short-sale file (run batch 3's #128)"))["SR"].astype(float)
    with np.errstate(all="ignore"):
        agg = pd.Series(np.nanmean(np.where(S["EL"], SR, np.nan), 1), S["idx"]).dropna().rolling(5).mean()
    med = agg.rolling(252).median().shift(1)
    r = sb.spy()
    return sb.timing(238, "heavy short selling", r[r.index >= agg.index[0]], on_days((agg > med).where(med.notna()), r.index), 0.0001)


def sig_239():
    rows = []
    for ln in open(need(os.path.join(D4, "equitypc.csv"), "put/call file not downloaded (--fetch)"), encoding="latin-1"):
        p = ln.strip().split(",")
        if len(p) >= 5 and re.match(r"^\d+/\d+/\d+$", p[0]):
            rows.append((p[0], p[-1]))
    pc = pd.Series(pd.to_numeric([v for _, v in rows], errors="coerce"), pd.to_datetime([d for d, _ in rows])).dropna().sort_index()
    r = sb.spy()
    r = r[(r.index >= pc.index[0]) & (r.index <= pc.index[-1] + pd.Timedelta(days=10))]
    return sb.timing(239, "put/call panic", r, on_days(held(above_pct(pc, 252, 0.9), 5), r.index), 0.0001)


def sig_240():
    r = sb.px_ret("TLT")
    s = (sb.fred("DGS10") - sb.fred("DTB3")).dropna()
    med = s.rolling(2520).median().shift(1)
    return sb.timing(240, "steep curve -> bonds", r, avail((s > med).where(med.notna()), r.index, 2), 0.0001)


def sig_241():
    r = sb.px_ret("TLT")
    a = pd.read_csv(need(os.path.join(D4, "auctions.csv"), "Treasury auctions not downloaded (--fetch)"), parse_dates=["date"])
    pos = pd.Series(0.0, r.index)
    n = 0
    for _, g in a.sort_values("date").groupby("term"):
        strong = g.btc > g.btc.rolling(8).mean().shift(1)
        for dte in g.date[strong & g.btc.rolling(8).mean().shift(1).notna()]:
            t = int(r.index.searchsorted(dte, side="right"))
            if t + 5 <= len(r):
                pos.iloc[t:t + 5] = 1.0
                n += 1
    first = a.sort_values("date").groupby("term").date.nth(8).max()
    s = sb.timing(241, "strong auction", r[r.index > first], pos, 0.0001)
    s["info"] = lambda: {"strong auctions": n}
    return s


def sig_242():
    r = sb.px_ret("FXE")
    S, E = spy_close().reindex(r.index), px("EFA")["close"].reindex(r.index)
    per = r.index.to_period("M")
    pos = pd.Series(0.0, r.index)
    last = None
    for p, ix in pd.Series(np.arange(len(r)), per).groupby(level=0):
        ix = ix.values
        if last is not None and len(ix) >= 10:
            j = ix[-3]
            if S.iloc[j] / S.iloc[last] > E.iloc[j] / E.iloc[last]:
                pos.iloc[ix[-2:]] = 1.0
        last = ix[-1]
    return sb.timing(242, "month-end dollar", r, drop_last(pos, "M"), 0.0001, note="foreign stocks measured in dollars")


def sig_243():
    q = (px("GLD")["close"] / px("SLV")["close"]).dropna()
    r = sb.px_ret("SLV")
    return sb.timing(243, "gold/silver stretched", r, on_days(above_pct(q, 756, 0.8), r.index), 0.0001)


def sig_244():
    q = (px("GDX")["close"] / px("GLD")["close"]).dropna()
    thr = q.rolling(756).quantile(0.2).shift(1)
    r = sb.px_ret("GDX")
    return sb.timing(244, "miners cheap to gold", r, on_days((q < thr).where(thr.notna()), r.index), 0.0001)


def country_pick(sid, name, score_fn, first):
    cols = {s: px(s)["close"].pct_change() for s in CTRY_DISK}
    cols.update({s: yf_close(s).pct_change() for s in CTRY_NEW})
    R = pd.DataFrame(cols)
    R = sb.nz(R[R["EWJ"].notna()].iloc[1:], "ctry")
    Rv, idx = R.values, R.index
    me, blocks = b2.month_ends(idx), []
    for a, e in zip(me[:-1], me[1:]):
        if a < first:
            continue
        with np.errstate(all="ignore"):
            sc = score_fn(Rv, a)
        elig = np.flatnonzero(np.isfinite(sc) & np.isfinite(Rv[a]))
        if len(elig) >= 12:
            blocks.append((a + 1, e + 1, elig, elig[np.argsort(sc[elig], kind="stable")[-3:]]))
    return fpicker(sid, name, Rv, idx, blocks, 0.0003, info=top_info(list(R.columns), blocks))


def sig_245():
    def sc(Rv, a):
        w = Rv[a - 1259:a - 251]
        return np.where(np.isfinite(w).sum(0) >= 950, -np.nansum(np.log1p(w), 0), np.nan)
    return country_pick(245, "five-year loser countries", sc, 1260)


def sig_246():
    def sc(Rv, a):
        w = Rv[a - 62:a + 1]
        return np.where(np.isfinite(w).sum(0) >= 55, -np.nanstd(w, 0), np.nan)
    return country_pick(246, "calm countries", sc, 70)


def sig_247():
    def sc(Rv, a):
        w = Rv[a - 20:a + 1]
        return np.where(np.isfinite(w).sum(0) >= 18, np.nansum(np.log1p(w), 0), np.nan)
    return country_pick(247, "last month's countries", sc, 70)


def sig_249():
    r = sb.px_ret("UNG")
    w, _, ntemp = weather()
    cold = ((w.temp <= ntemp - 5) & np.isin(w.index.month, (11, 12, 1, 2, 3))).where(ntemp.notna())
    return sb.timing(249, "cold snap -> gas", r, avail(held(cold, 7), r.index, 1), 0.0001)


def sig_250():
    r, d = sb.px_ret("IEF"), tff2("043602")
    net = (d.lev_s - d.lev_l) / d.oi
    return sb.timing(250, "crowded bond shorts", r, avail(above_pct(net, 156, 0.8), r.index, 6), 0.0001)


# ------------------------------------------------------------------ stocks: pickers
_SX = {}


def univ():
    """Equal-weight return of the eligible universe, and the 63-day median dollar volume."""
    if not _SX:
        S = b2.stocks()
        Rn, n_el = np.nan_to_num(S["R"]), S["EL"].sum(1)
        _SX["ub"] = np.where(n_el > 0, (Rn * S["EL"]).sum(1) / np.maximum(n_el, 1), 0.0)
        _SX["DV"] = b3.stock_npz()["DV"].astype(float)
    return _SX["ub"], _SX["DV"]


def stock_pick(sid, name, score_fn, note=""):
    S, blocks = b2.stock_blocks(score_fn)
    return fpicker(sid, name, S["R"], S["idx"], blocks, 0.0005, note=note, info=b2.pick_info(S, blocks))


def sig_248():
    S = b2.stocks()
    R, idx, EL = S["R"], S["idx"], S["EL"]
    ub, _ = univ()
    fed = pd.read_csv(need(os.path.join(DATA, "fomc_dates.csv"), "no Fed calendar"), parse_dates=["date"]).date
    blocks = []
    for dte in fed:
        t = int(idx.searchsorted(dte))
        if t < 260 or t + 2 > len(idx) or idx[t] != dte:
            continue
        b, _, n = beta_corr(R[t - 252:t], ub[t - 252:t])
        elig = np.flatnonzero(EL[t - 1] & np.isfinite(b) & (n >= 200))
        if len(elig) >= 100:
            blocks.append((t, t + 2, elig, elig[np.argsort(b[elig], kind="stable")[-20:]]))
    return b2.picker(248, "high-beta on Fed days", R, idx, blocks, 0.0005, info=b2.pick_info(S, blocks))


def sig_251():
    S = b2.stocks()
    R, idx, EL = S["R"], S["idx"], S["EL"]
    blocks = []
    for a in range(70, len(idx) - 6, 5):
        w = R[a - 4:a + 1]
        sc = np.where(np.isfinite(w).all(0), -w.sum(0), np.nan)
        elig = np.flatnonzero(EL[a] & np.isfinite(sc))
        if len(elig) >= 100:
            blocks.append((a + 1, a + 6, elig, elig[np.argsort(sc[elig], kind="stable")[-20:]]))
    return b3.tpicker(251, "last week's losers", R, idx, blocks, 0.0005, ann=252, info=b2.pick_info(S, blocks))


def sig_252():
    def sc(S, a):
        w = S["R"][a - 20:a + 1]
        return np.where(np.isfinite(w).sum(0) >= 18, -np.nansum(w, 0), np.nan)
    return stock_pick(252, "last month's losers", sc)


def sig_253():
    def sc(S, a):
        if a < 130:
            return np.full(S["R"].shape[1], np.nan)
        _, c, n = beta_corr(S["R"][a - 125:a + 1], univ()[0][a - 125:a + 1])
        return np.where(n >= 100, -c, np.nan)
    return stock_pick(253, "out of step", sc)


def sig_254():
    def sc(S, a):
        w = S["V"][a - 62:a + 1]
        with np.errstate(all="ignore"):
            return np.where(np.isfinite(w).sum(0) >= 55, -np.nanstd(w, 0) / np.nanmean(w, 0), np.nan)
    return stock_pick(254, "steady volume", sc)


def sig_255():
    def sc(S, a):
        if a < 130:
            return np.full(S["R"].shape[1], np.nan)
        w = S["R"][a - 125:a + 1]
        bad = np.argsort(univ()[0][a - 125:a + 1])[:10]
        with np.errstate(all="ignore"):
            return np.where(np.isfinite(w[bad]).sum(0) >= 8, np.nanmean(w[bad], 0), np.nan)
    return stock_pick(255, "down-day resilience", sc)


def sig_256():
    def sc(S, a):
        w = S["R"][a - 20:a + 1]
        with np.errstate(all="ignore"):
            return np.where(np.isfinite(w).sum(0) >= 18, -np.nanmax(w, 0), np.nan)
    return stock_pick(256, "boring stocks", sc)


def sig_257():
    return stock_pick(257, "neglected large stocks", lambda S, a: -univ()[1][a])


# ------------------------------------------------------------------ stocks: events
def cik_cols():
    """{(cik, year): column} for stocks in the panel."""
    S = b2.stocks()
    col = {s: k for k, s in enumerate(S["syms"])}
    ct = pd.read_csv(os.path.join(DATA, "cik_tickers.csv.gz"))
    ct = ct[ct.ticker.isin(col)]
    return {(int(c), int(y)): col[t] for c, y, t in zip(ct.cik, ct.year, ct.ticker)}, set(int(c) for c in ct.cik)


def sig_258():
    S = b2.stocks()
    idx = S["idx"]
    F = pd.read_csv(need(os.path.join(D4, "tender.csv"), "tender offers not parsed (--fetch)"), parse_dates=["date"]).sort_values("date")
    cc, _ = cik_cols()
    te, je, last = [], [], {}
    for cik, dte in zip(F.cik, F.date):
        j = cc.get((int(cik), dte.year))
        if j is None or (cik in last and (dte - last[cik]).days < 180):
            continue
        t = int(idx.searchsorted(dte)) + 1
        if t < len(idx) and S["EL5"][t, j]:
            te.append(t)
            je.append(j)
            last[cik] = dte
    return b2.events(258, "issuer tender offers", S["R"], S["EL5"], idx, np.array(te, int), np.array(je, int), 60, 0.001)


def ann_ar():
    if "ar" not in _SX:
        S = b2.stocks()
        ta, ja = b2.announcements()
        T, EL = len(S["idx"]), S["EL"]
        ok = (ta >= 25) & (ta + 45 < T)
        ta, ja = ta[ok], ja[ok]
        ok = EL[ta, ja]
        ta, ja = ta[ok], ja[ok]
        Rn, ub = np.nan_to_num(S["R"]), univ()[0]
        _SX["ar"] = (ta, ja, sum(Rn[ta + k, ja] - ub[ta + k] for k in (-1, 0, 1)))
    return _SX["ar"]


def earn(sid, name, hit, H):
    S = b2.stocks()
    ta, ja, _ = ann_ar()
    return b2.events(sid, name, S["R"], S["EL"], S["idx"], ta[hit] + 2, ja[hit], H, 0.0005, note="announcement dates approximated")


def sig_259():
    ta, ja, ar = ann_ar()
    o = np.lexsort((ta, ja))
    hit = np.zeros(len(ta), bool)
    for k in range(2, len(o)):
        a, b, c = o[k - 2], o[k - 1], o[k]
        if ja[a] == ja[b] == ja[c] and ta[c] - ta[b] <= 130 and ta[b] - ta[a] <= 130 and ar[a] > 0 and ar[b] > 0 and ar[c] > 0:
            hit[c] = True
    return earn(259, "earnings streak", hit, 40)


def sig_260():
    return earn(260, "earnings-dip bounce", ann_ar()[2] <= -0.10, 20)


def sig_261():
    ta, ja, ar = ann_ar()
    return earn(261, "Friday announcers", (b2.stocks()["idx"][ta].weekday == 4) & (ar > 0), 40)


def sig_262():
    V = b2.stocks()["V"]
    ta, ja, ar = ann_ar()
    with np.errstate(all="ignore"):
        base = np.array([np.nanmedian(V[t - 20:t, j]) for t, j in zip(ta, ja)])
        ratio = np.fmax(V[ta, ja], V[ta + 1, ja]) / base
    return earn(262, "loud earnings", ratio >= 4, 40)


def sig_263():
    S = b2.stocks()
    idx, syms, C = S["idx"], S["syms"], S["C"]
    F = pd.read_parquet(need(os.path.join(D2, "forms.parquet"), "SEC form index not parsed (batch 2 --fetch)"))
    F = F[(F.form == "424B4") & ~F.name.str.contains(r"acquisition|blank check|spac\b", case=False, regex=True)].copy()
    F["date"] = pd.to_datetime(F["date"])
    F = F.sort_values("date").drop_duplicates("cik")
    ct = pd.read_csv(os.path.join(DATA, "cik_tickers.csv.gz"))
    col = {s: k for k, s in enumerate(syms)}
    tk = {}
    for c, y, t in zip(ct.cik, ct.year, ct.ticker):
        if t in col:
            tk.setdefault(int(c), []).append((int(y), t))
    firstpx = np.array([np.flatnonzero(np.isfinite(C[:, j]))[0] if np.isfinite(C[:, j]).any() else -1 for j in range(len(syms))])
    te, je = [], []
    for cik, dte in zip(F.cik, F.date):
        for y, t in sorted(tk.get(int(cik), [])):
            j = col[t]
            f = firstpx[j]
            if f > 0 and pd.Timedelta(0) <= idx[f] - dte <= pd.Timedelta(days=10):
                te.append(f + 131)
                je.append(j)
                break
    return b2.events(263, "after the lock-up", S["R"], S["EL5"], idx, np.array(te, int), np.array(je, int), 40, 0.001,
                     note="only IPOs that reached $5M a day of trading at some point")


def sig_264():
    S = b2.stocks()
    R, EL, T = S["R"], S["EL"], len(S["idx"])
    ta, ja = b2.announcements()
    near = np.zeros(R.shape, bool)
    for k in range(-3, 4):
        ok = (ta + k >= 0) & (ta + k < T)
        near[ta[ok] + k, ja[ok]] = True
    with np.errstate(invalid="ignore"):
        t, j = np.nonzero((R <= -0.10) & EL & ~near)
    return b2.events(264, "big-drop bounce", R, EL, S["idx"], t + 1, j, 5, 0.0005)


def sig_265():
    S = b2.stocks()
    idx, EL = S["idx"], S["EL"]
    cc, ciks = cik_cols()
    F = pd.read_parquet(need(os.path.join(D2, "forms.parquet"), "SEC form index not parsed (batch 2 --fetch)"))
    F = F[(F.form == "8-K") & F.cik.isin(ciks)].copy()
    F["date"] = pd.to_datetime(F["date"])
    F["t"] = idx.searchsorted(F["date"].values)
    te, je = [], []
    for cik, g in F.groupby("cik"):
        ts, ys = np.sort(g.t.values), g.date.dt.year.values[np.argsort(g.t.values, kind="stable")]
        last = -10 ** 6
        for i in range(2, len(ts)):
            if ts[i] - ts[i - 2] <= 4 and ts[i] - last >= 60 and ts[i] + 1 < len(idx):
                j = cc.get((int(cik), int(ys[i])))
                if j is not None and EL[ts[i] + 1, j]:
                    te.append(ts[i] + 1)
                    je.append(j)
                    last = ts[i]
    return b2.events(265, "filing flurry", S["R"], EL, idx, np.array(te, int), np.array(je, int), 20, 0.0005)


def sig_266():
    S = b2.stocks()
    EL, C = S["EL"], S["C"]
    cs = np.cumsum(EL, 0)
    grad = np.zeros(EL.shape, bool)
    grad[127:] = EL[127:] & ((cs[126:-1] - cs[:-127]) == 0) & np.isfinite(C[1:-126])
    t, j = np.nonzero(grad)
    return b2.events(266, "graduation", S["R"], EL, S["idx"], t + 1, j, 60, 0.0005)


# ------------------------------------------------------------------ CHIMERA add-ons
def chimera_book():
    S = b2.stocks()
    idx, col = S["idx"], {s: k for k, s in enumerate(S["syms"])}
    out = []
    for a, b, c in sb.windows():
        cols = np.array(sorted({col[s] for s in c if s in col}), int)
        ia, s, e = int(idx.searchsorted(a)), int(idx.searchsorted(a)) + 1, int(idx.searchsorted(b)) + 1
        if len(cols) >= 12 and ia >= 25 and e > s:
            out.append((ia, s, min(e, len(idx)), cols))
    return S, out


def sig_267():
    S, book = chimera_book()
    R, idx, T = S["R"], S["idx"], len(S["idx"])
    picked = sorted({int(j) for *_, cols in book for j in cols})
    pin = {c: i for i, c in enumerate(picked)}
    Hd, A = np.zeros((T, len(picked))), np.zeros((T, len(picked)))
    for _, s, e, cols in book:
        Hd[s:e, [pin[int(j)] for j in cols]] = 1.0 / len(cols)
    Rn = np.nan_to_num(R[:, picked])
    tj, pj = np.nonzero(Rn >= 0.08)
    n_ev = 0
    for t, p in zip(tj, pj):
        if t + 2 < T:
            A[t + 2:t + 5, p] = 1.0
            n_ev += int(Hd[t + 2, p] > 0)
    base = (Hd * Rn).sum(1)
    share = float((Hd * A).sum() / max(Hd.sum(), 1e-9))
    on = np.flatnonzero(Hd.sum(1) > 0)
    lo, hi = int(on[0]), int(on[-1]) + 1
    c = 0.0005

    def run(cm=1.0, rng=None):
        Am = A if rng is None else np.roll(A, int(rng.integers(8, 56)) * (1 if rng.random() < 0.5 else -1), axis=0)
        x = (Hd * (1 - Am) * Rn).sum(1) - c * cm * (np.abs(np.diff(Am, axis=0, prepend=Am[:1])) * Hd).sum(1)
        return x[lo:hi], ((1 - share) * base)[lo:hi]

    def info():
        d = (Hd * A * Rn).sum(1)[lo:hi]
        return {"pauses": n_ev, "share of the book paused": round(share, 3), "return given up by pausing, % a year": round(d.mean() * 252 * 100, 2)}

    return dict(id=267, name="CHIMERA: jump pause", kind="edge", ann=252, index=idx[lo:hi], run=run, note="", info=info, n_act=n_ev)


def chimera_drop(sid, name, score_fn):
    S, book = chimera_book()
    R = S["R"]
    blocks = []
    for ia, s, e, cols in book:
        with np.errstate(all="ignore"):
            sc = np.nan_to_num(score_fn(R[ia - 20:ia + 1][:, cols]), nan=-1e9)
        blocks.append((s, e, cols, cols[np.argsort(sc, kind="stable")[:len(cols) - 5]]))
    return b2.picker(sid, name, R, S["idx"], blocks, 0.0, note="no extra trading: the picks kept are held at CHIMERA's own cost",
                     info=lambda: {"months": len(blocks)})


def sig_268():
    return chimera_drop(268, "CHIMERA: no lottery picks", lambda w: np.nanmax(w, 0))


def sig_269():
    return chimera_drop(269, "CHIMERA: no hottest picks", lambda w: np.nansum(w, 0))


# ------------------------------------------------------------------ Bitcoin and Ether timing
def btc_px():
    return sb.btc_daily_ret()[0]


def sig_270():
    m = met2()
    q = m["top"] / m["crowd"]
    med = q.rolling(365).median().shift(1)
    return b3.btc_edge(270, "top traders vs crowd", (q > med).where(med.notna()), 1)


def sig_271():
    m, c = met2(), btc_px()
    oi, p = m["oi"] / m["oi"].shift(7) - 1, (c / c.shift(7) - 1).reindex(m.index)
    return b3.btc_edge(271, "shorts piling in", held(((oi >= 0.05) & (p <= -0.05)).where(oi.notna() & p.notna()), 7), 1)


def sig_272():
    m, c = met2(), btc_px()
    oi, p = m["oi"] / m["oi"].shift(3) - 1, (c / c.shift(3) - 1).reindex(m.index)
    return b3.btc_edge(272, "leverage flush", held(((oi <= -0.10) & (p < 0)).where(oi.notna() & p.notna()), 7), 1)


def sig_273():
    t7 = met2()["taker"].rolling(7).mean()
    med = t7.rolling(365).median().shift(1)
    return b3.btc_edge(273, "aggressive futures buyers", (t7 > med).where(med.notna()), 1)


def sig_274():
    f3 = b3.fund_panel()["BTCUSDT"].rolling(3, min_periods=3).mean()
    return b3.btc_edge(274, "paid to be long", held((f3 < 0).where(f3.notna()), 7), 1)


def sig_275():
    fl = b3.cm("FlowInExNtv")
    av = fl.rolling(30).mean().shift(1)
    return b2.btc_dial(275, "exchange-inflow dial", held((fl >= 2 * av).where(av.notna()), 7), 2)


def sig_276():
    a = cm_file("cm_btc2.json", "AdrBalCnt")
    g = a / a.shift(30) - 1
    med = g.rolling(365).median().shift(1)
    return b3.btc_edge(276, "holder growth", (g > med).where(med.notna()), 2)


def sig_277():
    cp, Q = b3.coin_panel(), coin_q()
    s7 = pd.Series(Q[:, cp["col"]["BTCUSDT"]], cp["dates"]).rolling(7).sum() / pd.Series(Q.sum(1), cp["dates"]).rolling(7).sum()
    return b3.btc_edge(277, "Bitcoin's share", (s7 > s7.shift(28)).where(s7.shift(28).notna()), 1)


def eth_btc():
    e, b = coin_daily("ETHUSDT")[0], btc_px()
    return sb.nz(e.pct_change().dropna(), "ethd"), sb.btc_daily_ret()[1], (e / b).dropna()


def sig_278():
    re_, rb, q = eth_btc()
    av = q.rolling(50).mean()
    return switch(278, "alt-season switch", re_, rb, (q > av).where(av.notna()).astype(float).shift(1), 0.0005)


def sig_279():
    re_, rb, _ = eth_btc()
    ge = cm_file("cm_eth.json", "AdrActCnt")
    gb = b3.cm("AdrActCnt")
    g = pd.DataFrame({"e": ge.rolling(30).mean() / ge.rolling(90).mean(), "b": gb.rolling(30).mean() / gb.rolling(90).mean()}).dropna()
    f = g.e > g.b
    return switch(279, "busier network", re_, rb, f.astype(float).reindex(rb.index).shift(2), 0.0005)


def sig_280():
    d, r = tff2("133741"), sb.btc_daily_ret()[1]
    net = (d.am_l - d.am_s) / d.oi
    return sb.timing(280, "CME asset managers", r, avail((net > net.shift(4)).where(net.shift(4).notna()), r.index, 6), 0.0005, ann=365)


def sig_281():
    dv = pd.read_csv(need(os.path.join(DATA, "floor_x", "DVOL_BTC.csv"), "no DVOL file"), index_col=0, parse_dates=True)["close"]
    c = btc_px()
    rv = np.log(c / c.shift(1)).rolling(30).std() * np.sqrt(365) * 100
    gap = (dv - rv.reindex(dv.index)).dropna()
    med = gap.rolling(365).median().shift(1)
    return b3.btc_edge(281, "expected over actual", (gap > med).where(med.notna()), 1, note="a relative of batch 1's #32, on Bitcoin")


def sig_282():
    u = upbit("BTC")
    krw = b2.yfs("KRW=X")
    usd = (u["krw"] / krw.reindex(u.index, method="ffill")).dropna()
    q = (usd / coin_daily("BTCUSDT")[1].reindex(usd.index)).dropna()
    med = q.rolling(90).median().shift(1)
    return b2.btc_dial(282, "Korean volume dial", (q >= 2 * med).where(med.notna()), 1)


def sig_283():
    F = b3.fund_panel().rolling(7, min_periods=7).mean()
    gap = (F.drop(columns="BTCUSDT").mean(axis=1) - F["BTCUSDT"]) * 365
    return b2.btc_dial(283, "alt-froth dial", (gap > 0.10).where(gap.notna()), 1)


def sig_284():
    cp = b3.coin_panel()
    P, medq = pd.DataFrame(cp["P"], cp["dates"]), cp["medq"]
    above = (P > P.rolling(50, min_periods=40).mean()).values
    share = np.full(cp["T"], np.nan)
    for a in range(60, cp["T"]):
        ok = np.flatnonzero(np.isfinite(cp["P"][a]) & (medq[a] > 0))
        if len(ok) >= 50:
            share[a] = above[a, ok[np.argsort(medq[a, ok])[-100:]]].mean()
    s = pd.Series(share, cp["dates"])
    return b3.btc_edge(284, "coin breadth", (s > 0.5).where(s.notna()), 1)


def sig_285():
    c = btc_px()
    return b3.btc_edge(285, "half-price Bitcoin", c <= 0.5 * c.cummax(), 1)


def sig_286():
    c = sb.btc_hourly()
    day = c.index // 24
    c7, c23 = c[c.index % 24 == 7], c[c.index % 24 == 23]
    c7.index, c23.index = c7.index // 24, c23.index // 24
    asia = (c7 / c23.shift(1).reindex(c7.index) - 1).dropna()
    rest = (c23 / c7 - 1).reindex(asia.index).dropna()
    ix = pd.to_datetime(rest.index.values * 86400, unit="s")
    return b2.timing_rt(286, "Asia leads the day", pd.Series(sb.nz(rest.values, "btcrest"), ix),
                        pd.Series((asia.reindex(rest.index) > 0).astype(float).values, ix), 0.0005, 365)


def sig_287():
    c, r = b2.btc_hour_ret()
    s = sb.timing(287, "liquidation bounce", r, held(r <= -0.03, 4).shift(1), 0.0005, ann=8760)
    s["index"] = b2.hours_to_ts(s["index"])
    return s


def sig_288():
    js = json.load(open(need(os.path.join(D3, "fng.json"), "fear-and-greed file not downloaded (batch 3 --fetch)")))["data"]
    f = pd.Series([float(j["value"]) for j in js], pd.to_datetime([int(j["timestamp"]) for j in js], unit="s").normalize()).sort_index()
    return b2.btc_dial(288, "extreme-greed dial", f[~f.index.duplicated()] >= 75, 1, note="mirror of batch 3's #122")


def sig_289():
    r = sb.btc_daily_ret()[1]
    return timing_unit(289, "fourth quarter", r, pd.Series((r.index.month >= 10).astype(float), r.index), 0.0005, r.index.year, ann=365)


# ------------------------------------------------------------------ coin pickers
def coin_pick(sid, name, score_fn, k=10, note=""):
    cp = b3.coin_panel()
    P, medq, dates = cp["P"], cp["medq"], cp["dates"]
    me, blocks = b2.month_ends(dates), []
    for a, e in zip(me[:-1], me[1:]):
        ok = np.flatnonzero(np.isfinite(P[a]) & (medq[a] >= 1e6))
        if a < 100 or len(ok) < 30:
            continue
        t30 = ok[np.argsort(medq[a, ok])[-30:]]
        with np.errstate(all="ignore"):
            sc = np.asarray(score_fn(cp, a, t30), float)
        fin = np.isfinite(sc)
        if fin.sum() >= 20:
            el = t30[fin]
            blocks.append((a + 1, e + 1, el, el[np.argsort(sc[fin], kind="stable")[-k:]]))
    return fpicker(sid, name, cp["Rc"], dates, blocks, 0.001, ann=365, note=note, info=top_info([s[:-4] for s in cp["syms"]], blocks, 8))


def _vs_btc(cp, a, t30, n=90):
    return beta_corr(cp["Rc"][a - n + 1:a + 1][:, t30], cp["Rc"][a - n + 1:a + 1, cp["col"]["BTCUSDT"]])


def sig_290():
    def sc(cp, a, t30):
        b, _, n = _vs_btc(cp, a, t30)
        return np.where(n >= 60, -b, np.nan)
    return coin_pick(290, "low beta to Bitcoin", sc)


def sig_291():
    def sc(cp, a, t30):
        _, c, n = _vs_btc(cp, a, t30)
        return np.where(n >= 60, -c, np.nan)
    return coin_pick(291, "out of step with Bitcoin", sc)


def sig_292():
    return coin_pick(292, "high unit price", lambda cp, a, t30: cp["P"][a, t30])


def sig_293():
    def sc(cp, a, t30):
        w = cp["Rc"][a - 89:a + 1]
        bad = np.argsort(np.where(np.isfinite(w[:, cp["col"]["BTCUSDT"]]), w[:, cp["col"]["BTCUSDT"]], 9.0))[:10]
        return np.where(np.isfinite(w[bad][:, t30]).sum(0) >= 8, np.nanmean(w[bad][:, t30], 0), np.nan)
    return coin_pick(293, "down-day resilience (coins)", sc)


def sig_294():
    Q = coin_q()

    def sc(cp, a, t30):
        w = Q[a - 55:a + 1][:, t30]
        return -w[cp["dates"][a - 55:a + 1].weekday >= 5].sum(0) / w.sum(0)
    return coin_pick(294, "weekday coins", sc)


def sig_295():
    def sc(cp, a, t30):
        w = cp["P"][max(0, a - 364):a + 1][:, t30]
        return np.where(np.isfinite(w).sum(0) >= 180, -cp["P"][a, t30] / np.nanmax(w, 0), np.nan)
    return coin_pick(295, "beaten-down coins", sc)


def sig_296():
    k = b3.wk_ctx()
    if "cU" not in k:
        QV = np.diff(k["cQ"], axis=1, prepend=0.0)
        us = np.isin((k["h0"] + np.arange(k["T"])) % 24, np.arange(13, 21))
        k["cU"] = np.cumsum(QV * us, 1)

    def sc(k_, t, el):
        return (k_["cU"][el, t - 1] - k_["cU"][el, t - 673]) / (k_["cQ"][el, t - 1] - k_["cQ"][el, t - 673])
    return b3.weekly(296, "US-hours coins", sc)


def sig_297():
    cp, Q = b3.coin_panel(), coin_q()
    d = pd.read_csv(need(os.path.join(D4, "perp_vol.csv"), "futures volume not downloaded (--fetch)"), parse_dates=["date"])
    F = d.pivot_table(index="date", columns="sym", values="qv", aggfunc="last").reindex(index=cp["dates"], columns=ALTS)
    cols = np.array([cp["col"].get(s, -1) for s in ALTS])
    ok0 = cols >= 0
    spot = pd.DataFrame(Q[:, cols[ok0]], cp["dates"], np.array(ALTS)[ok0]).reindex(columns=ALTS)
    ratio = (F.rolling(7, min_periods=7).sum() / spot.rolling(7, min_periods=7).sum().replace(0, np.nan)).shift(1).values
    blocks = []
    for a in np.flatnonzero(cp["dates"].weekday == 0):
        if a < 1 or a + 7 > cp["T"]:
            continue
        ok = np.flatnonzero(np.isfinite(ratio[a]) & ok0)
        ok = ok[np.isfinite(cp["P"][a - 1, cols[ok]])]
        if len(ok) >= 6:
            blocks.append((a, a + 7, cols[ok], cols[ok[np.argsort(ratio[a, ok])[:3]]]))
    return fpicker(297, "least speculative", cp["Rc"], cp["dates"], blocks, 0.001, ann=365, info=top_info([s[:-4] for s in cp["syms"]], blocks))


def sig_298():
    cp, Q = b3.coin_panel(), coin_q()
    mk = json.load(open(need(os.path.join(D4, "upbit_markets.json"), "Korean market list not downloaded (--fetch)")))
    krw = b2.yfs("KRW=X").reindex(cp["dates"], method="ffill")
    K = np.full(Q.shape, np.nan)
    for b in mk:
        j, f = cp["col"].get(b + "USDT"), os.path.join(D4, "upbit", b + ".csv")
        if j is not None and os.path.exists(f):
            K[:, j] = (upbit(b)["krw"].reindex(cp["dates"]) / krw).values
    Kr = pd.DataFrame(K).rolling(30, min_periods=25).sum().values
    Qr = pd.DataFrame(Q).rolling(30, min_periods=25).sum().values
    me, blocks = b2.month_ends(cp["dates"]), []
    for a, e in zip(me[:-1], me[1:]):
        ok = np.flatnonzero(np.isfinite(cp["P"][a]) & (cp["medq"][a] >= 1e6))
        if a < 100 or len(ok) < 30:
            continue
        t30 = ok[np.argsort(cp["medq"][a, ok])[-30:]]
        with np.errstate(all="ignore"):
            sh = Kr[a, t30] / Qr[a, t30]
        el = t30[np.isfinite(sh) & (sh > 0)]
        if len(el) >= 12:
            blocks.append((a + 1, e + 1, el, el[np.argsort((Kr[a, el] / Qr[a, el]), kind="stable")[:5]]))
    return fpicker(298, "out of Korea's spotlight", cp["Rc"], cp["dates"], blocks, 0.001, ann=365, info=top_info([s[:-4] for s in cp["syms"]], blocks))


def sig_299():
    cp = b3.coin_panel()
    d = pd.read_csv(need(os.path.join(D4, "stables.csv"), "stablecoin files not downloaded (--fetch)"), parse_dates=["date"])
    S = d.pivot_table(index="date", columns="chain", values="usd", aggfunc="last").reindex(cp["dates"])
    chains = [c for c in S.columns if c in CHAINS]
    Sv = S[chains].values
    me, blocks = b2.month_ends(cp["dates"]), []
    for a, e in zip(me[:-1], me[1:]):
        if a < 40:
            continue
        cand = {}
        for i, c in enumerate(chains):
            now, was = Sv[a - 2, i], Sv[a - 32, i]
            js = [cp["col"][b + "USDT"] for b in CHAINS[c] if b + "USDT" in cp["col"]]
            js = [j for j in js if np.isfinite(cp["P"][a, j]) and cp["medq"][a, j] >= 1e6]
            if js and np.isfinite(now) and np.isfinite(was) and was >= 2e7:
                cand[js[-1]] = now / was - 1
        if len(cand) >= 8:
            el = np.array(sorted(cand), int)
            g = np.array([cand[j] for j in el])
            blocks.append((a + 1, e + 1, el, el[np.argsort(g, kind="stable")[-3:]]))
    return fpicker(299, "stablecoins arriving", cp["Rc"], cp["dates"], blocks, 0.001, ann=365, info=top_info([s[:-4] for s in cp["syms"]], blocks))


def sig_300():
    return coin_pick(300, "smaller coins", lambda cp, a, t30: -cp["medq"][a, t30])


SIGS = {i: globals()[f"sig_{i}"] for i in range(201, 301)}


# ------------------------------------------------------------------ run / report
def run_all(only, budget, K, force):
    t0, d = time.time(), out_dir()
    for sid in sorted(SIGS):
        if only and sid not in only:
            continue
        f = os.path.join(d, f"{sid:03d}.json")
        if os.path.exists(f) and not force and "missing" not in json.load(open(f)):
            continue
        if time.time() - t0 > budget:
            print(f"  time budget used; rerun to continue (next: #{sid})")
            return
        t1 = time.time()
        try:
            res = sb.judge(SIGS[sid](), K)
        except Missing as e:
            res = dict(id=sid, name=f"signal {sid}", missing=str(e))
        json.dump(res, open(f, "w"), indent=1, default=float)
        print(f"  #{sid:<3d} done in {time.time() - t1:4.0f}s" + (f"   NOT RUN: {res['missing']}" if "missing" in res else ""), flush=True)
    print("  all requested signals done -> --report")


def load_dir(d):
    return [json.load(open(os.path.join(d, f))) for f in sorted(os.listdir(d)) if f.endswith(".json")] if os.path.isdir(d) else []


def report():
    res = load_dir(out_dir())
    ran = [r for r in res if "missing" not in r]
    left = sorted(set(SIGS) - {r["id"] for r in res})
    older = [] if sb.NOISE else [r for d in ("signal_bench", "signal_bench2", "signal_bench3") for r in load_dir(os.path.join(ROOT, "out", d))
                                 if "missing" not in r]
    print(f"\n  SIGNAL BENCH, BATCH 4 {'-- FAKE PRICES (nothing should be kept)' if sb.NOISE else '-- real data'}: {len(ran)} signals judged"
          + (f", {len(left)} not yet run ({', '.join('#%d' % i for i in left)})" if left else ""))
    if not ran:
        return
    pool = ran + older
    ok_all = sb.bh_pass([r["p"] for r in pool])
    print(f"  {'#':>3s} {'signal':34s} {'from':10s} {'to':10s} {'kind':5s} {'score':>6s} {'1st half':>8s} {'2nd half':>8s}"
          f" {'2x cost':>7s} {'own Sharpe':>10s} {'luck p':>7s}  verdict")
    keeps = []
    for r, o in sorted(zip(ran, ok_all[:len(ran)]), key=lambda z: z[0]["p"]):
        legs = [o, r["T_h1"] > 0 and r["T_h2"] > 0, r["T_2x"] > 0, r["kind"] == "dial" or r["own_sh_2x"] > 0, r["n_act"] >= 100]
        v = "KEEP" if all(legs) else ("beats luck, fails " + "/".join(n for n, g in zip(
            ["", "halves", "costs", "own return", "count"], legs) if not g) if o else "no")
        keeps += [r["id"]] if v == "KEEP" else []
        print(f"  {r['id']:>3d} {r['name'][:34]:34s} {r['start']:10s} {r['end']:10s} {r['kind']:5s} {r['T']:>+6.2f} {r['T_h1']:>+8.2f}"
              f" {r['T_h2']:>+8.2f} {r['T_2x']:>+7.2f} {r['own_sh']:>+10.2f} {r['p']:>7.4f}  {v}")
    for r in sorted(ran, key=lambda z: z["id"]):
        extra = "; ".join(f"{k}: {v}" for k, v in r.get("info", {}).items())
        if extra or r.get("note"):
            print(f"      #{r['id']} {extra}{' | ' if extra and r.get('note') else ''}{r.get('note', '')}")
    print(f"\n  score: edge = Sharpe of (signal - comparison); dial = Sharpe(signal) - Sharpe(fixed size). own Sharpe = the signal's own."
          f"\n  luck p = share of {ran[0]['K']} broken versions scoring at least as well. KEEP = passes a {sb.FDR:.0%} false-discovery cut"
          f" across all {len(pool)} signals judged in batches 1-4, score > 0 in both halves and at double costs, own return positive"
          f" at double costs, 100+ active periods.")
    print(f"  VERDICT, BATCH 4: {('KEEP ' + ', '.join('#%d' % i for i in keeps)) if keeps else 'nothing kept'}")
    for r in res:
        if "missing" in r:
            print(f"  NOT RUN #{r['id']}: {r['missing']}")
    if older:
        surv = [r["id"] for r, o in zip(older, ok_all[len(ran):]) if o]
        print(f"  INFO (not a verdict): earlier signals whose luck p still passes the cut across all {len(pool)}: "
              + (", ".join('#%d' % i for i in surv) if surv else "none"))


def status(only=()):
    for sid in sorted(SIGS):
        if only and sid not in only:
            continue
        try:
            s = SIGS[sid]()
            print(f"  #{sid:<3d} ready   {s['name']:30s} {str(s['index'][0])[:10]} -> {str(s['index'][-1])[:10]}  ({len(s['index'])} periods, {s['n_act']} active)", flush=True)
        except Missing as e:
            print(f"  #{sid:<3d} MISSING {e}", flush=True)


def smoke():
    ok = True
    T, N = 3000, 40
    idx = pd.bdate_range("2010-01-01", periods=T)

    def cal(i, plant):
        g = np.random.default_rng(7000 + i)
        r = pd.Series(g.normal(0.0003, 0.01, T), idx)
        pos = pd.Series((idx.weekday == 0).astype(float), idx)
        if plant:
            r = r + 0.0025 * pos
        return timing_unit(i, f"cal{i}", r, pos, 0.0001, idx.year * 100 + idx.isocalendar().week.values)

    ps = [sb.judge(cal(i, False), 200)["p"] for i in range(30)]
    kept, low = int(sb.bh_pass(ps).sum()), int(np.sum(np.array(ps) < 0.05))
    good = kept <= 1 and low <= 5
    ok &= good
    print(f"  30 patternless calendar rules: {low} with p < 0.05, {kept} kept -> {'ok' if good else 'BAD'}")
    r = sb.judge(cal(99, True), 500)
    got = r["p"] < 0.01 and r["T_h1"] > 0 and r["T_h2"] > 0
    ok &= got
    print(f"  planted Monday effect: score {r['T']:+.2f}, p {r['p']:.3f} -> {'passes (ok)' if got else 'fails (BAD)'}")
    g = np.random.default_rng(1)
    pos = pd.Series((idx.weekday == 0).astype(float), idx)
    po = sb.judge(sb.timing(98, "old", pd.Series(g.normal(0.0003, 0.01, T), idx) + 0.0025 * pos, pos, 0.0001), 500)["p"]
    print(f"  the same planted effect under the old move-in-time test: p {po:.3f} (it cannot go far below 1 in 5: why the test was changed)")

    def fake(i, plant):
        g = np.random.default_rng(8000 + i)
        R = g.normal(0.0005, 0.02, (T, N))
        blocks = []
        for a in range(40, T - 22, 21):
            elig = np.sort(g.choice(N, 32, replace=False))
            top = g.choice(elig, 5, replace=False)
            if plant:
                R[a:a + 21, top] += 0.0015
            blocks.append((a, a + 21, elig, top))
        return fpicker(i, f"fp{i}", R, idx, blocks, 0.0005)

    ps = [sb.judge(fake(i, False), 200)["p"] for i in range(30)]
    kept, low = int(sb.bh_pass(ps).sum()), int(np.sum(np.array(ps) < 0.05))
    good = kept <= 1 and low <= 5
    ok &= good
    print(f"  30 patternless monthly pickers: {low} with p < 0.05, {kept} kept -> {'ok' if good else 'BAD'}")
    r = sb.judge(fake(99, True), 300)
    got = r["p"] < 0.01 and r["T_h1"] > 0 and r["T_h2"] > 0 and r["T_2x"] > 0
    ok &= got
    print(f"  planted monthly picker: score {r['T']:+.2f}, p {r['p']:.3f} -> {'passes (ok)' if got else 'fails (BAD)'}")
    a = fake(5, False)
    d = a["run"](1.0, None)[0] - a["run"](2.0, None)[0]
    good = d.min() >= -1e-12 and d.max() <= 0.001 + 1e-12 and 0 < (d > 1e-12).sum() <= 141 and d[d > 1e-12].min() < 0.001 - 1e-9
    ok &= bool(good)
    print(f"  picker costs are charged only on changed picks and never exceed a full turnover -> {'ok' if good else 'BAD'}")
    print("  SMOKE " + ("OK" if ok else "FAILED"))
    sys.exit(0 if ok else 1)


def main():
    ap = argparse.ArgumentParser()
    for f in ("smoke", "fetch", "status", "run", "report", "noise", "force"):
        ap.add_argument("--" + f, action="store_true")
    ap.add_argument("--only", default="")
    ap.add_argument("--budget", type=float, default=150)
    ap.add_argument("--k", type=int, default=K_NULL)
    a = ap.parse_args()
    sb.NOISE = a.noise
    only = {int(x) for x in a.only.split(",") if x}
    if a.smoke:
        smoke()
    elif a.fetch:
        fetch(a.budget)
    elif a.status:
        status(only)
    elif a.run:
        run_all(only, a.budget, a.k, a.force)
    elif a.report:
        report()
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
