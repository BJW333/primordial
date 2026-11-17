# Round 3 (2026-11-16): where each test's rules were fixed

These tests carry their rules and pass bar at the top of the script. Each script was committed
before its first real run; that commit is the pre-registration. None is hand-signed (Blake
authorised each run in chat).

| Test | Script (scripts/archive/) | Frozen in | Result commit |
|---|---|---|---|
| INSURE stage 1 | insure_screen.py | 2a53d38 | 0be7595 |
| LATE_TREND | late_trend.py | 80f25d6 | 598fcda |
| PLAY_ORB | play_orb.py | ba1eaff | 8175479 |
| INSIDER_MICRO | insider_micro.py | 13cd1ed | c3bbd02 |
| FADE_PUTS stage 1 | fade_puts.py | 26b2039 | cbac677 |
| PLAY_ORB_TICK | play_orb_tick.py | c3bbd02 (data-reading fix cd11081, before any result) | 32c011f |
| PIVOT | pivot_screen.py | 14528c3 | 4f175e3 |
| WEEKLY_BREAK, WALL_PIVOT | pivot2.py | e2c4026 | ee1b8ae |
| FLY | futures_mr_orb.py --daily | registered 2026-11-04 | 0be7595 |
