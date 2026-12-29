# EQT Hybrid Strategy

A rules-based two-regime strategy on **EQT Corporation (NYSE: EQT)** driven by Henry Hub natural gas prices. Backtested daily from January 2016 to 28 December 2026 (~2,700 observations).

---

## Strategy in brief

| Regime | Rule | Transaction cost |
|--------|------|-----------------|
| **Seasonal (Dec → May)** | Buy last trading day of December; sell last trading day of May | 0.40% round-trip |
| **Off-season Z-score (Jun → Nov)** | Enter when HH M2-aware 20-day Z-score < −0.25 AND 1-day HH momentum < −$0.20; exit after 10 consecutive days without signal | 0.20% per side |

The two regimes never overlap. Open Z-score trades are closed at the seasonal entry date.

---

## Performance (2016 – 28 Dec 2026)

| Metric | **EQT Hybrid** | EQT B&H |
|--------|---------------|---------|
| Total Return | **+421%** | +62% |
| Annualised Sharpe | **0.576** | 0.329 |
| Max Drawdown | −63% | −89% |

---

## Project layout

```
EQT Hybrid Strategy/
├── streamlit-app/
│   ├── app.py                  ← standalone Streamlit app (single tab)
│   ├── eqt_hybrid_tab.py       ← tab module (import into any multi-tab app)
│   ├── requirements.txt
│   ├── .streamlit/
│   │   └── secrets.toml
│   └── data/
│       ├── hh eqt.xlsx         ← place your HH M1/M2/EQT data file here
│       └── hh_eqt_archive.csv  ← every day ever seen; the xlsx is fixed-row and drops its oldest day
├── public-website/
│   └── eqt_hybrid_dashboard.html  ← standalone dark-theme HTML dashboard
└── docs/
    └── eqt_strategy.md         ← full strategy documentation
```

---

## Quick start

### Run locally
```bash
cd streamlit-app
pip install -r requirements.txt
# Copy your data file:
cp "path/to/hh eqt.xlsx" data/
streamlit run app.py
```

### Deploy to Streamlit Cloud
1. Push this folder to a GitHub repo
2. Go to share.streamlit.io → New app → point to `streamlit-app/app.py`
3. Add your data file path or use the sidebar uploader (no file = uploader mode)

### Add to an existing multi-tab app
```python
import eqt_hybrid_tab

with tab:
    eqt_hybrid_tab.render_eqt_hybrid(xlsx_path="data/hh eqt.xlsx")
```

### Standalone HTML dashboard
Open `public-website/eqt_hybrid_dashboard.html` directly in any browser — no server needed. Backtest data is embedded as JavaScript constants.

---

## Data file format

The tab expects an Excel workbook with a sheet named **HH EQT** containing:

| Column | Content |
|--------|---------|
| E (col 5) | M1 date |
| F (col 6) | M1 price (Henry Hub front-month) |
| H (col 8) | M2 price (Henry Hub second-month) |
| K (col 11) | EQT date |
| L (col 12) | EQT adjusted close |

---

## Disclaimers

Backtest results are hypothetical and do not reflect actual trading. Transaction costs are estimates; slippage is not modelled. Past performance does not guarantee future results. This is not investment advice.
