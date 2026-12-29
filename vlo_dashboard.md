# VLO Crack-Spread Trading Model

**Data through 2026-12-28** · 1993 bars · generated 2026-12-29 04:58 UTC

> Long-only refinery-margin mean reversion on Valero. Buy when the de-RINs Profit Index is statistically high *and* rising; exit after three consecutive signal-free sessions. **Signal is read off the previous session's close; the position is filled at the next morning's open.**

---

## Live signal — 2026-12-28

| | |
|---|---|
| Signal | 🔴 short condition — *not traded, long only* |
| Position | **FLAT** |
| Last trade | 2026-10-14 @ $459.79 → 2026-10-19 @ $445.76 · 3 bars · **-3.19%** (expire) |
| VLO close | **$366.07** |
| VLO open | $368.00 |
| Profit Index | **16.99** $/bbl (RBOB 1.39 · HO 32.60) |
| Z-score | **-1.56** (entry > +1.0) — fail |
| Momentum (30d) | **-17.74** $/bbl (entry > +0.5) — fail |
| Distance to signal | next bar's PI must reach **35.13** from 16.99 — momentum leg binds (z leg 28.41, momentum leg 35.13) |
| Crack → VLO linkage | 0.30 (120d corr, diagnostic only) |

## Last 10 sessions

Profit Index `▆▆██▇▇▆▆▁▂`  20.26 → 16.99

| Date | Open | Close | Profit Index | RBOB | HO | z | Momentum | Signal |
|---|---:|---:|---:|---:|---:|---:|---:|:--:|
| 2026-12-14 | 334.71 | 331.09 | 20.26 | 3.25 | 37.26 | -1.49 | -14.04 | · |
| 2026-12-15 | 327.54 | 327.20 | 20.84 | 3.66 | 38.02 | -1.30 | -13.99 | · |
| 2026-12-16 | 330.23 | 333.48 | 22.06 | 4.65 | 39.46 | -1.02 | -11.94 | · |
| 2026-12-17 | 337.92 | 347.49 | 22.15 | 3.59 | 40.71 | -0.95 | -15.59 | · |
| 2026-12-18 | 352.16 | 357.36 | 21.32 | 2.78 | 39.86 | -1.03 | -14.16 | · |
| 2026-12-21 | 357.83 | 360.98 | 21.04 | 2.97 | 39.11 | -1.03 | -14.55 | · |
| 2026-12-22 | 364.00 | 365.69 | 20.52 | 1.12 | 39.91 | -1.07 | -14.67 | · |
| 2026-12-23 | 362.20 | 367.29 | 20.42 | 3.31 | 37.53 | -1.04 | -15.39 | · |
| 2026-12-24 | 365.00 | 365.52 | 16.45 | 0.73 | 32.16 | -1.74 | -17.78 | · |
| 2026-12-28 | 368.00 | 366.07 | 16.99 | 1.39 | 32.60 | -1.56 | -17.74 | · |

## Performance

Locked window (2022-07-01 onward), **next-day-open fill**, costs 7 bps per side:

| | Strategy | Buy & hold |
|---|---:|---:|
| Compound return | **+228.7%** | +239.0% |
| CAGR | **+30.3%** | +31.2% |
| Sharpe | **1.38** | 0.94 |
| Annualised vol | 21% | 36% |
| Max drawdown | **-17.8%** | -42.9% |
| Win rate | 60.6% | — |
| Closed trades | 33 | — |
| Average hold | 12.1 bars | — |

### Four windows — next-day-open fill

| Window | Period | Sharpe | Compound | Max DD | Trades |
|---|---|---:|---:|---:|---:|
| **doc** | in-sample, the locked window | **1.38** | +229% | -18% | 33 |
| **oos** | out-of-sample 2019-02 to 2022-06 | **1.02** | +146% | -28% | 32 |
| **live** | live regime | **1.41** | +196% | -18% | 28 |
| **full** | all history | **1.17** | +709% | -28% | 65 |

Worst window Sharpe: **1.02**. `oos` is the only window disjoint from the one the parameters were chosen on. Circular-shift placebo on the open fill: **p = 0.021** (2026-10-14 run).

## Recent trades

| Entry | Price | Exit | Price | Bars | Net | Why |
|---|---:|---|---:|---:|---:|---|
| 2026-10-14 | $459.79 | 2026-10-19 | $445.76 | 3 | **-3.19%** | expire |
| 2026-09-16 | $391.68 | 2026-09-29 | $381.57 | 9 | **-2.72%** | expire |
| 2026-08-11 | $315.25 | 2026-09-11 | $388.00 | 22 | **+22.94%** | expire |
| 2026-06-25 | $240.70 | 2026-08-05 | $315.00 | 28 | **+30.73%** | expire |
| 2026-05-08 | $235.21 | 2026-05-26 | $243.26 | 11 | **+3.28%** | expire |
| 2026-05-01 | $250.40 | 2026-05-06 | $242.72 | 3 | **-3.21%** | expire |
| 2026-04-22 | $236.40 | 2026-04-30 | $245.88 | 6 | **+3.87%** | expire |
| 2026-02-20 | $198.54 | 2026-04-21 | $226.70 | 41 | **+14.04%** | expire |

## Model specification

```
Profit Index  = 0.5 x RBOB crack + 0.5 x HO crack   (de-RINs, front month)
de-RINs crack = raw crack - 42 x RVO

z-score    month-aware, lookback 30, alignment capped at M2
momentum   PI(t) - PI(t-30), raw front month
entry      z > +1.0 AND momentum > +0.5
exit       signal absent for 3 consecutive bars
direction  long only        execution  NEXT-DAY OPEN
cost       7 bps per side
```

**Data integrity checks run on every refresh:** de-RINs reconstruction asserted against the workbook (worst diff 0.0e+00); RVO outlier quarantine (|ΔRVO| > 0.15, 0 bars this run); permanent archive union so the panel can only grow; date-aligned revision check against the prior panel (1 restated cells this run).

### Caveats

- The panel is **RVO-limited**: RVO CY01 prints one business day behind the raw cracks, so the last bar is normally T−1 of the crack data.
- The **newest bar is provisional**. The last bar's Profit Index carries ~$1.9/bbl of typical error and up to $6.6, biased high on the distillate leg. Do not act on a same-day print.
- Returns are **price only** — no dividends, financing or borrow.
- Linkage is a **displayed diagnostic, not a gate**. Tested as an entry filter and rejected (selection-aware placebo p = 0.295).
- The forward curve is likewise a diagnostic. Tested as a replacement index and as an agreement gate; both rejected (`vlo-forward-index-swap.md`, `vlo-forward-agreement-gate.md`).

---

*Generated by `vlo_refresh.py`. Headline numbers are cross-checked against the interactive dashboard's tiles.*
