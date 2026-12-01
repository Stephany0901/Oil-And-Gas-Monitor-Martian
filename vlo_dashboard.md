# VLO Crack-Spread Trading Model

**Data through 2026-11-30** · 1974 bars · generated 2026-12-01 06:08 UTC

> Long-only refinery-margin mean reversion on Valero. Buy when the de-RINs Profit Index is statistically high *and* rising; exit after three consecutive signal-free sessions. **Signal is read off the previous session's close; the position is filled at the next morning's open.**

---

## Live signal — 2026-11-30

| | |
|---|---|
| Signal | 🔴 short condition — *not traded, long only* |
| Position | **FLAT** |
| Last trade | 2026-10-14 @ $459.79 → 2026-10-19 @ $445.76 · 3 bars · **-3.19%** (expire) |
| VLO close | **$339.65** |
| VLO open | $333.45 |
| Profit Index | **19.17** $/bbl (RBOB -5.48 · HO 43.83) |
| Z-score | **-2.37** (entry > +1.0) — fail |
| Momentum (30d) | **-24.85** $/bbl (entry > +0.5) — fail |
| Distance to signal | next bar's PI must reach **43.72** from 19.17 — momentum leg binds (z leg 39.93, momentum leg 43.72) |
| Crack → VLO linkage | 0.28 (120d corr, diagnostic only) |

## Last 10 sessions

Profit Index `█▇▆▆▅▅▄▃▂▁`  33.21 → 19.17

| Date | Open | Close | Profit Index | RBOB | HO | z | Momentum | Signal |
|---|---:|---:|---:|---:|---:|---:|---:|:--:|
| 2026-11-13 | 378.75 | 379.83 | 33.21 | 0.09 | 66.33 | -1.48 | -7.91 | · |
| 2026-11-16 | 373.82 | 369.73 | 31.35 | 0.05 | 62.65 | -1.77 | -11.34 | · |
| 2026-11-17 | 372.94 | 363.77 | 29.79 | -0.94 | 60.53 | -1.91 | -13.50 | · |
| 2026-11-18 | 360.57 | 343.70 | 28.61 | -1.51 | 58.73 | -1.96 | -16.18 | · |
| 2026-11-19 | 342.09 | 338.46 | 28.03 | -1.21 | 57.26 | -1.93 | -19.73 | · |
| 2026-11-20 | 336.34 | 334.18 | 27.51 | -1.23 | 56.25 | -1.86 | -16.99 | · |
| 2026-11-23 | 337.74 | 329.40 | 24.87 | -1.41 | 51.14 | -2.13 | -17.79 | · |
| 2026-11-24 | 327.38 | 324.67 | 24.13 | -1.45 | 49.71 | -2.08 | -23.11 | · |
| 2026-11-25 | 317.76 | 323.00 | 20.71 | -4.84 | 46.26 | -2.42 | -26.00 | · |
| 2026-11-30 | 333.45 | 339.65 | 19.17 | -5.48 | 43.83 | -2.37 | -24.85 | · |

## Performance

Locked window (2022-07-01 onward), **next-day-open fill**, costs 7 bps per side:

| | Strategy | Buy & hold |
|---|---:|---:|
| Compound return | **+228.7%** | +214.5% |
| CAGR | **+30.9%** | +29.6% |
| Sharpe | **1.39** | 0.90 |
| Annualised vol | 21% | 36% |
| Max drawdown | **-17.8%** | -42.9% |
| Win rate | 60.6% | — |
| Closed trades | 33 | — |
| Average hold | 12.1 bars | — |

### Four windows — next-day-open fill

| Window | Period | Sharpe | Compound | Max DD | Trades |
|---|---|---:|---:|---:|---:|
| **doc** | in-sample, the locked window | **1.39** | +229% | -18% | 33 |
| **oos** | out-of-sample 2019-02 to 2022-06 | **1.02** | +146% | -28% | 32 |
| **live** | live regime | **1.42** | +196% | -18% | 28 |
| **full** | all history | **1.18** | +709% | -28% | 65 |

Worst window Sharpe: **1.02**. `oos` is the only window disjoint from the one the parameters were chosen on. Circular-shift placebo on the open fill: **p = 0.021**.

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

**Data integrity checks run on every refresh:** de-RINs reconstruction asserted against the workbook (worst diff 0.0e+00); RVO outlier quarantine (|ΔRVO| > 0.15); permanent archive union with cell-wise precedence so the panel can only grow; date-aligned revision check against the prior panel; open-price coverage check.

### Caveats

- The panel is **RVO-limited**: RVO CY01 prints one business day behind the raw cracks, so the last bar is normally T−1 of the crack data.
- The **newest bar is provisional**. The last bar's Profit Index carries ~$1.9/bbl of typical error and up to $6.6, biased high on the distillate leg. Do not act on a same-day print.
- Returns are **price only** — no dividends, financing or borrow.
- Linkage is a **displayed diagnostic, not a gate**. Tested as an entry filter and rejected (selection-aware placebo p = 0.295).
- The forward curve is likewise a diagnostic. Tested as a replacement index and as an agreement gate; both rejected (`vlo-forward-index-swap.md`, `vlo-forward-agreement-gate.md`).

---

*Generated by `mkmd.py` from `engine5.py`. Numbers match the interactive dashboard by construction — both read the same panel.*
