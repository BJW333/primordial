# scripts/structflip -- STRUCTFLIP (SMC fib engine) tests, 2026-11-25

Write-up: `docs/STRUCTFLIP.md`. Ledger: `MECHANISM_MAP.md` -> STRUCTFLIP. Plans: `prereg/STRUCTFLIP_PREREG.md`. Output: `logs/structflip/`.
These are the chat-workspace scripts, copied as they ran. They are the record, not a turnkey tool: paths point at the chat sandbox
(`D='/home/claude/data/'` in `engine.py` / `engine3.py`, and `/mnt/user-data/uploads/.primordial_cache/` for the Alpaca 5-minute files).
To rerun: build the hourly pickles with the prep scripts into a scratch folder and change those two paths. No data is committed.
Data used: Alpaca 5-minute bars from `~/.primordial_cache` (22 funds, 2021-01..2026-05), Yahoo hourly (from 2023-12-29) and daily,
Coinbase public candles (hourly; daily volume for all USD coins), the 59-stock hourly file in `~/.primordial_intraday`.
This is a Python replication of the QuantConnect algorithm (4-hour signals, fills at the next hourly open, stops checked on hourly bars), not LEAN.

| script | what it does | log |
|---|---|---|
| `engine.py` | replication engine, rounds 1-2. Switches reproduce the original's two order faults (`sync_bug`, `faithful_adds`) | |
| `engine3.py` | `engine.py` plus every round 3-6 option (breakout, sweep, gap and pyramid entries, trails, risk dial, give-back, caps, daily bars, per-fund cost). Built by `mk3.py` and later in-chat patches | |
| `r3lib.py`, `r4lib.py` | shared helpers: ticker sets, dip / month-end / crash-bounce / T-bill sleeves, luck test (positions shifted in time), yearly stats | |
| `prep.py`, `prep2.py`, `prep3.py` | build the hourly files (Alpaca 5m -> 9:30-based hours, Yahoo splice, Coinbase coins, split fixes on the 59 stocks) | |
| `fetch_cb.py`, `fetch_cb2.py`, `fetch_cb3.py` | Coinbase candles: BTC/ETH from 2015; coins listed before Oct 2020; daily volume of all 387 USD coins and hourly bars of the 72 ever in the top 10 | |
| `t1.py` .. `t5.py` | round 1, is it real: replication as QuantConnect ran it, long / short and entry-type split, buy-and-hold comparison, luck tests on his 7, 19 other ETFs, 9 other coins | (in chat; summarized in the write-up) |
| `t6.py`, `t7.py`, `t8.py` | rounds 1-2 single changes against the keep rule | `stage2_single.txt`, `stage2_round2.txt` |
| `t9.py`, `t10.py`, `t11.py` | fragility (swing, fib zone, stop), combinations, checks, the v2 file's expected numbers | `stage2_fragility_combos.txt`, `stage3_checks.txt`, `stage3_final.txt` |
| `t12.py` | round 3: 19 single changes + swap to static SPY/gold | `stage4_round3_single.txt` |
| `t13.py`, `t14.py` | where the worst drops come from; round 3b | `stage4_round3b.txt` |
| `t15.py`, `t16.py` | round 3c (give-back limit), RULE and GUESS builds, leave-one-out, swing spread; double costs, luck tests, where it earns | `stage5_builds.txt`, `stage5_checks.txt` |
| `t17.py`, `t18.py` | round 3d (30% lock, coin gate, shorts-in-stress, dip-until-up); gap entry, robustness reads, bootstrap, bigger coin book | `stage6_round3d.txt`, `stage6_f1_robustness.txt` |
| `t19.py`, `t20.py` | what the QuantConnect file should show; final numbers with the interest correction | `stage6_qc_expect.txt`, `stage6_final_numbers.txt` |
| `t21.py` | year-by-year tables for each version | `stage7_yearly.txt` |
| `t22.py`, `t23.py` | round 4: asset groups alone and added, eight pick / size rules; combinations K1-K9; dip sleeve on more funds | `stage8_assets.txt`, `stage8_assets_combos.txt` |
| `t24.py`, `t25.py` | round 4c: every Coinbase coin, top 3 / 6 / 10 by volume with a Bitcoin gate; the version with the sleeve | `stage8_assets_L.txt`, `stage8_final.txt` |
| `t26.py` | round 5: Magnificent 7, 20 largest, Dow (2024-03 on) | `stage9_bigstocks.txt` |
| `t27.py`, `t28.py` | round 6: commodity funds and miners, hourly and daily; miners checks and the build with miners | `stage10_commodities.txt`, `stage10_miners_checks.txt` |
| `qcread3.py` | reads a QuantConnect result JSON: yearly table, order checks, profit by symbol (`python3 qcread3.py result.json`) | |
