# scripts/kperp -- Kalshi perps forward paper test (2026-11-24 / 25)

Write-up: `docs/KALSHI_PERP_BOTS.md`. Ledger: `MECHANISM_MAP.md` -> KALSHI PERPS.
`forward.py` -- the frozen forward paper test of three bots (crash bounce, S&P bounce, crowd fade). Standalone: `python3 forward.py`
(pandas, numpy; public Kalshi, Yahoo and Binance endpoints). It replays recorded quotes, so the ledger is the same whenever it runs.
Do not edit the rules: a change is a new registration. Copied 2026-11-25 from the chat write-up (`claude/kperp-forward-test.md`) and run once
to check it (2026-11-26 00:30 UTC: no trades yet).
Not here: the backtest code and logs of rounds 1-5 (sent in chat as `kperp_tests.zip`, `kperp_round2.zip`, `kperp_round3.zip`, `kperp_round4.zip`).
