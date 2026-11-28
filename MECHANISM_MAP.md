# Deep-State Mechanism Map — research findings, Aug 5–8 2026

**Spec under test (frozen, unchanged throughout):** `deep_state.py` FROZEN dict,
sha256 `709f4e8b25b2a1e5`.
MACD(12,26) below zero with depth >= 0.25 ATR; close > SMA200; sag age <= 15 bars;
exit at first close >= EMA26 or 40 bars; **no stop**.
Genome form: `and(lt(ema_spread_atr, -0.25), and(lte(spread_runlen, 15), gt(close, roll_mean(close, n=200))))`,
`--stop 99 --max-hold 40 --anchor 26`.

**Judge:** PRIMORDIAL v0.1.9 — holdout names x holdout years, luck bar deflated by
logged trials, PSR, breadth (exact binomial, >= 10 holdout names), cost stress 2x/3x,
block bootstrap (mechanism-scaled blocks = clip(2 x max_hold, 48, n/6); fixed-48
recorded alongside as informational).

---

## 1. Verdicts by universe

| ground | holdout SR | bar | PSR | breadth | cost 2x/3x | bootstrap (scaled / blk48) | verdict |
|---|---|---|---|---|---|---|---|
| US megacap (20) | +1.24 | +0.85 | 0.994 | skipped (8 names) | +1.19 / +1.15 | +0.20 / — | **reject** (bootstrap) |
| **US midcap (sp400)** | **+0.73** | **+0.69** | **1.000** | **0.67 / 150, p≈0** | **+0.69 / +0.62** | **+2.26 / +0.00** | **PASS — deployed** |
| US smallcap (sp600) | +0.59 | +0.00 | 0.999 | 0.65 / 197, p≈0 | +0.40 / +0.19 | +0.00 / +0.00 | **reject** (bootstrap) |
| Global indexes (22, untradable) | +0.85 | +0.43 | 0.999 | skipped (8 names) | +0.84 / +0.82 | +0.94 / +0.67 | pass, but not implementable |
| Global ETFs (43, tradable) | +0.81 | +0.26 | 0.996 | 0.88 / 17, p=0.0012 | +0.78 / +0.75 | +0.04 / +0.51 | **reject** (bootstrap) |
| **UK (FTSE 250)** | **+0.65** | +0.00 | 0.981 | **0.69 / 72, p=0.0006** | +0.52 / +0.40 | **+1.12 / +1.39** | **PASS** |
| **Canada (TSX)** | **+0.77** | +0.00 | 1.000 | **0.76 / 82, p≈0** | +0.74 / +0.64 | **+2.36 / +2.81** | **PASS** |
| Australia (ASX 200) | +0.78 | +0.00 | 1.000 | 0.73 / 70, p=0.0001 | +0.70 / +0.62 | +0.00 / +4.10 | **reject** — inconclusive* |

\* Australia: two of three scaled-block paths returned exactly 0.00 = no trades
completed on that resample (blocks cutting the sample, not edge vanishing); the
completing path returned +4.59 and all fixed-48 paths passed. Recorded as a
rejection because the gate is frozen; interpreted as "path-robustness untested",
not "no edge".

## 2. Rejected hypotheses (other families)

| idea | ground | result | killer |
|---|---|---|---|
| Short side (fade bear rallies) | sp600 | +0.09 vs bar +0.43 | **PSR 0.008** — mechanism is asymmetric |
| Cross-sectional dip (xs_rank_roc_m bottom decile + SMA200) | sp600 | +0.23 vs bar +0.26 | PSR 0.105 |
| Crypto cross-sectional reversion | coinbase spot 1h/4h, maker | flat across buckets | zero-trial screen; 46–70bps costs |
| Volatility contraction (coiled -> expansion) | sp400 | compressed bucket WORST (+0.71% vs +2.52% at 20d) | zero-trial screen |
| Evolution search (6 universes, ~10k candidates) | ETF, crypto, sp600-150, megacap, sp500, 5m ETFs | **0 survivors, ever** | bar / beta-capture |

## 3. What the map says

The edge is **behavioural overreaction in mid-tier equities**, and it requires
**many imperfectly-correlated names**:

- **Megacaps fail** — too efficient, and only 8 holdout names (breadth can't run).
- **Midcaps pass** — US, UK, Canada; Australia strongly suggestive.
- **Smallcaps fail** — gross edge and breadth are there (0.65, p≈0) but cost
  stress decays fast (+0.19 at 3x) and bootstrap is flat: path-fragile.
- **Index/ETF baskets fail** — best breadth ever measured (0.88) yet bootstrap
  dies: 43 correlated instruments are ONE bet in costume. Correlation, not
  instrument count, is what the bootstrap is measuring.
- **Short side is absent** — consistent with a liquidity-provision story: you are
  paid for absorbing forced selling; there is no mirror-image forced buying.

**Replication across four independent markets** (different exchanges, currencies,
investor bases, sector mixes, regulators) with breadth 0.67–0.76 and p <= 0.0006
is the strongest evidence class in this project — stronger than the single-market
result the live system was deployed on.

## 4. Caveats on the record

1. **sp400 bootstrap is calibration-dependent.** The deployed pass has fixed-48
   median 0.00; it passes only under mechanism-scaled blocks, a change made AFTER
   deep-state failed the old sizing. Disclosed, controls re-verified, gate then
   frozen in both directions. UK and Canada pass under BOTH calibrations, which is
   what retires this concern — not an argument, a replication.
2. **The recalibration is not a ratchet.** It has since REJECTED two candidates the
   old sizing would have passed (global ETFs, Australia). It cuts both ways.
3. **Survivorship.** Every equity universe is current membership; delisted names are
   absent. The SMA200 gate blunts this (dead companies are rarely above their
   200-day average) but does not remove it. Point-in-time re-test required before
   capital.
4. **Foreign cost assumptions.** UK/CA/AU runs charged US-midcap costs. LSE/TSX/ASX
   spreads are wider. Cost stress at 3x (+0.40 to +0.64) suggests margin, but a
   foreign deployment needs real spread data.
5. **Fresh-fingerprint bars.** UK/CA/AU ran at bar 0.00 (first look). SRs of
   +0.65–0.78 clear any plausible debt, unlike sp400's +0.73-vs-+0.69 squeaker.

## 5. Method notes worth keeping

- **Screen free, then spend.** `explore_xs.py` / `explore_vol.py` run train-only,
  log nothing, and killed two whole families (crypto XS, vol contraction) for zero
  trials. In-sample tables are the "929 look profitable" stage — never evidence.
- **Hand ideas first, evolution last.** Evolution burns 50+ effective trials into a
  fingerprint and raises the bar for every later hand idea on that ground.
  (Learned the hard way: sp500 evolution ran before hand ideas.)
- **Write the prediction before the run.** Every probe above had one; the UK
  prediction ("survives, breadth ~0.6+, SR +0.4–0.8, watch cost stress") was
  confirmed on a market the strategy had never seen.
- **In-sample rank is anti-predictive at the top.** Independent confirmation:
  a published 1,152-strategy enumeration found its best in-sample strategy
  (Sharpe 2.01) ranked 807th out of sample. Same lesson our null results teach.
- **Counting survivors without deflation isn't a survivor count.** Testing N
  candidates against one out-of-sample period makes that period in-sample. The
  ledger exists to charge that debt.

## 6. Live status (unchanged by any of this)

Deep-state paper-trades the frozen spec on Alpaca account DEEPSTATE (PA39YN7UIO10)
via Oracle VPS cron, weekdays 22:15 UTC: recorder -> mirror -> next-open fills.
Graded against `PREREGISTRATION.md`: **60 closed trades**, PASS at mean net/trade
>= +0.30% AND win >= 60%, FAIL below +0.15% or 55%, one 30-trade extension.
Closed trades so far: **0**. Nothing in this document changes the deployed spec,
which stays frozen until the forward verdict.

## 7. Open questions

- Germany (`dax_mid`) — built, unrun. Fifth market.
- Australia re-test with a wider universe or a different block size chosen on
  principle *before* looking (the current result is inconclusive, not negative).
- Point-in-time universe re-test (delisted names included) — required before capital.
- Time-conditioning: does the edge concentrate in high-VIX regimes? Sizing
  question, one trial on sp400.
- Real foreign spread data before any non-US deployment.

### §8 update (2026-08-08, later)

Search-control failure root-caused and fixed: (1) parsimony penalty was
absolute-scaled — negligible on planted controls, crushing on real data —
now scale-relative; (2) coverage-aware cell floor (15% of attemptable cells);
(3) random immigrants vs population collapse; (4) budget 10x24 -> 20x48.
All tuned on the control (planted answer known), never on real data.
Post-fix, on Blake's machine: negative 0 survivors, machinery PASSED,
search control RECOVERED the planted mechanism (lt(1.24, volz), 3 nodes,
stable 6 final gens, survived +21.35 vs bar +11.34). The judge was not
modified. The "6 universes / 0 survivors" footnote weakens accordingly:
future nulls from this searcher are meaningful statements about the ground.
# Distress-Volatility — findings, 2026-08-10

**Rule (unchanged across every ground below):**
`and(gt(pctile_rank(atr_pct, n=252), 0.9), lt(close, roll_mean(close, n=200)))`
`--tf 1d --stop 99 --max-hold 40 --anchor 26`

In words: buy a name whose ATR sits in the **top decile of its own trailing
year** AND which is **below its 200-day average**. Exit on the first close
above the 26-day EMA, else after 40 bars. No stop.

**Provenance.** Not from a paper or a public algorithm. It fell out of
`explore_vol.py`: unconditionally the highest-ATR bucket had the *best*
forward returns (+2.52% at 20d), but gated to UPTRENDS that bucket dropped to
+0.80%. The difference implied the high-vol winners were the ones *below*
trend. The `--below-trend` screen then showed a steep monotone gradient
(+3.49% at 20d, +7.72% at 40d for the top decile vs +0.43%/+0.98% for the
calmest), which earned the first trial.

**Mechanism story.** Distress premium: forced sellers (margin calls,
tax-loss harvesting, index deletion, mandate limits) sell regardless of
price; whoever absorbs that flow is compensated. Same liquidity-provision
economics as deep-state, but the mirror setup — chaos in broken names rather
than sags in healthy ones.

---

## 1. All ten grounds (base rule, verified from run.json artifacts)

| ground | SR | bar | PSR | breadth | cost 2x/3x | bootstrap (scaled) | verdict |
|---|---|---|---|---|---|---|---|
| **Japan (Nikkei)** | **+0.76** | 0.00 | 1.000 | **0.91 / 35, p≈0** | +0.74 / +0.71 | +0.45 | **PASS** |
| **Germany (MDAX)** | **+0.43** | 0.00 | 0.998 | 0.79 / 19, p=0.0096 | +0.40 / +0.35 | +0.42 | **PASS** |
| **Korea (KOSPI)** | **+0.38** | 0.00 | 0.995 | 0.73 / 26, p=0.0145 | +0.35 / +0.33 | +0.26 | **PASS** |
| **UK (FTSE 250)** | **+0.33** | 0.00 | 0.998 | 0.62 / 92, p=0.014 | +0.26 / +0.20 | +0.51 | **PASS** |
| Taiwan (TWSE) | +0.69 | 0.00 | 0.991 | 0.88 / 16, p=0.0021 | +0.59 / +0.50 | +0.24 (need +0.35) | reject |
| India (Nifty) | +0.66 | 0.00 | — | — (too few holdout names) | — | — | reject |
| Australia (ASX) | +0.35 | 0.00 | — | — | — | 0.00-ish | reject |
| Canada (TSX) | +0.43 | 0.00 | — | 0.85 / 72 | — | **0.00** | reject |
| US midcap (sp400) | +0.82 | +0.87 | 1.000 | — | — | — | reject (bar) |
| US smallcap (sp600) | +0.45 | +0.53 | — | — | — | — | reject (bar) |

**Positive SR on all ten grounds. PSR ~1.000 wherever measured. Four clean
gauntlet passes on four independent markets (UK, Germany, Japan, Korea) —
three continents, four currencies, four regulatory regimes.**

## 2. How the failures failed (this matters)

- **Both US grounds lost to the BAR, not the data.** sp400 +0.82 vs +0.87 and
  sp600 +0.45 vs +0.53 — both would have passed against a zero bar. Those
  grounds carry 15+ and 9 effective trials respectively, mostly from
  deep-state work and from this family's own refinement attempts. The
  deflation is doing exactly its job; it is not evidence of absence.
- **Bootstrap is the dominant killer elsewhere** (Canada, Taiwan, Australia).
  Canada returned literal 0.00 paths = *no trades completed on the resample*,
  which is a measurement failure, not a demonstrated absence of edge. Taiwan
  missed narrowly (+0.24 vs +0.35) with all paths completing.
- **India died on breadth** — too few holdout names accumulated enough trades,
  so the gate could not run.

## 3. Refinement attempts — all four made it worse (recorded so nobody retries)

| variant | ground | SR | bar | outcome |
|---|---|---|---|---|
| base | sp600 | +0.45 | +0.53 | reference |
| + stabilized (above 10-bar low) | sp600 | +0.35 | +0.60 | worse |
| + volume confirmation (volz>1) | sp600 | +0.51 | +0.65 | raw up, **net further from passing** |
| + depth (>20% below SMA200) | sp600 | **+0.92** | +0.69 | best SR, killed by bootstrap [0,0,0] |
| hold 40 -> 15 bars | sp600 | +0.31 | +0.73 | much worse |

Two lessons. **(a)** The volume result is the canonical trap: raw SR rose
0.45 -> 0.51 while the bar rose 0.53 -> 0.65, so spending the trial moved it
*away* from passing. Raw-SR comparisons across variants are how noise gets
promoted. **(b)** Cutting the hold from 40 to 15 bars cost two-thirds of the
edge (+0.92 -> +0.31 on the depth variant's ground). **The premium requires
long holds** — you are paid for sitting through the ugly part.

That last point also explains the bootstrap failures: long holds are exactly
what block resampling cannot reconstruct. The gate and the mechanism are in
structural tension here, and no threshold change should be used to resolve it.

## 4. Caveats — read before ever sizing this

1. **Survivorship bias is worse here than for any other idea tested.**
   "Broken, high-volatility midcap" IS the delisting profile. Every universe
   is current membership, so the bucket is enriched with names that survived
   their distress by construction. Deep-state's SMA200 gate partly insulated
   it; this rule deliberately inverts that gate and has no such protection.
   **Point-in-time re-test is mandatory before capital.**
2. **All four passes ran at a 0.00 bar** (first look at each ground). They
   clear any plausible debt, but no deflation was actually applied.
3. **Foreign cost assumptions are US-midcap.** Distressed foreign midcaps
   trade wide. UK's cost stress (+0.26/+0.20) is the thinnest of the four
   passes and is the first thing that would break in reality.
4. **No family-wise correction across grounds.** Ten grounds, four passes;
   the ledger deflates per fingerprint, not across a campaign.
5. **+0.33 to +0.76 is thin.** Deep-state validated at +0.65 to +0.77 with
   bootstrap clearing both calibrations everywhere it passed.

## 5. Status — CLOSED (superseded; see DISTRESS_VOL.md section 6)

**Dead. Zero honest passes on ten grounds; pre-registered Gate A failed
0/5** (base genome, us_sp600, five hash-keyed splits: SR median +0.41,
range [+0.40, +0.46], bar +0.76 -- run 20260811_004913). The four foreign
"passes" above ran at 0.00 luck bars (fingerprints carrying one trial;
bar formula returns 0 for n < 2); charging the family's real debt (5
variants, 14 peeks) puts the minimum bar at +0.89, above the best foreign
SR (+0.76). The SURVIVORS.md rows for uk/de/jp/kr at bar +0.00 are
superseded by this closure. Full correction and what-was-learned:
DISTRESS_VOL.md section 6. Keepable finding: same entry family and exit,
ABOVE the 200-day (deep-state) clears every gate; BELOW it prints a
stable +0.4 that clears nothing honest anywhere -- the premium is for
absorbing sags in healthy names, not chaos in broken ones.

# Addenda — closures recorded 2026-08-11

## Open-gap intraday family: CLOSED 0-for-3

Registered one-look holdout (explore_open_gap.py --holdout-cell, cell
fixed pre-look: gap <= -2 ATR, 09:30 auction entry, 120m exit, 25 bps,
pass = net > 0 AND t >= 2): net -0.442%/trade, t = -0.70, win 48% over
95 trades / 82 sessions (2022-12-30 .. 2025-12-30). Train reference was
+0.191%. By year: 2023 +0.91%, 2024 +0.50%, 2025 **-2.60%** -- the edge
did not fade, it inverted; buying the auction on 2-9 ATR gap-downs is
being the counterparty to real news, and 2025 collected. Daily-bar gap
variants previously 0-for-2 vs bars ~+0.9. Family closed.

## Rotation, sp500 PIT check: INCONCLUSIVE, leaning credible

Registered two-run comparison (test_weekly_rotation.py sp500pit mode,
TRIALS=14): survivor mode holdout +1.15 SR, +2.50 sd above matched null
(99.6th pct) but at the null MEDIAN in train (68.8th) -- one-regime
smell. PIT mode (863 names, membership-gated rule AND null, departed
names 5.4% of position-slots): holdout +0.67 SR, +1.48 sd (97th pct),
and above its null in BOTH windows (94.8th train / 97.2th holdout) --
the script's own verdict flipped to "weak but persistent." Neither
registered trigger fired (BIAS-DRIVEN needed PIT < +1.0; SHAPE ROBUST
needed PIT >= +2.0). Read: the edge attenuated but did not collapse when
dead names were restored, and part of survivor-mode's regime-dependence
was the NULL being survivorship-inflated (random picks from
guaranteed-survivors earn +0.99 in train; restore the dead and random
earns +0.26 while the ranking still finds the live names). CORRECTION
2026-08-13: the "+2.72 sd" sp400 figure has NO primary source -- it
appears nowhere in the repo except this addendum's own assertion; it
entered the record via conversation, uncommitted. The only reproduced
sp400 monthly result (2026-08-11 run) is holdout SR +0.66, 29.4th pct,
-0.51 sd vs its turnover-matched null: NOT a pass. Separately, the
name rotation correlates +0.869 with the industry-ETF rotation (same
edge twice) and is RETIRED as a duplicate -- the ETF leg (+1.92 sd
holdout, honest 30-trial bar +0.36, cleared) is the one under paper
test per ROTATION_PREREG.md. The sp400 PIT verdict is therefore MOOT
for trading; the Norgate/Sharadar purchase case now rests on
deep-state Gate C and the distress PIT completion only.

## Options expression layer (deep-state) -- CLOSED 2026-08-13
Screen: replay frozen genome sp400+sp600 (32,453 trades), reprice each as
60d BS call, IV = 21d trailing RV x VRP, delta-equivalent sized vs delta-1
stock null. Grid: {atm,itm} x VRP{1.00,1.15,1.30} x spread{3,6,10}%/side.
Rule (pre-stated): ALIVE iff >=3/4 honest cells (VRP>=1.15, sp>=6%) incl.
(1.15,6%) anchor beat stock. Result: 0/18 cells beat stock anywhere.
|z|=0.930 vs 0.80 walk baseline -- drift edge, not vol edge; realized moves
do not exceed implied by enough to pay spread+VRP toll. Options expression
closed for deep-state; no chain data purchase. Selftest recovered both
planted answers (null->DEAD, 2x-vol->ALIVE). scripts/kill_test_options_
expression.py, out/options_killtest.json. Corollary: analyst-headline
options ideas closed a fortiori (published family + weaker signal + event-
inflated IV cannot clear a toll deep-state cannot).


## Crypto intraday 15m (coinbase_liquid_v2) -- CLOSED CONDITIONALLY 2026-08-14
Registered evolutionary search: 28 USD pairs 2021-06 -> 2026-08, 15m base
(1h/4h allowed), long/flat, 24h wall-clock hold cap, taker/taker modeled at
25 bps commission (70 bps round trip all-in). 0 survivors of 6 candidates
vs bar +1.70; this holdout now carries 54 effective trials. Evolution
abandoned 15m by gen 1 and camped on 4h -- same flight-to-coarse as
us_liquid_5m: at these tolls sub-hour holds are unmineable. All finalists
momentum-shaped; train stagnated at +0.136 for 17 generations; best
holdout -1.08. Prereg was signed post-run (process violation, noted in the
prereg itself). Account taker tier UNVERIFIED at close-out: if >= 25 bps the verdict stands conservatively, if < 25 it is not conclusive and the seam reopens. Tier lookup owed before any future crypto ground or redeploy. runs/20260814_124328.

## Monthlow dip family -- CLOSED 2026-09-01
MONTHLOW_PREREG.md. Fresh 21d closing low AND >= 10% below 21d high, buy
next open, +5% take-profit (target_pct gene, added 2026-09-01), 20-bar cap,
no stop. us_sp600, 5 hash-keyed splits each.
| genome | median SR | range | bar | splits | trades/split | run |
|---|---|---|---|---|---|---|
| monthlow_dip | +0.19 | [+0.13, +0.26] | +0.87 | 0/5 | ~5,100 | 20260901_130125 |
| monthlow_dip_healthy (+SMA200) | +0.28 | [+0.21, +0.45] | +0.94 | 0/5 | ~1,300 | 20260901_142317 |
Neither pass. Healthy variant beat base (+0.09) but not the bar, so NOT
INTERESTING per rule. Read: fourth dip shape dead on sp600; health gate
again moves SR in the right direction; capped upside + 20-bar hold prints a
stable +0.2 vs deep-state's +0.59 on the same ground. Confirms "the premium
requires long holds" (DISTRESS_VOL sec 3). sp600 holdout now 24 trials.
Prereg signed late (split 1 started), recorded in the prereg. Family closed.

## Monthlow dip family, sp500 ground (Amendment 1) -- CLOSED 2026-09-01
| genome | median SR | range | bar | splits | trades/split | run |
|---|---|---|---|---|---|---|
| monthlow_dip | +0.34 | [+0.28, +0.36] | +1.19 | 0/5 | ~3,500 | 20260901_145616 |
| monthlow_dip_healthy | +0.30 | [+0.24, +0.40] | +1.20 | 0/5 | ~930 | 20260901_170907 |
Note vs pre-run prediction (base <= +0.15): base printed HIGHER on sp500
than sp600 (+0.34 vs +0.19), and the SMA200 gate added nothing here (it
added +0.09 on sp600). Read: the gate only pays where below-trend junk
exists to exclude; on large caps it is near-redundant. Raw dip premium
~+0.3 exists on both grounds but clears no honest bar anywhere. sp500
holdout now 75 trials. Family closed on all grounds; no further looks.

## sp500 deletion flow -- frozen cell FAILED 2026-09-01 (0 trials)
explore_index_deletion.py. 385 deletions 2009-2026, 119 scorable (yfinance
cannot fetch delisted paths -- 266 events missing, all numbers biased UP;
distress cell is where the bias binds hardest). Train: distress (n=26)
T->+60 SPY-adj +9.3% [t +0.9] -- FAILS frozen t>=2. No tail look taken.
Shape matches mechanism (sag into T, T-1 +2.6% = forced sell front-run,
recovery after) in both distress and non-distress blocks, but unscorable
at this coverage. Ground closed. Pre-committed next: sp600 deletion study
on Norgate PIT with delisted histories -- its own frozen study, not a
retry of this one.

## Crypto funding-extreme absorption -- screen DEAD 2026-09-01 (0 trials)
explore_crypto_funding.py, Coinbase INTX funding 2023-05->2026, BTC+ETH,
maker 46bps. Primary (fund3<=p10 AND ret3<0, +5d): -0.12% [t -0.2] n=84
on train -- FAILS, no tail look. Funding deciles show zero forward-return
gradient at daily hold; the liquidation-aftermath story does not survive
its own free proxy. Mirror (short) -2.07% [t -3.5]: short-side asymmetry
confirmed again. Funding archive (out/funding_*.csv) retained + growing.
Kraken venue's +1.40 [t +1.2] on 1y was noise, superseded. Seam closed at
daily granularity; anything faster is the archived-data class (Kalshi).

## EDGAR secondaries CORRECTION 2026-09-01: date-parse bug
All prior EDGAR numbers (primary +0.00, run-up +1.07 [t +8.3], distress
+5.08 [t +1.8]) were computed on MONTH-precision dates (form.idx offset
bug, assistant error) -- invalid in both directions, prior entry void.
Refetched day-precision, frozen study re-run as its FIRST valid look.

## EDGAR distress-issuer raise -- DEAD 2026-09-01 (0 trials)
Corrected-date study. Primary (all secondaries) legitimately dead: +0.19
[t +1.1] n=3,232 train, no tail look. Distress-issuer cell (train +3.12
[t +2.0] n=132, seen twice incl. bug era, so tail-ONLY design): tail
+0.09 [t +0.1] n=47. DEAD. Post-2021 distress raises are not absorbed
profitably. EDGAR event pipeline (5,110 day-precision 424B events,
self-updating via refetch) retained as infrastructure for the analyst
leg. Seam closed.

## Multi-horizon sign vote (mh_vote) -- family DEAD 2026-09-09 (15 trials)
MH_VOTE_PREREG.md, coinbase_daily_30 (coinbase_liquid_v2, 2022-01->
2026-06, spot taker, 1d), validate_genome --splits 5, runs 20260909_*.
Signal: four DISJOINT segment sign votes (bars 0-7/7-14/14-30/30-60,
vol-scaled dead zone), score in [-4,+4]; Donchian 20d cross as entry.

- base_donchian20: median SR -0.84 [-1.05,-0.36], 57-66 tr/split, 0/5.
  Dead as pre-stated. Baseline level set.
- vote_alone: median SR -2.47 [-5.03,-1.58], 37-46 tr/split, PSR <=
  0.13 everywhere, 0/5. WORSE than bare Donchian: entering after 2+
  weeks of unanimous uptrend bought tops. Direct evidence AGAINST the
  premise -- high trend-consistency scores predicted reversal, not
  continuation, on this ground.
- gate2 (the idea): 0/5, trades collapsed ~60 -> 12-20 per split with
  no improvement in survivors (pooled PSR 0.04-0.21). The vote
  decimated; it did not select. Printed median -923.53 is a DISPLAY
  ARTIFACT (all-stop-out cell, std ~ 0.003; fixed by the v0.1.8 clip),
  and one split's +0.00 was zero eligible cells, not breakeven. Both
  numbers' VERDICTS stand via pooled PSR, which never had the bug.
- gate4: run 20260909_161032. THREE trades total across 5 splits
  (1/0/0/1/1); every split zero eligible cells, printed +0.00 (the
  v0.1.8 artifact, live specimen). Unanimous +4 at a fresh 20d-high
  cross almost never co-occurs on this ground. Trade-starved as
  pre-stated, and moot regardless -- the sizing ladder was conditional
  on gate2 being INTERESTING. Trials charged: all four runs (ledger
  shows 18 effective on this holdout incl. synthetic-era smoke).

Family CLOSED on this ground per the decision rule -- both parents dead,
combo dead, nothing to size. mh_vote atom stays in the crypto adapter as
vocabulary (it is a computed feature, not doctrine). NOT licensed by this
close: sign-flipping the vote (fading high scores) -- that is a NEW
family owing its own prereg, and it starts skeptical because this
holdout leaked into its motivation. Windows/dead-zone re-tuning on this
ground: same prohibition, per the STOP clause.

## Breakout family, sp400 ground -- DEAD 2026-08-14 (4 trials)

Prereg BREAKOUT_PREREG.md (signed late but pre-result, 41aa9f4; violation
recorded there). sp400, --splits 5, all four 0/5:

| genome | run | 5-split median SR | holdout trades/split |
|---|---|---|---|
| breakout_donchian20 (control) | 20260814_133352 | -0.07 | ~2,650 |
| breakout_donchian55 (control) | 20260814_140304 | -0.14 | ~1,440 |
| breakout_compress | 20260814_143209 | -0.24 | ~1,140 |
| breakout_rvolconf | 20260814_163614 | -0.16 | ~1,050 |

Family CLOSED on sp400 per the decision rule; neither mechanism variant
beat the decayed baseline. rvolconf dead -> the analyst-price-target leg
gated on it is CLOSED with it (no data spend). sp600 half of the prereg
(4 candidates) was never run: recorded here as ABANDONED, not run-and-
hidden; running it now would be a fresh look owing a note in the prereg.

## Seconds-scale dip timing (BTC 1s) -- DEAD BY MECHANISM 2026-09-18 (0 trials)

scripts/dip_hazard.py, 48h / 989k Coinbase BTC-USD ticks, memoryless and
rising-hazard planted controls both recovered. 1s hazard P(dip ends | it
lasted k) never rises: 0.68 -> ~0.50 (flat=break), ~0.25-0.27 (flat=hold).
No exhaustion clock. "Wait the train-window average dip, then buy":
-0.09 bps gross @5s (break), -0.08 bps (hold); no k with n > 30 clears
1 bps gross vs ~50 bps taker RT. Dead by mechanism, not just costs; the
Kalshi wrapper idea closes with it. Off-repo screen, ledger not charged.

## Dip-count exhaustion (crypto minute-scale) -- REAL BUT UNTRADEABLE 2026-09-18 (0 trials)

scripts/dip_count_hazard.py (chain = consecutive lower-low dips; planted
controls recovered). Flat at <= 15s. At 1m-15m a weak, consistent
gradient: P(rebound | N) climbs ~4-5pp over N=1..5 on BTC (60s .486 ->
.535) and replicates on ETH/SOL/XRP/DOGE (5/5 assets). Best cells pay
3-16 bps vs ~70 bps taker RT (~15 maker): an order of magnitude short.
Hourly: present but low power. Daily: no read (sample-starved; raw tables
were pure bull-market drift). N=4 kink recurs across views -> covered by
runlen4 (see next entry). Off-repo screens, ledger not charged.

## Runlen crypto daily family -- DEAD 2026-09-18 (4 trials) -- PROCESS VIOLATION

**Violation, recorded not backfilled:** prereg/RUNLEN_PREREG.md was never
signed and was not committed before the four runs below; genomes and
prereg sat untracked until this entry. Results stand as observed; the
family gets no benefit of the doubt.

coinbase_daily, --splits 5, all 0/5:

| genome | run | 5-split median SR | holdout trades/split |
|---|---|---|---|
| runlen2 (2 down closes) | 20260918_014452 | -0.52 | ~560 |
| runlen3 | 20260918_020535 | -0.29 | ~345 |
| runlen4 | 20260918_022627 | -0.18 | ~190 |
| runlen3_deep (+3-day move bottom 10%) | 20260918_032726 | -0.59 | ~75 |

Dose-response: SR improves with k (2 -> 3 -> 4) but never crosses zero;
runlen3_deep worse than runlen3, so the depth filter adds nothing. The
minute-scale exhaustion gradient does not survive to a tradeable daily
edge. Family CLOSED; the dip-count seam is fully closed with it.

## Single-day dip-buying, US + intl equities -- SEAM CLOSED 2026-10-25 (off-ledger screens)

Idea: S&P name drops > X% in a day -> buy -> ride the rebound. Ten
screens, all off-ledger event studies with pre-stated rules in the script
headers; outcome measured vs SPY or vs the same-day index average.

| test | commit | result |
|---|---|---|
| dip5: fixed >5%, sp500 survivor vs PIT | (untracked) | survivor H20 t +6.3 -> PIT t -1.5, 2018+ t -2.9. VOID (41% dead-name coverage); direction: survivorship was the edge |
| dipz: drop >= 3x lagged ATR, sp400 kill-only | 165f4b4 | t -0.29, both halves < 0. CLOSED |
| dipgap: gap vs intraday drop split | dea8104 | spread WRONG sign on sp600/400/500. CLOSED. **Prereg unsigned at run (violation, recorded)** |
| dipband: 2%-X bands, close entry | eeec2fc | passes on sp400/600 only, sp500 PIT negative everywhere = survivorship fingerprint |
| dipbase: bands vs same-day index avg | 706e441 | dose-response rises every step on sp400/600, not on sp500 PIT; indistinguishable from asymmetric survivorship. Open only for Norgate PIT |
| dip_features: 17 features + GBM per index | ee79943 | NO SIGNAL (sp500 PIT model t +1.5). sp400/600 model t +6..+8 = log_dollarvol LOOK-AHEAD via current membership (small-then names that grew into the index) |
| market_trend_dips: WEAK (index < 200dma) vs STRONG, 8 intl | be599a3 | passed barely: 6/8, t +2.25 |
| market_trend_fresh: same spec, 6 fresh markets | 3a73f2b | DOES NOT REPLICATE: 3/6, -13 bps t -0.92. be599a3 = luck |
| dip_combo_search: 19,635 combos x H10/20 | dce4200 | none pass; discovery max t ~4-5 = null max |
| dip_combo_classic: +RSI/BB/MACD/stoch/MAs, 64,875 combos (look #2) | 7eeb903 | none pass |

Durable lessons:
- Current-membership lists manufacture dip-rebound edges. Any feature
  that proxies "will still be in the index" (small size, low liquidity,
  deep drawdown that later recovered) wins on survivor lists and becomes
  a severe falling knife on PIT data (big-drop & low-dollarvol combos:
  -350..-490 bps per 20d, t -7 on sp500 PIT 2018+).
- Same-day index baselines cancel uniform survivor lift, not the
  asymmetric part (big droppers delist most).
- Price/volume/classic-TA separators exhausted. Remaining levers: event
  data (earnings dates, news, downgrades), Norgate PIT sp400/sp600,
  deep_state forward paper (the multi-day dip edge already in the book).

## Insider-buys-the-dip (SEC Form 4) -- FAIL 2026-10-25 (off-ledger screen)

scripts/fetch_insider_buys.py + scripts/insider_dip_test.py, commit 647e052
(spec committed before the run). 191,955 open-market purchases (code P,
>= $25k, officers/directors), 11,888 tickers, 2006-2026; median filing lag
2 days. Dip = -10% over 10 trading days; INSIDER = purchase filed in the
prior 5 days; CONTROL = same dip, no insider filing in 20 days; 60-day hold,
outcome vs equal-weight index average.

| ground | MAIN spread 60d (all) | 2010-17 | 2018-26 |
|---|---|---|---|
| sp500 PIT (decides) | +74 bps t +0.71 | +253 t +1.42 | -74 t -0.59 |
| sp400 | (contaminated, see note) | | |
| sp600 | -152 t -1.20 | -385 t -2.30 | +41 t +0.22 |

LEVEL (insider dips vs index, sp500): +57 bps t +0.61. Clusters (2+
insiders) negative on sp500/sp400. Insider-dip vs insider-no-dip: no
difference -> the dip adds nothing. FAIL by the pre-stated rule.
Note: sp400 row (-1271 bps) is a bad Yahoo price; this script lacked the
|fwd| > 200% glitch filter the dip scripts use. Verdict unaffected.
Read: the insider-purchase effect likely lives below S&P size; at S&P
names a post-drop insider buy is largely priced in.

### Day summary 2026-10-25
Twelve tests of "buy the dip, ride the rebound" on S&P 400/500/600 plus 14
non-US markets: fixed %, volatility-scaled, gap vs intraday, drop bands,
bands vs index, 17-feature model, 39k and 130k indicator-combo searches,
market-regime (passed 8 markets, failed 6 fresh ones), insider buying.
All failed. Recurring killers: survivorship in current-membership lists
and multiple-testing luck. Remaining levers, if ever reopened: 8-K Item
2.02 earnings dates (no-news residual dip, innocent-bystander dip),
Norgate PIT sp400/sp600. deep_state forward paper continues.

## Tax-loss C2 placebo + cost gates -- FAIL 2026-10-25

scripts/validate_taxloss.py, prereg/TAXLOSS_PREREG.md (commit fb1200a or
earlier). Cell unchanged from check_c2_cohorts.py (sp600 current list).
GATE 1 placebo FAILS as frozen: December ranks #2 of 12 by cohort mean
(+7.47%, t +3.43, 14/16) behind July (+13.98%, t +1.21, one outlier year).
December is #1 by t, but re-ranking by t after the look is not allowed.
GATE 2 cost passes (+6.75% at 3x). Context: sp500 membership-gated Dec
+1.35% t +0.34, rank #6/12; sp400 Dec rank #2. Every sp600 month averages
+2.5% = survivor lift. Read: survivorship + concentration; C2 CLOSED.
Only a Norgate PIT sp600 run could reopen it, as a new look.

## Spinoff day-20 entry -- VOID (n) 2026-10-25, strongest signal of the day

scripts/fetch_spinoffs.py + scripts/spinoff_test.py (EDGAR 10-12B 2006+,
CIK->ticker via Form 4 data). 521 registrants, 395 with symbols, Yahoo
prices for 195, 142 usable (< 150 pre-stated minimum) -> VOID.
Buy close day 20, hold 120d vs IWM, 40 bps: +14.3% t +4.15; pre-2016
+17.2% t +2.97 (n 51); 2016+ +12.2% t +2.88 (n 91). Forced-selling window
days 0-20: -0.0% vs IWM -- the hypothesised dip did NOT appear; signal
looks like the published long-run spinoff premium, not a dip rebound.
Caveats: ~50% price coverage (acquired + bankrupt spinoffs missing), and
the >= 140-bar requirement drops fast deaths. NEXT: Norgate delisted
prices for the missing ~190 spinoffs, rerun unchanged.

## Spinoff rerun with Alpaca fallback -- PASS as frozen, weak on clean data 2026-10-25

coverage_probe.py: Alpaca returns full 2016+ history for 13/13 known
deaths/buyouts (SIVB, FRC, SBNY, BBBY, ATVI, TWTR, CELG, XLNX, PXD, HES,
WBA, JNPR, X) -> free survivorship repair for 2016+. Caveat: recycled
symbols (BBBY runs to 2026 = a different company); scripts must cut at
long gaps before relying on Alpaca for dead names.
spinoff_test.py --fallback alpaca (commit 2c3bd69, spec unchanged): +50
spinoffs recovered, n 181. ALL +8.4% t +2.69 -> PASS by the frozen rule.
BUT 2016+ (coverage ~95%) fell from +12.2% t +2.88 to +3.3% t +0.94 once
dead spinoffs returned; the pass rests on 2006-15 (coverage ~35%).
Forced-selling window -0.4% (no dip). Read: survivorship inflated it; on
clean data the spinoff premium is small/insignificant. Not for capital;
forward paper optional.

## Factor portfolio (S&P 500 top-20 monthly, survivorship-free) -- FAIL 2026-10-25

scripts/factor_portfolio.py, commit 2d2d826. S&P 500 PIT membership +
Alpaca prices incl. delisted (730 of 863 names), 2017-02 -> 2026-05,
112 rebalances, 10 bps/side, recycled-ticker gap guard.
PRIMARY MOM+LOWVOL: +7.5%/yr, Sharpe 0.61, -4.4%/yr vs equal-weight
(t -1.07), halves -3.8% / -5.0% -> FAIL. Context: MOM alone +18.2%/yr,
Sharpe 0.82, +7.2%/yr vs EW t +1.31 (not promoted -- context row);
LOWVOL -3.6%/yr vs EW; market switch worse. EW +11.6%, SPY +15.5%
(Sharpe 1.00). Read: low-vol fought growth leadership; SPY beat EW by
~3%/yr this decade, a headwind for any pick-from-the-list strategy.
Monthly returns saved (data/factor_portfolio_returns.csv) for an
industry_rotation dup check. Next candidate: quality from SEC financial
statement data sets.

## Turbo momentum (big-cap + vol-managed) -- primary FAIL; MOM_BIG strongest of the day 2026-10-25

scripts/turbo_portfolio.py, commit 8b99af4. Same survivorship-free S&P
500 machine; BIG = top 100 by 63d dollar volume; VM = scale to 15% target
vol (cap 1.5x, 4%/yr leverage cost). PRIMARY MOM_BIG_VM: +13.7%/yr,
Sharpe 0.95, max DD -13.7%, -1.8%/yr vs SPY t -0.54 -> FAIL. VM averaged
0.69x exposure (15% target << momentum's ~24% natural vol): cut drawdown,
gave up return -- target mis-set, not a dead lever.
Context: MOM_BIG +24.3%/yr, Sharpe 1.00 (= SPY), max DD -21.0% (SPY
-22.9%), +9.0%/yr vs SPY t +1.71 -- best risk/return of the day, not
significant, context row on twice-used data. Only clean test left is
forward: Alpaca paper bot for MOM_BIG (+ optional pre-registered VM with
24% target) proposed.

## Turbo momentum out-of-sample 2010-2016 -- does NOT replicate 2026-10-25

scripts/turbo_oos.py, commit 7fe239d. Frozen MOM_BIG and MOM_BIG_VM24
(24% target set before the run) on 2010-01 -> 2016-12 (no prior portfolio
test touched these years). S&P 500 PIT membership + Yahoo prices (member
coverage 338/497 in 2010 rising to 408/506 in 2016; buys only the 100
largest, where missing names matter least).
MOM_BIG +15.6%/yr Sharpe 0.94 (+2.3%/yr vs SPY t +0.77); MOM_BIG_VM24
+16.7%/yr Sharpe 0.92 (+3.7%/yr t +0.93); SPY +13.6%/yr Sharpe 1.08.
Both beat SPY on return, both fail the Sharpe >= SPY rule -> neither
replicates. Read: giant-stock momentum's extra return is extra risk
(higher-beta market), not an edge; 2017-2026 was the mega-cap decade.
Implication: leverage the best-Sharpe asset (SPY) directly, with a trend
switch -- testable on 1993+ SPY history.

## Residual momentum FAIL + last-5-years rescore 2026-10-25

scripts/residual_momentum.py: RESMOM_BIG last 5y (2021-06 -> 2026-05)
+5.2%/yr Sharpe 0.38 vs SPY +14.0%/0.93 -> FAIL (pre-stated).
scripts/last5.py rescored all saved portfolios on the last 5y vs SPY
leveraged to equal vol (4%/yr borrow): MOM +28.8%/yr Sharpe 1.08 beats
same-risk SPY +20.0% (t vs SPY +1.88); MOM_VM +15.4% Sharpe 1.07 DD -12%
beats +13.2%; MOM_BIG +27.7% beats +21.5%. Quality, lowvol, combos, resmom
all lose. Caveat: t < 2, AI mega-cap era; 2010-16 OOS lost on Sharpe.
Next: forward Alpaca paper bot, MOM + MOM_VM.

## Blow-up scan (accumulation / squeeze / laggard) -- all FAIL 2026-10-25

scripts/blowup_scan.py, commit 5fd7d8d. S&P 500 PIT, last 5y deciding.
Target: up >= 50% in 6 months (base rate 2.4% last 5y). Lift / t (NW):
ACCUM 0.59x -1.61 (+3.9%/yr), SQUEEZE 1.08x +0.14 (~2 picks/mo),
LAGGARD 1.21x +0.57 (-5.2%/yr) -> all FAIL. Context: MOM 3.61x t +3.17,
+26.6%/yr vs same-risk SPY +19.7% -- momentum is the best blow-up finder.
Limit: large caps rarely blow up; next = broad US universe incl. delisted.

## Exit rules for all-US steady momentum -- FAIL, no stop helps 2026-10-25

scripts/exit_rules.py. Rule picked on 2017-21 by Sharpe: NONE (hold the
month). Last 5y: NONE +23.0%/yr Sharpe 0.79 vs same-risk SPY +22.3%, SPY
Sharpe 0.91 -> FAIL (Sharpe). Every stop lowered return in both periods:
VOLSTOP (3x own monthly vol) +21.0%, TS35 +18.0%, TS20 +16.2%, BUFFER
(keep while top 60) +21.8% with ~half the trades, MA50 +3.3% (31 trades
per month). Read: these names rebound after dips; selling locks in losses.
The problem is the picks (momentum = levered beta), not the exits.
Next: earnings surprise (10-Q), alone and with momentum.

## Earnings surprise (SUE) at 10-Q filing date -- FAIL 2026-10-25

scripts/fetch_earnings.py + earnings_test.py, commit d4c1841. SEC
companyfacts, first-filed quarterly net income (no restatements), seasonal
surprise / 8q std. 108,964 surprises matched to prices (4,194 stocks).
Event = 10-Q/10-K FILING date (2-4 weeks after the press release).
Drift (top-minus-bottom decile, 3m after filing): 2017-21 +0.05% t +0.04;
last 5y +1.71% t +1.30 -> no drift left at filing date.
Last 5y: SUE_MOM (primary) +12.3%/yr Sharpe 0.60 vs same-risk SPY +18.3%
-> FAIL; SUE +2.2%. Next: re-time to 8-K item 2.02 (announcement) date.

## Momentum add-ons (regime/FIP/cluster/volume/invvol) -- FAIL 2026-10-25

scripts/momentum_plus.py, commit 93d643c. Steady momentum all-US base.
Selected on 2017-21 by Sharpe: REGIME (only add-on > BASE 0.98, at 1.00).
Last 5y: REGIME +17.6%/yr Sharpe 0.70 vs same-risk SPY +20.5% -> FAIL.
Non-selected, last 5y: INVVOL +29.1% Sharpe 1.02 DD -22.6% (vs same-risk
SPY +20.5%); FIP +24.4% Sharpe 1.00 DD -19.0% (vs +18.6%) -- both beat
SPY but both lost to BASE in 2017-21 -> forward-paper candidates only.
VOLUME worst (+9.5%), drags FIP_VOL to +16.7%. HEDGED skill check +4.4%/yr
t +0.41, pick beta 1.32 -> return is mostly levered market exposure.

## Insider clusters + same-month seasonality -- both FAIL 2026-10-25

scripts/insider_season.py, commit d782555. Both periods required.
INSIDER (3+ officers/directors buying >= $25k within 30 days, signal =
3rd filing date; >= $5, >= $5M/day; 30 bps): 4,749 clusters since 2015,
2,203 matched. Drift vs SPY: 2017-21 3m +3.1% (median +0.2%) t +0.48;
last 5y 3m +0.2% t +0.32, 6m -1.5% (median -7.8%) t -1.39. Portfolio
+6.1%/yr (2017-21), -5.4%/yr (last 5y) -> FAIL. Effect traded away.
SEASON (Heston-Sadka same-calendar-month, min 3 yrs, from 2019; >= $10,
>= $20M/day; 20 bps; ~89% monthly turnover): 2019-21 +34.6%/yr Sharpe
0.88 (SPY 1.22); last 5y -20.0%/yr, DD -76.9% -> FAIL.

## 13F best new ideas + buybacks -- both FAIL 2026-10-25

scripts/fetch_13f.py, fetch_shares.py, funds_buybacks.py, commit f76c55c.
BESTIDEA (each 20-500-position manager's largest new position, at 13F
filing date; 179,506 ideas, 9,777 managers; ranked by # managers): drift
vs SPY 3m -0.0% (both periods), 6m ~0 -> nothing left after the 45-day
lag. Portfolio last 5y +17.2%/yr Sharpe 0.86 vs same-risk SPY +16.8%,
SPY 0.91; 2017-21 +17.6% vs +18.9% -> FAIL (crowded large caps).
BUYBACK (1-25% 1y share shrink, cover-page counts at filing date):
2017-21 +8.1%/yr DD -45%; last 5y +11.4% vs same-risk SPY +18.0% -> FAIL.

## Crypto pump study v1 -- FADE signal real (untradeable as tested), RIDE invalid (look-ahead) 2026-10-26

scripts/pump_study.py, commit 73423ff. Binance archive, 686 USDT pairs incl.
delisted; pump = hour $vol >= 10x 7d median AND close >= +10%; 1/coin/72h.
Last 5y: 7,499 pumps, 545 coins. Coin minus BTC after detection: 1h -1.7%,
24h -4.3% (median -8.0%, 77% down), 7d -6.1% (median -11.4%). FADE 24h net
0.3%: mean +4.0% median +7.7% t +16.5 (tiny coins +5.6%); 2018-21 mean
+0.3% median +4.1%. Verdict PASS but unrealistic: assumes every tiny coin
shortable, 0.3% cost, BTC hedge, no stop.
RIDE 'PASS' (+3.8%, t +21.7) is INVALID: early 5m signal searched only
inside hours known to close +10% (look-ahead). Redo in pump_study2.py.

## Crypto pump study v2 -- RIDE FAIL, realistic FADE FAIL 2026-10-26

scripts/pump_study2.py, commit b08029a.
RIDE v2 (no look-ahead; 150 random coins, every 5m bar with >= 10x 24h
median volume and >= +5%, 1/coin/6h): 5,101 triggers last 5y. Buy at the
trigger close: +15m -0.06% (median -1.4%), +30m -0.39% (median -2.1%,
65% down), +60m -1.05% -> FAIL; v1 ride pass was look-ahead.
FADE v2 (coins with a Binance USD-M perp that month, short pump-hour close,
24h, +30% stop at stop/open, 1% cost, raw P&L): mean +0.7% median +4.8%
t +2.07; years 2022 +1.0%, 2023 -1.1%, 2024 -0.4%, 2025 +1.2%; 2018-21
-2.4% -> FAIL. Profit lives in non-shortable tiny coins (all-coins +2.2%
at same settings). Stop hit 15%; runaways to +626% in 24h (ALPACA).
Use: pump detector as an entry filter only.

## Commodities: 5 strategies x 20 futures -- SEASON PASS (pending roll check), rest FAIL 2026-10-26

scripts/commodities_test.py, commit 3e39538. Yahoo continuous front futures
(20 mkts, 2000+), CFTC disaggregated COT 2006+, ETF carry estimate. Equal
risk per market, 2 bps. Bar (tightened after noise check, pre-run):
last-5y Sharpe >= 0.5, 2007-21 >= 0.3, improves 50/50 blend with STEADY.
SEASON (sign of same-calendar-month mean, prior yrs >= 5): 2007-21 +2.2%/yr
Sharpe 0.67; last 5y +4.2%/yr Sharpe 1.36, DD -4%, 2022 +6%; corr with
stock momentum +0.01; blend Sharpe 0.79 -> 1.71; ETF long-only 0.81 -> PASS.
TREND last 5y 0.62 but 2007-21 0.16 -> FAIL. CARRY -0.37, COT 0.07,
REPORTS -0.33 -> FAIL. Caveat: continuous-futures roll jumps are
calendar-seasonal -> season_check.py before trusting.

## Commodity SEASON roll check -- DOES NOT SURVIVE (roll artifact) 2026-10-26

scripts/season_check.py, commit 939f566. Roll days detected as futures-vs-
ETF return divergence (>4x typical and >1.5%), ETF return substituted.
Same 11 ETF markets: raw futures 2007-21 Sharpe 0.53 / last 5y 1.14 ->
roll-cleaned 0.22 / 0.51 -> FAIL (bar 0.3 / 0.5). ETF-only long/short
-0.17 / -0.33. Top P&L markets hogs 28%, cattle 13% -- no ETF, uncleanable,
strong contract-month gaps. Read: SEASON pass was mostly Yahoo continuous-
futures roll jumps. Lesson: any calendar/seasonal futures test needs
roll-adjusted (back-adjusted) data.

## Commodity ETFs: ADX trend strength + volume -- all FAIL 2026-10-26

scripts/commodity_adx.py, commit f3fa2eb. 14 commodity ETFs (real prices
and volumes, no roll artifacts), daily, equal risk, 5 bps. Long/short
judged: ADX_TREND (ADX>25, DI direction) 2008-21 Sharpe 0.17 / last 5y
-0.01; ADX_VOL (+ volume surge >= 1.2) 0.23 / 0.44; ADX_RISING 0.17 /
-0.16; VOL_BREAKOUT (50d high/low on 2x volume, hold 20d) 0.46 / 0.23 ->
all FAIL. Context: TREND12 0.40 / 0.41; HOLD -0.11 / 0.91 -- long-only
'wins' last 5y are the commodity bull (inflation 2021-22, gold 2024-26),
not the signals. ADX adds nothing over plain trend.

## ADX + non-price data (CFTC flow/room/OI, EIA inventories) -- FAIL, ADX closed 2026-10-26

scripts/adx_fundamentals.py, commit 87fe71c. 12 commodity ETFs (energy 4
for inventories); CFTC used from Friday release, EIA from release day.
2008-21 / last-5y Sharpe: ADX alone 0.06/0.08; +FLOW 0.05/-0.26; +ROOM
0.13/0.34; +OI 0.06/0.19; +INV (crude/gasoline/natgas vs 5y same-week avg)
0.04/0.38 (2022 +6%). Candidate (best 2008-21) ADX_ROOM -> last 5y 0.34 <
0.5 -> FAIL. Non-price data helps ADX slightly but nothing near an edge;
time in market 10-23%. ADX closed.

## ADX + OBV + CMF weighting diagnostic (S&P 500 PIT) -- no consistent edge 2026-10-26

scripts/adx_obv_variants.py, commit 4f61e5a. Diagnostic, no pass/fail.
Live-price fix: adline_obv.py picked delisted 'zombie' names (stale ADX on
NaN prices) -> its yearly S_ADX_OBV table is superseded by TOP20_EW here.
Avg qualifiers/month: ADX+OBV 97, ADX+CMF 86, all three 80 (of 503).
10y growth vs controls: BASE_SIZE 4.69x; ALL_SIZE 4.62x; ADX_CMF_SIZE
4.66x; TRIPLE_SIZE 5.04x (2017-21 13.2%/0.85 vs ctrl 17.7%/1.01; last 5y
24.4%/1.25 vs 18.6%/0.95). BASE_EW 2.69x; ALL_EW 2.71x; TRIPLE_EW 2.77x;
TOP20_EW 3.59x (beats BASE_EW both periods, ~SPY 3.69x). Filters lag
2019/2021, win 2020/2024 -> momentum fingerprint; smaller DD 2017-21.
CMF ~ OBV. No filter beats its control in both periods on return.

## Attention spikes (Wikipedia) + short volume (FINRA Reg SHO) -- both FAIL 2026-10-27

scripts/fetch_attention_short.py + attention_short_test.py, commit 40e20e0.
S&P 500 PIT. ATTENTION: 744 companies' daily page views 2015+; spike = 7d
avg >= 3x prior 90d median, used next day. 1,183 spikes / 442 stocks.
21d vs SPY: 2017-21 +0.13% t +0.79; last 5y -0.16% t +0.41 -> FAIL (no
effect in large caps). SHORT: FINRA consolidated short interest returned
HTTP 204 for 2016-01 (treated as failure -> bug) -> fallback daily short-
sale volume ratio (20d), 2018-09+: Q1 +1.24%/mo ... Q5 +0.92%; spread
+1.5%/yr t +0.65, halves -0.4% / +3.4% -> FAIL. True short interest
untested (204 = empty window, fix pending).

## Attention follow-ups (same-day/direction, small caps, slow growth) -- all FAIL, consistent NEGATIVE drift 2026-10-27

scripts/attention2_test.py, commit e6786d8. 2,206 companies' page views.
Same day: spike-day |move| S&P 2.78% vs 1.40% (2.0x), SMALL 5.43% vs 1.98%
(2.7x); direction 51% up. Pre-stated 21d rule -> all FAIL. Consistent
sign: attention -> later underperformance. SMALL good-news spikes (next
close) 21d -2.56% t -1.60 / -1.24% t -2.37; 63d -3.44% t -1.75 / -6.24%
t -6.09. SMALL 7d spikes 63d -2.98% / -6.11% t -3.95. Attention growth
spreads negative: S&P -4.4/-3.6 %/yr (t -1.78), SMALL -6.1/-0.4. 63d
horizon is post-hoc -> fresh test on MID caps (non-S&P, above-median
liquidity, untouched) with a pre-stated 63d rule next.

## Attention FADE confirmed on MID caps (first PASS); rebound/bottom signals all FAIL 2026-10-27

scripts/attention_rebound.py, commit e37baae. Good-news attention spikes
(daily views >= 3x 90d median AND stock +2% that day), non-S&P liquid
stocks, vs equal-weight same-size benchmark, next-close entry.
MID (untouched universe, pre-stated 63d rule): 2017-21 -3.19% t -2.82
n 1067; last 5y -3.07% t -3.05 n 1314 -> FADE CONFIRMED (PASS).
Path: MID 126d -8.8%/-4.4%, 252d -22.8%/-11.7%; SMALL 126d -8.3%/-9.2%,
252d -16.7%/-17.3% -- decline persists a full year, no bottom.
REBOUND: 31 combos of A attn-normal, B round-trip, C vol-quiet, D price-
turn, E insider-buy + F time (median low day SMALL 81, MID 72). Selected
on 2017-21: SMALL A+C+D -> last 5y -0.36% t +0.26 FAIL; MID A+B+E ->
-4.21% t -1.90 FAIL. Use: avoid-filter / hedged short book (next: cost +
borrow-aware portfolio test).

## Momentum HYPE-only vs QUIET (post-hoc diagnostic) -- regime-flipping, no edge; attention line closed 2026-10-27

scripts/momentum_hype.py. Top-20 steady momentum among: all / hyped (good-
news spike in 2y) / quiet (Wikipedia page, no spike).
2017-21: STEADY 30.4% sh 0.98 | HYPE 19.1% 0.61 | QUIET 34.3% 1.27.
Last 5y: STEADY 23.0% 0.79 | HYPE 27.1% 0.96 | QUIET 15.4% 0.79.
Ranking flips between periods -> regime, not edge. Attention summary: fade
real (20-30% underperf over 2y, small/mid); short book fails net of 3-6%
borrow; no bottom; avoid filter hurts momentum. Line closed to avoid
forking paths. Open: forward paper short book on easy-to-borrow names.

## FADE TRADE FOUND: liquid-MID weak-trend short + 50% stop -- PASS (stop post-hoc) 2026-10-27

scripts/fade_predict.py: day-21 flags on good-news spikes. Selected on
2017-21 (15 rules): WEAK_TREND (12m ret < same-size avg) -16.0% t -4.32;
last 5y -15.3% t -8.26, vs unflagged -8.4% t -2.40 -> PASS. DILUTION
-23% recent but ~0 2017-21 -> FAIL. Insider sell ~ base rate.
scripts/fade_book2.py: real book, no trades dropped, liquid MID +
WEAK_TREND, 581 trades, short wins 65%, median -18%/-23%, but squeezes
(+1198%, +639%) -> +0.4% / +9.9% t 1.96 -> FAIL.
scripts/fade_stop.py (stop idea post-hoc): cover at close >= +50% over
entry -> +11.8% sh 0.95 dd -13% / +16.7% sh 1.39 t 2.73 -> PASS. Robust:
25% stop 15.2%/20.9%; 100% stop 10.0%/15.3%; 3% borrow still positive.
Next: verify worst trades aren't data errors; frozen-rule Alpaca paper bot.

## Rebound signals after fade (earnings beat / market washout / trend back / capitulation) -- FAIL 2026-10-27

scripts/rebound_signals.py. 3,672 good-news spikes (small+mid). After fade
detected (>=10% behind bench), 15 combos, buy next close, hold 126d.
Selected MKT_WASHOUT (2017-21 +3.22% t +1.04, mostly Mar-2020 V) ->
2021-06+ -8.73% t -2.39 -> FAIL. EARN_BEAT keeps fading (-14.7% / -3.3%);
TREND_BACK fake (win 24-28%); CAPITULATE not a bottom. Fade is one-way;
squeezes unpredictable -> stop-loss is the right tool, not a rebound signal.

## Rebound round 2 (squeeze fuel / reignite / activist 13D / buyback) -- FAIL; rebound question closed 2026-10-27

scripts/fetch_rebound_data.py (FINRA Reg SHO all stocks 2018-08+, 6,187
stocks; 11,521 new 13Ds matched) + scripts/rebound2.py (bar t > 3).
Baseline faded -8.6% / -6.0%. SQUEEZE_FUEL -3.9% / -15.9% t -3.52 (bull
trap recently, nothing earlier); REIGNITE -8.1/-6.1; ACTIVIST -9.2/-4.7;
BUYBACK -4.4/-5.7. Selected SQUEEZE_FUEL+REIGNITE (+5.75% t 0.76) ->
-16.54% t -2.83 -> FAIL. Two rounds, ~30 rules, 9 mechanisms: no rebound
signal. Fade is one-way; comebacks unpredictable -> stop-loss, not a
rebound model. Rebound line closed.

## Sector tailwind rebound -- FAIL; hint only in commodity industries (post-hoc, tiny n) 2026-10-27

scripts/sector_tailwind.py. Industry = ETF with highest return corr over
252d pre-spike (>=0.40; 26 ETFs; 731 of 3,553 unmatched). TAILWIND = ETF
beat SPY >=5% over 63d and > 200d MA, while faded. Baseline -8.6%/-5.7%;
TAILWIND -7.7% / -3.3%; +FOLLOWING -8.5% / -1.7% t +0.21 -> FAIL.
Softens the fade, no rebound. By ETF (diagnostic, both periods): OIH +5.2%
(med +10%, win 55%, n 29), XME +8.6% (n 49), LIT +8.6% (n 20), SLX +1.0%;
XBI -16.7%, XLI -22.4%, IYT -14.1%. Commodity-linked hint only, post-hoc.
Rebound line closed (3 rounds, 11 mechanisms).

## Attention bottom via MA reclaim + OBV + ADX -- FAIL 2026-10-27

scripts/attention_bottom.py. After a >=10% dip from the spike close: M20/M50
reclaim, OBV turn, ADX uptrend, ADX downtrend-exhaust (close-only ADX), 31
combos. Selected M20 both universes -> last 5y SMALL -0.14% t +0.49, MID
-3.72% t -2.57 (27% win) -> FAIL. MID signals fire into dead-cat bounces.

## Attention fade short book (FAIL after costs) + year-two rebound (none: decline continues) 2026-10-27

scripts/attention_fade_book.py. Hedged short, 0.2%/side, borrow MID 3% SMALL
6%. MID 252d gross +10.2%/+4.6%; net +6.6%/+1.1% t 0.47 -> FAIL. YEAR TWO
(day 252->504): MID -10.4% t -3.74 / -9.5% t -4.99; SMALL -7.9% / -13.4%
-> no rebound; ~20-30% underperformance over 2 years.

## Momentum + avoid-hyped filter -- FAIL (hyped picks were the winners) 2026-10-27

scripts/momentum_avoid.py. Drop stocks with a good-news spike in prior 504d
(dropped 4.9 / 8.3 of top-20 picks per month). STEADY 30.4%/23.0% -> AVOID
21.0%/11.1%; STEADY_TS 23.6%/16.2% -> 13.6%/3.3% -> FAIL. Fade = hype
WITHOUT trend; hyped stocks still in the momentum top 20 are winners.

## Momentum crash warning (hype among losers) -- FAIL, signal is backwards 2026-10-27

scripts/crash_warning.py. JUNK rate = good-news spikes among bottom-half
12m-return liquid stocks / liquid stocks with pages; warning = above 80th
pct of expanding history -> next month momentum (STEADY) cut to 50%.
Warnings 38% of months. Momentum in warning months +3.20%/mo vs normal
+1.91% (opposite of hypothesis). DIAL_CASH 20.6%/19.4% vs MOM 30.4%/23.0%,
worst -29% vs -31% -> FAIL. Signal marks high-excitement / high-vol
regimes (caught Mar-2020 -18%, Nov-2025 -18% but also Nov-2020 +32%,
Apr-2026 +28%), not crashes. Portfolio_combo corrected to STEADY: MOM
26.6%/yr, worst -31%; MOM + FADE 50% 33.6%, worst -27%, sh 1.00.

## Long-only multi-asset trend sleeve on top of momentum -- FAIL (too weak long-only) 2026-10-27

scripts/trend_sleeve.py. NONEQ 11 ETFs (bonds/gold/commodities/FX), held
if 12m return > BIL, inverse-vol slots, rest cash. NONEQ alone +3.6%/yr,
vol 3%, ~1.5%/yr over cash; corr vs MOM +0.21. MOM + NONEQ 100%: 26.7%,
sh 0.87, worst -27% vs MOM 26.6%, 0.88, -31% -> FAIL (Sharpe not higher).
2022 only +2.7%: long-only can't short bonds, which is where real managed
futures earned. MOM x1.15 lev: 29.4%, worst -36%. Lesson: diversifiers
for momentum need a short side (fade, trend futures) or puts.

## Crypto trend sleeve (BTC/ETH > 200d MA) with momentum -- PASS, but driven by 2017 2026-10-27

scripts/crypto_sleeve.py. Sleeve held 62% of days; corr vs MOM +0.28.
Sleeve alone 61.1%/yr (2017-21 137%, last 5y 16.0%, worst -59%).
MOM 80/CRYPTO 20: 36.6% sh 1.12 vs MOM 26.6% 0.88 -> PASS (both periods).
BUT last 5y only 23.7% vs 23.5% (sh 0.85 vs 0.79); 2017 (+1100% BTC)
drives the early gap. Filter: 2018 -59% (BTC -74%) weak; 2022 -7% (BTC
-64%) strong. MOM 100% + CRYPTO 20% last 5y 26.6% ~ MOM x1.15 25.5%.
Verdict: modest diversifier, not a reliable return adder ex-2017.

## Crypto Wikipedia hype: fade / sell-the-hype / rebound -- regime-flipping, rebound PASS is noise 2026-10-27

scripts/crypto_attention.py (log-return 'normal' after inf bug fix). 53
hype spikes, 8 coins. FADE 90d median vs normal: 2017-21 +25.6% (hype =
continuation), 2021-06+ -23.0% (74% neg) -> regime flip, FAIL. SELL THE
HYPE overlay: 2017-21 sh 1.19 vs 1.40, last 5y 0.63 vs 0.55 -> FAIL.
REBOUND (>=40% below spike close + views normal, hold 180d): 2017-21 n 12
+117.6% (one DOGE +1336%; ex-it ~+7%), 2021-06+ n 18 +6.8% (median ~+5%,
win 10/18, range -82%..+153%, 3 buys on 2025-04 bottom) -> PASS by rule
but noise. Crypto attention line closed.

## Two-way multi-asset trend (managed-futures style) stacked on momentum -- PASS 2026-10-27

scripts/trend_ls.py. 14 ETF stand-ins for futures (SPY EFA EEM / TLT IEF
TIP / GLD SLV DBC USO DBA / UUP FXY FXE); sign = 12m return vs cash,
equal-risk sizing 0.30/vol/14, excess-of-cash returns, monthly. Avg 7.4
long / 6.6 short, gross 3.1x; corr vs MOM -0.02. Trend alone +5.0% excess,
sh 0.44, worst -26%. MOM + TREND 100%: 31.7%/yr sh 0.96 (2017-21 35.2% sh
1.09; last 5y 28.9% sh 0.86, worst -27%) vs MOM 26.6% sh 0.88 -> PASS.
2022: MOM -6.3%, TREND +20.8%, combo +14.4%. Beats MOM x1.15 (29.4%,
sh 0.87). Next: real futures version (micro contracts) on QuantConnect.

## Fade on futures-type markets (commodity/FX/index Wikipedia hype) -- FAIL, too few events, news not hype 2026-10-27

scripts/commodity_attention.py. 14 markets (metals, energy, grains, FX,
S&P). Spike = views >= 3x 90d median AND +10% over ~30d: only 6 events in
9 years (PALL/USO/UNG Feb-Mar 2022 = Ukraine invasion; URA 2017, 2025).
After: USO +20%, UNG +99% at 90d -> news-driven continuation, not fade.
Sell-the-hype in trend sleeve: 28.9% -> 28.8%, no effect. Fade is a
small-cap / hard-to-short phenomenon; doesn't transfer to futures.

## Three-engine stack (momentum + two-way trend + fade) sizing study 2026-10-27

scripts/stack3.py. Corr MOM/TREND -0.02, TREND/FADE +0.03, MOM/FADE +0.30.
MOM 26.6% sh 0.88 dd -31% | +TREND100 31.7% 0.96 -34% | +FADE50 34.3% 1.01
-26% | +FADE100 41.9% 1.10 -26% | +T50+F50 37.2% 1.06 -30% (last5y 35.4%,
dd -25%) | +T100+F50 39.6% 1.08 -34% | +T100+F100 47.5% 1.16 -35%.
Best balance T50+F50. FADE stop post-hoc, modeled as shorting; ETF stand-ins
for futures; big fade years 2020/21/26. Next: QC micro-futures trend
backtest; small-cap check of fade stop; QC puts version of fade.

## Fade 50% stop-loss validated on SMALL caps (unseen by stop rule) -- PASS 2026-10-27

scripts/fade_stop_check.py. Frozen rules (liquid half, WEAK_TREND, short
day 22, EW same-size hedge). SMALL 421 trades, 3% borrow: no stop +4.7% /
+14.5%; 50% stop delayed 1 day +10.2% sh 0.88 / +16.8% sh 1.35 t 2.33,
dd -17%/-18% -> PASS (beats no-stop both periods). 6% borrow: +7.0% /
+13.4% t 1.91. MID re-check, delayed stop: 0.5% borrow +11.0% / +16.4%
t 2.66; 3% borrow +8.3% / +13.5% t 2.25. Stop is a real fix; delay
harmless. Caveat: WEAK_TREND selected on pooled small+mid. Next: puts
version on QuantConnect.

## Volatility reduction: risk-balanced stack WORKS (MOM 0.44 / TREND 0.81 / FADE 0.96) 2026-10-27

scripts/vol_reduce.py. Current stack MOM100/T50/F50: 37.2% vol 36% sh 1.06
dd -30% (2017-21 sh 1.13, last5y sh 1.00). C risk-balanced (weights =
inverse vol from first 24 months, scaled to 20% target): 31.1% vol 24%
sh 1.26 dd -23%; 2017-21 29.1% sh 1.22; last5y 32.8% sh 1.28 dd -23% ->
WORKS (vol -33%, Sharpe higher both periods). A top40/60: lower return,
no Sharpe gain. B vol-target MOM: stack sh 1.03/1.13 (fails 2017-21).
D vol-target stack: 26.2% sh 1.10 dd -21% (fails 2017-21 narrowly).
Fade now largest weight -> puts test (QC) and borrow cost are critical.

## mh_vote on G10 FX -- family DEAD 2026-11-15, mh_vote CLOSED CROSS-ASSET
prereg/FXMH_PREREG.md (signed, committed bc419f7 pre-run), runner
scripts/fxmh_screen.py, logs/fxmh_screen.txt. Second ground for the
hypothesis dead on crypto 2026-09-09; FIRST two-sided test (G10 shorts).
Ground: 8 majors, Dukascopy hourly -> daily (16:00/17:00 NY clock,
inverted pairs flipped), fx_screen costs + 2x, 2004-01 -> 2026-10.
Controls: noise all-fail (10-universe calibration, 0 false passes with
the 100-trade floor), planted rows beat RANDOM by >= 0.5 whole-Sharpe.

| row | 2012-21 | 2021-now | whole | 2x | ann | tr | blend |
|---|---|---|---|---|---|---|---|
| BASE donchian20 | -0.18 | -0.31 | -0.10 | -0.13 | -4.4% | 1299 | 0.73 |
| VOTE_ALONE | +0.03 | -0.45 | -0.10 | -0.13 | -4.5% | 1276 | 0.85 |
| GATE2 (the idea) | +0.06 | -0.37 | -0.06 | -0.09 | -2.5% | 818 | 0.93 |
| GATE4 | +0.23 | -0.52 | -0.05 | -0.06 | -0.6% | 97 | 0.69 |
| control RANDOM | -0.20 | -0.54 | -0.28 | -0.32 | -7.5% | 958 | fail (correct) |

All four rows fail every leg; GATE4 also under the 100-trade floor.
Read: daily G10 breakout trend is ~zero gross and negative in the
2021-now window for every variant -- consistent with BLOC (best FX row,
0.25/0.38, failed) and the managed-futures record. The vote neither
rescued crypto (where it was actively negative) nor FX (where it is
indistinguishable from the bare breakout). GATE2 > BASE by 0.04 whole
Sharpe is noise, not a signal, and is not promoted.

mh_vote VERDICT, cross-asset: trend-consistency scoring of breakouts is
dead on both grounds charged (coinbase_daily, G10 FX daily). Seam
closed. Unchanged prohibitions: no sign-flip (fading high scores) on
any ground without a fresh prereg carrying this double holdout leak; no
window/dead-zone/threshold re-tuning on either holdout. FX family
remains closed per the 2026-11-15 verdict; this run was its charged
exception and found nothing.

## Combo screen (small-coin pre-jump), Binance hourly -- EXPLORE FAIL 2026-11-16

scripts/combo_binance.py, frozen at commit c2e700c, prereg/COMBO_BINANCE_PREREG.md
(not hand-signed: run authorized by Blake in chat, recorded in the prereg).
Ground: Binance USDT spot incl. delisted, hourly, 582 coins; universe = >= $1M/day
and not top-20 by volume (~225 coins/hour). Trade: buy next open, +10% target or
4h, 0.70% round trip. 12 conditions, every single/pair/triple = 298 rules (223
with >= 1,000 trades on >= 250 days). Explore 2021-06 -> 2025-10, 9.34M coin-hours.
Controls: ALL -0.69%/trade (= costs, gross ~0); SPIKE (+10% hour) -1.92%, n=8,009;
RANDOM -0.69%.
Winner: rotation + us_daytime + quiet_dip, 1,645 trades, +0.01% after costs,
-0.69% at 2x costs -> FAIL (needs > 0 at 2x). By year: 2021 +0.67, 2022 -0.12,
2023 -0.33, 2024 -0.04, 2025 -1.43.
Shuffle test (300 runs, max over all rules): real best score +0.04 vs shuffled
best -7.21 median, -6.09 at 95% -> p 0.003. The conditions DO sort trades (10 of
the top 12 rules contain quiet_dip: a low-volume drop of 4%+ in 3h bounces, gross
about +0.5%/trade) but only up to break-even at 0.70% costs, and it fades by year.
None of the "before the jump" conditions (small_buyers, hidden_buying,
volume_waking, quiet_climb, leader_moved, repeat_jumper) reached the top.
Holdout 2025-11 -> 2026-10 NOT looked at (--final refuses after an explore FAIL).
Closed on this ground. Not licensed: lower-cost reruns, threshold/target/hold
changes, promoting another rule, flipped rules -- each is a new family.
Engine notes (found on fake data before the run): shuffle offsets must stay
beyond the longest look-back; score daily TOTALS, not daily averages.
pump.fun version (scripts/pumpfun_recorder.py, prereg/COMBO_PREREG.md): parked,
not started -- its trigger was "only if Binance history shows an edge".

## VOLRIDE (volume-spike ride), Binance hourly -- EXPLORE FAIL 2026-11-16

scripts/volride_binance.py, frozen at commit bdabf03, prereg/VOLRIDE_PREREG.md
(not hand-signed: run authorized by Blake in chat, recorded in the prereg).
Idea (Blake): buy the coins whose volume just spiked, ride each to +10% or +15%,
let trend conditions pick which ones.
Ground: same data and base universe as the combo screen (582 coins, >= $1M/day,
top-20 dropped). Spiked = 3h volume >= 2x own normal, cap 100 per hour:
1,602,185 spiked coin-hours of 9,343,093. Trade: buy next open; sell at +10% (A)
or +15% (B); stop on an hourly close 10% under entry; else out at 12h; 0.70%
round trip. 7 trend conditions, every single/pair/triple = 63 rules x 2 exits =
126, all with >= 1,000 trades on >= 250 days. Explore 2021-06 -> 2025-10.
Controls: every coin, no volume filter -0.68% (A) / -0.69% (B), n=721,591; every
SPIKED coin -0.67% (A) / -0.70% (B), n=333,989. A volume spike by itself adds
nothing: both sit at minus the cost (gross ~0).
Winner: up_24h + above_avg + market_up, exit A: 98,386 trades, -0.62% after
costs, -1.32% at 2x costs -> FAIL. By year: 2021 -0.63, 2022 -0.84, 2023 -0.42,
2024 -0.56, 2025 -0.66 (negative every year). Best gross edge of any rule is
about +0.08% per trade against 0.70% of costs.
Shuffle test (300 runs, max over all 126): real best -9.58 vs shuffled best
-7.74 median, -6.72 at 95% -> p 1.000. When every rule loses about the cost the
score mostly counts trades, and the real trend conditions fire more often on
spiked hours than slid ones do, so "worse than shuffled" here means "no edge",
not "reliably wrong".
Exit B was worse than exit A by 0.05-0.07% for every rule in the top 12 (the
full 126-row table was not saved).
Holdout 2025-11 -> 2026-10: NOT looked at, still clean.
Not licensed by this result: a tighter/looser spike bar, other targets, stops or
hold lengths, lower-cost reruns, flipped (fade) rules -- each is a new family.
Engine note (found on fake data before the run): with a sparse universe, slide
conditions along the coin's FULL history, not only among the spiked rows.

## VOLRIDE2 (eight altered versions of the volume-spike ride) -- EXPLORE FAIL 2026-11-16

scripts/volride2_binance.py, frozen at commit 85fa8b2, prereg/VOLRIDE2_PREREG.md
(not hand-signed: Blake asked in chat for altered versions to be designed and
tested; design and thresholds set by Claude, recorded in the prereg).
Ground: same data, universe and "spiked" definition as VOLRIDE. Explore 2021-06
-> 2025-10, 9,343,093 coin-hours, 1,602,270 spiked. 0.70% round trip.
Exits: A cap = +10% target / -10% close stop / 12h (round 1's exit);
R run = no cap, sold on a close 15% under the highest close since buying, else 7 days.
Controls, avg trade after costs: every coin any hour A -0.66% (n=721,095),
R -0.94% (n=57,465); every spiked coin A -0.68%, R -0.83%.
All 15 tests (trades, avg after costs, score):
  hot_market R   20,259  +0.01%   +0.01   <- winner
  second_leg R    6,841  -0.51%   -0.78
  base_break R   18,290  -0.46%   -1.18
  washout    R    9,880  -1.02%   -1.36
  hot_market A   31,779  -0.30%   -1.62
  washout    A   14,043  -0.43%   -1.79
  trend      R   37,862  -0.83%   -2.30
  young      R    2,309  -1.37%   -2.83
  young      A    7,278  -0.52%   -4.81
  second_leg A   19,624  -0.57%   -6.14
  extreme    R   17,782  -2.05%   -7.63
  base_break A   32,898  -0.65%   -9.46
  top3       R   11,872  -2.58%  -10.57
  extreme    A   31,819  -1.07%  -16.44
  top3       A   19,722  -1.37%  -21.48
Winner hot_market + run: +0.01% after costs, -0.69% at 2x costs; by year 2021
+0.22, 2022 -2.15, 2023 +2.84, 2024 +1.43, 2025 -1.74. Shift test (300 runs,
best of 15): shifted best -0.49 median, +0.84 at 95% -> p 0.266. FAIL on all
three legs (p, mean barely > 0, 2x cost < 0).
Read: no altered LONG version clears the fee. Letting winners run did not help
(run exit worse than the cap for trend-type entries). Buying the panic
(washout + cap) is +0.27% before costs: a small bounce, under the fee. The
clearest thing in the table points the other way: the biggest spikes that are
already up (extreme, top3) LOSE more than the fee -- before costs about -0.4%
/ -0.7% in 12h and -1.4% / -1.9% within a week. Same picture as the older
"fade is real" note and the combo screen's SPIKE control (-1.2% before costs).
Holdout 2025-11 -> 2026-10: NOT looked at, still clean.
Not licensed by this result: any threshold/target/stop/hold change, promoting a
non-winner, a SHORT version of extreme/top3. The short side would be a new
family; its explore numbers are already seen (flattered), so only the holdout
could judge it, and it needs futures data (funding cost, which coins can be
shorted) that is not in data/binance_1h.
Engine note: this family uses a whole-market time shift (all coins moved by one
common offset) instead of per-coin sliding, so signals keep their clustering.
False-alarm rate on fake noise 5/200 at the 5% bar.

## MAJORS (video grid vs trend ride on the 10 biggest coins) -- EXPLORE FAIL 2026-11-16

scripts/majors_screen.py, result of record from commit 2f6e3b0,
prereg/MAJORS_PREREG.md (not hand-signed; Blake proposed the idea in chat, did
not explicitly say run it). Idea: apply the TikTok grid-bot video to BTC / ETH /
SOL etc.; tested next to the trend ride the research sweep pointed to.
Ground: data/binance_1h, each day the 10 most-traded USDT coins (107 coins ever
in it), 10 equal slots, long only, decisions at closes traded one hour later,
0.10% a side. Explore 2021-06 -> 2025-10 (1,614 days).
HOLD (own every top-10 coin): -10.7% a year, Sharpe +0.26, worst drop -90%.
Rows (a year / Sharpe / worst drop / avg invested / 1st half / 2nd half / Sharpe at 2x cost):
  grid_no_stop    -0.2% / +0.23 / -70% / 31% / -45.8% / +83.2% / +0.12
  grid_stop      -22.2% / -1.40 / -69% / 13% / -40.4% / -44.6% / -1.65
  grid_stop_up   -11.2% / -1.02 / -44% /  7% / -21.0% / -25.2% / -1.23
  breakout       +35.1% / +1.05 / -36% / 35% / +36.5% / +176.8% / +1.01   <- winner
  above_avg      +16.3% / +0.56 / -66% / 55% / -28.2% / +171.7% / +0.50
Shuffle test (200 runs; hourly moves re-dealt in a common random order with
each coin's volatility path kept; best of 5): shuffled best +0.68 median, +1.30
at 95%, 36 of 200 at or above +1.05 -> p 0.184. FAIL on the luck leg only;
breakout met the other three (Sharpe >= 0.7, both halves up, positive at 2x).
Read: (1) the grid fails on big coins in all three forms -- same answer as
HYDRAGRID's backtest (Jul 2026) and fx_grid (2026-11-15); stops and the
200-day lockout make it worse, not better. Grid family closed on crypto.
(2) breakout (20-day high in, 10-day low out) is the best row of the day and
beat holding the same coins by a wide margin, but 4.4 years cannot tell a
Sharpe-1 trend rule from luck: on patternless re-deals of the same moves the
best of five rows reaches +1.05 about one time in five. Not proven, not dead.
Holdout 2025-11 -> 2026-10: NOT looked at.
Process faults, recorded: (a) first run voided -- LUNAUSDT was delisted at
$0.00005 on 2022-05-13 and a different token relisted under the same ticker 438
hours later at $8.56; the hole was filled and grid_no_stop was credited a
171,000x jump (+635% a year). Fix: a hole > 24h ends the coin. The four other
rows had been seen before the fix and did not change. (b) commit 3fb5d1a claims
the fix but carried the old script (copy to the Mac had not landed); its run
repeated the void table; corrected in 2f6e3b0.
Not licensed: other look-backs, exits, top-N, sizing, short side, promoting
above_avg. Licensed as a NEW pre-registered confirmation, rules unchanged: the
frozen breakout row on data not yet fetched or seen (Binance 2017-08 -> 2020-12).

## CLOCKSHOCK (time-of-day and crash-rebound on the 10 biggest coins) -- EXPLORE FAIL 2026-11-16

scripts/clockshock_screen.py, frozen at commit 9531125, prereg/CLOCKSHOCK_PREREG.md
(not hand-signed; Blake stated the goal "a higher frequency structural strategy
in crypto", did not ask for this specific test). Same data, universe, slots,
costs (0.10% a side) and shuffle test as MAJORS. Explore 2021-06 -> 2025-10.
Rows (trades over the whole file / a year / Sharpe / before-cost Sharpe / Sharpe at 2x / 1h late):
  late_us      hold 21:00-23:00 UTC daily      21,088 / -45.3% / -2.32 / +0.64 / -5.27 / n.a.
  us_hours     hold 15:00-21:00 UTC Mon-Fri    15,062 / -47.6% / -1.31 / -0.08 / -2.53 / n.a.
  rebound_6h   buy a crash hour, hold 6h        1,430 /  -4.1% / -0.22 / +0.14 / -0.58 / -0.34
  rebound_24h  hold 24h                         1,268 /  -7.8% / -0.19 / -0.02 / -0.37 / -0.26
  rebound_mkt  24h, only if BTC crashed too       761 /  +1.9% / +0.20 / +0.32 / +0.09 / +0.18   <- winner
(crash hour = down >= 2% and >= 4x the coin's usual hourly move)
Shuffle test (200 runs, best judged row): shuffled best +0.16 median, +0.90 at
95% -> p 0.433. FAIL on every leg except double costs.
Read: (1) the 21:00-23:00 UTC effect is still there before costs (Sharpe +0.64
on the top-10 basket) but it is a few hundredths of a percent an hour against
0.20% a day of costs: only someone trading at ~zero cost, or already trading at
that time for another reason, can use it. (2) US stock-market hours: nothing,
even before costs. (3) Buying crash hours on big coins earns about zero before
costs; the market-wide version is slightly positive, lost a third in the first
half (2022 crashes kept going) and made it back after. No rebound edge at an
hourly close. Same answer as the washout row in VOLRIDE2 and the grid rows in
MAJORS: dips on Binance-listed coins are not reliably bought back within a day.
Holdout 2025-11 -> 2026-10: NOT looked at.
Note: the trades column counts the whole file (2021-01 -> 2026-10), not only
the explore window; no holdout return was computed or printed.
Not licensed: other hours or weekdays, other crash sizes / holds, a zero-cost
rerun of late_us, a short version.

## MAJORS_CONFIRM (frozen breakout row on 2018-2020) -- NOT CONFIRMED 2026-11-16; luck test found faulty afterwards

scripts/majors_confirm.py, frozen at commit 37adc7c before the data was
downloaded; prereg/MAJORS_CONFIRM_PREREG.md (not hand-signed; Blake asked for
the run in chat). Data: Binance hourly 2017-08 -> 2020-12, 190 USDT coins, saved
to data/binance_1h_early; 34 coins ever in the top 10; 103 exchange-outage hours
bridged; no coin-specific holes. Judged 2018-01-01 -> 2020-12-31 (1,096 days).
HOLD: -18.6% a year, Sharpe +0.24, worst drop -86%.
BREAKOUT (unchanged from MAJORS): +39.3% a year, Sharpe +1.02, worst drop -46%,
invested 34% of HOLD's amount; halves +32.7% / +103.7%; Sharpe +0.99 at 2x cost,
+0.93 at 0.35% a side. By year breakout / HOLD: 2018 -17% / -72%, 2019 +37% /
+8%, 2020 +138% / +76%.
Legs: Sharpe >= 0.7 yes; both halves yes; 2x cost yes; beats HOLD at the same
size yes; luck test NO (shuffled +0.79 median, +1.96 at 95%, p 0.358).
Verdict of record: NOT CONFIRMED.

POST-HOC FINDING (scripts/shuffle_null_check.py, written after the verdict;
changes no verdict): the registered luck test was built wrong. It re-deals price
moves but keeps the real top-10-by-volume list. In real data a coin enters that
list after it has pumped and then sags, which is why HOLD loses. Re-dealing the
moves breaks that link, so in the shuffled world HOLD itself makes +64% a year
(2018-20; real -18.6%) and +18% a year (2021-25; real -10.7%); a day-block
shuffle that keeps every coin's exact daily moves gives +102% / +70%. The
breakout was being measured against a world far kinder to holding than the real
one. This also undercuts the luck leg of MAJORS (its only failed leg for
breakout). Not affected: combo, VOLRIDE, VOLRIDE2 (they shuffle conditions, not
prices) and CLOCKSHOCK's verdict (failed on returns regardless).
A luck test that keeps real prices and the real list (the breakout's in/out
record moved later by one common random number of days, >= 60 from either end;
calibrated on fake noise at 5 of 80 under the 5% bar) gives:
  2018-2020: shifted +0.38 typical, +1.04 at 95%, 12 of 200 at or above -> p 0.065
  2021-2025: shifted +0.37 typical, +0.97 at 95%,  4 of 200 at or above -> p 0.025
These two numbers are NOT confirmations: the test was chosen after two failures
and three luck tests were tried. Status of the breakout row: four of five
pre-stated legs passed on two separate periods with near-identical numbers; the
fifth leg was faulty; a fairer version lands at 3% and 7%. Unresolved, leaning
real. The only untouched data is the held-back year 2025-11 -> 2026-10.
Lesson for the engine: a shuffle must not change what the do-nothing benchmark
earns. Check HOLD under any new shuffle before trusting it; fake data needs a
universe that depends on past prices to expose this.
Not licensed: changing the rule; re-scoring other rows with the new test and
calling it a pass.

## BREAKOUT_5Y (breakout ride, past five years; held-back year opened) -- HELD-BACK YEAR FAIL 2026-11-16

scripts/breakout_report.py, frozen at commit 346d064 before the look;
prereg/BREAKOUT_5Y_PREREG.md (not hand-signed; Blake directed a five-year test
after being told the held-back year is a one-time look). Rule unchanged from
MAJORS. Bar = the one written in MAJORS_PREREG.md.
HELD-BACK YEAR 2025-11-01 -> 2026-10-31: breakout +7.9%, Sharpe +0.45, worst
drop -20%; HOLD -49.2%; Bitcoin -29.5%. Sharpe >= 0.7: NO. Beats HOLD at the
same size (+7.9% vs -14.2%): yes. -> FAIL.
FIVE YEARS 2021-11-01 -> 2026-10-31: breakout +18.0% a year, Sharpe +0.69, worst
drop -36%, total +128.7%, invested 34% on average; HOLD -28.8% a year (-90%);
Bitcoin +4.6% a year (-77%). By year breakout / HOLD / Bitcoin: 2021 (Nov-Dec)
-11.5 / -12.8 / -24.7; 2022 -19.8 / -87.1 / -64.5; 2023 +86.4 / +120.9 / +154.4;
2024 +41.1 / +88.0 / +121.4; 2025 +16.0 / -39.3 / -5.2; 2026 (Jan-Oct) +5.6 /
-35.6 / -12.3.
Description (not tests):
- 381 trades in 54 coins (~76 a year), 36% winners; average winner +27.6% (25
  days), average loser -9.8% (10 days); best +320% (SOL Oct 2023), worst -37%.
  The 10 best trades are 113% of the sum of all trade returns; the other 371
  average -0.47%.
- Worst drops: -36% (Mar -> Nov 2024, 244 days); -33% (Nov 2021 -> Nov 2023,
  736 days under water); -28% from Jul 2025, not recovered by Oct 2026.
- 38% of months up; nothing held 24% of hours; monthly correlation with
  Bitcoin +0.65.
- Costs per side -> a year: 0% +19.8, 0.10% +18.0, 0.20% +16.2, 0.35% +13.6,
  0.50% +11.1.
- Neighbouring settings, five years: 10/5 +9.0% (Sharpe 0.43); 15/8 +18.2%
  (0.69); 20/10 +18.0% (0.69); 30/15 +6.2% (0.35); 40/20 -3.2% (0.07); 55/20
  +1.1% (0.19); every order a day late +10.1% (0.46); above-50-day-average row
  +3.7% (0.31). Same table on 2018-2020: 10/5 +25.7%, 15/8 +33.8%, 20/10 +39.3%,
  30/15 +45.8%, 40/20 +42.8%, 55/20 +35.0%, a day late +41.5% -- broad and
  robust then, narrow and fragile now.
- Time-shift luck number: five years p 0.055; held-back year p 0.204.
Read: the rule kept its shape (lost far less than holding in 2022 and 2026) but
on the last five years it is a Sharpe-0.7 strategy with a 36% worst drop, two
years under water, all profit from about ten trades, and only the 15-20 day
setting works. The strong 2018-2020 result was a broad effect that has since
narrowed (professional crypto trend traders' index also lost in 2025). Sized to
a 10% worst drop it earns roughly 5% a year. It does not meet Blake's goal
(17% a year, 10% worst drop, low correlation). No untouched Binance data is left
for this rule. Row closed as a stand-alone strategy; not licensed: picking 15/8
or any other setting from the table above.

## BREAKOUT_IMPROVE (six changes for a steadier breakout) -- NONE PASSES 2026-11-16

scripts/breakout_improve.py, frozen at commit 3b88c09, prereg/BREAKOUT_IMPROVE_PREREG.md
(not hand-signed; Blake asked for improvements to be designed and tested; list
and rules set by Claude). Base = the MAJORS breakout row. Goal: ~17% a year
with a ~10% worst drop. Judged on size-free measures in two periods.
Columns: a year / Sharpe / worst drop / return per unit of worst drop / longest
under water / at the size with a 10% worst drop (no borrowing).
DESIGN 2021-11 -> 2026-10 (seen before the changes were chosen):
  base       +18.0% / 0.69 / -36% / 0.50 / 736d / +5.0%
  vol_size   +19.0% / 0.89 / -25% / 0.77 / 446d / +7.7%
  btc_trend  +18.6% / 0.78 / -40% / 0.42 / 730d / +4.3%
  book_vol   +12.8% / 0.77 / -17% / 0.76 / 425d / +7.6%
  ensemble    +8.7% / 0.43 / -40% / 0.29 / 761d / +2.7%
  top5       +13.9% / 0.57 / -40% / 0.39 / 563d / +3.8%
  safe       +11.0% / 0.91 / -18% / 0.56 / 523d / +5.8%
CHECK 2018-01 -> 2020-12:
  base       +39.3% / 1.02 / -46% / 0.72 / 385d / +7.4%
  vol_size   +29.2% / 1.06 / -28% / 0.92 / 373d / +9.6%
  btc_trend  +20.5% / 0.78 / -30% / 0.73 / 484d / +7.1%
  book_vol   +13.0% / 0.71 / -35% / 0.35 / 701d / +3.6%
  ensemble   +38.5% / 1.08 / -36% / 0.91 / 374d / +9.4%
  top5       +32.1% / 0.84 / -54% / 0.55 / 834d / +5.6%
  safe       +13.7% / 1.11 / -13% / 1.01 / 484d / +10.5%
(vol_size = slot x min(1, 60% / coin's 30-day yearly swing); btc_trend = new
buys only with Bitcoin above its 200-day average; book_vol = book x min(1, 15%
/ its 30-day yearly swing); ensemble = six settings averaged; top5 = 5 coins;
safe = the first four together.)
Rule: IMPROVES = Sharpe >= base + 0.10 AND return-per-drop > base in BOTH
periods; GOAL = >= 17% a year at a 10% worst drop in BOTH. Result: no variant
improves, none meets the goal.
Near misses, stated as such: vol_size beat the base on every measure in both
periods but its Sharpe gain in the check period was +0.04 (needed +0.10); safe
missed the same margin by 0.01 (+0.09). The margin is not relaxed after the
fact.
Read: sizing positions by volatility is the one change that helped risk in both
periods (worst drop -36 -> -25 and -46 -> -28). The Bitcoin trend filter and the
5-coin list hurt; book-level volatility targeting and the ensemble each helped
in one period and hurt in the other. Best case, the family reaches about 1.0
return per unit of worst drop and 6-10% a year at a 10% drop; the goal needs
1.7 and 17%. Still under water for well over a year at a time. More rules on
this one return stream cannot get there (same lesson as the CHIMERA drawdown
work). Both periods are now spent for these changes.
Not licensed: lowering the margin; mixing the best parts of this table into a
new variant and calling it tested.

## 2026-11-16 -- Second-strategy search round 3: four ideas, four FAIL (closed)
All pre-registered in the script docstrings and committed before their real runs (2a53d38, 80f25d6,
ba1eaff); controls failed correctly; smokes (noise fails, planted passes) verified. Bar unless
noted: Sharpe >= 0.5 early window, >= 0.7 from 2021-11, blend with CHIMERA > 1.42, > 0 at 2x costs.
- FLY (2s5s10s Treasury curve snap-back; scripts/archive/futures_mr_orb.py --daily, registered
  2026-11-04, first real run): 0.15 / 0.43, blend 1.26. FAIL.
- INSURE stage 1 (scripts/archive/insure_screen.py): selling 21-day variance on oil (OVX/USO), gold
  (GVZ/GLD), long bonds (VXTLT/TLT), silver (VXSLV/SLV), 1 vol-point haircut. Insurance IS dear on
  73-80% of days (oil 41.8 implied vs 36.7 realised) but BOOK = 0.14 / 0.65, blend 1.03, negative
  at a 2-point haircut; -35% in March 2020, -19% on 2013-04-15 (gold crash); loses in CHIMERA's bad
  months (-2.5%). No leg passes alone. FAIL -> no QuantConnect stage.
- LATE_TREND (scripts/archive/late_trend.py): SPY 3:30pm -> close in the direction of the day's
  move, only when yesterday's VIX > its 252-day median; 2016-2026, ES costs. +0.46 bp per trade
  before costs (t 0.4), Sharpe -0.39 / -0.30. Every-day version +0.02 bp. FAIL (kill-only run) ->
  no 2004-2015 test.
- PLAY_ORB (scripts/archive/play_orb.py; Zarattini-Barbon-Aziz opening breakout on the 20 highest
  relative-volume stocks; 51,820 picks, 2016-02 -> 2026-05, Alpaca SIP). Judged row LONG, 3 bp
  slippage: 0.93 / 0.71 (both window legs pass) but blend 1.39, Sharpe -0.31 at 6 bp, -4.11 under
  the strict entry-bar rule. FAIL on three legs. The paper replicates at its own costs (long+short,
  commission only: Sharpe 3.20 vs 2.81 claimed; 2.92 after publication), so the result is a cost
  and fill question: 12 bp per trade before costs, break-even slippage ~5 bp a side, and the whole
  edge sits in the 6% of trades whose entry minute touched the stop before closing above it
  (+272 bp each if kept, -36 bp if counted as stopped) -- 1-minute bars cannot say which.
Not licensed: picking a slippage or entry-bar rule after the fact; promoting the long+short info
row; promoting a single INSURE leg. A tick-data version of PLAY_ORB (long+short) would be a new
pre-registered test.

## BREAKOUT family (big-coin breakout ride) -- CLOSED by Blake 2026-11-16, 17:26 ET

Closed as a candidate for the next main strategy. Runs behind this entry:
MAJORS, MAJORS_CONFIRM, BREAKOUT_5Y, BREAKOUT_IMPROVE (all above).
Rule: 10 most-traded coins on Binance; buy a 20-day closing high, sell a 10-day
closing low; 10 equal slots; long only; 0.10% a side.

WHAT WAS SUCCESSFUL (worth keeping)
- It made money in both periods and beat holding by a wide margin: 2018-2020
  +39.3% a year vs -18.6% for holding the same coins; 2021-11 -> 2026-10 +18.0%
  a year vs -28.8% (Bitcoin held: +4.6%).
- It cut the damage in every bad year: 2018 -17% vs -72% (holding); 2022 -19.8%
  vs -87.1% (Bitcoin -64.5%); 2026 Jan-Oct +5.6% vs -35.6% (Bitcoin -12.3%);
  held-back year +7.9% vs Bitcoin -29.5%.
- Costs are not what kills it: still +13.6% a year at 0.35% a side.
- Capacity is fine: the 10th most-traded coin did a median $132M a day.
- Sizing each position by the coin's volatility was the one change that helped
  on every measure in both periods: worst drop -36% -> -25% and -46% -> -28%
  at about the same return (BEST CURRENT VERSION = base + vol_size: +19.0% a
  year / -25% on 2021-26, +29.2% / -28% on 2018-20).
- Engine lessons that outlast the idea: (1) a delisted-and-relisted ticker
  (LUNA) must end the coin; (2) a shuffle test must not change what the
  do-nothing benchmark earns -- check HOLD under any new shuffle; (3) the
  time-shift luck test (real prices, real list, in/out record moved in time).

WHY IT IS CLOSED
- Goal is ~17% a year at a ~10% worst drop; the best version earns ~8-10% a
  year at that drop. Six pre-stated improvements did not close the gap.
- Not independent: monthly correlation with Bitcoin 0.6-0.7.
- Fragile on recent years: ten of 381 trades made all the profit; only the
  15-20 day setting works after 2021; a day's delay halves it.
- Failed the pre-stated bar on the held-back year (Sharpe 0.45 < 0.7).
- Under water for more than a year at a time in every version.
- No untouched Binance data left; further tuning would be fitting to seen results.

IF IT IS EVER REOPENED
Only as a small crypto slice beside CHIMERA, starting from base + vol_size, and
only after a pre-registered check on another venue's history (Coinbase or
Kraken, a list a US account can trade). Not licensed: new settings, coin
picking, relaxed pass margins.

## BTC_INSURE stage 1 (do Bitcoin options price in more movement than happens?) -- FAIL 2026-11-16

scripts/btc_insure_stage1.py, frozen at commit bc568ed, prereg/BTC_INSURE_PREREG.md
(not hand-signed; Blake asked for the check after it was explained).
Data: Deribit's Bitcoin volatility index, daily, 2021-03-24 -> 2026-11-16 (public
API, saved to data/deribit_dvol_btc.csv); Bitcoin hourly closes from
data/binance_1h. One result per calendar month, 2021-04 -> 2026-10 (67 months):
insurer's result = (priced_in^2 - happened^2) / (2 x priced_in), volatility points.
Priced in 58.3% on average, happened 51.7%: gap +6.7 points. Insurer won 73% of
months; average month +4.65; average winner +11.5, average loser -14.0; worst
-67.7 (May 2021: priced in 75%, happened 126%, Bitcoin -35%).
By year (priced in / happened / insurer's total / months won):
  2021 90.6 / 75.5 / +93.2 / 8 of 9      2022 72.4 / 61.3 / +91.9 / 8 of 12
  2023 47.7 / 41.4 / +58.9 / 9 of 12     2024 56.4 / 51.7 / +43.1 / 9 of 12
  2025 45.7 / 43.2 / +22.1 / 8 of 12     2026 42.6 / 41.1 /  +2.4 / 7 of 10
Legs: Sharpe >= 1.0 yes (1.04); profit in both halves yes (+244 / +68);
return per unit of worst drop >= 1.7 NO (0.82); within 0.30 of Bitcoin and
CHIMERA NO (Bitcoin +0.32, CHIMERA +0.07); no average loss in CHIMERA's six
worst months yes (+5.8). -> FAIL, no stage 2.
Read: the overpayment is real (sellers won about three months in four) but
(1) it has shrunk every single year, from ~15 points of gap in 2021 to ~1.5 in
2026 -- the yearly total fell 93 -> 92 -> 59 -> 43 -> 22 -> 2; (2) it is paid
for by crash months: -16.4 points on average in Bitcoin's six worst months, and
one month (May 2021) cost fifteen average months; (3) even at index level, with
no costs, it is 8.2% a year at a 10% worst running loss -- half the goal, and a
published check suggests about half of that survives real trading. It does not
move with CHIMERA (+0.07) and made money in CHIMERA's worst months, so it
diversifies stocks, not Bitcoin crashes. Month-end marks only; drops inside a
month are worse than shown.
Not licensed: defined-risk variants, shorter expiries, timing the sale on the
index level -- each a new idea needing real option quotes.

## FLOOR_TOUCH stage 1 (buy the S&P at the bottom of the day's expected range) -- FAIL 2026-11-16

scripts/floor_touch.py, frozen at commit ef003f8, prereg/FLOOR_TOUCH_PREREG.md (not
hand-signed; Blake: "test the idea", 17:38 ET). Log: logs/floor_touch.txt.
Blake's idea: option prices give the day's expected range, option market makers'
positions give a ceiling and a floor; trade the reversal when they line up. Stage 1
= the free part: range from yesterday's VIX on the SPY 1-minute cache, floor side,
long only, hold to the close, plus two carry-overs from the combo screen (quiet
volume, dip count) and volatility sizing. The market-maker levels were NOT tested.
Data: 2,704 full days 2016-01-04 -> 2026-11-09. Floor touched on 368 days (14%),
median touch 11:01. Futures costs (about 1.7 bp a round trip).
| row | trades | bp/trade before costs (t) | win | early / recent Sharpe | blend |
|---|---|---|---|---|---|
| BASE | 368 | -2.8 (-0.6) | 47% | -0.39 / -0.46 | 0.65 |
| QUIET (quieter half of touches) | 181 | -4.7 (-0.8) | 43% | -0.63 / -0.21 | 0.66 |
| DIPCOUNT (third lower low at the floor) | 298 | -3.9 (-0.9) | 48% | -0.41 / -0.39 | 0.69 |
| BOTH | 158 | -5.1 (-0.9) | 45% | -0.47 / -0.21 | 0.71 |
| info HALF (0.5x range) | 695 | -1.9 (-0.7) | 56% | -0.27 / -0.53 | 0.62 |
| info WIDE (1.5x range) | 166 | +1.4 (+0.2) | 54% | -0.01 / -0.26 | 0.97 |
| info CEIL (short the top of the range) | 354 | -3.7 (-1.0) | 41% | -0.43 / -0.49 | 0.91 |
| control RANDOM | 368 | +0.4 (+0.1) | 54% | -0.30 / -0.19 | 0.77 |
All four judged rows fail every leg; control fails correctly. -> stage 1 CLOSED;
stage 2 not owed.
Read: (1) no bounce at the edge of the expected range, on either side: after a
floor touch the day closed under the floor 52% of the time, and both the floor
buy and the ceiling short lost a few bp before costs -- the same mild
"leaving the range continues" seen in spy_noise_band. (2) Neither carry-over
sorted the trades: quiet touches and third-lower-low entries were slightly worse
than plain touches. The crypto findings did not transfer to the S&P. (3) The long
side moves with CHIMERA (+0.24) and loses in its bad months (-2.7%). (4) Loss
years are the falling ones (2018 -32%, 2022 -14% at 10% volatility): the floor
breaks exactly when it matters. Worst trades: 2026-11-05 -336 bp, 2018-02-05 -304.
Seen after the verdict, NOT licensed: touches in the first half hour averaged
+9.9 bp (104 trades), every later hour was negative; one slice of seven, no test.
Data note: 6 of 368 touches were a one-minute wick or stray print (touch bar
closed more than 0.2% above the floor); fills use closes, so the effect is small.
Design note: QUIET was changed from "volume under normal" (42 trades) to "quieter
than the median earlier touch" from trade counts alone, before any return.
Not licensed: other range widths, exits, stops, time-of-day filters, flipping to
"follow the break". The market-maker ceiling / floor from real option chains is
untested; running it would be a new pre-registered test (QuantConnect chains),
with this result as its prior.

## FLOOR_TOUCH_X (the expected-range idea on 19 assets in 7 classes) -- FAIL 2026-11-16

scripts/floor_touch_x.py, prereg/FLOOR_TOUCH_X_PREREG.md (not hand-signed; Blake, 17:46
ET: "why are we just testing it on SPY why not a bunch of asset classes"). Log:
logs/floor_touch_x.txt. Second ground for FLOOR_TOUCH stage 1.
PROCESS VIOLATION: the freeze commit failed (no git identity in the device shell) and
the run, chained after it, executed anyway. The script and prereg were staged, not
committed, when the real numbers printed. sha256 9a849a57243456ec in the prereg is the
file that ran; committed unchanged afterwards (39cdd08). Not backdated.
Rule: floor = yesterday's close x (1 - yesterday's option volatility index / 100 /
sqrt(252)); day must open above it; a resting buy at the floor fills at the floor when
the day's low is under it; sold at the close; sized 1% / expected move; 1-2 bp a side
(crypto 10). Daily bars 2012-07 -> 2026-11-13 (Yahoo, adjusted), CBOE indexes; BTC / ETH
on Binance daily bars with Deribit's index, 2021-03 -> 2026-10. Market-maker levels NOT
tested.
| row | trades | bp/trade before costs (t, daily totals) | early / recent Sharpe | blend | 2x costs |
|---|---|---|---|---|---|
| BOOK (7 classes, judged) | 10,056 | +0.8 (+0.4) | -0.93 / -0.87 | 0.35 | -1.50 |
| NONSTOCK (metals, oil, bonds, crypto; judged) | 3,417 | +0.5 (+0.1) | -1.19 / -0.90 | 0.29 | -1.66 |
| control RANDOM | 10,173 | +2.3 | -0.38 / -0.75 | 0.48 | |
| info BOOK ceiling short | 10,627 | -7.2 (-3.7) | -1.82 / -1.54 | | |
| info NONSTOCK ceiling short | 3,487 | -15.7 (-4.3) | -1.36 / -1.83 | | |
| info HALF / WIDE (0.5x / 1.5x range) | 19,030 / 4,418 | -0.3 / +5.6 | | | |
Both judged rows fail every leg; control fails correctly. BOOK lost in 14 of 15 years.
By class, floor buy before costs (t on daily totals): US_INDEX +0.6 (+0.2), INTL +1.7
(+0.7), STOCKS +0.8 (+0.3), METALS -4.1 (-0.9), OIL +4.1 (+0.7), BONDS -6.8 (-3.1),
CRYPTO +9.1 (+0.7; cost is 20 bp a round trip). No class clears the five legs.
By asset (bp): QQQ -6.5, IWM +7.1, DIA +0.1, EEM -0.7, EFA +1.8, FXI +10.9, EWZ -1.5,
AAPL +0.4, AMZN +7.3, GOOG -11.0, GS +3.1, IBM +3.5, GLD +2.4, SLV +8.4, GDX -17.4,
USO +4.1, TLT -6.8, BTC +9.7, ETH +8.7; SPY (seen) -2.0. Two of 19 above t +2, three
under -2: what noise looks like.
Stage-1 rules on the other minute data on disk: QQQ BASE -9.6 bp (t -2.0), QUIET -18.6
(-3.0), DIPCOUNT -6.8, BOTH -13.2, ceiling short -11.6 (-2.7); GLD BASE +0.6, QUIET
+2.5, DIPCOUNT +0.3, BOTH -0.1, ceiling short -2.7. Daily-bar and minute versions
agree to within about 3 bp (SPY -2.0 / -2.8, QQQ -6.5 / -9.6, GLD +2.4 / +0.6).
Read: (1) the edge of the option-implied range is not a wall in any asset class. A
buy at the floor earns about nothing before costs (+0.8 bp on 10,056 trades) and
loses the costs. (2) The top of the range is worse to fade: shorts lose 7 bp before
costs across the book and 35-41 bp in BTC / ETH -- a break above the range tends to
continue, the breakout effect already measured. (3) Neither carry-over helped on QQQ
or GLD either; on QQQ quiet touches were the worst. (4) Moves with CHIMERA (+0.30)
and loses in its bad months (-3.4%).
Reporting error found after the run: the printed "(t by day)" column averaged each
day's trades (+7.9 for BOOK). That is the ratio bias from the combo screen (lesson 2):
days that keep falling collect many fills and get the weight of a one-fill day. On
daily TOTALS the t is +0.35. The verdict legs never used that column. The frozen
script is left as run; the corrected figures are appended to the log.
Seen after the verdict, NOT licensed: fills on days when only 1 asset filled averaged
+33.5 bp (830), 2-3 assets +23.7, 4-7 +8.4, 8 or more -31.0 (3,336). The count is only
known at the close and is mostly the same look-ahead (a day that keeps falling adds
fills), so it is not a tradable split as measured. A tradable form ("few other assets
have hit their floor SO FAR today") needs minute data for every asset and would be a
new pre-registered test.
Not licensed: other range widths, exits, stops, dropping assets, promoting a class or
an asset, flipping to "follow the break". The expected-range half of the idea is now
closed on the S&P and on 19 other assets. The market-maker ceiling / floor from real
option chains is still untested; this result and stage 1 are its prior.

## Expected-range idea, three alterations tested 2026-11-16 (Blake, 18:03 ET: "test all of them")

Research note: claude/2026-11-16-floor-touch-alterations.md (project). None of the three
preregs is hand-signed. Each script was committed before its real run (29cf57c, 407bb91,
448c606); the commit-then-run slip of FLOOR_TOUCH_X was not repeated.

### RANGE_BREAK (C: buy a break of the TOP of the day's expected range, BTC / ETH) -- PASS on the bar, goal fit NO
scripts/range_break_crypto.py, prereg/RANGE_BREAK_PREREG.md, logs/range_break_crypto.txt.
Rule: expected move = 30-day standard deviation of daily returns x 1.13; buy-stop at
yesterday's close x (1 + expected move), filled at that level when the day's high is over
it; sold at the UTC day's close; sized 1% / expected move; 10 bp a side; BTC + ETH equal
weight; Coinbase daily bars. UNSEEN window 2017-01 -> 2021-03-24 (never touched by
FLOOR_TOUCH_X); SEEN 2021-03-25 -> 2026-10-31 (the flip was chosen from these years).
| | unseen | seen | whole |
|---|---|---|---|
| trades | 691 | 893 | 1,584 |
| bp/trade before costs | +103.4 | +39.3 | +67.2 (t +6.1) |
| Sharpe, 10 bp a side | 2.05 | 0.75 | 1.33 |
| Sharpe, 20 bp a side | 1.59 | 0.03 | 0.73 |
| Sharpe, 35 bp a side (Coinbase retail) | 0.87 | -1.09 | -0.21 |
Six legs: trades yes; unseen Sharpe 2.05 (>= 0.5) yes; seen 0.75 (>= 0.7) yes, narrowly;
blend with CHIMERA 1.79 (> 1.42) yes; 2x costs +0.73 yes; luck test 0 of 500 random
long-crypto books at or above it (their 95th percentile 0.33) yes. -> PASS.
EFFECT on unseen years: +103.4 bp, t +5.3 -> CONFIRMED.
GOAL FIT: NO. At 10% volatility +13.7% a year, worst drop -12%, ratio 1.16 (need 1.7);
correlation with Bitcoin +0.41 daily / +0.48 monthly (need <= 0.30). By the pre-stated
rule this is a real effect and not a main-strategy candidate.
By year at 10% vol: 2017 +47.7, 2018 +0.7, 2019 +22.5, 2020 +29.0, 2021 +18.5, 2022 -3.6,
2023 +14.1, 2024 +15.5, 2025 -5.2, 2026 +10.3. BTC alone 0.95, ETH alone 1.33. With
CHIMERA: correlation +0.25, +0.1% on average in its bad months.
Info: the option-index range (2021-03 on) gives +37.3 bp and Sharpe 0.45, so on the
original trigger the seen leg would have failed; the judged trigger passed it by 0.05.
After the verdict (info only):
- Not a fill artefact. On Binance hourly bars, waiting for the breaking hour to finish
  and buying its close: BTC +64.4 bp (2018 -> 2021-03) / +29.4 (2021-03 on); ETH +67.4 /
  +32.3, against +67.5 / +36.4 and +73.9 / +43.6 with the fill at the level.
- It is shrinking: +103 bp (2017 -> 2021-03), +70 without 2017, +39 (2021-03 on), +32.5
  over the last five years (Sharpe 0.62 there).
- Fees decide it: at 20 bp a side the seen window is flat; at 35 it loses 10% a year.
- Concentrated: the best 50 of 1,584 trades make 84% of the net profit; in the market on
  38% of business days.
Read: intraday continuation after a one-expected-move up day in BTC / ETH is real, was
large through 2021 and is now about +30 to +40 bp a trade -- a small positive at 10 bp a
side, nothing above that. It moves with Bitcoin. It is a relative of the closed breakout
ride and fails the same goal measures.
Not licensed: other look-backs or widths, other exits, stops, more coins, the short side
of the floor, promoting the unseen-window numbers as the expectation. Open, Blake's
call: a forward paper test at real fees, or the same rule on CME Bitcoin / Ether
futures where a round trip costs a few bp (new pre-registered test).

### GAMMA_GATE (B: fade the S&P range only when market makers are long gamma) -- FAIL, gate does not sort
scripts/gamma_gate.py, prereg/GAMMA_GATE_PREREG.md, logs/gamma_gate.txt. Free form only:
SqueezeMetrics daily GEX (open-interest estimate, 2011-05 on); HIGH = yesterday's GEX
above its 252-day median. Trade = the FLOOR_TOUCH_X SPY floor buy, 2012-07 -> 2026-11-13.
| row | trades | bp/trade before costs (t) | early / recent Sharpe | blend |
|---|---|---|---|---|
| HIGH (judged) | 233 | -1.6 (-0.4) | 0.04 / -0.83 | 0.77 |
| LOW | 288 | -2.2 (-0.4) | -0.73 / 0.09 | 0.75 |
| TOP FIFTH of GEX | 84 | +0.1 | 0.04 / -0.42 | 1.00 |
| HIGH, ceiling short | 183 | -2.2 (-0.7) | -0.01 / -0.91 | 0.75 |
| LOW-FOLLOW (buy the top on LOW days) | 337 | +4.0 (+1.0) | 0.05 / 0.03 | 0.79 |
| HIGH on QQQ / IWM / DIA | 883 | -1.4 (-0.6) | 0.33 / -1.10 | 0.74 |
| LOW on QQQ / IWM / DIA | 957 | +2.5 (+0.8) | -0.31 / 0.20 | 0.81 |
HIGH fails every leg; luck share 0.324; 2x costs -0.42. EFFECT: HIGH minus LOW = +0.6 bp,
t +0.1 -> the gate does NOT sort trades. HIGH was worst in 2022-2025 (2024 -18.5%).
The gate does what the research says to volatility (floors are hit on 233 HIGH days vs
288 LOW days out of 1,974 vs 1,640) and nothing to what happens after a touch.
-> the free form of the market-maker half is CLOSED. Untested and a new decision for
Blake: per-strike walls from option chains (QuantConnect), and real dealer positions
(Cboe Open-Close, paid, six-month free trial). Prior from this run and LATE_TREND: low.

### ALONE_TOUCH stage 1 (A: buy a large stock at its floor only when the market is holding up) -- FAIL
scripts/alone_touch.py, prereg/ALONE_TOUCH_PREREG.md, logs/alone_touch.txt. 99 of today's
S&P 100 (BK would not download) + SPY, Yahoo hourly bars 2024-01-22 -> 2026-11-13, range
from 20-day actual movement x 1.13, fill at the floor in the first hourly bar under it,
sold at the close, 2 bp a side. Market state = SPY's move to the START of the fill hour
in units of its own expected move: ALONE > -0.25, CROWD <= -0.5.
| row | trades | bp before costs | bp after costs (t, daily totals) | book Sharpe |
|---|---|---|---|---|
| ALONE (judged) | 8,215 | -0.3 | -4.3 (-1.5) | -0.99 |
| MID | 1,508 | -2.0 | -6.0 | -0.45 |
| CROWD | 3,931 | +4.4 | +0.4 | -0.42 |
| ALL | 13,654 | +0.8 | -3.2 | -1.01 |
| ALONE minus SPY | 8,215 | -2.5 | -6.5 (-2.7) | -1.75 |
ALONE fails legs 2-5 (both halves negative, luck share 0.530, 2x costs -1.83). EFFECT:
ALONE minus CROWD = -4.7 bp, t -0.6 -> NOT confirmed; if anything the wrong way round.
-> closed at stage 1; the minute-bar test is not owed. The +33 / -31 bp pattern in
FLOOR_TOUCH_X was the look-ahead it was flagged as: once the market's state is taken
BEFORE the fill, it is gone. Bias note: today's membership flatters a dip-buyer and it
still shows nothing. Fourth dead single-stock dip-buy form on large US stocks.
Engine notes from the fake-data checks (all found before any real return): (1) a fake
level computed with a slightly different volatility estimate from the rule's makes every
noise history pass (range_break: +60 bp on noise) -- generator and rule must share the
estimate exactly; (2) a hedge measured from the START of the fill hour counts the
market's fall before the fill (+22 bp on noise).

## 2026-11-16 -- Round 3, second batch: insider (small stocks), fade with puts, breakout on ticks -- all FAIL (closed)
Each frozen in a commit before its real run (13cd1ed, 26b2039, c3bbd02); controls failed correctly.
- INSIDER_MICRO (scripts/archive/insider_micro.py, kill-only): officer/director purchases >= $25k,
  stocks trading $200k-$5M a day, buy the day after the filing, hold 30 days, 1.5% a side.
  11,450 events, 2,276 trades. Sharpe 0.31 / -0.20, blend 0.88. Drift vs IWM over 30 days before
  costs: +0.3% (t 1.1) and +0.4% (t 1.4), medians negative; "price already up 10%" split no better.
  Beats random small stocks (-13%/yr) but nowhere near its costs. With the 2026-10-25 FAILs
  (clusters in liquid stocks, insider dip-buys in S&P names) insider buying is closed in every size.
  Only 52% of insider rows have a price history here (delisted names missing), which flatters it.
- FADE_PUTS stage 1 (scripts/archive/fade_puts.py): the 1,002 validated fade entries, 6-month
  at-the-money puts at Black-Scholes prices, volatility = M x the stock's 63-day volatility, 5%
  spread. M = 1.25 (judged): Sharpe -0.88 / -0.78, $0.63 back per $1. M = 1.0: $0.78 back.
  Break-even M = 0.78 (random liquid stocks: 0.68). 50% finish in the money vs 43% for random
  stocks: the fade is real, but a relative drift of this size does not pay for an option. Second
  FAIL for "options on a drift edge" (deep_state was the first). No QuantConnect stage.
- PLAY_ORB_TICK (scripts/archive/play_orb_tick.py): long+short opening breakout, Alpaca SIP trades.
  (a) Of 2,657 doubtful entries, 577 (22%) were really stopped after the fill, 1,965 survived,
  115 could not be matched (counted as stopped). (b) Slippage measured on 1,000 random breakouts:
  worst price in the second after the trigger: entry +11.1 bp, stop exit +7.9 bp; average price in
  that second: +3.4 / +2.2 bp. Profit before slippage, tick-resolved: +7.4 bp a trade (Sharpe 2.29,
  commission only), 86% of trades exit at the stop. Judged (worst-price fills): -10.6 bp a trade,
  Sharpe -2.66 / -3.84. Info, average-price fills: +2.0 bp, Sharpe 1.04 / 0.08, blend 1.41 -- fails
  the recent leg and the blend even then. Size: a pick trades $12.5M in its first five minutes; a
  20% position is 16% of that on a $10M account. FAIL -> closed.
  Process note: the first tick download dropped NYSE-listed trades (their regular-trade condition
  code is a blank); found and fixed before any result was computed (cd11081); rules unchanged.
Not licensed: choosing a fill definition between "average" and "worst" after the fact; limit-order
or delayed-entry variants are new ideas owing their own registration.

## 2026-11-16 -- PIVOT (classic floor-trader pivot points, 20 assets in 7 classes) -- FAIL (closed)
scripts/archive/pivot_screen.py, frozen in 14528c3 before the run; control failed correctly; smoke
(noise fails, planted bounce passes) verified. Blake's idea ("explore pivot points").
Levels from the previous day: P = (H+L+C)/3, R1 = 2P-L, S1 = 2P-H, R2 = P+(H-L), S2 = P-(H-L).
Judged: S1_BOUNCE (day opens above S1, resting buy at S1, sold at the close), sized 1% / 20-day
volatility, classes equal-weighted, 2012-07 -> 2026-11-13 (crypto from 2021).
- S1_BOUNCE: 20,325 trades, -1.0 bp before costs (t -0.6), Sharpe -1.07 / -1.38, blend 0.11,
  negative every year. Every class between -2.5 and -0.3 bp. FAIL.
- Textbook version on minute bars (buy S1, sell at P, stop at S2): SPY -0.5 bp (792 trades), QQQ
  -1.4 (809), GLD +1.1 (614); P reached 36% of the time, stopped at S2 36%. Nothing.
- Info rows: S2 bounce +0.8 bp; R1 break +4.4 (t 3.1) and R2 break +7.7 (t 5.3) before costs,
  both lose or sit at zero after costs at 2x; "above the pivot is bullish" +2.3 bp, loses after
  costs; weekly S1 bounce +15.5 bp (t 2.3), Sharpe 0.18 / -0.44.
- Info row that cleared the bar's numbers: WEEKLY R1 BREAK (buy a break of last week's R1, hold to
  the week's last close): 6,400 trades, +20.1 bp before costs (t 3.7), Sharpe 1.00 / 0.77, blend
  1.59, worst -15%, Sharpe +0.75 at 2x costs, corr with CHIMERA +0.25. One of eight info rows, not
  judged, NOT promoted. It is a weekly breakout (trend) rule and long-only on a stock-heavy book.
Read: same as FLOOR_TOUCH_X -- support levels are not walls in any asset class; a break of
resistance tends to continue a little. A weekly-break test would be a new pre-registered
hypothesis on data not used here (years before 2012-07, or other assets).

## Break-of-the-top batch, 2026-11-16 evening (Blake, 18:38 ET: "test them")

Research note: claude/2026-11-16-range-break-combos.md (project). Three pre-registered
runs, each script committed before its real run (cbf315e, acb61ef, 55c206d). No prereg
hand-signed. All three FAIL.

### BREAK_COINS (the rule on the largest coins after BTC / ETH; plain, no-push, quiet, minus-Bitcoin) -- FAIL x4
scripts/break_coins.py, prereg/BREAK_COINS_PREREG.md, logs/break_coins.txt. Each UTC day
the 10 most-traded Binance coins after BTC and ETH (93 coins over time); expected move =
30-day standard deviation x 1.13; buy the CLOSE of the first hour whose high is over
yesterday's close x (1 + expected move); sell at midnight UTC; 10 bp a side;
2021-03 -> 2026-10. Never run through this rule before.
| row | trades | bp/trade before costs (t, daily totals) | 2021-23 / 2024-26 Sharpe | blend | luck share |
|---|---|---|---|---|---|
| PLAIN | 3,995 | +24.0 (+2.0) | -0.18 / -0.43 | 0.97 | 0.000 |
| NO_PUSH (taker-buy share of the breaking hour <= 50%) | 777 | +1.8 (+0.1) | -0.50 / -0.99 | 0.69 | 0.967 |
| QUIET (7-day volatility <= 0.75 x 30-day) | 1,107 | +29.4 (+1.5) | -0.53 / 0.47 | 0.97 | 0.203 |
| MINUS_BTC (Bitcoin short against it, 20 bp a side) | 3,995 | +6.9 (+0.8) | -1.79 / -1.21 | -0.31 | 0.197 |
| info PLAIN filled at the level | 3,995 | +29.0 | 0.12 / -0.17 | 1.19 | |
| info PUSH (the trades NO_PUSH drops) | 3,218 | +29.4 (+2.3) | -0.02 / 0.04 | 1.08 | |
All four fail; no EFFECT confirmed. 2026 was -23% (PLAIN, at 10% volatility).
Read: (1) PLAIN's +24 bp is real against being long these coins on random days (their
random books lose: median Sharpe -1.20) but it is the size of the 20 bp round trip.
(2) With Bitcoin sold against it, +6.9 bp: the continuation is mostly the whole market
moving, not the coin. That is why RANGE_BREAK moves with Bitcoin, and why a
market-neutral version has nothing in it. (3) NO_PUSH is the wrong way round at this
horizon: breaks WITH aggressive buying made +29, without +2. The minutes-scale study
does not carry to hours. (4) QUIET does nothing (+29 vs +22 for the rest).
By coin (bp): SOL +30, BNB +24, XRP +62, DOGE +19, ADA +6, SUI +55, PEPE +30, MATIC +52,
TRX -2, SHIB -34, AVAX -54.
Data-handling flaw found after the run, not rerun: a day with fewer than 23 hourly bars
blanks the daily close, which switches the rule off for the next 30 days. Four such days
in 2021 removed about 130 days of that year for every coin (2021 has 350 breaks against
675-814 in later years). No bias in direction; fewer 2021 trades. Fixed in
range_break_futures before its run.
Not licensed: other thresholds, list sizes, exits, flipping NO_PUSH to "push only".

### RANGE_BREAK_FUT (RANGE_BREAK at futures fees and hours, cautious entry) -- FAIL
scripts/range_break_futures.py, prereg/RANGE_BREAK_FUT_PREREG.md,
logs/range_break_futures.txt. Seen data (same coins and years as RANGE_BREAK): an
implementation estimate, not new evidence. Binance spot hourly bars for BTC / ETH cut
into CME sessions (6pm -> 5pm New York, Monday-Friday); buy the close of the breaking
hour, sell at the session close; 5 bp a side.
| row | trades e / r | bp before costs | early / recent Sharpe | blend |
|---|---|---|---|---|
| BREAK (judged) | 374 / 532 | +25.8 (t +2.2) | 0.99 / 0.40 | 1.38 |
| BTC alone | 197 / 270 | +27.8 | 0.92 / 0.71 | 1.50 |
| ETH alone | 177 / 262 | +23.7 | 0.72 / 0.03 | 1.11 |
| filled at the level | 386 / 546 | +31.5 | 1.08 / 0.64 | 1.52 |
| 2 bp a side | | | 1.13 / 0.61 | 1.50 |
| 10 bp a side | | | 0.76 / 0.05 | 1.16 |
| all 7 days | 658 / 775 | +24.9 | 1.07 / 0.51 | 1.43 |
Fails leg 3 (recent 0.40, need 0.7) and leg 4 (blend 1.38); luck share 0.000; 2x costs
+0.35. Recent window: +3.7% a year at 10% volatility, +18.4 bp a trade. Goal measures:
ratio 0.39, Bitcoin correlation 0.32. By year: 2018 -3.2, 2019 +13.3, 2020 +27.8, 2021
+3.6, 2022 -8.0, 2023 +10.7, 2024 +6.0, 2025 -5.1, 2026 +14.8. Yahoo's real futures
daily bars, filled at the level, agree on size (BTC +25.9 bp, ETH +23.7).
Read: lower fees do not rescue it. Even at 2 bp a side the recent Sharpe is 0.61. What
RANGE_BREAK's pass rested on was the fill at the level (+6 bp), the weekends, 2017, and
a seen window starting in March 2021 (a strong year); with the cautious entry on
weekday sessions the last five years are 0.40. RANGE_BREAK stays a pass on its own
pre-stated terms and is downgraded in practice: small, Bitcoin-linked, not improved by
a cheaper venue. First draft of the script used a mismatched fake-data generator (14
false passes of 20 on noise) and Yahoo bars with unclear hours; both replaced before
any real return.

### BREAK_X (buy the break of the top in 18 stock, bond, metal and oil funds and stocks) -- FAIL x2, effect real before 2012
scripts/break_x.py, prereg/BREAK_X_PREREG.md, logs/break_x.txt. Yahoo adjusted daily
bars 1999 -> 2026-11-13, range from 30-day actual movement x 1.13, buy-stop filled at
the level, sold at the close, 1-2 bp a side + 1 bp slippage. UNSEEN 2000-01 -> 2012-06;
SEEN 2012-07 on.
| row | trades u / s | bp before costs | unseen / seen Sharpe | blend | last five years |
|---|---|---|---|---|---|
| BOOK (6 classes) | 8,697 / 11,448 | +7.5 (t +5.0) | 0.97 / -0.10 | 0.66 | Sharpe -0.50, +1.3 bp |
| NONSTOCK (metals, oil, bonds) | 1,602 / 2,947 | +7.4 (t +3.5) | 0.63 / -0.11 | 0.80 | Sharpe -0.45, +1.8 bp |
Both fail leg 3, leg 4 and 2x costs. EFFECT on unseen years CONFIRMED for both (+12.5 bp
t +4.7; +11.3 bp t +3.0), luck share 0.000.
BOOK by period, bp before costs: 2000-04 +15.3, 2004-08 +9.4, 2008-12 +13.9, 2012-17
+7.6, 2017-21 +2.9, 2021-26 +1.3. Per asset the unseen window is positive in 17 of 18
(IWM +20, EEM +31, FXI +23, AAPL +21, GOOG +20, USO +19); in the last five years the
largest is GLD +8.2 (t 2.0) and most are within 4 bp of zero.
Read: breaks of the day's expected range used to continue in every asset class and the
effect has been competed away, steadily, over twenty years. Crypto is the same effect
at an earlier stage of the same decline (+103 bp to 2021, +39 after, +18 to +26 on the
cautious weekday version). The fill at the level flatters all of these by a few bp.
Not licensed: promoting GLD or any asset, other widths or look-backs.

## BACKFILL (written 2026-11-16) -- research from 2026-10-28 to 2026-11-15 that had no entry here
These tests were run, logged (logs/archive) and indexed (scripts/INDEX.md) at the time, but their
results lived only in Claude project notes. Entered now from those notes; nothing was re-run.
Plain-English overview of everything: docs/RESEARCH_SUMMARY.md.

### CHIMERA build, 2026-10-28 -> 2026-11-10
- Momentum-crash research: published crash fixes target the short leg; CHIMERA is long-only, so
  its drops are market beta + concentration. Tested and failed: volatility targeting, the 693- and
  2,619-rule crash-warning searches, turning points, per-stock stops.
- REGIME sizer (size from MTUM: calm 100%, normal 70%, stressed 35%; rest T-bills), QuantConnect
  2017-01 -> 2026-06: 24.1% / Sharpe 0.945 / worst -19.1% vs fixed 70%: 24.0% / 0.863 / -30.8%.
  KEPT. Research luck test p = 0.15; proof must come from paper trading.
- Fixes for leadership-flip losses, all FAIL: weekly / fast-down regime (1990-2016 8.9% / 0.55 vs
  11.3% / 0.67 monthly; QC weekly check 23.9% / 0.90 / -22.2% vs 25.3% / 0.96 / -20.8%), four
  staggered tranches (1.21 vs 1.26), 12m+6m blend (20.6% vs 25.6%), DBMF sleeve (Sharpe 1.28 vs
  1.35, worst -23.1% vs -18.9%).
- Diversifier scan (37 funds, 2016-12 -> 2026-06): nothing listed gets near Sharpe 1.5; ceiling
  about +0.1. Sleeve tests on QC: T-bills 24.1% / 0.945 / -19.1%; gold 27.0% / 1.022 / -23.6%
  (FAIL: worst drop); gold/KMLM trend 27.1% / 1.019 / -23.6% (FAIL); GUARD (gold, KMLM or T-bills
  when stressed) 25.7% / 0.978 / -19.4% -- missed its bar, CHOSEN by Blake.
- Lock lab (what to hold after the +30% lock; 234 windows 2000-2025): no basket beats the 11
  equal-weight sectors on the pre-stated rule -> unchanged.

### Second-strategy search, futures and commodities, 2026-11-04 -> 2026-11-10
- futures_lab on QuantConnect (31 markets, 2010-2026), Sharpe early / last 5y / blend:
  BASIS_MOM 0.31 / 0.67 / 1.44 (closest), SKEW 0.19 / -0.10, CARRY_MOM -0.26 / 0.38, NATGAS_EIA
  0.40 / -0.02, TSY_CARRY -0.53 / -1.00, FX_CARRY -0.40 / 0.58. All FAIL.
- futures_mr_orb daily spreads: CRACK -0.43 / 0.24, CRUSH 0.26 / -0.77, CORN_WHEAT 0.19 / 0.02,
  book 0.09 / 0.03. Hourly breakouts on 10 futures: ORB -3.0 bp a trade, last-hour momentum -3.7,
  noise band -5.7, random -3.7. All FAIL (FLY finally run 2026-11-16: 0.15 / 0.43).
- nq_mr_ga (genetic search, Nasdaq intraday mean reversion): test Sharpe -0.48; shuffled data
  scored higher in training. FAIL.
- gold_choch ("smart money" 15-minute gold setup): 488 trades, -0.057 R, same as random 1:3
  brackets. FAIL.
- Primordial evolution on 16 commodity funds, hourly: 0 survivors of 54 trials.
- shape_edge (12 chart shapes x indicators, ~1,850 rules): best rule t 1.24 vs 1.23 for the best
  rule on shuffled data (p 0.475). FAIL.
- flows_screen: HEDGE_PR -0.01 / 0.69, PRESSURE 0.19 / 0.55, MONTH_END 0.75 / 0.67, AUCTION
  0.63 / 0.36, TSY_CAL (month-end + auction) 0.98 / 0.72, blend 1.75 -> PASS.
- spy_noise_band (Zarattini-Aziz-Barbon, exact rules, SPY minutes 2016-2026): Sharpe 0.37 (paper
  1.33), 0.03 after publication, worst -47%. FAIL.
- TSY_CAL on QuantConnect: v1 "confirmed" (1.14 / 0.80) was wrong -- slippage never applied to the
  traded contracts and the roll order was rejected on 114 days. v2 (corrected): CAGR 5.9%,
  Sharpe 0.62 / 0.56 (needs 0.7), worst -21%, one day -11.2% at 11x leverage. NOT CONFIRMED;
  SHELVED by Blake 2026-11-16. Lesson: set costs on the mapped contract, roll at the rebalance,
  cap leverage in the rules.

### Brain sentiment long / short (QuantConnect, 2026-11-10) -- FAIL
-11.2% a year, Sharpe -2.3 / -2.4; about zero before costs, costs 7-14% a year.

### Currencies, 2026-11-10 -> 2026-11-15 -- 0 of 14 (Dukascopy hourly 2004 -> 2026-10)
- fx_screen: PAIR (AUD/NZD gap) -0.43 / -0.20; BLOC 0.25 / 0.38 (closest); CATCHUP -2.38 / -3.02
  (about +1.4 before costs, costs twice the edge); HOME -2.86 / -2.41; NEWS not run (no RBNZ dates).
- fx_grid (AUD/NZD grid, no doubling): no stop -0.50 / -0.76, basket stop -0.71 / -1.06, with a
  volatility pause -0.70 / -1.05; the snap-back paid 2004-2012 only.
- fx_rotation (weekly reversal, 18 currencies): -0.33 / -1.23; G10 alone 0.05 / -0.13.
- fx_calendar: MONTH_END -0.48 / -0.40, FOMC_CARRY -0.26 / -0.22, GOTOBI -0.49 / -1.22.
- fx_active: FIXREV (fixing pattern) 3.8 bp a day 2004-13 -> 0.8 since 2014, fails at zero cost;
  SPILL no edge. (mh_vote on FX has its own entry above.)

### Structural ideas, 2026-11-15
- structural_screen: NIGHT (momentum picks held overnight only) +36% a year before costs, 23.1% /
  1.07 at 2 bp a side, 11.3% / 0.61 at 4 bp -> FAIL by rule; LOWVOL 0.76 / 0.55 FAIL; VIXCARRY
  0.72 / 0.02 FAIL; CEF discounts 0.47 / 0.83, blend 1.31 FAIL.
- night_screen (index and commodity funds overnight): all FAIL; night_gap GAP1 FAIL (2017-21
  worse than holding); GAPSTEP PASS, weak, SHELVED -> docs/NIGHT_GAPSTEP.md.
- mine_seismic stage 1: blast counts vs mine output, median yearly correlation +0.06 (coal),
  +0.10 (quarries). FAIL.

## EXPECTED-RANGE IDEA -- CLOSED 2026-11-16 (Blake, 18:53 ET: "if u think close it then we will")

Closed as a line of research on Claude's recommendation and Blake's decision. Eight
pre-registered runs in one day; scripts stay in scripts/ under their own INDEX heading.
| run | what | verdict |
|---|---|---|
| FLOOR_TOUCH | buy the S&P at the bottom of the option-implied daily range; quiet-volume and dip-count rows | FAIL x4 |
| FLOOR_TOUCH_X | the same on 19 assets in 7 classes | FAIL x2 |
| GAMMA_GATE | only on days market makers are positioned against moves (free estimate) | FAIL, gate does not sort |
| ALONE_TOUCH | only when a stock falls while the market holds up | FAIL |
| RANGE_BREAK | BTC / ETH: buy a break of the top instead | PASS on the bar, goal fit NO |
| BREAK_COINS | that rule on 10 other large coins; order-flow, quiet-week, Bitcoin-hedged rows | FAIL x4 |
| RANGE_BREAK_FUT | that rule at futures hours and fees, cautious entry | FAIL |
| BREAK_X | that rule on 18 funds and stocks, 2000-2026 | FAIL x2; real before 2012 |
What is settled:
1. The edge of the day's expected range is not a wall in any market, with or without a
   positioning gate or a market-state filter.
2. A break of the top used to continue everywhere (+15 bp a trade in the early 2000s,
   Sharpe 0.97 before 2012) and has been competed away (+1 bp over the last five years).
3. In crypto the same effect is still visible (+18 to +26 bp a trade on a tradable
   version since 2021), about the size of its fees, and it is the whole market moving:
   +7 bp with Bitcoin hedged out. It cannot be made independent of Bitcoin.
4. RANGE_BREAK's pass stands on its pre-stated terms and is not a candidate: it rested on
   a fill at the level, weekends, 2017 and a seen window that began in March 2021.
Not tested, and the only way back in: market-maker positioning in Bitcoin options from
real Deribit history (paid), as a new pre-registered test. Prior: low.
Do not re-propose: other range widths, look-backs, exits, stops, time-of-day or
volume filters, other coins, cheaper venues, hedged versions of the same trade.
Carry-forward for the next search: price-pattern trades on liquid markets keep turning
out real-but-competed-away (this, noise band, opening range, dip counts). Look for
edges that exist because someone is forced or paid to be on the other side.

## 2026-11-16 -- PIVOT follow-ups: WEEKLY_BREAK on unseen data, WALL_PIVOT confluence -- both FAIL (closed)
scripts/archive/pivot2.py, frozen in e2c4026 before any real run; smokes verified (noise fails,
planted passes); controls failed correctly. Logs: logs/archive/pivot2_weekly.txt (OLD ground),
pivot2_weekly_fresh.txt (FRESH ground, run on its own -- the two together exceed the 3-minute shell
limit; same code), pivot2_wall.txt. The docstring says 41 fresh funds; the list has 40.
- WEEKLY_BREAK (the pivot_screen side row: buy a break of last week's R1, hold to the week's close).
  OLD ground (same 18 funds, 1993 -> 2012-06): 5,005 trades, +29.4 bp before costs (t 4.3), Sharpe
  0.71, beats all 200 random-entry books -- but HOLDING the same book scores 1.02. FAIL (below hold).
  FRESH ground (40 other funds in 7 classes, 2012-07 -> 2026-11): 13,732 trades, +9.1 bp (t 3.3),
  Sharpe 0.21 / 0.26, blend 1.27, -0.32 at double costs, hold 0.74, beats 92% of random books
  (needs 95%). FAIL on every leg. The 1.00 / 0.77 seen in pivot_screen did not carry to fresh funds
  in the same years: best-of-seven selection. Breaks do continue (+9 to +29 bp a week before costs,
  better than random entries) but earn less than simply holding. Closed.
- WALL_PIVOT (Blake: "our iv wall idea ... combining it with price pivots"): days when the
  option-implied floor (close x (1 - vol index / sqrt(252))) and pivot S1 sit within 0.2 of the
  day's expected move; resting buy at their midpoint, sold at the close; 20 assets, 2012-07 on.
  1,179 trades, -7.4 bp before costs (t -1.1), Sharpe -1.16 / -0.28, blend 0.65. Floor on
  non-confluence days: +1.9 bp. Top of the range + R1: short +3.1 bp, break -3.1 bp. Negative in
  six of seven classes (crypto +30.9 bp, t 1.2, 20 bp cost). FAIL: agreement between the two
  levels makes the level no stronger. Dealer walls from real option positions remain untested
  (needs option-chain history).
Not licensed: other tolerances, other levels (S2, P), exits, or a crypto-only version.

### BACKFILL part 2 (written 2026-11-16): CHIMERA-build experiments, 2026-10-27 -> 2026-11-03
Each had a log and an index line but no entry here. The description is the script's own; the
result is the last verdict line of its log, copied by script (nothing re-run, nothing retyped).

- momentum_overlay: test CHIMERA's on/off rules on Primordial's own daily -> LOCK30+S20: Sharpe 1.02 vs 1.14, worst -34.7% vs -37.6% -> FAIL
- momentum_rebound: Blake's EXACT stop-and-buy-back idea on top of the -> LOCK30+R20: Sharpe 0.68 vs 1.14, worst -40.1% vs -37.6% -> FAIL
- momentum_rebound10: Blake's stop-and-buy-back idea, ADX swapped for a NEW 10-DAY HIGH on top of the -> LOCK30+H20: Sharpe 0.78 vs 1.14, worst -30.6% vs -37.6% -> FAIL
- profit_guard: Blake's "protect the year" idea, two parts tested separately. -> IDEA 2 GUARD   : FAIL
- buyback_lab: creative BUY-BACK switches for a momentum stop, each built -> PASS -- port DDCTRL to QuantConnect as a switch
- dd_check: two checks on DDCTRL (drawdown control) before trusting it. -> FAIL -- DDCTRL is mostly just holding less; keep CHIMERA-70
- dd2_lab: DD2: the drawdown dimmer, rebuilt. Pass test: judge.py. -> FINAL: DD2 alone (book 126d, zero 1.0x vol, floor 0%) -> FAIL
- regime_sizer: REGIME SIZER alone (TEST A) and with the DD2 dimmer on -> TEST B  REGIME + DD2 126d, 1.5x vol    -> FAIL
- regime_fast: can REGIME react faster than once a month? -> FAIL -- keep REGIME checking monthly
- momentum_tranche: fix the HOLDINGS, not the timing. -> SPEED BLEND: Sharpe 1.00 vs 1.21, worst -19.3% vs -19.1%, losing yrs 2 vs 2, halves 1.46/1.27 and 0.67/1.16 -> FAIL
- momentum_variants: change WHICH stocks the book picks instead of timing -> HIGH52    Sharpe 0.36 vs 1.19 | worst -37.9% vs -37.6% | last5y 0.06 vs 1.14 -> FAIL
- momentum_cap: ONE pre-stated test: does capping how many of the top 20 -> Sharpe 0.74 vs 0.82 | worst drop -50.0% vs -48.5% -> FAIL
- momentum_gap: Huang (2022, Review of Financial Studies) "The Momentum -> FAIL -- keep LOCK30 as is
- momentum_more: a second batch of add-ons on steady momentum (all -> BASE: return +23.0% vs same-risk SPY +22.3% | Sharpe 0.79 vs SPY 0.91 -> FAIL
- value_momentum: does a VALUE book (cheap stocks) cancel momentum's bad -> VM70+LOCK30: Sharpe 0.78 vs STEADY 1.10 and T70 0.99 | worst -45.0% vs -37.6% -> FAIL
- crowding_signal: TWO research-based crash signals for a winners-only -> FAIL -- keep CHIMERA-70 as is
- crowd_combo_search: CROWD and WBETA combined with every warning sign -> FAIL -- keep CHIMERA-70 as is
- macro_combo_search: can an early warning predict momentum's drops if we -> FAIL -- keep CHIMERA-70 as is
- crash_warning_search: can an EARLY WARNING spot momentum crashes before -> FAIL -- keep LOCK30 as is
- adx_psar: Wilder's own pairing: ADX (is there a strong trend?) + -> 2008-21 Sharpe 0.22 (need >= 0.3), last 5y 0.27 (need >= 0.5), improves momentum blend: True -> FAIL
Read: every stop, buy-back, crowding, macro-warning and stock-selection change to steady momentum
failed its pre-stated test; buyback_lab's DDCTRL pass was reversed by dd_check (it was mostly just
holding less). Only the monthly REGIME sizer survived, and it is in CHIMERA.

## AUDIT 2026-11-16 -- record checked; one measurement added (full text: docs/AUDIT_2026-11-16.md)
- All round-3 tests ran the code frozen before them; stale status lines fixed; two backfill blocks
  added above. Mistakes and weak spots are listed in the audit file.
- Measurement (not a strategy test): on 190 random stock-days 2017-2026, the SIP daily-bar close
  equals the closing-auction print 98% of the time (mean gap 0.1 bp); the bar open equals the
  opening-auction print 89% of the time, mean signed gap +0.5 bp (seller's favour), mean absolute
  gap 4 bp. NIGHT's assumed 2 bp a side was therefore a guess on the high side for auction orders;
  its FAIL-by-rule rested on that guess. NIGHT stays shelved until Blake reopens it; reopening
  means a new pre-registered QuantConnect test with auction orders, not a re-score of the old run.
- Flagged as the two results in the ledger closest to the goal: the hype-fade short book with a
  50% stop (never run forward; dropped only because it shorts stocks) and NIGHT.

## CORRECTION 2026-11-16 -- the attention FADE "PASS" (2026-10-27) was a benchmark artifact
Applies to the entries above titled "FADE TRADE FOUND", "Fade 50% stop-loss validated on SMALL
caps", "Three-engine stack" and "Volatility reduction: risk-balanced stack WORKS".
The fade was dropped from CHIMERA at the end of October as a benchmark artifact (project plan:
"Dead engines: futures trend (QC -6%/yr), attention fade (benchmark artifact)"), but no entry here
said so, and the 2026-11-16 audit first repeated the PASS as a lead before finding this.
Check from the recorded trades (data/fade_trades.csv, 1,002 trades, median hold 333 days):
- the shorted stocks rose 9.0% on average (2017-21 +17.1%; 2021-25 +1.2%);
- the hedge used in every fade test, the equal-weight average of same-size stocks, rose 21.7%;
- IWM over the same windows rose 10.8%.
Hedged short per trade: +12.7% vs the equal-weight average; +1.8% vs IWM (2017-21 -0.6%, 2021-25
+4.2%; MID +0.7%, SMALL +3.4%), before borrow fees and trading costs.
Read: hyped weak-trend stocks lag an equal-weight average of their peers, but that average cannot
be bought (it is rebalanced daily across hundreds of names and built from stocks with price
history). Against a fund one can hold, the short earns about nothing. Status: DEAD, not "blocked
by shorting". FADE_PUTS (2026-11-16) failed for the same underlying reason.
Lesson: judge every hedged or relative result against something that can actually be held.

## Recorded 2026-11-16 from other chats (results and ideas that were not in the repo)
- Wikipedia + Google Trends attention spikes on a hand-picked list of well-known stocks (chat
  "Wikipedia views stock signal backtest", script attn_spike_study.py, not in the repo): down-spikes
  with both signals, 39 events, +4.0% median vs SPY over 21 days (mean +11.5%, five winners MSTR x2,
  COIN, SMCI, HOOD, SOFI), positive median each year 2022-2026; Wikipedia-only -1.4%, Trends-only
  +0.3%. Set aside as hindsight (the list is survivors). Unproven; needs a list fixed in advance
  that includes dead companies.
- Exchange-listing footprints (research + one check, claude project note 2026-11-16): 10 memecoins
  added to BitGo's public code for Robinhood Chain: +7 days mean +3.4%, median -10.5%; two winners
  carry it. Not a signal alone; a forward monitor was proposed, not built.
- Proposed, not tested: Kalshi crypto contracts as a maker; 21:00-23:00 UTC as execution time for
  crypto trades made anyway (the effect is Sharpe +0.64 before costs, destroyed by daily trading);
  two-sided trend on big coins through futures.
- QuantConnect files recovered into qc/ (see qc/README.md).

## RE-RUN AUDIT 2026-11-16 -- 88 stored results re-executed, no verdict changed; three old PASS entries corrected
Detail: docs/AUDIT_2026-11-16.md section 8.
- Re-run from cached data and compared with the logs: 67 identical (all ten round-3 results, eight
  tests from the other chats, momentum_v2 / regime_sizer / dd2_lab, 45 older); 21 with the same
  verdict and small number changes from newer or re-downloaded data; none flipped. Not re-run:
  four that need more than three minutes, two that need an e-mail argument, nine with a one-look
  guard (their saved result files say failed, as recorded here).
- Applies to "Attention FADE confirmed on MID caps (first PASS)" (2026-10-27): same equal-weight
  hedge as the rest of the fade work -> covered by the CORRECTION above. Status DEAD.
- Applies to "Two-way multi-asset trend (managed-futures style) stacked on momentum -- PASS"
  (2026-10-27): the ETF result reproduces (trend_ls), but the version on real futures lost about 6%
  a year on QuantConnect (source: project plan "Dead engines: futures trend (QC -6%/yr)"; that
  QuantConnect log is not in the repo). Status DEAD.
- Applies to "Crypto trend sleeve ... PASS, but driven by 2017": unchanged, never a lead.
- The daily stock price cache is outside the repo (~/.primordial_cache). Re-downloaded prices give
  the same verdicts, not the same digits.
- Not allowed next: quoting any of the entries above as a PASS without this note.

## CHECK 2026-11-16 -- "coins sag while on the most-traded list" is mostly compounding, not a short
Audit section 10 (docs/AUDIT_2026-11-16.md). Not a strategy test; a description of the MAJORS HOLD
benchmark on windows already opened. Holding Binance's 10 most-traded coins: -28.0% a year
compounded over 2021-11 -> 2026-10, but the plain average of its daily moves is -5.1% a year
(t -0.2); 2021-06 -> 2025-10: -9.6% compounded, +21.6% average (t +0.6). The basket swings 74-79%
a year, and compounding at that swing costs about a quarter a year by itself. Short the list, long
Bitcoin: +15.0% a year compounded, swing 42%, t +1.2 (five years); +7.9%, t +0.8 (2021-06 ->
2025-10); +21.9%, t +0.8 (held-back year). Before funding, fees and squeezes. Read: about half a
Sharpe before costs, not different from zero. Not a lead. Lesson (same as the fade): turn a gap
between two compounded numbers into the daily profit of the actual trade before believing it.
Not licensed: a short-the-list test on these windows (numbers seen).

## deep_state -- SHUT DOWN (recorded 2026-11-16 from Blake)
Blake: "it was doing terribly for the whole 2 months since summer and then we shut it down and
replaced it with chimera". No trade-by-trade grade against PREREGISTRATION.md (60 closed trades,
+0.30% a trade, 60% winners) is on record, so this is a stop, not a registered FAIL. Section 6
above ("Live status") is superseded. Read: every deep_state pass (US mid-caps, UK, Canada) was on
lists of surviving companies, and the 2026-10-25 dip work showed such lists manufacture
dip-rebound edges; a poor live record is what that explanation predicts. Lesson: a backtest pass
on our strictest test still failed live. Do not count deep_state as a working signal.

## SIGNAL BENCH, batch 1 (2026-11-16) -- 22 of 50 signal ideas on one scorecard: 3 KEEP (#1, #39, #3), each with a caveat
scripts/signal_bench.py, frozen at commit 5e28332 before any real-data run (Blake, 22:49 ET: "write a
script to test all 50"; rule sheet = the script's docstring, not hand-signed). Ideas and sources:
docs/SIGNAL_IDEAS.md. Logs: logs/signal_bench.txt, logs/signal_bench_noise.txt. Results: out/signal_bench/.
Scorecard: each signal against the same asset or universe at the same average size (timing and
selection: yearly mean of the difference over its yearly swing; size dials: Sharpe difference); luck
p from 500 versions with the signal broken (moved in time, or random stocks / coins / signs). KEEP =
passes a 10% false-discovery cut across all signals run, score > 0 in both halves and at double
costs, own return positive at double costs, enough trades. Checks before the run: fake-data
self-test (40 patternless signals: none kept; planted edge and planted dial found); every signal on
fake prices: nothing kept (two low p-values, 0.006 and 0.018, did not repeat on five other sets).
| # | signal | window | score | halves | luck p | verdict |
|---|---|---|---|---|---|---|
| 1 | overnight-persistence picker (20 stocks with the highest overnight return over 63 nights, held overnight only) | 2017-04 -> 2026-06 | +3.45 | +4.68 / +2.16 | 0.002 | KEEP |
| 39 | Bitcoin 21:00-23:00 UTC, no costs | 2017-08 -> 2021-05 | +1.87 | +1.37 / +2.68 | 0.002 | KEEP |
| 38 | volatility cap on momentum picks | 2017-04 -> 2026-06 | +0.05 | -0.12 / +0.22 | 0.004 | beats luck, fails halves |
| 3 | pension rebalancing (S&P minus Treasuries against their recent relative move) | 2002-08 -> 2026-11 | +0.36 | +0.41 / +0.29 | 0.010 | KEEP |
| 2 | VIX-curve size dial | 2009-09 -> 2026-11 | +0.05 | 0.00 / +0.08 | 0.036 | no |
| 29 | Fed and jobs days | 2003 -> 2026-11 | +0.32 | +0.58 / +0.04 | 0.036 | no |
| 43 | Coinbase price gap | 2017-08 -> 2026-10 | +0.61 | +0.77 / +0.40 | 0.046 | no |
| 27 | turn of the month | 1993 -> 2026-11 | +0.18 | +0.27 / +0.08 | 0.080 | no |
| 42 | stablecoin supply | 2018-12 -> 2026-10 | +0.38 | +0.68 / -0.06 | 0.124 | no |
| 32 | expected minus actual swings | 1995 -> 2026-11 | +0.15 | +0.15 / +0.15 | 0.140 | no |
| 6 | dividend month | 2017-02 -> 2026-06 | -0.42 | | 0.208 | no |
| 8 | dealer-positioning dial | 2012-05 -> 2026-11 | -0.05 | | 0.463 | no |
| 5 | buy at the close on rebalance day (+0.02% a year) | 2017-04 -> 2026-06 | +0.01 | | 0.481 | no |
| 34, 36, 33, 28 | bonds lead stocks; buyback blackout; off-exchange buying; option expiry week | | about 0 | | 0.50-0.55 | no |
| 48, 31, 45, 15, 50 | weekly coin winners; total insider buying; weekend futures gap; activist filings; Bitcoin expected-swing dial | | negative | | 0.59-0.88 | no |
Not run: #37 Fed liquidity (FRED would not download). Not testable from free data yet (27, listed
with reasons in the log): #4, 7, 9-14, 16-26, 30, 35, 40, 41, 44, 46, 47, 49.
Read:
- #1 passes the rule and is NOT usable as tested. Picks earned +80% a year overnight before costs
  (all stocks +16%) and lost 66% a year in the daytime. Looked at after the verdict (info only):
  the picks swing about 100% a year and are mostly micro-cap speculative stocks (most picked FCEL,
  BNGO, WKHS, GNPX, SENS, NVAX; 452 distinct names; many now trade under $2M a day). FLAW in the
  frozen filter: the $5 price floor used split-adjusted prices, so former penny stocks pass (later
  reverse splits raise their adjusted history). The pattern (gap up overnight, fade in the day) is
  real in the data and published (Lou, Polk, Skouras 2019); nothing here shows it can be traded.
  Positive overnight in 9 of 10 years (2022 -3%), smaller in the second half.
- #39 confirms on unseen years what CLOCKSHOCK found on 2021-25: the two hours earned 13.9 bp a day
  against a fair share of 2.3 bp (Bitcoin, 2017-08 -> 2021-05). No costs in the test, so it is an
  execution-timing finding only; CLOCKSHOCK measured it at 0.64 Sharpe before costs since 2021.
- #3 is small and steady: 0.36, both halves, 0.31 at double costs, own Sharpe 0.31 after costs, on
  a simplified form of the published signals, including years after the paper's sample. Below the
  house bar alone. A cousin of the Treasury month-end leg (0.75 / 0.67 on paper).
- None of the size dials passed (VIX curve, dealer positioning, expected-swing index, volatility
  cap). The VIX-curve dial was slightly negative on CHIMERA's stock picker (-0.07).
Not licensed: changing any threshold, window or cost of the 22; promoting a near miss (#38, #2, #29,
#43); treating a KEEP as a strategy. Licensed as NEW registered tests: #1 on stocks trading $50M+ a
day with unadjusted prices and real auction prices; #3 on futures with the paper's exact signals.

## SIGNAL BENCH, BATCH 2 (28 more signals, all on free data) -- 4 KEEP by the rule, each with a caveat 2026-11-17
scripts/signal_bench2.py, frozen at commit ea91c5a before any real-data run (fake-price run kept
nothing: logs/signal_bench2_noise.txt). Log: logs/signal_bench2.txt. Ideas and sources:
docs/SIGNAL_IDEAS.md, "BATCH 2". Not hand-signed (Blake, 2026-11-16 23:27 ET: 50 signal ideas
"testable with data that is accessible to you ... write a script to test all 50"; batch 1, another
chat, had judged 22 of its 50; this batch brings the number judged to 50).
Same scorecard and judge as batch 1. Pass rule stricter in one leg: the luck p must pass a 10%
false-discovery cut across all 50 signals of both batches. 1,000 broken versions per signal.

KEEP by the rule (score = Sharpe of signal minus comparison; halves; luck p):
- #65 funding carry with a switch (hold Bitcoin, sell the perpetual future, only after the 7-day
  funding rate is over 10% a year): +3.85; +5.76 / +0.82; p 0.001. By year, funding earned while
  on: 2020 +16.8%, 2021 +29.9%, 2022 +0.5%, 2023 +4.2%, 2024 +9.6%, 2025 +0.5%, 2026 0 (switch on
  0% of days; funding +2.6% for the year against T-bills 3.1%). Real income when on; OFF since
  early 2025. Price gaps between the two legs, exchange risk and US access are not in the test.
- #69 overnight persistence across 48 funds (hold overnight the 5 with the best overnight record):
  +1.13; +2.03 / +0.42; p 0.001. Picks overnight +18.9% a year before costs, the same picks in the
  daytime -9.9%. Most picked: EWZ, GDX, EWY, SLV, EWT, FXI, XLE, USO. Fading: score 2.85
  (2000-07), 1.21 (2008-14), 0.40 (2015-20), 0.29 (2021-26). On the 30 most liquid funds alone:
  +1.22 whole period, +0.58 since 2015 (own Sharpe 0.62 after 1 bp a side).
- #67 new-listing sag (short coins in days 2-30 on Binance against Bitcoin): +1.15; +1.04 / +1.26;
  p 0.002. New coins trail coins listed 60+ days by 10.9% a month before costs (2021 +23, 2022
  +1, 2023 +7, 2024 +3, 2025 +14, 2026 +21, after the coin's trading cost). As a trade it is not
  usable: the short book's worst drop is -90%, worst day -55%, and it needs shorting small new
  coins (not possible from the US; funding paid by shorts not in the test). Use: never hold a
  coin in its first month.
- #55 Treasury month-end on a fund (TLT, last 4 trading days of each month): +0.55; +0.57 / +0.53;
  p 0.009. +3.8% a year unlevered, Sharpe 0.65, worst drop -13%; the other days of the month
  earned +0.4% a year. Positive in 19 of 25 years. Same rule on the 7-10 year fund: Sharpe 0.95.
  Monthly correlation with CHIMERA -0.03. Windows of 2, 3, 5, 6 days: Sharpe 0.77-0.90. CAVEATS:
  (1) not new evidence: the futures version (flows_screen MONTH_END, 0.75 / 0.67) was seen on the
  same years; (2) weak lately: Sharpe 0.32 over 2021-26, and negative in 10 of the 13 month-ends
  from 2025-10 to 2026-10 (-6.4% in 2026 through October).
  Data-handling flaw found after the run, not rerun: the unfinished month of November 2026 had its
  latest four days counted as a month-end (-3.2%). It works against the signal.

Not kept (luck p in brackets): expected announcers (0.031), stepping out of momentum picks after
earnings (0.054; the stepped-out days earned 0.08% a year, so it costs nothing and adds nothing
proven), copper / gold -> bonds (0.089), utilities dial (0.109), Fed-cycle even weeks (0.110; first
half only), Fed liquidity (0.115), day before a holiday, funding clock, oil -> stocks, weekly
buying pressure, volatility-managed S&P (-0.02) and Bitcoin (-0.16), day-night tug of war in large
stocks (0.00), earnings-day jump drift (-0.45), miner stress, Korean premium, gold / platinum,
Wikipedia fear, volume shock, funding froth, hour-of-day persistence (-0.37), valuation dial,
Bitcoin weekend -> Monday (-0.84), new-listing quiet period (-0.83).
Read: (1) every size dial failed again (seven here, four in batch 1, one of which beat luck in one
half only): they do not raise return per unit of risk. (2) The overnight-up / daytime-down pattern has now shown up in three places
(CHIMERA's picks, small stocks, liquid funds) and is fading in funds. (3) What passed is forced
or paid flow (index funds at month-end, futures holders paying funding) and attention (new
listings), not price patterns. (4) Earnings dates are approximated (8-K with the largest volume
jump before each 10-Q / 10-K); wrong dates weaken #4, #12 and #72, so their failures are weaker
evidence than the others.
Not licensed: other windows, thresholds or universes for any signal; promoting a non-KEEP; calling
a KEEP a strategy. Each KEEP's next step is a separate pre-registered test on data not used here.
Pooled information (not a verdict): of batch 1's signals, #1, #3, #38, #39 still pass the luck cut
across all 50.

## SIGNAL BENCH, BATCH 3 (50 more signals, 101-150) -- 4 KEEP by the rule, each with a caveat 2026-11-17
scripts/signal_bench3.py, frozen at commit 176a2cf before any real-data run (fake-price run kept
nothing: logs/signal_bench3_noise.txt). Log: logs/signal_bench3.txt (with after-the-verdict notes from
scripts/signal_bench3_notes.py). Ideas and sources: docs/SIGNAL_IDEAS.md, "BATCH 3". Not hand-signed
(Blake, 00:06 ET: "another 50 signal ideas completely different then write a script to test them").
Same judge. Pass rule: luck p passes a 10% false-discovery cut across all 100 signals of batches 1-3;
score positive in both halves and at double costs; own return positive at double costs; 100+ active
periods. 2,000 broken versions per signal.

KEEP by the rule (score; halves; luck p):
- #112 financial-conditions dial (half size in the S&P when the Chicago Fed index is higher than 4
  weeks ago): +0.24 (Sharpe 0.88 against 0.64 at a fixed size); +0.16 / +0.34; p 0.0005; +0.17 on
  CHIMERA's picker. The first size dial of 20 to pass. UNVERIFIED: the index is re-estimated every
  week, so today's file contains later knowledge. Of 136 archived releases recovered, the tighter /
  looser reading as published differs from today's file in 11% of weeks. The archive blocked the
  rest of the download, so the rule has not been run on as-published data. Treat as not proven.
- #137 old coins (of the 30 most-traded coins, the 10 listed longest, monthly): +1.36; +0.91 /
  +1.78; p 0.001. Picks +31% a year (plain average) against -7% for the 30 and +25% for Bitcoin.
  Picks: XRP, BNB, ETH, BTC, ADA, LTC, LINK, TRX. Against Bitcoin alone the edge is +0.17 Sharpe;
  worst drop -83%; correlation with Bitcoin 0.85. So: the 30 most-traded coins as a group lose, the
  old ones do about as well as Bitcoin. A second confirmation of "avoid young, hot coins" (#67),
  not a strategy.
- #140 uncrowded coins (of Bitcoin and 12 large coins, hold the 3 with the lowest 7-day futures
  funding, weekly): +0.68; +0.67 / +0.71; p 0.0125. Picks +81% a year (plain average) against +56%
  for the 13 and +31% for Bitcoin; Sharpe 1.07 against Bitcoin's 0.55. Most picked: BNB, TRX, BCH,
  DOT, SOL, AVAX; their funding averaged -7.3% a year against +9.5% for the group. CAVEATS:
  concentrated (against Bitcoin: 2021 +263%, 2024 +42%, about zero in 2022, 2023, 2025, 2026);
  worst drop -87%; correlation with Bitcoin 0.72. Daily correlation with #137's edge +0.11, so a
  separate finding.
- #102 corporate-bond month-end (LQD, last 4 trading days): +0.47; +0.42 / +0.56; p 0.0095. +2.8% a
  year, Sharpe 0.70. Monthly correlation with #55 (Treasury month-end) +0.70: the same bet on
  another fund, not a second edge. Sharpe 0.44 over 2021-26; 4 of the last 13 month-ends positive.

Beat luck, failed a leg: #139 funding carry on the best 3 of 13 coins (second half -1.51: picking
the highest payers stopped beating carrying all 13; negative at double costs); #110 the week before
earnings (+0.16, both halves, p 0.0015; negative at double costs: the run-up is the size of a
10 bp round trip).
Not kept, luck p under 0.1: credit-spread dial (0.017, score +0.05), quarter-end window dressing
(0.030), coins leaving exchanges (0.033; +0.54, both halves), inflation pricing -> commodities
(0.035), fear stretch (0.039), crowd positioning (0.059), Asian-hours persistence (0.082), leverage
build-up dial (0.083). The other 34: no (list in the log).
Read: (1) of 100 signals judged, 11 passed the rule; they reduce to about five separate findings:
bond month-end flows (#3, #55, #102), the overnight pattern (#1, #69, fading), crypto timing and
carry (#39, #65, off since 2025), "the hot coin sags" (#67, #137, #140), and one unverified dial
(#112). (2) Rumour-mill ideas scored 1 of about 35 across the three batches (the new-listing sag).
(3) Macro and cross-market lead-lag (dollar, real yields, mortgage rates, money supply, gold, oil,
copper, chips, Bitcoin against stocks) scored 0 of about 17.
Not licensed: other windows, thresholds, universes or lags; promoting a non-KEEP; treating #112 as
proven before a run on as-published data; treating #137 / #140 as strategies before a test on
another exchange's coins.


## SIGNAL BENCH, BATCH 4 (100 more signals, 201-300) -- 6 KEEP by the rule; one worth a follow-up (#211), one joins the quiet-coin family (#297), four do not hold up 2026-11-17
scripts/signal_bench4.py, frozen at commit b36dc09 before any real-data run. Log: logs/signal_bench4.txt
(with after-the-verdict notes from scripts/signal_bench4_notes.py). Ideas and sources:
docs/SIGNAL_IDEAS.md, "BATCH 4". Not hand-signed (Blake: "another 100 signal ideas completely different
then write a script to test them; after this we are done creating signals tonight").
Same judge. Pass rule: luck p passes a 10% false-discovery cut across all 200 signals of batches 1-4;
score positive in both halves and at double costs; own return positive at double costs; 100+ active
periods. 2,000 broken versions per signal.

FAKE-PRICE RUN KEPT ONE (logs/signal_bench4_noise.txt): #298 at p 0.001. Checked before the freeze: six
other sets of fake prices gave it p 0.24-0.72; 320 further fake draws on eight signals were uniform. So
the luck test is sound and this is the false alarm a 10% cut allows: about one run in ten of 100 signals
keeps something from noise. Every KEEP below was therefore checked for when it worked, whether it can be
traded as tested, and whether it is only market exposure.

LUCK TEST CHANGED FOR CALENDAR RULES (before the run). Moving a calendar rule in time can land it back
on the same calendar days, so its luck p had a floor (about 1 in 7 for a weekday rule; shown in --smoke:
a planted Monday effect gets p 0.20 under the old test, 0.002 under the new). New test: rotate the rule
by a random amount inside each lunar month / year / 4-year term. Batch 3's #130 (Monday Bitcoin) and
#147 (weekend Bitcoin) re-checked that way: p 0.036 and 0.77. Neither passes; verdicts unchanged.

KEEP by the rule (score; halves; luck p), with what the notes found:
- #211 after three down days (hold the S&P fund for one day after three falls in a row; 1993-2026):
  +0.63; +0.65 / +0.60; p 0.0005. THE ONE TO FOLLOW UP. 719 days (8% of all); +26 bp on those days
  against +3 bp on the rest; +29 / +25 / +25 bp in 1993-2003 / 2004-14 / 2015-26; positive in 32 of
  34 years (2015 -8.1%, 2019 -1.2%). Alone, after costs: +5.3% a year in the market 8% of days, own
  Sharpe 0.72, worst drop -18% (worst days -7%: Oct 1997, Aug 1998, Oct 2008). It grows with the
  number of falls (1: +8 bp, 2: +14, 3: +26, 4: +43, 5: +66; same since 2015) and shows on the
  Nasdaq fund (+44 bp), small caps (+21), the Dow (+17) and long bonds (+12, both halves), not on
  gold; faded abroad (EFA +29 -> +2 bp). Correlation with CHIMERA's picker +0.23 daily, 0.00 monthly.
  CAVEATS: (1) the test buys at the close of the third down day, which needs an order placed just
  before a close you are still measuring; bought at the next open instead it keeps the daytime half
  only (score +0.30, +0.37 / +0.21, p 0.011). (2) It is a trader's rule in print since about 2004.
  (3) It did not exist before the 1990s: on the 1926-1992 market index the day after three falls
  was -5 bp (stale index prices; INFO). It is a feature of the dip-buying era and could end with it.
  (4) It is paid most when fear is high (VIX above its 1-year median: +31 bp; below: +16 bp).
- #297 least speculative coins (of Bitcoin and 12 large coins, hold the 3 with the least futures
  against spot volume, weekly; 2021-2026): +0.86; +1.19 / +0.50; p 0.006. Picks +83% a year (plain
  average) against +52% for the 13 and +29% for Bitcoin; Sharpe of the gap to Bitcoin +1.06. By
  year against the 13: 2021 +122%, 2022 +44%, 2023 -40%, 2024 +12%, 2025 +23%, 2026 +29%. Most
  picked: TRX, BNB, XRP, DOT, LTC, ADA. Correlation of its edge with #140 (lowest funding) only
  +0.21, so a third reading of "avoid the coins the speculators are in" (#67, #137, #140), from
  different data. CAVEATS: worst drop -69%; 13 coins, 6 years, one exchange.
- #201 same-month seasonality in industries (5 of 49 industries with the best record in the coming
  calendar month; 1931-2026): +0.34; +0.40 / +0.27; p 0.0005. +3.2% a year over all industries.
  DOES NOT HOLD UP: by era +5.2% (1931-59), +0.1% (1960-89), +7.5% (1990-2009), -0.4% a year
  (2010-26); gone at 20 bp a side; there are no funds for 49 industries.
- #221 small caps in January (Ken French smallest fifth; 1926-2026): +0.77; +1.02 / +0.49; p 0.0005.
  HISTORY ONLY: January +6.5% (1926-59), +6.6% (1960-89), +2.7% (1990-2009), +1.3% against +1.0%
  in other months (2010-26). On the small-cap fund since 2001 January (+0.5%) is worse than other
  months (+0.9%).
- #287 liquidation bounce (Bitcoin for 4 hours after an hourly fall of 3%+; 2017-2026): +0.88;
  +1.23 / +0.17; p 0.0005. FADED AND NOT FILLABLE: +151% in 2017, +28% 2020, +52% 2021, about zero
  since (2022-26: 68 falls, p 0.14). Entered an hour later: +0.40, second half +0.05.
- #251 last week's losers (20 large stocks with the worst 5 days, re-picked every 5 days; 2016-2026):
  +0.41; +0.37 / +0.45; p 0.0015. NOT AN EDGE: the picks' beta is 1.60 (W, CVNA, GME, UPST...); after
  removing beta +2.7% a year (Sharpe 0.11); worst drop -63%; negative at 20 bp a side; bought one day
  later +0.24 with +0.09 in the second half; its edge is +0.40 correlated with CHIMERA's.

Beat luck, failed a leg: #202 five-year loser industries (+0.16; +0.32 / -0.04; p 0.0005).
Not kept, luck p under 0.05: sunny New York (0.011; nothing in the second half, negative at double
costs), high unit price coins (0.014; own return negative), alt-season switch (0.016; +0.73, both
halves), steep curve -> long bonds (0.017; +0.31, both halves), January bounce in industries (0.019),
graduation (0.022), winter half (0.025; +0.20, both halves over 100 years), negative co-skewness
(0.025), high-beta on Fed days (0.033; first half negative), pre-election year (0.038), holder growth
(0.045), low beta to Bitcoin (0.047), stablecoins arriving (0.050). The other 80: no (list in the log).
By family: calendar, weather and sky lore (moon, storms, sun, winter half, election cycle, January
barometer, Bitcoin's fourth quarter) 0 of 8; fear gauges of 13 funds 0 of 12; company events from SEC
filings 0 of 9 (issuer tender offers +0.35 on 131 events, first half negative); add-ons inside
CHIMERA's picks 0 of 3 (the jump pause gives up 4% a year); Binance futures positioning 0 of 5; size
dials 0 of 13.
Worst of the batch (INFO): calm and boring industries (p 0.98, 0.9995: over 100 years the volatile
industries beat the calm ones), beaten-down coins (-0.94: coins far below their high kept lagging, so
"buy what fell" is not the mirror of "the hot coin sags"), Friday announcers (-0.78), Bitcoin after
CME asset managers add (-0.71).

Read: (1) 200 signals judged, 17 passed the rule. Counting only what survives a second look: bond
month-end flows (#3, #55, #102), the fading overnight pattern (#1, #69), crypto carry and hours (#65
off since 2025, #39), avoiding crowded / young / speculated coins (#67, #137, #140, #297), one
unverified dial (#112), and now the one-day bounce after falls in US stock indexes (#211). (2) Size
dials are 1 of 33. Rumour-mill ideas are 3 of about 74 by the rule (new-listing sag, the bounce after
falls, the faded liquidation bounce). (3) Nothing meets 17% a year with a 10% worst drop on its own.
LESSONS: (a) a random-stock luck test does not remove market exposure: a picker that selects jumpy
stocks passes in a rising market (#251). Report beta-adjusted return for every picker that passes.
(b) Calendar rules need the rotation test. (c) With 100 signals at a 10% cut, expect about one false
KEEP per batch; a KEEP is where the checking starts.
Not licensed: other streak lengths, holding periods or funds for #211 (the 1-5 ladder and the other
funds in the notes are INFO); treating #211 as a strategy before a pre-registered test with
market-on-close orders on QuantConnect; treating #297 / #140 / #137 as strategies before a test on
another exchange's coins; promoting any non-KEEP.


## SIGNAL BENCH, BATCH 5 (50 chart signals, 301-350) -- 13 KEEP by the rule, three findings: the dip bounce in stock funds (10 signals, the same finding as #211), a coin trend filter (2), a volatility dial (1) 2026-11-17
scripts/signal_bench5.py, frozen at commit 6b96b35 before any real-data run (fake-price run kept nothing;
--check shows no signal uses later data: logs/signal_bench5_noise.txt). Log: logs/signal_bench5.txt (with
after-the-verdict notes from scripts/signal_bench5_notes.py). Ideas and sources: docs/SIGNAL_IDEAS.md,
"BATCH 5". Not hand-signed (Blake, 10:38 and 11:00 ET: "50 more signals: ranges, indicators, prediction,
directional prediction; do research, then test them"). The list was fixed in a plan by another chat whose
script was lost when the computer link dropped; this script is written from that plan, settings textbook.
Groups: IDX = SPY QQQ IWM DIA (2000-2026); X = 24 funds (2007-2026); COIN = Bitcoin and Ether
(2017-2026). A signal runs on every member; results are averaged. Pass rule as before, false-discovery
cut across all 250 signals of batches 1-5. Rules are traded at the close they are seen at; every pass was
re-run bought at the next open in the notes.

KEEP by the rule (score; halves; luck p), with what the notes found:
ONE FINDING, TEN SIGNALS: US stock funds bounce the day after a weak day (the finding of batch 4's #211).
- #302 weak close (close in the bottom fifth of the day's range; index funds; next day): +0.78;
  +1.03 / +0.46; p 0.0005. THE STRONGEST FORM. On 20% of days; +0.19% next day against +0.01% on the
  rest; by third +1.12 / +0.58 / +0.54. With #211's days taken out it still scores +0.43. Bought at
  the next open: +0.67, +0.98 / +0.28, p 0.001.
- #301 RSI(2) under 10: +0.67; +0.68 / +0.68; p 0.0005. Mostly #211's days (+0.12 without them;
  edge correlation with #211 +0.79). Next open: +0.38, p 0.010.
- #350 three of five dip signs: +0.70; +0.82 / +0.56; p 0.0005. +0.35% next day on 6% of days. Next
  open: +0.45, second half +0.07.
- #330 bottom quarter of the 20-day range: +0.48; +0.54 / +0.41; p 0.004. Next open: +0.43, p 0.007.
- #303 under the lower band: +0.42; +0.33 / +0.52; p 0.0065. Next open: +0.26, p 0.06.
- #312 weak close on 24 funds: +0.75; +0.98 / +0.45; p 0.0005. IT IS THE STOCK FUNDS: sectors, foreign
  stocks and property +0.94 (EEM, VNQ, XLF, XLK largest); bond funds +0.19 (nothing at the next
  open); gold, silver, oil, commodities -0.19; currencies -0.19. Next open, all 24: +0.47, p 0.001.
- #345 pattern table, #346 logistic model, #349 look-alike days (models trained on earlier data only):
  +0.49, +0.55, +0.33; p 0.001, 0.001, 0.0045. They learned the same thing: the logistic model's
  largest weights are a low close position and a low 5-day return. Edge correlation with the weak
  close +0.56, +0.63, +0.39. Weaker than the plain rules once bought at the next open (+0.23, +0.32,
  +0.19) and nearly gone at double costs for two of them. No extra.
- #309 overbought exit (out the day after RSI(2) above 95): +0.41; +0.38 / +0.44; p 0.007. DOES NOT
  HOLD UP: nothing in the middle third (-0.12), fails bought at the next open (+0.16, p 0.15).
  INFO (defined after the results, so not a test): holding the four index funds only on days after ANY
  of the five dip signs (301, 302, 303, 330, 350): in the market 32% of days, +9.4% a year after
  costs, Sharpe 0.68, worst drop -23%, positive in 25 of 27 years (2025 +15.5%, 2026 +15.4%); holding
  the funds all the time +10.5%, Sharpe 0.51. Bought at the next open: +8.2%, Sharpe 0.60. Correlation
  with CHIMERA's picker +0.51 daily, +0.45 monthly: it is stock exposure taken on weak days, so it
  would add to CHIMERA's drops, not offset them.
A COIN TREND FILTER:
- #342 Bitcoin and Ether while above the Ichimoku cloud: +0.92; +1.15 / +0.61; p 0.001. Same return
  as holding (+54% a year) with Sharpe 1.23 against 0.76 and worst drop -48% against -88%. It sat out
  2018 (-23% against -77%) and 2022 (-28% against -65%) and gave up part of 2020-21 and 2023-24. A day
  late: +0.85, p 0.002. 2022-26 alone: +0.59, p 0.03. Works on each coin.
- #341 Bitcoin and Ether while above the 20-day average: +0.69; +1.00 / +0.25; p 0.0055. Same idea,
  weaker: 2022-26 alone +0.24 (p 0.23).
  CAVEAT: the gain is two bear markets avoided, so the real sample is two or three cycles; and it is a
  relative of the 200-day switch the ledger closed. A pass here does not re-open that.
A VOLATILITY DIAL:
- #334 range-forecast dial (half size in the index funds when tomorrow's forecast range is in the top
  fifth of the past year): +0.13 (Sharpe 0.76 against 0.64); +0.12 / +0.13; p 0.0015. The second dial
  of 34 to pass. A dial from plain 20-day volatility gives the same 0.76, so the range model adds
  nothing; worst drop -45% against -50%; ON CHIMERA'S PICKER IT HURTS (0.78 against 0.82).

Not kept, luck p under 0.05: supertrend on coins (0.02; second half +0.15), down 3% in three days
(0.024), RSI(2) under 10 on coins (0.028), logistic model on 24 funds (0.035; nothing in the second
half), MACD on coins (0.043).
Failed outright: every trend indicator on the 24 funds (MACD, parabolic SAR, supertrend, cloud, Aroon,
CCI, Donchian, Keltner, golden cross: 0 of 9, all scores zero or negative); every bar pattern (narrow
day, inside day, squeeze, outside day, wide up day, gap above the high, monthly breakout, top of the
range: 0 of 8); dip rules on Bitcoin and Ether 0 of 4; the range forecast as a buy signal 0 of 2; the
dip rule on bonds, commodities and currencies.

Read: (1) 250 signals judged, 30 passed the rule. This batch's 13 are three findings, and the big one
was already known from #211. Counting relatives inflates the number of passes; count findings. (2) What
the chart signals say: US stock funds (indexes, sectors, foreign, property) bounce after a weak day, the
weak close is the cleanest way to see it, and about two-thirds of it survives waiting for the next
open. Trend indicators do nothing on funds. On Bitcoin and Ether a trend filter does not add return but
halves the worst drop. (3) The dip bounce is stock exposure on weak days: correlated with CHIMERA, not a
diversifier. (4) Still nothing at 17% a year with a 10% worst drop on its own.
Not licensed: the "any of five" combination or any other mix of dip signs without a pre-registered test
(market-on-close and next-open versions, on QuantConnect); other settings, lookbacks or funds for any
indicator; treating #342 as a strategy or as re-opening the 200-day switch; using #334 on CHIMERA.


## SIGNAL BENCH, BATCH 6 (150 chart signals, 351-500: 56 dips, 52 trends, 42 bar patterns) -- 46 KEEP by the rule and no new finding: 31 widen the dip bounce in stocks, 13 widen the coin trend filter, 2 do not hold up 2026-11-17
scripts/signal_bench6.py, frozen at commit edf21e1 before any real-data run (fake-price run kept
nothing; --check shows none of the 150 uses later data: logs/signal_bench6_noise.txt). Log:
logs/signal_bench6.txt (with after-the-verdict notes from scripts/signal_bench6_notes.py). Ideas:
docs/SIGNAL_IDEAS.md, "BATCH 6". Not hand-signed (Blake, 11:59 ET: "lastly 150 signals that are focused
towards dips, trends and bar patterns, and test them"). Groups: IDX (SPY QQQ IWM DIA), SECT (9 sector
funds, 1999-), WORLD (11 foreign stock funds, 2004-), STK (10 largest US stocks, 2004-, 5 bp a side), X
(24 funds), COIN (Bitcoin, Ether), ALT (8 large coins, 2020-, 10 bp a side). Pass rule as before,
false-discovery cut across all 400 signals of batches 1-6. Known in advance from batch 5: the dip bounce
in US stock funds and the coin trend filter; so each dip prints its score with the known dip days (after
a weak close or three down days) taken out, and every pass was re-run bought at the next open.

DIPS: 32 of 56 KEEP. All but one are the known finding seen another way.
- US index funds, 17 of 26: two and four down days, close below yesterday's / the 3-day low, gap down
  and fall, falls of 1.5%, RSI(3), RSI(5), two-day RSI(2), Williams %R, very weak close, weak close
  twice, weak close on a wide down day, 20-day low, and three in-until-out versions. Scores +0.38 to
  +0.87. With the known dip days taken out nearly all score zero or below (the exceptions: Williams
  %R +0.34, very weak close +0.19). Best: #374 weak close held until the first up close: +0.87;
  thirds +1.11 / +0.50 / +0.91; +0.62 bought at the next open (p 0.002). Bought at the next open,
  15 of the 17 keep a score of +0.31 to +0.62 (p 0.002-0.026); #355 gap down and fall goes to zero
  and #353 to +0.19.
  NOT passing: pullback in an uptrend (+0.07), correction (10% under the high), 5% under the 10-day
  high, gap down and recover, double seven (+0.30, p 0.04), falls of 2.5% (too few days).
- Sector funds (1999-2026), 5 of 8: weak close +0.68 (+0.65 at the next open, second half +0.18),
  three down days, RSI(2), lower band, sector fell with the S&P.
- Foreign stock funds (2004-2026), 5 of 6: weak close +0.97; +1.14 / +0.76; held alone +9.6% a year,
  Sharpe 1.01, worst drop -16%, 20 of 23 years (2022 -4.3%, 2023 -0.7%, 2026 +18.0%). BUT bought at
  the next open it keeps +0.32 (+4.5% a year, Sharpe 0.47) and the other four keep nothing: in
  foreign funds the bounce is mostly the overnight gap, so it exists only for an order at the close.
  Largest in FXI, EWY, EEM, EWJ, EWT; nothing in EWC.
- The 10 largest US stocks, 4 of 8: three down days +0.46, RSI(2), fall of 3%, lower band; all keep
  +0.34 to +0.47 bought at the next open (p 0.002-0.004); largest in AMZN, AAPL, MSFT. The weak close
  beats luck there but dies at double costs (5 bp a side).
- THE BOUNCE BELONGS TO THE MARKET'S FALL, NOT THE LAGGARD: sector fell with the S&P +0.26, sector
  fell while the S&P rose -0.08; large stock fell while the S&P rose -0.81; coin fell while Bitcoin
  rose -0.96; yesterday's worst sector 0.00.
- Coins, 1 of 8: #401 a coin the day after it falls 8%+ (+0.75; +1.03 / +0.28; p 0.0085). DOES NOT
  HOLD UP WELL: +112% of its summed return came in 2021 and +5%, +3%, +7%, -5%, +8% in the years
  since; Dogecoin +6.6% a time against +0.8 to +2.2% for the others; a day late +0.31 (p 0.10).
  Weak close, three down days and the other coin dips: no.
TRENDS: 12 of 52 KEEP, all on coins; 0 of 30 on index funds, 24 funds, sectors, foreign funds, large stocks.
- Bitcoin and Ether (2017-2026), 8 of 14: above the 50-day average (#407: +0.97; +1.04 / +0.91),
  above the 100-day, 10 above 30, 20 above 50, above 30 days ago, 20-day average rising, cloud and
  not overheated, conversion above base line. Eight coins (2020-2026), 4 of 8: above the cloud
  (+1.08), above the 50-day average, above 30 days ago, and each coin held only while Bitcoin is
  above its cloud (#427: +1.21).
- One finding: average correlation between the 12 daily edges +0.66. Each earns about what holding
  earns (#407 +62% a year against +56%) with Sharpe 1.0-1.6 against 0.7-1.1 and worst drop -44% to
  -66% against -88% (two coins) or about -50% against -78% (eight coins). All 12 still pass acted on
  a day late (p 0.002-0.010). On 2022-26 alone only #407 (+0.77, p 0.02), #411 above 30 days ago
  (+0.67) and #427 (+0.66) stay clear; the rest are +0.03 to +0.42. #407 by year against holding:
  2018 -23% / -77%, 2022 -40% / -65%, 2025 +45% / -6%, 2026 +21% / -17%; it trails in 2017, 2020,
  2021, 2023, 2024. Coin by coin (cloud): SOL +1.15, BTC +0.94, BNB +0.88, ADA +0.81, DOGE +0.67,
  ETH +0.59, XRP +0.16, LTC -0.01.
  CAVEAT as for #342: the gain is bear markets sat out, so the real sample is two or three cycles; a
  relative of the 200-day switch the ledger closed, which this does not re-open.
BAR PATTERNS: 2 of 42 KEEP, neither a pattern finding.
- #496 three up closes in a row on Bitcoin and Ether (+0.63; +0.74 / +0.51): 78% of its days are
  trend days (#407); it is the coin trend seen on a short clock.
- #483 inside day on 24 funds (+0.28; 2x costs +0.03): nothing in the middle third (-0.46), gone
  bought at the next open. The false pass a batch this size is expected to have.
- Hammer, shooting star, engulfing, doji, morning star, piercing line, soldiers, crows, inside and
  outside days, key reversals, swing lows, narrow days, gaps, strong closes, weekly bars: no, on
  index funds, 24 funds and coins alike.

Read: (1) 400 signals judged, 76 passed the rule, and there are still four findings. Batches 5 and 6
added 59 passes and no new finding; they mapped the edges of two known ones. (2) The dip bounce: US
index and sector funds, foreign stock funds (at the close only), the largest single stocks; a market
fall, not a laggard; any reasonable way of saying "the market just had a weak day" finds it, and the
weak close says it best. (3) The coin trend filter: any reasonable trend rule, two coins or eight;
same return, about half the worst drop; the 50-day average is the simplest that also holds on 2022-26.
(4) Trend rules outside coins: 0 of 39 across batches 5 and 6. Bar patterns: 0 real of 50. (5) Nothing
at 17% a year with a 10% worst drop on its own; the dip bounce is stock exposure (correlated with
CHIMERA), the coin trend still has drops near 50%.
Not licensed: picking the best-scoring variants (#374, #407, #427, #385) and calling them the result;
any mix of dip signs or of trend rules without its own pre-registered test; other settings; treating
#385's at-the-close numbers as achievable without testing real closing-auction fills on QuantConnect;
re-opening the 200-day switch; any further signal batches on dips, trends or patterns (this family is
mapped: a seventh batch would add passes, not findings).


## SIGNAL BENCH, BATCH 7 (100 intraday signals, 501-600: 30-minute bars of 4 index funds, hourly bars of coins) -- 4 KEEP by the rule: late-day weakness in index funds is bought back overnight (#541, #539), a coin crash bounce (#596), a slow hourly coin trend (#568); nothing else intraday survives costs 2026-11-17
scripts/signal_bench7.py, frozen at commit d8665f8 before any real-data run (fake-price run kept
nothing; --check scrambles all data after a random moment and no position before it moves, for all 100:
logs/signal_bench7_noise.txt). Log: logs/signal_bench7.txt (with after-the-verdict notes from
scripts/signal_bench7_notes.py). Ideas: docs/SIGNAL_IDEAS.md, "BATCH 7". Not hand-signed (Blake, 12:14
ET: "100 more signals for a total of 500 that can be used as indicators in a strategy that is higher
frequency, say 10 trades a week; test those").
Data: 30-minute bars of SPY, QQQ, IWM, DIA from Alpaca, 2016-02 to 2026-11 (a day = the overnight gap
plus 13 bars; 1 bp a side); hourly Binance bars of Bitcoin and Ether 2017-10 to 2026-10 (5 bp) and of 8
large coins 2020-10 to 2026-10 (10 bp). Keys were passed on the command line and are in no file.
LUCK TEST FOR INTRADAY RULES (fixed before the run): a broken version is the same positions moved by
whole days, so it keeps the rule's hours and tests only the condition; pure time-of-day rules are
rotated inside the day. Pass rule as before, false-discovery cut across all 500 signals of batches 1-7,
100+ trades per member.

KEEP by the rule (score; halves; luck p; trades a week over the group; net return per trade):
- #541 index fund held overnight after an UP day that closed under its day's average price: +1.13;
  +1.54 / +0.68; p 0.0005; 2.5 a week; +0.088%. 57% of trades gain; alone +2.8% a year, Sharpe 1.18,
  worst drop -4%, 10 of 11 years.
- #539 held overnight after the last half hour fell 0.3%+: +0.88; +1.13 / +0.60; p 0.014; 1.8 a week;
  +0.188%. 59% gain; alone +4.3% a year, Sharpe 0.90, worst drop -7%, 9 of 11 years. Daily results
  +0.72 correlated with weak close -> overnight.
  SAME IDEA, NOT KEPT: weak close -> overnight (#502: +0.77, both halves, p 0.037; +0.089% a trade,
  3.7 a week), three down days -> overnight (#505: +0.71, p 0.036), weak close -> overnight and
  first hour (#507: +0.57, p 0.10). The luck test here is hard on overnight rules: it compares with
  other nights, and every night earned: all nights in the four funds made +12.2% a year before
  costs in 2016-2026 (a plain down day -> overnight scores +0.47 and is no better than other nights).
  INFO (put together after the results, so not a test): any of #541, #539, #502 -> overnight: 6.2
  trades a week over the four funds, 57% gain, +0.080% a trade after 1 bp a side, +6.3% a year,
  Sharpe 1.01, worst drop -9%; +4.7% a year at 2 bp a side. By year: 2016 +2.2, 2017 +6.2, 2018
  +1.0, 2019 +0.3, 2020 +30.3, 2021 +6.9, 2022 +1.3, 2023 +4.8, 2024 +10.7, 2025 -1.2, 2026 +5.0.
  Half of it is 2020. Correlation with CHIMERA's picker +0.25 daily, +0.09 monthly. By fund: QQQ
  +0.109% a trade, IWM +0.095%, SPY +0.075%, DIA +0.039%.
- #596 any of 8 large coins for 6 hours after it falls 6%+ in 6 hours: +0.82; +0.95 / +0.71; p
  0.0005; 5.3 a week; +0.74% after 10 bp a side. 1,683 trades, 61% gain, median +0.90%, worst -46%.
  By year (summed): 2020 +5, 2021 +86, 2022 +14, 2023 +17, 2024 +28, 2025 -1, 2026 +6. Positive on 7
  of 8 coins (SOL +1.23% a trade, BNB +0.91, DOGE +0.84, ADA +0.75, XRP +0.67, BTC +0.54, ETH +0.37,
  LTC -0.04). The 10 best trades are 19% of the total. An hour late 71% is left, two hours late 40%;
  at 30 bp a side 46% is left. CAVEATS: its two relatives did not hold up (#287 Bitcoin after a 3%
  hour: nothing since 2022; #401 a coin the day after an 8% fall: mostly 2021); it buys into
  falling markets, where real fills are worse than a bar's close.
- #568 Bitcoin and Ether while the 20-hour average is above the 100-hour: +0.70; +1.11 / +0.07; p
  0.0015; 2.2 a week; +0.92% a trade (34% of trades gain). +54% a year, Sharpe 1.19, worst drop -58%
  against holding's +57%, 0.79, -87%. The coin trend filter (#342, #407) on a 4-day clock. WEAK
  LATELY: 2025 -19% against -6% holding, 2026 -21% against -16%.

WHERE THE DIP BOUNCE IS EARNED (the question 501-508 were built to answer). After a weak close in the
index funds, daily bars 2016-2026: the night after +0.099% (other nights +0.036%); the next day's
session +0.079% (other sessions -0.001%); the night after that +0.065% (others +0.044%). 2000-2015:
+0.074 (0.021), +0.118 (-0.034), +0.062 (0.024). On 30-minute bars the session's part is all after
10:30 (+0.067% a trade net; beats luck, p 0.001, but gone at double costs) and the first hour is
nothing (-0.022%). So: about 40% the night after, about half the next session from 10:30, none in the
first hour. CLARIFICATION of the batch 5 and 6 notes: "bought at the next open" there meant bought at the
next open and held to the open after (the session plus the following night); that is why about
two-thirds was left. The claim stands; the wording was loose.

WHAT FAILED (96 of 100), by kind:
- Same-session dips in index funds: down 1% at noon, at 14:00, at 15:00 -> to the close (-0.56 to
  -0.64), weak at 15:30 -> last half hour (-0.77), first hour down, gap down, a falling bar, three
  falling bars, 30-minute RSI, lower band, under the day's average price, afternoon washout: all
  negative. Weakness during the session CONTINUES into the close; the bounce starts after it.
- Intraday strength: first hour up, above the average price, day's high late, three rising bars
  (-1.49), gap up, up 1% at noon, a rising bar: all negative after costs.
- Time of day: first half hour, 10-11, 12-13, last hour, last half hour: -0.78 to -1.57. There is no
  half hour worth paying 2 bp a round trip for.
- Volume, range and cross-fund rules (heavy first or last bar, 2x-volume bars, quiet morning, quiet or
  wild first hour, narrow day, weakest or strongest fund at noon, bonds against stocks at noon): no.
- Other overnight rules: up day -> overnight, last bar up -> overnight, strong close -> first hour,
  above the average price on a down day, heavy last bar: no.
- Coins: every hourly dip rule on Bitcoin and Ether (6-hour falls, RSI, lower band, 72-hour low,
  capitulation hour, sellers in control); every fast trend rule (50-hour and 200-hour averages, 24-,
  72-, 168-hour momentum, hourly MACD, 24-hour average price, Kaufman: scores -2.52 to +0.54, none
  through both halves and double costs); bursts; the three sessions as time-of-day rules; session
  lead-lag (US -> Asia, Asia -> Europe, Europe -> US); weekend -> Monday; trend and dip together;
  the stronger of Bitcoin and Ether daily; on 8 coins the weakest (-1.62) and the two strongest
  (-0.30) daily, the 200-hour average, the Bitcoin gate, buyers in control (-2.66).
- Beat luck with a positive score but failed a leg: #504 weak close -> next day after 10:30 (costs),
  #506 three down days -> next open to close (first half -0.13), #529 afternoon thrust (53 trades
  each), #567 / #570 / #571 / #575 slow hourly coin trends (second half negative).

Read: (1) 500 signals judged, 80 passed the rule. (2) For a strategy trading about 10 times a week,
the intraday tests leave three usable indicators and they are not new edges: late-day weakness in index
funds -> buy the close, sell the next open (about 6 trades a week over four funds, about +0.08% a trade
after costs); after a weak close, also hold the next session from 10:30; and a coin that has just
fallen 6% in 6 hours -> the next 6 hours (about 5 trades a week over eight coins). (3) Everything that
trades inside the session loses to costs. At 1 bp a side for funds and 5-10 bp for coins the only
intraday returns big enough to keep are the overnight gap and crash rebounds. (4) The overnight form
of the dip bounce has the profile closest to the goal seen so far (as INFO: +6.3% a year, worst drop
-9%, monthly correlation with CHIMERA +0.09) but half of it is 2020, it is 11 years, and it depends on
closing- and opening-auction fills that a bar test cannot show.
Not licensed: the "any of three" overnight combination or any sizing of it before a pre-registered test
with auction orders on QuantConnect; other thresholds (0.3%, 6%, 6 hours, 20/100) or other funds and
coins; calling #596 a strategy before a test with order-book fills; further intraday batches (the next
step is strategy tests of what exists, not more signals).

## SIGNAL BENCH, BATCH 8 (50 signals that are not in a textbook, 601-650: self-checking rules, what makes the dip bounce bigger, combined findings, new data) -- 21 KEEP by the rule, no new finding: the dip bounce is paid for fear (bigger in downtrends, rough months, VIX jumps, month-end); the coin trend gate stacks on the quiet-coin picks (#622, #623); self-checks, five new data sources and two prunings of CHIMERA add nothing 2026-11-17
scripts/signal_bench8.py, frozen at commit e4ed806 before any real-data run (fake-price run kept
nothing; --check recomputes every daily rule with the last 300 rows removed and no earlier position
moves; the three intraday rules reuse batch 7's scramble test: logs/signal_bench8_noise.txt). Log:
logs/signal_bench8.txt (with after-the-verdict notes from scripts/signal_bench8_notes.py). Ideas:
docs/SIGNAL_IDEAS.md, "BATCH 8". Not hand-signed (Blake, 12:43 ET: "find 50 more and do research; be
really creative, create something new, and test them").
Data: the groups of batches 5-7 (index funds, 24 funds, 9 sectors, 11 foreign stock funds, Bitcoin and
Ether, 8 large coins, 30-minute and hourly bars), plus data not used before: Cboe implied correlation
(3-month and 1-month), the Cboe dispersion index, 9-day VIX, 2- and 5-year Treasury yields, Binance's
Bitcoin order-book depth since 2023, daily fund volume from the 30-minute bars. Tried and not available:
liquidation data, exact ex-dividend days, GDELT news tone.
Pass rule as before; false-discovery cut across all 550 signals of batches 1-8. Luck tests: positions
moved in time; for the two gated coin pickers random picks with the gate moved in time; for the three
intraday rules the same hours on other days.
WHY THIS BATCH. After 500 signals more textbook rules only re-found four findings. So four questions
instead: (1) can a rule check itself (trade it only where it paid over the past year); (2) what makes
the dip bounce bigger (each condition tested against its other half); (3) do the findings add up when
combined; (4) data and cross-market rules not tried before.

KEEP by the rule: #601, #607, #608, #609, #611, #613, #614, #615, #617, #618, #619, #620, #621, #622,
#623, #625, #627, #636, #643, #646, #648 (21). Stated odds before the run: the conditional dips would
mostly pass as relatives of the known bounce, and they did. Sixteen of the 21 are finding A again.

1. SELF-CHECKING RULES (601-610): 4 KEEP, and the self-check adds nothing.
- #601 dip rule on 24 funds, traded per fund only while it paid over the past year: +0.61; halves +0.79
  / +0.36; p 0.0005. #609 dip rule only while the market's day-to-day correlation is negative: +0.56;
  +0.71 / +0.35; p 0.0005. #608 whichever of six dip signs paid best last year: +0.58; +0.84 / +0.26;
  p 0.001.
- SECOND LOOK: on the same days the plain weak close scores higher than all three (+0.65 against #601's
  +0.61; +0.76 against #609's +0.56; +0.85 against #608's +0.58) and earns more (+4.1%, +8.2%, +8.9% a
  year against +3.1%, +5.2%, +5.2%). The days the check switched off bounced as much as the days it kept
  (+0.183% against +0.181% for #609). #601's check did learn where the bounce lives: it let through 78%
  of weak closes in stock funds, 70% in bond funds, 51% in gold, oil and commodities, 58% in currencies.
  That is all it learned.
- #607 the three-down-days bounce on the US market since 1929, traded only while it paid over the past 3
  years: +0.18; +0.11 / +0.24; p 0.018. The one place a self-check did its job: in 1960-1992, when the
  plain rule lost 4.9% a year, the check had it on for 10% of its days and lost 1.0%. In 1993-2026 it
  was on 90% of the time and made +4.3% a year against the plain rule's +4.8%. A safety switch, at a
  small cost, for a rule that stops working. (Index prices before the 1990s are stale, so this tests the
  self-check, not a tradable profit.)
- NOT KEPT: self-checking trend on 24 funds -0.25; self-checking dip on 8 coins -0.62; self-checking
  trend on 8 coins +0.26 (p 0.21); "dip or trend, whichever paid" on funds +0.16 and on coins +0.24
  (second halves negative); trend rule only in a trending market -0.14. A rule that does not work is not
  rescued by trading it only after it paid.

2. WHAT MAKES THE DIP BOUNCE BIGGER (611-620, 627, 628, 636, 637, 640; index funds; a weak close plus
one condition). For scale: any weak close +0.201% next day against +0.017% on other days.
- Fear: with the VIX up 10%+ that day (#611) +0.301% next day, score +0.53, KEEP; with the VIX not
  rising (#612)
  +0.044%, score -0.05. No fear, no bounce.
- Trend: under the 200-day average (#618) +0.341%, +0.68, KEEP; above it (#617) +0.108%, +0.32, KEEP.
- Volatility: in a rough month (#619) +0.272%, +0.70, KEEP; in a calm month (#620) +0.121%, +0.36, KEEP.
- Time of month: last 4 trading days (#627) +0.273%, +0.61, KEEP; first 4 days (#628) +0.022%, -0.08.
- Bonds: bonds up that day (#613) +0.220%, +0.64, KEEP; bonds down (#614) +0.174%, +0.39, KEEP. Breadth:
  6+ sectors weak (#615) +0.182%, +0.46, KEEP; 3 or fewer (#616) +0.139%, +0.26, p 0.0475, not kept.
  Volume (2016-2026 only): heavy (#637) +0.271%, light (#640) +0.140%; neither kept (p 0.13, 0.15).
- #636 a graded dip score: +0.73; +0.91 / +0.54; p 0.0005; on 14% of days, +0.219% next day. No better
  than the plain weak close (#302, +0.78).
- READ: the bounce is what a buyer is paid for taking the other side of fear. It is about three times
  larger in downtrends, more than twice as large in rough months, and absent when the VIX does not rise
  and in the first days of a month. The month-end result fits finding B's forced rebalancing: funds that
  sell stocks into month-end leave a larger bounce. None of this is a new finding: every KEEP here is a
  slice of finding A, and the slices where it is biggest are the ones where holding stocks is most
  uncomfortable.

3. DO THE FINDINGS ADD UP (621-626): 4 KEEP, one near miss.
- #622 the 3 of 13 large coins with the lowest futures funding (#140), held only while Bitcoin is above
  its 50-day average: +0.87; +1.25 / +0.37; p 0.007. +72% a year compounded, Sharpe 1.29, worst drop
  -52%, in the market 51% of the time. The same picks with no gate: +75%, 1.12, -87%. Bitcoin with the
  same gate: +23%, 0.74, -39%.
- #623 the 3 with the least futures against spot volume (#297), same gate: +1.14; +1.64 / +0.44; p
  0.0015. +88% a year, Sharpe 1.51, worst drop -40%; no gate +82%, 1.20, -69%.
  By year, gated / not gated: #622: 2021 +851 / +1290; 2022 -23 / -72; 2023 +117 / +155; 2024 +109 /
+222; 2025 -18 / -14; 2026 -14 / -6. #623: 2021 +1408 / +1296; 2022 -12 / -49; 2023 +71 / +71; 2024 +47
/ +134; 2025 +1 / +4; 2026 +15 / +6.
  So findings C and D do stack: about the same return with a much smaller worst drop. CAVEATS: the
gate's whole gain is one bear market (2022); it costs return in strong years (2024); 2021 is most of
both; 13 coins on one exchange; five and a half years; a -40% to -52% worst drop is still four to five
times the goal.
- #621 long Treasuries on the last 4 days of a month, only when stocks beat bonds over the month to then
  (#55 with #3's trigger): +0.58; +0.62 / +0.54; p 0.0015. Month-ends with the trigger: 180, average
  +0.43%, 62% positive. Without: 111, +0.20%, 58%. The trigger doubles the gain per month-end, as
  pension rebalancing says it should. But the other months still paid, so skipping them lowers the
  total: +3.2% a year from 7.4 month-ends against +4.1% a year from all 12. Positive in 20 of 25 years.
  It did not avoid the recent bad run: the last 13 month-ends lost 8.1% in all, 7.5% of it in the 8 with
  the trigger.
- #625 coin crash bounce (#596) while the coin is under its 50-day average: +0.41; +0.55 / +0.20; p
  0.0155; 951 trades, +0.51% a trade after costs. #624 the same above the 50-day average: +0.93; +1.02 /
  +1.14; p 0.0005; 772 trades, +1.10% a trade; beat luck and both halves but NOT KEPT on the count leg
  (96 active periods a coin; the rule asks 100). The coin bounce is twice as large in an uptrend: the
  opposite of stocks, where the bounce is largest in a downtrend.
- NOT KEPT: weak close -> overnight only when fear is high (#626) +0.14, p 0.05.

4. NEW DATA AND CROSS-MARKET RULES (629-650): 3 KEEP, none of them new.
- #643 foreign stock funds bought at the US close after the S&P fund closed weak, sold at the next open:
  +0.39; +0.42 / +0.35; p 0.0055; +0.104% a night against +0.005%; +3.9% a year, Sharpe 0.47, worst drop
  -16%; thirds +0.46 / +0.05 / +0.56; 16 of 23 years. SECOND LOOK: it is #385 (a foreign fund's own weak
  close). When the US closed weak and the fund itself did not, the night made +0.047% (+0.5% a year
  after costs); when the fund closed weak and the US did not, +0.104%. The fund's own close is the
  signal; the US close adds little.
- #644, the mirror (after a strong US close): -0.80, worse than 99.9% of broken versions. Foreign funds
  lose the night after a strong US day (-0.038% against +0.049%): the gain is already in their US-hours
  price.
- #646 on a weak S&P day, the 3 sectors that fell most: +0.44; +0.56 / +0.29; p 0.0025; +0.152% next
  day. The 3 that fell least (#647): +0.060%, score 0.00. But the S&P fund itself made +0.162% on those
  days: picking sectors adds nothing to buying the index. First third +0.01.
- #648 a broad coin dip (6+ of 8 coins down 5%+ in a day), hold all 8 the next day: +0.66; +0.93 /
  +0.19; p 0.014; 105 days; +1.66% next day against +0.14%; the day after that +0.52%. By year (days;
  summed return): 2020: 7, +13%; 2021: 32, +123%; 2022: 27, +5%; 2023: 6, 0%; 2024: 12, +14%; 2025: 15,
  -3%; 2026: 6, +3%. The crash bounce (finding E) on daily bars, and like it mostly 2021.
- #645 leveraged-fund flow into the close: beat luck (p 0.0245), second half negative and negative at
  double costs. Not kept.
- NOTHING: implied correlation high (#629) +0.09; dispersion priced high (#630) -0.03; 1-month
  correlation above 3-month (#641) +0.16, p 0.21; the hump in the yield curve for bonds (#631) -0.04;
  9-day fear above 1-month (#635) +0.14; Bitcoin order book, bids over offers within 1% (#639) +0.03 and
  within 5% (#642) +0.29, p 0.20, three years of data; stocks up with VIX up (#633) +0.16, second half
  negative; stocks down with VIX down (#634) -0.12; coin dip on a weak stock day (#649) -0.07; coins
  while tech stocks trend (#650) +0.23, p 0.20.

5. INSIDE CHIMERA (632, 638): dropping the 5 highest-beta picks -0.44; dropping the 5 most correlated
picks -0.41. Both prunings make the picker worse. CHIMERA's picks are left alone.

VERDICT. No new finding in 50 creative tries. The count stays at four findings and a thin fifth. What
the batch added is knowledge about them: (a) the dip bounce is a fear premium, largest in downtrends,
rough months, VIX jumps and into month-end, absent without fear; (b) the coin trend gate on the
quiet-coin picks keeps the return and cuts the worst drop from -87% / -69% to -52% / -40%, on one bear
market's evidence; (c) the pension trigger doubles the bond month-end gain per trade but lowers the
yearly total; (d) a self-check does not improve a working rule, though it would have switched off the
three-down-days rule in the decades it lost; (e) the coin crash bounce is twice as large in uptrends.
Scorecard after 8 batches: 550 judged, 101 passed the rule, 80 work today (5 findings), 15 real but not
usable or nothing extra, 6 not real.
Licensed next: a pre-registered strategy test of quiet coins with the trend gate (#622 / #623) on a
second exchange's coins and funding data; the QuantConnect test of the dip bounce with auction orders,
with "under the 200-day average" and "VIX up" recorded as descriptive splits, not as filters chosen
after the fact.
Not licensed: sizing the dip bounce up in downtrends or dropping it when the VIX is flat before a test
fixed in advance (these splits were read off the same history); treating #622 / #623 as a strategy on
one bear market; trading the bond month-end only with the trigger; any use of the order-book,
correlation or dispersion data; more signal batches of these kinds.

## SIGNAL BENCH, BATCH 9 (50 price and structural patterns, 651-700: night against day, forced and scheduled flows, the fear premium in new places, coin structure) -- 18 KEEP by the rule. New: bonds rise the day after stocks outrun them (#667), fall into Treasury auctions (#671), and the S&P fund is strong into month-end after a month in which stocks trailed bonds (#665, half of it the known dip bounce). Month-end buying is in every bond fund. Night-only holding fails on costs everywhere. CORRECTION to batch 8: the gated coin picks' small worst drop depended on reading the gate on Mondays 2026-11-17
scripts/signal_bench9.py, frozen at commit 607dafd before any real-data run (smoke test passes; --check
recomputes the 24 conditional daily rules with the last 300 rows of every price file removed and no
earlier position moves; the 2 hourly rules pass batch 7's scramble test; the fake-price run kept
nothing, lowest luck p 0.03: logs/signal_bench9_noise.txt). Log: logs/signal_bench9.txt (with
after-the-verdict notes from scripts/signal_bench9_notes.py). Ideas and sources: docs/SIGNAL_IDEAS.md,
"BATCH 9". Not hand-signed (Blake, 13:08 ET: "do some research and come up with 50 more price or
structural pattern ideas that have a high probability of working; be very creative, come up with new
ideas, and test them").
Data: the groups of batches 5-8, plus 15 funds downloaded from Yahoo with dividend-adjusted open, high,
low, close (AGG, MUB, JNK, SVXY and 11 industry funds: data/signal_bench9/).
WHY THIS BATCH. Everything that survived 550 signals is a flow or a premium with a mechanical reason. So
all 50 have one, and none repeats an earlier signal (turn of the month, expiry week, holidays, month-end
dollar, the weekend futures gap, the funding clock were tested before).
NEW LUCK TESTS (fixed before the run): night against day: each day a coin is tossed for which half is
held, same costs, compared with half the fund held all the time. Rules that pick months: the same window
in the same number of months picked at random, so the test is of the trigger, not of the window.
Calendar windows: moved inside the month (as batch 4). Everything else as before. False-discovery cut
across all 600 signals of batches 1-9.

KEEP by the rule: #658, #659, #664, #665, #666, #667, #668, #671, #677, #679, #680, #683, #685, #687,
#688, #689, #690, #695 (18). Stated odds before the run: night against day in foreign funds about 60%
(WRONG, it failed); month-end in the other bond funds about 50% (passed); the gated coin picks about 50%
(one of two passed); slices of the weak close mostly pass as relatives (they did).

1. NIGHT AGAINST DAY (651-657): 0 KEEP.
- Before costs, a year: 11 foreign stock funds night +5.8% / day +4.9%; 5 Asian funds +5.2 / +6.2; 4
  European and American +6.8 / +3.5; 4 US index funds +9.6 / +1.1; 9 US sector funds +11.2 / -0.4; gold
  and silver +13.9 / -3.4; 5 bond funds +4.2 / -0.3.
- The prediction for foreign funds was wrong: Asian funds earn as much in New York hours as at night.
- The night does earn more in US index and sector funds, gold and silver and bond funds. But holding
  only the night is two trades a day: 5% a year at 1 bp a side. Against half the fund held all the time:
  gold and silver +0.31 (+0.17 / +0.47, p 0.0005) but -0.12 at double costs; sectors +0.08 with a
  negative second half (the gap narrowed from 20 points a year in 1999-2012 to 3.5 in 2013-2026); index
  funds -0.08; bonds -0.85; foreign funds -0.30 to -0.50.
- READ: the night-over-day gap is real and not tradable at these costs. It is the reason the dip bounce
  is half earned overnight (batch 7), not a separate rule.

2. FORCED AND SCHEDULED FLOWS (658-673, 687): 9 KEEP.
- MONTH-END BUYING IS IN EVERY BOND FUND. #658 IEF and AGG on the last 4 trading days: +0.77; +0.71 /
  +0.83; p 0.0005. #659 HYG and EMB: +0.58; +0.80 / +0.29; p 0.004. Last 4 days, a month: TLT +0.34%
  (60% positive), IEF +0.23%, AGG +0.19% (67% positive), LQD +0.23%, HYG +0.24%, EMB +0.29% (fading:
  +0.63 / +0.17 / +0.06 by third), TIP +0.22%, MUB +0.13%. All eight are positive in every third. Last 13 month-ends, summed: TLT -8.1%, IEF -0.9%, AGG -1.2%, LQD -2.8%, EMB -1.8%, HYG +0.2%,
  TIP +0.6%, MUB +1.1%: the weak last year (finding B's caveat) is in Treasuries and corporate bonds
  alike. These are finding B again, wider.
- #664 the give-back (TLT always, out on the first 3 days of a month): +0.55; +1.13 / +0.04; p 0.0015.
  TLT's first 3 days made -0.21% a month: -0.32% in 2002-2010, -0.32% in 2010-2018, 0.00% in 2018-2026.
  It existed and is gone. Not usable now. IEF -0.06%, the others about zero.
- REBALANCING ON A THRESHOLD (new). #667 TLT the day after the 5-day gap between stocks and bonds is in
  the top tenth of its past year: +0.55; +0.44 / +0.68; p 0.0035. TLT +0.12% on those days (10% of days)
  against +0.01% on others; by third +0.10% / +0.20% / +0.07%; unchanged with month-end days left out
  (+0.14% against -0.02%). After stocks had a top-tenth 5 days +0.06%; after bonds had a bottom-tenth 5
  days +0.08%; both +0.13%. As a rule +2.9% a year, Sharpe 0.61, worst drop -9%. #668 the same day out
  of the S&P fund: +0.34; +0.38 / +0.31; p 0.028; the S&P fund made -0.04% on those days against +0.06%
  (first third -0.14%, since then about zero). This is Harvey, Mazzoleni and Melone's rebalancing
  pressure, on a threshold instead of a calendar. Bonds side holds in every third; the stock side is
  weak since 2010.
- THE AUCTION CYCLE (new, an avoid rule). #671 TLT always, out on the 3 days ending on a 10- or 30-year
  auction: +0.52; +0.27 / +0.75; p 0.001. Over those 3 days TLT made -0.18% (486 auctions; an average 3
  days makes +0.05%); 10-year -0.22%, 30-year -0.12%; by third -0.14% / -0.09% / -0.30%. The rebound
  after (#670, 5 days) is not kept: +0.19, second half negative (+0.49% / +0.16% / -0.24% by third).
  Bonds are sold into auctions; they no longer bounce after.
- THE STOCK SIDE OF MONTH-END (new, mixed). #665 S&P fund on the last 4 days of months in which stocks
  trailed bonds (read 5 days before the end): +0.62; +0.78 / +0.44; p 0.0005. 111 such months averaged
  +1.02% over the 4 days, 70% positive; the 180 months when stocks led averaged -0.05%. By third +1.42%
  / +0.88% / +0.76%; last 36 months +0.44% in 13 months. As a rule: in the market 7% of days, +4.6% a
  year, Sharpe 0.73, worst drop -10%, positive in 21 of 25 years.
  WHAT IT IS, HONESTLY: (a) it is about stocks having fallen, not about bonds: months when stocks were
  down +1.47% (75 months), months when stocks were up but less than bonds +0.08% (36). (b) Half of it is
  the weak-close bounce at month-end (#627): of the +1.02%, +0.54% came on the 22% of days that followed
  a weak close. (c) PLACEBO: the same rule moved 10 trading days earlier (a mid-month window) gives
  +0.62% after stocks trailed against +0.14% after they led. So about half of the gap is a plain bounce
  after a bad stretch, found mid-month too, and month-end about doubles it. It is stock exposure after
  falls: expect it to move with finding A.
- #666 the mirror (out of the S&P fund on the last 4 days when stocks led): +0.35; +0.43 / +0.27; p
  0.0005. #687 S&P fund on the first 3 days after a month in which stocks led: +0.45; +0.51 / +0.39; p
  0.023: +0.43% (66% positive) against +0.12% after months when stocks trailed. Whole turn (last 4 +
  first 3 days): after stocks led +0.38%, after they trailed +1.16%.
- NOT KEPT: TLT month-end in refunding months (#661) +0.56% a window against +0.23% in other months: the
  right direction, p 0.05, not kept; quarter-ends (#663) no better than other month-ends (+0.26% against
  +0.38%); dash for cash, out on the 8th- to 4th-last days (#669) +0.25, p 0.039, misses the cut;
  municipal coupons (#660) +0.04; volatility falling fast (#672) -0.21; commodity index roll (#673)
  -0.31.

3. THE FEAR PREMIUM IN NEW PLACES (674-686, 700): 5 KEEP, all relatives of finding A.
- #677 weak close on 12 industry funds: +0.86; +0.79 / +0.98; p 0.0005. +0.19% next day against +0.01%;
  +0.18% bought at the next open and held to the open after. By fund: SMH +0.36, GDX +0.30, KRE +0.27,
  XRT +0.26, KBE +0.21, XBI +0.21, IBB +0.18, XME +0.17, IYT +0.13, XOP +0.10, XHB +0.09, ITB +0.05.
  When the S&P fund also closed weak +0.31%; when it did not +0.08%: again the market's fall, not the
  fund's own. The S&P fund itself made +0.18% in the same years: industry funds are the same bounce, not
  a better one.
- SLICES (index funds; all weak closes +0.18% next day). By weekday of the weak close: Mon +0.41% (#679
  KEEP, +0.67), Tue +0.21%, Wed +0.19%, Thu +0.10% (#680 Tue-Thu KEEP, +0.51), Fri +0.03% (#678 -0.08).
  After a weak Friday the weekend gap is +0.08% and Monday's session -0.05%. Friday against the rest:
  -0.13% a trade, chance p 0.12.
- By other weak closes in the prior 5 days: none +0.06% (#682 lone weak close +0.04, no), one +0.21%,
  two or more +0.28% (#683 KEEP, +0.63). Two or more against fewer: chance p 0.15.
- By week: option-expiry week +0.05% (#684 -0.03, no), the week after +0.26% (#685 KEEP, +0.54), other
  weeks +0.21%. Expiry week against the rest: -0.19% a trade, chance p 0.015.
- READ: the bounce is small after a weak Friday, after a first weak close and in expiry week. Only the
  expiry-week gap is unlikely to be chance on its own, and three cuts were tried. Leads, not rules.
- NOT KEPT: Bitcoin fell 1%+ over the weekend -> index funds' Monday session (#686): +0.16% against
  +0.05% on other Mondays, 107 Mondays, +0.43, p 0.0575: close, new, worth one more look on more data.
  Short-volatility fund after a weak close (#674) -0.04 and after a VIX jump (#675) -0.22: the fear
  premium is not collected in SVXY. Junk bonds after a weak stock close (#676) -0.09. Around a Fed
  decision (#681) +0.03. The day everything was sold -> bonds (#700) +0.01.

4. COIN STRUCTURE (688-699): 4 KEEP.
- #695 uptrend, stretched (8 coins, more than 30% above the 50-day average): +1.20; +1.54 / +0.73; p
  0.0005. +1.15% next day against +0.14%; a day late +1.09%. In the market 8% of coin-days; +35% a year,
  Sharpe 1.40, worst drop -20% (holding the 8: +69%, 1.07, -78%). The mirror, uptrend not stretched
  (#694): +0.19, no. So the pay in a coin uptrend is in its steepest part. CAVEATS: 772 of 1,434
  coin-days and nearly all the return are 2021 (+383%; 2023 +13%, 2024 +45%, 2020, 2022, 2025, 2026 each
  -2% to -8%); the 10 best days are 44% of the total; since 2022 +0.57% a day on 551 coin-days; LTC
  negative. A relative of finding D (the trend), and it buys blow-offs.
- #688 old coins (#137) with the trend gate: +1.01; +1.19 / +0.80; p 0.0035. +29% a year, Sharpe 0.77,
  worst drop -63%, in the market 51% of the time; no gate +6%, 0.44, -83%; Bitcoin with the same gate
  +19%, 0.66, -58%. By year, gated / not: 2021 +211 / +55; 2022 -47 / -65; 2023 +113 / +81; 2024 +29 /
  +89; 2025 +2 / -16; 2026 -7 / -13. The gate helps the return here, and the worst drop is still -63%.
- #689 crash bounce when Bitcoin fell 3%+ too: +0.70; +0.80 / +0.63; p 0.0035; 1,172 trades, +0.82% a
  trade. #690 when the coin fell alone: +0.78; +0.78 / +0.95; p 0.001; 858 trades, +0.83% a trade (an
  hour late +0.67%). In coins the bounce does not need the market to have fallen: the opposite of
  stocks. 2025 is weak in both (+0.32%, -0.04% a trade).
- NOT KEPT: both quiet measures with the gate (#697) +1.01 but second half -0.11: no better than either
  measure alone; the stronger of Bitcoin and Ether (#693) +0.51, p 0.0375, misses the cut; uptrend with
  low funding (#691) +0.38 and with high funding (#692) +0.51: crowding does not split an uptrend;
  funding falling (#696) +0.23; Bitcoin within 25% of its high (#698) p 0.26; rising floor (#699) -0.20.

CORRECTION TO BATCH 8 (#622, #623). The second look at #688 asked how much depends on when the gate is
read, and the answer is: a lot. Before costs, gate read on Mondays (as tested in batch 8): #622 worst
drop -49%, 2022 -23%; #623 -39%, -11%. Gate read every day: #622 -59%, 2022 -46%; #623 -48%, -35%
(returns are higher: +95% and +96% a year against +76% and +91%). Bitcoin with the gate: -39% on
Mondays, -57% daily. So batch 8's "worst drop cut from -87% and -69% to -52% and -40%" was helped by the
weekday: read daily it is about -59% and -48%. The gate still cuts the worst drop by 20 to 30 points and
still passed its test; the size of the cut was overstated. Any strategy test must fix the reading day in
advance and report other days.

VERDICT. 18 KEEP; three things are new. (1) Bonds rise the day after stocks outrun them over 5 days
(#667): small, steady in every third, not a month-end effect. (2) Bonds fall over the 3 days into 10-
and 30-year auctions (#671): an avoid rule. (3) The S&P fund is strong into month-end after a month in
which stocks trailed bonds (#665): about half the known dip bounce, about half month-end. Month-end
buying is in every bond fund tested. The other passes are relatives of findings A, C, D and E.
Scorecard after 9 batches: 600 judged, 119 passed the rule, 97 work today (6 findings: A-E and the stock
side of month-end), 16 real but not usable or nothing extra, 6 not real.
Licensed next: one pre-registered "bond flows" test on QuantConnect: month-end across TLT, IEF, AGG, LQD
with the threshold-rebalancing day (#667) and the auction step-aside (#671), on bond futures as well as
funds; and #665 inside the dip-bounce test as a separate leg. #686 once more on a longer Bitcoin history
(Bitstamp from 2012).
Not licensed: trading the Friday, cluster or expiry-week slices; night-only holding; the give-back
(#664); #695 as a strategy (it is 2021); sizing anything on batch 8's -40% figure for the gated coins.

## SIGNAL BENCH, BATCH 10 (50 structural signals with no scheduled fund flows, 701-750: twins and baskets, carry, stale prices and venues, anchors, coin market structure, capital structure) -- 4 KEEP by the rule, no new finding: two are the dip bounce seen through a spread (#705, #748), two are the coin uptrend (#726, #731). Carry 0 of 9 2026-11-17
scripts/signal_bench10.py, frozen at commit b5ee233 before any real-data run (smoke test passes;
look-ahead check passes for the 49 daily rules and the hourly rule; the fake-price run kept nothing:
logs/signal_bench10_noise.txt). Log: logs/signal_bench10.txt (with after-the-verdict notes from
scripts/signal_bench10_notes.py). Ideas and sources: docs/SIGNAL_IDEAS.md, "BATCH 10". Not hand-signed
(Blake, 13:41 ET: "create 50 new signals that are structural, completely new and creative, and are not
based on any scheduled fund selling, and test them").
Data: batches 5-9, plus 20 stocks and funds from Yahoo, the USDC/USDT price from Binance, and FRED
series for spot oil, spot gas, 3-month interest rates and the Baa spread (data/signal_bench10/). Changed
before the freeze and said so in the rules: CCL/CUK dropped (Yahoo has no CUK history); the Baa spread
used for #718 instead of the high-yield spread (FRED now serves only 3 years of it).
"Structural" here means a relation that holds because of how things are built, not because a fund must
trade on a date: two wrappers of one asset, a fund and its parts, who is paid to hold, prices that
cannot update at the same time, where orders and holders' cost sit. Pass rule as before, false-discovery
cut across all 650 signals.

KEEP by the rule: #705, #726, #731, #748 (4). Stated before the run: 3 to 8 passes; share-class twins
about 40% (failed, close); stale bond funds about 40% (failed two legs); "above holders' cost" about 50%
(failed); carry about 25% (0 of 9).

1. TWINS AND BASKETS (12): 2 KEEP, both the dip bounce.
- #705 S&P fund when it is cheap to its own sectors (3-day gap in the bottom tenth of its past year) ->
  next day: +0.46; +0.45 / +0.47; p 0.006. +0.19% on its days (11% of days) against +0.02%; bought at
  the next open and held to the open after +0.19%; a day late +0.20%; +4.6% a year. WHAT IT MARKS: the
  S&P fund fell 0.32% over the 3 days into its days; 63% of them are in rough months; in calm months its
  days made +0.03%, in rough months +0.27%; 27% follow a weak close (+0.37% after one, +0.12%
  otherwise). The gap between the fund and its sectors is 0.22% on a typical day and closes; what pays
  is that the gap opens when the market is being sold. Finding A through a different window.
- #748 country twins (EWA/EWC, EWY/EWT, EWG/EWU; hold the leg that is 2 standard deviations cheap until
  the gap closes): +0.63; +0.88 / +0.28; p 0.0005. +5.5% a year against +2.9% for the same funds at the
  same size; a day late +0.46; by third +1.04 / +0.48 / +0.21 (fading). 20% of held days follow the
  leg's own weak close: those made +0.27%, the rest +0.03% (other days +0.03%). So nearly all of it is
  the foreign-fund weak-close bounce (#385).
- NOT KEPT: share-class twins (#701: GOOG/GOOGL, BRK-A/B and four more) +0.46, p 0.0335, first half
  +0.14; junk-fund twins (#702) +0.33, second half negative; aggregate bond fund cheap to its parts
  (#709) beat luck, second half negative; gold-fund, Treasury-fund and industry twins, EFA, EEM and the
  dollar fund against their parts, sectors against their biggest stocks: nothing.

2. CARRY (9): 0 KEEP. Oil fund in contango +0.26 and in backwardation -0.28 (the wrong way round for
carry); gas fund +0.05; currency carry -0.06 and -0.12; short volatility in contango +0.19 (p 0.14), in
backwardation -0.23, near-end calm -0.05; junk bonds when the spread is wide +0.11. Being paid to hold
did not show up as an edge over holding the same funds at the same size.

3. STALE PRICES AND VENUES (8): 0 KEEP. Slow bond funds after their own up day (#721): beat luck (p
0.004), second half negative and negative at double costs: +0.74 in the first half
  (2011-2018), -0.12 since.
After their liquid cousin rose: -0.36. Crypto stocks from open to close after Bitcoin rose 3%+ overnight
(#723): +0.33% against -0.15%, +0.34, p 0.08, not kept. Coins an hour behind Bitcoin (#725): beat luck,
dies at costs. Index funds after Bitcoin fell on a weeknight: nothing. The control behaved: fast funds
do not follow their own up days (-1.01).

4. ANCHORS (8): 2 KEEP, both the coin uptrend.
- #726 a coin for 5 days after a close above a round price level (1, 2, 5, 10, 20, 50...) that no close
  of the prior 30 days was above: +1.06; +1.22 / +0.95; p 0.0005. +9.8% over the 5 days (88 events)
  against +3.8% after a new 30-day high that crossed no level (1,568) and +1.1% for all days. The level
  adds to the breakout. CAVEATS: by year (crossing / plain new high) 2021 +17.6% / +9.1% (36 events),
  2024 +13.8% / +3.6% (14), 2022, 2023, 2025, 2026 about zero; Dogecoin +29.7% a time (16), Bitcoin
  -0.2%, Litecoin -0.9%; the book's return is 2021 (+70%) and 2024 (+20%); in the market 2% of
  coin-days.
- #731 a coin while under 10% of the past 180 days' volume traded on days that closed above today's
  close: +0.93; +1.11 / +0.71; p 0.007. +0.51% next day; 96% of its days are within 10% of the 180-day
  high. But near the high WITH supply overhead made -0.02%, so the overhead measure adds something to
  "near the high". By year 2021 +75%, 2022 -3%, 2023 +11%, 2024 +56%, 2025 -13%, 2026 -3%; since 2022
  +0.28% a day. The coin trend (finding D) with a volume twist.
- NOT KEPT: back above the holders' cost (#729) +0.73, p 0.0485; above last year's close, 8 coins (#733)
  +1.05, second half +0.02; above the 180-day volume-weighted price (#728) +0.41, p 0.08; far under
  holders' cost +0.09; just under a round number: out -0.88 (being just under a level is good, not bad);
  above last year's close, index funds -0.13.

5. COIN MARKET STRUCTURE (7): 0 KEEP. USDT in demand against USDC (#734) +0.58 in both halves, p 0.0775:
the best of the misses. Funding evenly spread -0.94, dollar coins off their peg: out -0.98, futures
share low -0.23, coins moving on their own +0.04, coins while liquid +0.05.

6. CAPITAL STRUCTURE AND PARITY (6): 0 KEEP. Property cheap to bonds +0.23 (p 0.10); credit calm with
stocks weak +0.09; utilities, oil stocks, inflation bonds against their anchors: nothing.

VERDICT. 4 of 50; none is a new finding. Structure that is not a scheduled flow mostly failed: carry 0
of 9, stale prices 0 of 8, coin market structure 0 of 7, capital structure 0 of 6. The two "twin" passes
are the dip bounce measured as a spread; the two "anchor" passes are the coin uptrend. Near misses worth
one more look on more data: share-class twins (#701), USDT in demand (#734), crypto stocks after an
overnight Bitcoin rise (#723).
Licensed next: nothing new from this batch; #705 and #748 belong inside the dip-bounce test as
descriptive splits. Not licensed: trading round numbers or supply overhead as strategies (2021 and 2024
are all of it); any carry rule.

## SIGNAL AUDIT (all 650 signals of batches 1-10 checked: result files, price files, look-ahead by cutting the data, main passes worked out again from raw files, the pass rule applied once over everything) -- no signal uses later data; 10 verdicts change when the rule is applied once over all 650 (131 pass); one of my own audit recomputations was wrong and was fixed; caveats listed 2026-11-17
scripts/signal_audit.py; full output logs/signal_audit.txt; re-run luck tests in out/signal_audit/.
Asked by Blake, 14:06 ET: "review every single signal we have created; make sure they are valid and
there are no issues and you haven't made any mistakes, and then list the ones that worked or passed".
Nothing here changes a rule. Verdict changes below come only from applying the written pass rule
consistently.

WHAT WAS CHECKED AND WHAT CAME OUT
1. RESULT FILES. 650 judged signals (1 planned signal, #37, was never run for lack of data), ids unique,
no missing or non-finite numbers, no two signals with identical results. Own Sharpe above 3 only where
already known and explained: #1 (tiny speculative stocks), #65 and #139 (funding carry).
2. PRICE FILES. 101 daily files: no repeated or unsorted dates, no zero or negative prices, no high or
low that contradicts the open or close. Days with no range (high = low) exist in 9 foreign funds, all
before 2004 and before those funds' tests start. Moves over 25% a day are real (Amazon 1999-2001, crypto
stocks, Dogecoin). One gap over 6 days in old files: September 2001.
3. LOOK-AHEAD. Every signal was rebuilt with every data file cut at 2024-06-28 as it is read; a signal
that uses only the past must give the same daily results before the cut. 612 of 650: identical. 32:
results identical but the test could not cut their data files (Ken French files, some coin files), so
they are not proven this way; none of them is on the list of signals that work today. 6 could not be
rebuilt under the cut (#12, #238, #268, #269, #632, #638); none of them passed. 8 event rules (#15, #72,
#258-#262, #266) differ only in the weeks before the cut, because they leave out an event whose holding
period runs past the end of the data; compared 150 days before the cut they are identical. This is the
first look-ahead test batches 1-4 have had.
4. WORKED OUT AGAIN from the raw price files with plain code that shares nothing with the scorecard:
#302 +0.18% against +0.01% (logged +0.19% / +0.01%); #211 +0.26% / +0.03% (same); #385 +0.22% / 0.00%
(same); month-end TLT +0.34%, IEF +0.23%, LQD +0.23% (same); #667 +0.12% / +0.01% (same); #671 -0.18%
over 486 auctions (same); #665 +1.02% in 111 months against -0.05% in 180 (same); #407 Sharpe 1.32
against 0.79, worst drop -55% against -88% (logged 1.33); #596 +0.75% a trade, 1,627 trades, 62% gain
(logged +0.74%, 1,683, 61%).
   A MISTAKE OF MINE IN THE AUDIT: my first recomputation of #596 gave +0.48% a trade. The fault was in
  the recomputation, not the signal: it ended a hold 6 hours after the first run of falling hours and
  ignored later falls inside the hold, which is a different rule. Written as the rule is defined it
  gives +0.75%. Both versions are in the log.
5. THE PASS RULE, APPLIED ONCE. The rule says the luck p must pass a 10% false-discovery cut across
every signal tested. Each batch applied that cut over the signals tested up to then, so early verdicts
were made against a smaller pool. Applied once over all 650 (cut: p <= 0.0255): 131 pass. Against the
batch-time verdicts, #668 (p 0.028) no longer passes, and 9 earlier signals now do: #29, #113, #212,
#240, #278, #305, #340, #358, #362. Second look at those nine: #305, #358, #362 are the dip bounce
(relatives of finding A); #340 is the coin trend; #278 (Ether while Ether/Bitcoin is above its 50-day
average, else Bitcoin) holds in every third (+1.04 / +0.49 / +0.61, +0.47 since 2022): a real relative
of the coin trend; #29 (Fed and jobs days) passes by a hair with a second half of +0.04; #113
(credit-spread dial) lowers the return; #212 (winter half) is nothing before 1960 and negative since
2022; #240 (steep curve -> bonds) is gone since about 2018. Those four go under "passed, not usable".
6. FEWER BROKEN VERSIONS IN BATCHES 1 AND 2 (500 and 1,000 instead of 2,000). The 13 signals with p
under 0.06 were judged again with 2,000: scores unchanged; p moved a little (#29 0.036 -> 0.025; #55
0.009 -> 0.0065; #3 0.010 -> 0.0105). The list uses the 2,000 figures.

ERRORS FOUND IN EARLIER WORK, ALL ALREADY RECORDED: the gated coins' worst drop depended on reading the
gate on Mondays (corrected in batch 9); "bought at the next open" in batches 5 and 6 meant held to the
open after (clarified in batch 7); batch 4's random-stock luck test left market exposure in (#251, moved
to "not real"); batch 4's fake-price run kept one signal by chance.

CAVEATS THAT STAND (not errors; limits of what a bar test can show)
- Daily rules read the signal from a close and trade at that same close. Bought at the next open
  instead: the dip bounce keeps about two-thirds; #667 keeps +0.07% of +0.12%; #665 keeps +0.81% of
  +1.02%; foreign funds keep little.
- The 8 and 13 large coins and the 10 largest stocks were chosen knowing which ones grew large. Scores
  compare against holding the same names, so the edges stand, but the yearly returns quoted for coin
  rules are returns of survivors.
- Coin histories are 5 to 9 years: one or two bear markets. Most coin passes rest on 2021.
- #112 is still unverified (its index is revised with later data); #39 was tested without costs.
- A pass is a candidate. No signal has had its own pre-registered strategy test with real fills.

THE LIST AFTER THE AUDIT: 650 judged, 131 pass the rule, 105 hold up on a second look (6 findings), 20
real but not usable or nothing extra, 6 not real. docs/SIGNAL_CATALOG.md has every one with its numbers.

## KALSHI BTC SCALPER (15-minute and hourly up/down contracts) -- CLOSED by Blake 2026-11-25, 12:22 ET: buy-at-the-ask scalper DEAD; resting-order version shelved unresolved (tested 2026-11-24, off-ledger screen, no PRIMORDIAL trials)

Code and data are NOT in this repo: ~/Desktop/kalshi_scalper (research/permtest.py,
research/hourly_test.py, research/resting_order_test.py; full tables in
research/RESULTS.md; downloaded data in research/cache). Nothing was frozen or
pre-registered: Blake asked in chat (2026-11-24) to turn his old Kalshi
15-minute bots into a scalper ("buy in, ride a small gain, sell") and to use a
shuffle test to decide which of the old indicators to keep. No real orders were
placed. This is the first data on the "Kalshi crypto contracts as a maker" item
listed as proposed-not-tested on 2026-11-16.
Data: Kalshi public 1-minute bid/ask for 4,192 settled KXBTC15M markets,
2026-10-10 -> 2026-11-24 (45 days); Coinbase 1-minute BTC / ETH / SOL. Entries
only with the contract between 15c and 85c, 3c or less between bid and ask, and
not in the last two minutes.
Fees (Kalshi API, read 2026-11-24): crossing the spread costs 0.07 x price x
(1 - price) a contract (1.75c at 50c); an order that rests and is filled later
is free on this series. In at the ask and out at the bid: about 3.8c a contract.
Test: 25 rule-based indicators (17 from the old bots, 8 new from outside
reading). For each: when it says up or down at the end of a minute, how far the
contract's price moves that way over the next 1 and 3 minutes and to the close.
Luck tests, 3,000 runs each, the worse p reported: (a) every market gets the
readings of another market of the same day and minute; (b) all of a market's
calls reversed on a coin flip. A pass must hold in the first 30 days and repeat
in the last 15.
PASSED (1-minute move in cents per signal, first 30 days / last 15):
  contract's own last-minute move, followed    +0.30 (p 0.004) / +0.37 (p 0.016)
  Bitcoin moved, contract not caught up         +0.23 (p 0.013) / +0.35 (p 0.008)
  Bitcoin direction over the last 60 seconds    +0.26 (p 0.034) / +0.45 (p 0.003)
All three are one effect: the last minute's move carries on for about one more
minute. By 3 minutes none holds in both halves. Nothing predicts the close.
NOT PROVEN: 5-minute Bitcoin momentum (+0.21 p 0.013 / +0.20 p 0.16), ETH/SOL
leading Bitcoin (5-minute and 1-minute), fair value with measured volatility,
Bitcoin direction on a volume spike, previous window and Bitcoin direction
agreeing.
FAILED: order-flow score and its four parts, RSI, MACD, Bollinger, 15-minute
momentum, following the previous window, buying the side already ahead,
following an unusually big Bitcoin move, and "spike fade" (bet against a move
away from the 5-minute average: -0.23 / -0.28, the wrong way in both halves).
The old bots gave spike fade the biggest weight (0.40): their combined vote
scored -0.10c a signal with it and +0.06c without. The old LSTM was noise and
could never vote up (it needed an output above 0.65; its highest in 45 days was
0.643); removed. Sentiment, Deribit put/call and order-book rules: no history,
not tested.
SCALPER (buy at the ask, sell at the bid a minute later, fee both ways): every
indicator nets between -3.1c and -4.3c a contract. With the two contract
signals agreeing by 2c or more the move is +0.5c to +1.0c and the net -2.9c to
-3.4c. Replay of the built bot on Blake's one 30-minute tick recording
(2026-06-18): 7 trades, -15c; too few to mean anything.
HOURLY (KXBTCD, 1,025 markets, the strike nearest Bitcoin each hour, same 45
days): the same three pass (+0.16 to +0.41, p <= 0.001) and net -3.6c to -3.9c.
Fair value with measured volatility, held 10 minutes: +0.53 (p 0.001) / +0.68
(p 0.007), net about -3.1c. Nothing predicts the hourly close. Same fee and
smaller moves per minute: slightly worse than 15-minute.
RESTING ORDERS, rough (one order a minute at the bid in the signal's direction,
cancelled free after a minute, no fee, valued one minute later). Minute bars
cannot show the place in the line at that price, so both ends were run:
                                        filled only when price     filled on any trade
                                        trades through             at the price
  no signal, both sides                 -1.34c                     +0.37c
  with the two signals agreeing (2c+)   -0.81c (-0.82 / -0.80)     +0.87c (+0.92 / +0.79)
  against them                          -1.71c                     -0.13c
Held to the close with the signals: -0.84c (95% range -1.67 to -0.05) /
+0.93c (+0.15 to +1.82). The signals add about 0.5c a fill at both ends. About
12% of orders are touched and not traded through; they are the big winners,
and with the signals a fill on roughly 45% of them is break-even. Outside
evidence: a bot seller's write-up (botforkalshi.com, 6,298 windows,
June-August 2026) reports nothing profitable after fees, and live resting
orders losing about 5.8c a contract (no signal, a different rule; a vendor's
own figures, not checked).
Read: (1) the same lesson as every fast test here: the effect is real and a
fraction of the cost. (2) A longer contract does not help: the fee depends on
the contract's price, not on how long it runs. (3) The resting-order question
sits between a small loss and a small gain and cannot be settled on minute bars.
Limits: one 45-day stretch in which Bitcoin fell from about $83k to $60k (range
$55k-$85k); minute bars; 25 indicators on one sample (one or two would pass by
luck, hence the two-halves rule); the Coinbase price was used where Kalshi
settles on the CF Benchmarks index; the hourly and resting-order screens were
run once, after the 15-minute results were known.
Status: CLOSED 2026-11-25 (Blake, 12:22 ET, "yes" when asked whether to close
the whole idea). The scalper is dead on both series. The resting-order version
was shelved WITHOUT the tick-data test, so it is unresolved, not disproven: the
best case is under 1c a contract at small size against professional
market-makers, and it does not fit the goal of markets that can take $10M+.
Reopening it needs about 24 hours of tick data first (data/recorder.py in that
folder records it; never run).
Not licensed: more indicators on the same 45 days; tuning targets and stops on
the 30-minute recording; any version that pays the ask, on any timeframe;
reading the "any trade at the price" column as a result.

## LONG-TERM PORTFOLIO (S&P 500 + gold with leverage, REGIME-sized stock leg) -- SURVIVOR as a long-term holding, not a CHIMERA companion 2026-11-25 (off-ledger, no PRIMORDIAL trials)

Write-up: docs/PORTFOLIO_SPY_GOLD.md. Scripts: scripts/portfolio/. Rule sheets: prereg/PORTFOLIO_V2_PREREG.md,
prereg/BIGWINNERS_PREREG.md, prereg/DDCUT_PREREG.md (written before each run in chat, not committed first: violation).
Asked by Blake 2026-11-24: a basket backtester, then the best-returning portfolio without hindsight.
Data: Yahoo total-return prices; PIT S&P 500 members (fja05680/sp500); SEC EDGAR XBRL frames. Departed-name
coverage 16-56%: every stock-level verdict below is VOID-grade pending Norgate.
Closed:
- Dividend / Aristocrat baskets: 11-12.5%/yr vs SPY 14.4% (2016-26).
- Smooth climbers (R2 x CAGR / ulcer): honest 2021-26 -0.3%/yr vs SPY 10.5%; smoothness rank IC 0.08, sign-flipping.
- 672k weight permutations: winners bond-heavy, 1-4%/yr out of sample.
- PIT momentum sleeves 2000-26 (MOM, FIP, HI52, composite; vol and trend overlays): 0/16 pass train, best DSR 0.06;
  holdout MOM +2.4%/yr excess t 0.37. Earlier 38%/yr Mom15 = inclusion bias + 15-name concentration.
- Weekly vol targeting, 200d trend, 30% yearly lock on the levered book: fail the same-return judge.
Open-weak: 2-year doubler model (logistic lift 2.2x, +12.5 pts, t 1.2; GBM overfit). Vol-driven -> survivorship-exposed.
Survivor: 94.5% SPY + 49.5% gold, stock leg x1.43 calm / x1.0 normal / x0.5 stressed (CHIMERA's REGIME on SPY 21d vol
vs last 60 month-ends + SPY 12m sign). 2005-01 -> 2026-11 daily: 15.2%/yr, Sharpe 0.80, MaxDD -31% (base 14.4% / 0.67 /
-49%; SPY 10.5% / 0.53 / -55%). Holdout 2021-26 17.2% / -22%. Same-return fixed base: Sharpe 0.65, MaxDD -54%.
Luck test p 0.012 (500 circular shifts; < 0.017 for 3 rules). Both-legs REGIME p 0.060 (fail).
Simple version 45% SPY + 55% GDE: 14.3%/yr, Sharpe 0.77, MaxDD -44% monthly.
Not licensed: re-tuning REGIME cutoffs / window / multipliers on 2005-26; stacking vol targeting on REGIME; any
stock sleeve without Norgate; choosing leverage level by backtest. Open: managed futures third leg; small bitcoin slice.

## STRUCTFLIP (SMC fib engine: structure-flip trend follower on 7 tickers + one-day dip sleeve) -- CANDIDATE, QuantConnect backtest run, not yet paper traded 2026-11-25 (off-ledger, no PRIMORDIAL trials)

Write-up: docs/STRUCTFLIP.md (whole run, every table). Scripts: scripts/structflip/. Logs: logs/structflip/. Rule sheets:
prereg/STRUCTFLIP_PREREG.md (rounds 1-6, each written in chat before its run, not committed first: violation).
QuantConnect: qc/structflip_v4.py (final), qc/smc_fib_original.py (as received). QuantConnect project: STRUCTFLIP.
Asked by Blake 2026-11-25: is his SMCFibEngine real, and can it be made steadier without losing the return.
Method: Python replication (4-hour signals, hourly fills), 2021-01 -> 2026-11, his 7 tickers (SPY QQQ AAPL GLD SLV BTC ETH);
outside sets: 19 other ETFs, 9 other coins, BTC/ETH 2016-2020; luck test = same positions shifted in time. Not LEAN.
What the original did: stops and targets mostly never placed (entry fill handled before the ticket was assigned), flips stacked
lots and cancelled stops, coins at zero fee. As run: 25.8%/yr, worst drop -29.7% (22.4% / -30.1% with real coin fees).
All profit = the structure-flip trade, long side. Pullback-zone entries ~0. Shorts lose but hedge 2022.
Tested, about 80 changes in 6 rounds (keep rule: better Calmar in both halves on his 7 AND not worse on each outside set):
- Passed: T-bill interest on idle cash (interest, not skill); structure trail on coins (tiny on his 7, large on BTC/ETH 2016-20).
- Near misses, combined into the final build: no profit targets; risk dial on new trades (10% / own 21-day vol, 0.5x-1.5x);
  no zone entries on coins; dip sleeve (catalog finding A: SPY+QQQ 30% each for a day after a weak close, +2.6 to +6%/yr every year).
- Failed: breakout / sweep / fair-value-gap entries, daily-structure agreement, strong breaks only, relative-strength gate,
  pyramiding, swing and timeframe ensembles, position and weight caps, cluster sizing, constant-risk trim, profit ratchet,
  6R give-back limit, 30% yearly lock, Bitcoin 50-day gate on BTC/ETH, shorts-only-in-stress, month-end sleeves (small),
  coin crash-bounce at spot fees, swap to SPY x REGIME + gold, his dynamic risk engine and regime-score filter (round 1).
- More assets: 20 old Coinbase coins (-0.3%/yr alone, p 0.37), bonds, foreign, DIA/IWM, 59 stocks 2016-25 (p 0.85 / 0.98),
  Magnificent 7 / 20 largest / Dow (p 0.59-0.68, 2024-03 on), energy / farm / industrial / basket commodity funds: none pass.
  11 sectors add long exposure, not timing (p 0.24). Six most-traded Coinbase coins with a Bitcoin gate: near miss
  (24.9% / -11.8% vs 17.9% / -14.0%; Sharpe lower 2024-26). Miners (GDX GDXJ SIL XME COPX URA) pass narrowly on 2.7 years
  (p 0.08; correlation 0.72 with the gold and silver legs): option in the file, OFF by default.
Final file, Python 2021-26: 22.6%/yr, worst drop -17.5%, Sharpe 1.48 (stock shorts on: 23.3% / -13.0%).
QuantConnect, v4 defaults, 2015-01 -> 2026-11: 30.0%/yr, worst drop -17.4%, Sharpe 1.29, $100k -> $2.28M, no errors, a stop behind
every coin entry. 2021-26: 19.5% / -17.1% (matches the Python test). 2015-20: 41.4% / -16.7%, 71% of it BTC/ETH; gold and silver
trades about zero 2015-2023; stock trades small until 2020. Years: +15 +32 +90 -7 +75 +70 +8 -4 +33 +54 +28 +5.
Luck tests on the final structure: his 7 p 0.001; BTC/ETH 2016-20 p 0.004; his 5 stock/metal legs p 0.03 (QQQ 0.01, SPY 0.69);
19 other ETFs p 0.96.
Read: coin trend-following (catalog finding D) with working stops, plus the dip bounce (finding A), plus long exposure to QQQ,
gold and silver. Fitted to 2021-26 by construction; BTC/ETH 2016-20 was a check set, not untouched. Forward guess given to
Blake: 12-15%/yr, 10-12% drop in a normal year, 20-25% bad case.
Corrections recorded in the write-up: the "9 other coins" result of round 1 was a hindsight list; stock-only Sharpe in rounds
4-5 annualized on 365 days (about 20% high).
Not licensed: re-tuning swing / fib zone / stop / dial target / sleeve weight on 2021-26; miners on by default before a
long-history run; adding any asset group for its return; quoting 30%/yr as the expectation; calling 2015-20 out-of-sample for coins.
Open: QuantConnect runs with AllowEquityShorts=true and with the miners option; paper trading (mechanics in months, return in a year+).

## KALSHI PERPS, round 1: catalog signals as an active bot -- 0 of 8 PASS 2026-11-24 (off-repo screen, prereg by hash)

Write-up for all five Kalshi-perp entries: docs/KALSHI_PERP_BOTS.md. Code and logs of rounds 1-5 are NOT in this repo (sent to
Blake in chat as kperp_tests.zip, kperp_round2.zip, kperp_round3.zip, kperp_round4.zip). Entries copied 2026-11-25 from the chat
write-ups; numbers not re-run for the copy.
Public Kalshi perps API (1m bid/ask candles from 2026-06-03, 14-day trade tape, 38 min of live books),
Coinbase/Binance reference, fees from the 2026-10-19 CFTC filing (crypto 4/2 bp taker/maker at entry, 2/0 at
$10M 30-day volume; index 0.24/0.12 bp; 98%/100% rebated to 2026-12-31). Rules in kperp/PREREG.md, frozen by
sha256 d025b583, NOT committed before the run (deviation, recorded).

| cell | result |
|---|---|
| dip count N=4, 30m, BTC perp OOS | gross -0.1 bp vs -0.9 any-time, p 0.125; net -4.6 at 2 bp. 1-2 bp effect. DEAD |
| crash bounce #596, 8 perps | 42 trades, +163 bp net, p 0.0005; fails 100-trade leg. Binance 2021-26 +77 bp (2025 +3). 7 fresh coins +39 bp, p 0.02. OPEN for a forward test |
| trend gate #568 | no timing gain (p 0.59 / 0.39). DEAD as a gate or a lean |
| premium lean | +1.0 bp gross, p 0.0085; -3.7 net. Real, under costs |
| late evening #39 | +2.8 bp in the unseen year (t 0.9); -2.1 on Kalshi quotes. DEAD |
| Binance lead | quotes already there; -0.5..+0.3 bp on BTC and -1.0..-1.4 on ETH at real bid/ask. DEAD |
| S&P weak close on US500 perp | +9.6 bp net, both halves, p 0.117 on 2021-26 (0.0005 on 2000-26). 3 down days +35 bp, p 0.0005. Perp cost ~2.5 bp RT. OPEN |
| market making | resting orders lose before fees (BTC -0.06 bp/fill, -0.53 bp/$ at 10s); sim -0.95 bp/$, 0 of 14 days. DEAD |

Lesson: at 0.3-0.8 bp spreads the fast effects that are real are worth 2 bp or less. Near-zero fees do not make
them tradeable; they make the market tight enough to price them in.

## KALSHI PERPS, round 2: crash bounce #596 on unseen years + sizing -- EFFECT PASSES, STRATEGY SHORT OF GOAL 2026-11-24 (off-repo, prereg by hash)

PREREG2.md sha256 6b58f583, not committed before the run (deviation, recorded).
| cell | result |
|---|---|
| H1 Binance 2018-2020, original 8 coins, 10 bp a side | 882 trades, +23.2 bp, halves +15 / +31, +3 at 20 bp, luck p 0.0055. PASS |
| weak spots | t 1.1; ETH -45 bp; March 2020 -76 bp (88 trades); an hour late -18 bp; liquid four +11 bp |
| H2 size for a 10% worst drop (hourly marks, 15 coins) | none: 1/40 gives +8.7%/yr at -12.8% (2021-26), +4.3% at -9.5% (2018-20). FAIL |
| H3 S&P bounce bot (3 down days or weak close, US500 perp, seen years) | +8.7%/yr, -22% worst drop 2000-26; 2018 -15% |
| H4 both on one account | 2021-26 +20%/yr, -14%; 2018-26 +16%/yr, -22%; monthly correlation of the two -0.23 |
| H5 forward paper test | frozen 2026-11-24 22:30 UTC, scripts/kperp/forward.py replays Kalshi quotes; first read at 50 trades or 2027-05-24 |

Correction: round one's 18% worst drop counted closed trades only; hourly marks give 30% (8 coins at 1/8).

## KALSHI PERPS, round 3: chart-structure setups (sweeps, BOS, FVG, order block, day break, retest) on BTC/ETH/SOL -- 0 of 7 PASS 2026-11-24

Binance 1m 2021-01..2026-11, long+short, stop / 2R target / 24h, Kalshi perp costs (2 bp a side + spread).
PREREG3.md sha256 79e6586b, not committed before the run (deviation, recorded). Script p9_setups.py (in kperp_round3.zip, not in repo).
| setup | trades/day | gross bp (random) | net | 2021-23 / 2024-26 | luck p |
|---|---|---|---|---|---|
| sweep of prior-day high/low, fade | 2.3 | +3.7 (+0.6) | -2.4 | +1.8 / -6.7 | 0.066 |
| sweep of Asia range, fade | 2.9 | +3.5 (+0.7) | -2.5 | +0.8 / -5.9 | 0.063 |
| break of structure | 6.7 | +2.4 (+1.0) | -3.7 | -7.2 / -0.2 | 0.34 |
| fair-value gap | 18.4 | +0.7 (+0.5) | -5.4 | -5.1 / -5.6 | 0.40 |
| order block | 14.3 | -1.0 (+0.5) | -7.1 | -7.0 / -7.1 | 0.86 |
| prior-day break to day end | 2.3 | -1.2 (+0.1) | -7.3 | -6.1 / -8.6 | 0.59 |
| break and retest | 2.0 | -4.2 (+0.9) | -10.2 | -10.9 / -9.6 | 0.94 |
Lesson: bracket geometry sets the win rate (1 in 3 at 2R); the setups move it by a point or two. Engine lesson:
"one trade at a time" with resting orders must cancel causally; the random-walk control caught a +4 bp look-ahead.

## KALSHI PERPS, round 4: positioning setups (OI flush, build, absorb, crowd, big accounts, funding, trapped sweep) -- 1 of 8 PASS 2026-11-24

Binance futures 5m metrics, BTC ETH SOL, 2021-01..2026-11, trailing-percentile thresholds, fixed-time exits,
2 bp a side + Kalshi spread. PREREG4.md sha256 169d847b (+ addendum), not committed before the run (deviation).
| setup | trades/day | net bp | halves | luck p | verdict |
|---|---|---|---|---|---|
| FLUSH 1h (price dump + OI collapse) | 0.97 | -1.2 (price-only twin +5.8) | +8 / -9 | 0.13 | FAIL |
| FLUSH 4h | 0.29 | +9.9 (twin -11.9) | +25 / -4 | 0.12 | FAIL |
| BUILD | 0.71 | -5.0 | -12 / -1 | 0.46 | FAIL |
| ABSORB | 4.07 | -7.9 | -6 / -9 | 0.84 | FAIL |
| CROWD fade (global long/short account ratio, 30d 5% extremes, 24h) | 0.76 | +42.9 | +60 / +30 | 0.0005 | PASS |
| BIG_ACCOUNTS | 0.66 | +6.1 | +21 / -2 | 0.18 | FAIL |
| FUNDING extreme | 2.52 | -6.3 | -4 / -9 | 0.37 | FAIL |
| TRAPPED_SWEEP | 0.79 | -11.0 (sweeps without OI rise +4.8, p 0.001) | -18 / -6 | 0.87 | FAIL |
CROWD on six fresh coins (XRP DOGE ADA LTC BNB LINK): 3,130 trades, +15.3 bp net, p 0.0005, PASS; 3 of 6 positive.
Account at 1/3 per coin: +42%/yr, -36% worst drop, 2025 -12%. No unseen years. OPEN for a forward test.
(This CROWD is not the CROWD of the floor-touch and crowd_combo_search entries above; it is Binance's long/short account ratio.)

## KALSHI PERPS, round 5: crowd fade chosen on 2021-23, judged on 2024-26 + forward paper test -- EDGE HALVES, 7%/yr AT A 10% WORST DROP; FORWARD TEST RUNNING 2026-11-25

Script p11_walkforward.py (chat workspace, not in repo). 2024-26 had already been seen, so not blind; it removes the pick-the-winner bias only.
Ranked on 2021-23 only (t of net per trade): CROWD 3.49, FLUSH_BIG 1.03, BIG_ACCOUNTS 1.08, FLUSH 0.86, the other four negative. Picked: CROWD.
| cell | result |
|---|---|
| CROWD on 2024-01..2026-11 | 907 trades, +29.5 bp net (2021-23: +59.6), t 2.52, luck p 0.0035; 2024 +45, 2025 -6, 2026 +54 |
| sized on 2021-23 for a 10% worst drop (8% of the account a trade), entered right away | 2024-26: +7.1%/yr, worst drop 9.7% |
| entered 03:00 UTC next day (Binance's public daily file; what a US bot can do), 13% a trade | 2024-26: +7.9%/yr, worst drop 18.7% |
Forward paper test, scripts/kperp/forward.py (replays Kalshi's recorded quotes; same ledger whenever run):
crash bounce + S&P bounce frozen 2026-11-24 22:30 UTC (PREREG2), first read at 50 crash-bounce trades or 2027-05-24;
crowd fade frozen 2026-11-25 07:00 UTC (PREREG5 sha256 ac53cd69), first read at 100 trades or 2027-05-25.
Continue only if mean net > 0 and worst marked drop <= 10% (S&P bot: mean net > 0). Run 2026-11-26 00:30 UTC: no trades yet.
Not licensed: editing the forward rules (a change is a new registration); quoting the three-bot combination (+34%/yr, -18%, seen years,
after the fact) as a forecast; sizing any of the three above the size its own worst drop allows.

## QUADENSEMBLE / TETRAD (four published leveraged-fund strategies at 25% each: T11, T10, S3, S2) -- TIMING REAL, DRAWDOWN ONLY SIZED DOWN; v2 AND v3 CONFIRMED ON QUANTCONNECT; v3 PAPER TRADING SINCE 2026-11-28 (off-ledger, no PRIMORDIAL trials)

Write-up: docs/QUAD_ENSEMBLE.md. Files: qc/quad_ensemble_v1.py, qc/quad_ensemble_v2.py, scripts/quad/, logs/quad/ (added the same
evening from the chat that did the work). Plan prereg/QUAD_PREREG.md written in chat before the improvement runs,
after stage 1 had been seen (so the changes are post-hoc ideas); not committed first (deviation, recorded).
Python replication (not LEAN), Yahoo daily adjusted prices, 2020-01..2026-11-24, 5 bp a side; outside window 2013-2019.
| cell | result |
|---|---|
| as intended | 221%/yr, worst drop -70% (March 2020), worst day -40%, Sharpe 2.16; years 406, 230, 319, 232, 366, 102, 42 |
| luck test (positions moved in time, 2,000) | Sharpe 2.31 vs mean 0.43, best 1.23; p < 0.0005; 2024-26 p < 0.001; 2025-26 p 0.046 |
| 2013-2019 (before the four were written) | 94% / -52%, Sharpe 1.62 (hold TQQQ 52% / -58%) |
| code fault | default QC prices are adjusted for later reverse splits: UVXY "costs" $30,325 in 2020, share count rounds to 0 at $10k. As QC runs it 194% / -65% (2020 +146%, not +406%) |
| fixed size (rest T-bills) | 50%: 90% / -42%; 25%: 41% / -23%; 10%: 17% / -9%. Sharpe 2.2 at every size: the yardstick |
| 17 changes vs the same-return fixed size | PASS: REGIME size dial (113% / -38% vs -49%), drawdown throttle (180% / -40% vs -64%). FAIL: the other 15 |
| trade at the same close | ideal 381% / -41%; decided at 15:30 and filled at the close 119% / -56% vs 149% / -37% next open (2024-26). DEAD |
| v2 as shipped (size 0.35 x REGIME x throttle, rest BIL) | 27.7% / -9.3%, Sharpe 2.12, worst day -5.5%; 2013-19 15.8% / -12.7% |
| v2 audit before the QuantConnect run | 5 faults fixed (history mode, once-per-bar guard, stale-history stop, sells before buys, missing bars); sleeve decisions = test engine on 1,734 of 1,734 days; result unchanged by the fixes |
| v2 ON QUANTCONNECT (Blake's backtest, 2026-11-25) | 27.64% / -9.3%, $53,906 at the 11-23 close (stand-in $54,217); years 24, 32, 16, 30, 61, 19, 13; daily-return correlation with the stand-in 0.9999, curves never more than 0.66% apart; 717 order days in common of 719 / 718; 0 invalid orders; UVXY filled at $10.72-39.91 in 2020. MATCH |
| Sharpe convention | QuantConnect 1.60 (deducts the T-bill rate, samples weekends); same curve on trading days above T-bills 1.89; the 2.1 figures here use a zero rate |
The four sleeves are one bet: all long 3x tech on 43% of days. REGIME x throttle's edge over plain smaller size is March 2020 (ties in
2023-26 and 2013-19, worse ulcer index: it failed leg (a) of its own rule and was shipped for the worst-drop cut, and said so).
Not licensed: re-tuning the two dials or size 0.35 (chosen after the results); reading 2020-24 returns as the expectation (fading: 102, 42);
running it beside CHIMERA as if unrelated (correlation not tested, expected high).
The QuantConnect match confirms the code and the replication, not the edge. Read on the edge: real timing (mostly the dip-buying, as in
signal-catalog finding A), smaller than the backtest; plan on ~16%/yr at a 10-13% worst drop at size 0.35 (2013-19 and 2025-26), not 28%.
v3 (qc/quad_ensemble_v3.py, 2026-11-28): the decision moved from the close to 30 minutes before the next open (second try at 10 minutes),
because a live daily bar can be missing or not final at the close; same closes, same market-on-open fill. Stand-in 27.52% / -9.26%
(v2 27.66% / -9.25%), same book on 717 of 717 shared closes. QuantConnect "Alert Red Baboon": 27.42% / 9.3%, all 4,261 orders filled the
same day at the open, five split mornings sized identically, correlation with the stand-in 0.9998. Live-fault tests in logs/quad/audit_v3.txt.
Deployed to QuantConnect paper 2026-11-28 15:19 ET ($10,000), in the slot freed by liquidating industry_rotation.
Open: first paper decision 2026-11-30. Stop and re-examine on a drop past 15% at size 0.35 (outside every test).

## STRATEGY SET (TETRAD, STRUCTFLIP, CHIMERA, industry_rotation): correlations and mixes from the four QuantConnect result files -- THREE WITHOUT ROTATION BEST ON THE BACKTESTS; ROTATION PAPER TEST STOPPED FOR A SLOT 2026-11-28 (off-ledger, no PRIMORDIAL trials)

Write-up: docs/STRATEGY_SET.md. Script scripts/quad/multi_compare.py; logs/quad/four_strategies.txt. Shared window 2020-01..2026-05-29
(CHIMERA's file ends 2026-06-01, so the October-November 2026 selloff is not in it). Not pre-registered: a read of four finished backtests.
| cell | result |
|---|---|
| daily correlation | TETRAD-STRUCTFLIP 0.27, TETRAD-CHIMERA 0.25, STRUCTFLIP-CHIMERA 0.35; Rotation with CHIMERA 0.57, with SPY 0.82 |
| with SPY (beta) | TETRAD 0.30 (0.16), STRUCTFLIP 0.53 (0.40), CHIMERA 0.47 (0.49), Rotation 0.82 (0.94); three-way mix 0.61 (0.35) |
| alone | TETRAD 31.1% / -7.3%; STRUCTFLIP 27.0% / -17.0%; CHIMERA 31.2% / -19.1%; Rotation 22.4% / -35.0%; SPY 15.9% / -33.7% |
| a quarter each | 28.6% / -16.8% |
| a third each without Rotation | 30.4% / -11.1%, no losing year (43, 34, 2, 21, 52, 28, 18) |
| a third each without TETRAD / STRUCTFLIP / CHIMERA | 27.5% / -20.2% ; 28.8% / -19.6% ; 27.3% / -17.0% |
The guess in the TETRAD entry that it would fall with CHIMERA was wrong. Rotation adds market exposure, not a separate return.
Blake, 2026-11-28: industry_rotation's QuantConnect paper deployment liquidated to free a slot (ran 2026-08-13..2026-11-28; its
24-rebalance test not completed, NOT graded, not a failure; final paper equity not recorded); TETRAD v3 deployed in the slot.
Not licensed: reading 30% / -11% as the expectation (all backtests on this history; plan on a 15-20% worst drop); picking a split other than
a third each from this table; calling the set uncorrelated with the market (0.61). Open: a fourth strategy that is not long US stocks;
STRUCTFLIP paper when a slot opens; re-run CHIMERA to today for the three-way read through the selloff.
