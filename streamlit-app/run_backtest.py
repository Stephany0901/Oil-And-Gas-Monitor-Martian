"""
run_backtest.py — LOCAL script (not deployed to Streamlit Cloud)
================================================================
Reads your HH / EQT Excel workbook, runs the full backtest, then:
  1. Rewrites the JS data constants inside eqt_hybrid_dashboard.html
     so the self-contained dashboard is always in sync.
  2. Writes eqt_dashboard_summary.md for the Streamlit Summary view.

Commit both output files to GitHub — Streamlit Cloud loads them directly.
No computation happens on the server.

Usage
-----
    python run_backtest.py                              # uses default paths
    python run_backtest.py --xlsx "path/to/hh eqt.xlsx"
    python run_backtest.py --xlsx "..." --html "..." --md "..."
"""

import argparse
import json
import datetime
import pathlib
import numpy as np
import pandas as pd

# ── default paths (edit these for your local setup) ──────────────────────────
HERE         = pathlib.Path(__file__).parent
DEFAULT_XLSX = HERE / "data" / "hh eqt.xlsx"
DEFAULT_HTML = HERE / "eqt_hybrid_dashboard.html"
DEFAULT_MD   = HERE / "eqt_dashboard_summary.md"


# ─────────────────────────────────────────────────────────────────────────────
# BACKTEST ENGINE
# ─────────────────────────────────────────────────────────────────────────────

def _run_backtest(df_hh: pd.DataFrame, df_eqt: pd.DataFrame) -> dict:
    data = df_eqt.join(df_hh, how="inner").dropna(subset=["price", "m1"])
    data["m2"] = data["m2"].fillna(data["m1"])
    data = data.reset_index()
    data.columns = ["date", "price", "m1", "m2"]
    data = data[data["date"] >= "2016-01-01"].reset_index(drop=True)

    Z_LB = 20
    m1v    = data["m1"].values
    m2v    = data["m2"].values
    months = data["date"].dt.month.values
    z_scores = np.full(len(data), np.nan)

    for i in range(Z_LB, len(data)):
        cm  = months[i]
        wpx = np.where(months[i - Z_LB:i] == cm, m1v[i - Z_LB:i], m2v[i - Z_LB:i])
        if np.any(np.isnan(wpx)):
            continue
        mu, sd = wpx.mean(), wpx.std()
        if sd > 0:
            z_scores[i] = (m1v[i] - mu) / sd

    data["z"]   = z_scores
    data["mom"] = data["m1"].diff(1)

    TC = 0.002

    def in_seasonal(d):
        return d.month == 12 or (1 <= d.month <= 5)

    n = len(data)
    eq = 1.0
    in_seas = in_z = False
    seas_ep = seas_eq = z_ep = z_eq = None
    dns = 0
    equity = np.zeros(n)
    signal = ["FLAT"] * n
    trades = []
    open_trade = None

    for i in range(n):
        curr = data.iloc[i]
        prev = data.iloc[i - 1] if i > 0 else curr
        z_sig = (
            not np.isnan(prev["z"])
            and prev["z"] < -0.25
            and not np.isnan(prev["mom"])
            and prev["mom"] < -0.20
        )
        seasonal_now = in_seasonal(curr["date"])

        if seasonal_now and not in_seas:
            if in_z:
                # Z-score trade cut short by seasonal window opening
                rt = round((float(curr["price"]) / open_trade["entry_px"] - 1 - 2 * TC) * 100, 2)
                open_trade.update({
                    "exit_date": str(curr["date"].date()),
                    "exit_px":   round(float(curr["price"]), 2),
                    "exit_reason": "Seasonal window opened",
                    "ret": rt,
                })
                trades.append(open_trade)
                open_trade = None
                eq    = z_eq * (1 + curr["price"] / z_ep - 1 - 2 * TC)
                in_z  = False; dns = 0
            in_seas = True; seas_ep = curr["price"]; seas_eq = eq
            open_trade = {
                "entry_date": str(curr["date"].date()),
                "entry_px":   round(float(curr["price"]), 2),
                "regime":     "SEASONAL",
            }

        if not seasonal_now and in_seas:
            rt = round((float(curr["price"]) / open_trade["entry_px"] - 1 - 0.004) * 100, 2)
            open_trade.update({
                "exit_date":   str(curr["date"].date()),
                "exit_px":     round(float(curr["price"]), 2),
                "exit_reason": "May window end",
                "ret": rt,
            })
            trades.append(open_trade)
            open_trade = None
            eq = seas_eq * (1 + curr["price"] / seas_ep - 1 - 0.004)
            in_seas = False

        if in_seas:
            signal[i]  = "SEASONAL"
            equity[i]  = seas_eq * (curr["price"] / seas_ep)
        elif in_z:
            signal[i] = "ZSCORE"
            dns = 0 if z_sig else dns + 1
            equity[i] = z_eq * (curr["price"] / z_ep)
            if dns >= 10:
                rt = round((float(curr["price"]) / open_trade["entry_px"] - 1 - 2 * TC) * 100, 2)
                open_trade.update({
                    "exit_date":   str(curr["date"].date()),
                    "exit_px":     round(float(curr["price"]), 2),
                    "exit_reason": "10-bar signal drought",
                    "ret": rt,
                })
                trades.append(open_trade)
                open_trade = None
                eq = z_eq * (1 + curr["price"] / z_ep - 1 - 2 * TC)
                equity[i] = eq; in_z = False; dns = 0
        else:
            equity[i] = eq
            if z_sig and not seasonal_now:
                in_z = True; dns = 0; z_ep = curr["price"]; z_eq = eq
                signal[i] = "ZSCORE"
                open_trade = {
                    "entry_date": str(curr["date"].date()),
                    "entry_px":   round(float(curr["price"]), 2),
                    "regime":     "ZSCORE",
                }

    # Handle any still-open trade at last bar
    if open_trade is not None:
        last = data.iloc[-1]
        open_trade.update({
            "exit_date":   "—",
            "exit_px":     round(float(last["price"]), 2),
            "exit_reason": "Open",
            "ret":         round((float(last["price"]) / open_trade["entry_px"] - 1) * 100, 2),
        })
        trades.append(open_trade)

    bh = data["price"].values / data["price"].values[0]

    def sharpe(e):
        r = np.diff(e) / e[:-1]
        return round(float(np.mean(r) / np.std(r) * np.sqrt(252)), 3)

    def maxdd(e):
        pk = np.maximum.accumulate(e)
        return round(float(((e - pk) / pk).min() * 100), 1)

    data["equity"] = equity
    data["bh"]     = bh
    data["signal"] = signal

    ann = []
    for yr, grp in data.groupby(data["date"].dt.year):
        ann.append({
            "year":   int(yr),
            "hybrid": round(float(grp["equity"].iloc[-1] / grp["equity"].iloc[0] - 1) * 100, 1),
            "bh":     round(float(grp["bh"].iloc[-1]    / grp["bh"].iloc[0]    - 1) * 100, 1),
        })

    weekly = data.set_index("date")[["equity", "bh"]].resample("W").last()

    # Most-recent-first for the dashboard (last 20 closed + any open)
    trades_display = list(reversed(trades))

    return {
        "data":   data,
        "weekly": weekly,
        "annual": ann,
        "trades": trades_display,
        "stats": {
            "hybrid": {"ret": round(float(equity[-1] - 1) * 100, 1),
                       "sharpe": sharpe(equity), "maxdd": maxdd(equity)},
            "bh":     {"ret": round(float(bh[-1] - 1) * 100, 1),
                       "sharpe": sharpe(bh),    "maxdd": maxdd(bh)},
        },
        "current": {
            "signal":   signal[-1],
            "z":        round(float(data["z"].iloc[-1]), 3),
            "eqt_last": round(float(data["price"].iloc[-1]), 2),
            "eqt_date": str(data["date"].iloc[-1].date()),
        },
    }


# ─────────────────────────────────────────────────────────────────────────────
# EXCEL READER
# ─────────────────────────────────────────────────────────────────────────────

def _to_dates(s: pd.Series) -> pd.Series:
    """Parse a date column that may mix real dates and Excel serial numbers."""
    num = pd.to_numeric(s, errors="coerce")
    serial = num.notna() & (num > 20000) & (num < 80000)
    out = pd.to_datetime(s.where(~serial), errors="coerce")
    out[serial] = pd.to_datetime("1899-12-30") + pd.to_timedelta(num[serial], unit="D")
    return out


def _read_xlsx(xlsx_path: str) -> dict:
    print(f"Reading {xlsx_path} …")
    df = pd.read_excel(xlsx_path, sheet_name="HH EQT", header=None)

    hh_raw = df.iloc[2:, [5, 6, 8]].copy()
    hh_raw.columns = ["date", "m1", "m2"]
    hh_raw["date"] = _to_dates(hh_raw["date"])
    hh_raw = hh_raw.dropna(subset=["date"])
    hh_raw["m1"] = pd.to_numeric(hh_raw["m1"], errors="coerce")
    hh_raw["m2"] = pd.to_numeric(hh_raw["m2"], errors="coerce")
    hh_raw = hh_raw.set_index("date").sort_index()

    eqt_raw = df.iloc[2:, [11, 12]].copy()
    eqt_raw.columns = ["date", "price"]
    eqt_raw["date"] = _to_dates(eqt_raw["date"])
    eqt_raw = eqt_raw.dropna(subset=["date"])
    eqt_raw["price"] = pd.to_numeric(eqt_raw["price"], errors="coerce")
    eqt_raw = eqt_raw.set_index("date").sort_index()

    hh_raw, eqt_raw = _union_archive(hh_raw, eqt_raw)
    return _run_backtest(hh_raw, eqt_raw)


# The source workbook is fixed-row: each new day pushes its oldest day out.
# Keep every row ever seen in an archive so the backtest start never drifts.
# Rows in the new workbook override the archive (settlement revisions win).
ARCHIVE = HERE / "data" / "hh_eqt_archive.csv"


def _union_archive(hh_raw: pd.DataFrame, eqt_raw: pd.DataFrame):
    new = hh_raw[["m1", "m2"]].join(eqt_raw[["price"]], how="outer")
    if ARCHIVE.exists():
        old = pd.read_csv(ARCHIVE, parse_dates=["date"]).set_index("date")
        dropped = old.index[old.index < new.index.min()]
        if len(dropped):
            print(f"  Archive restores {len(dropped)} day(s) before {new.index.min().date()} "
                  f"(earliest {dropped.min().date()})")
        merged = new.combine_first(old)
        # A date present in the new file keeps the new file's values, even NaN-free gaps
        merged.loc[new.index, :] = new.combine_first(old.loc[old.index.intersection(new.index)])
    else:
        merged = new
    merged = merged.sort_index()
    ARCHIVE.parent.mkdir(parents=True, exist_ok=True)
    merged.rename_axis("date").to_csv(ARCHIVE)
    hh = merged[["m1", "m2"]].dropna(subset=["m1"])
    eqt = merged[["price"]].dropna()
    return hh, eqt


# ─────────────────────────────────────────────────────────────────────────────
# UPDATE HTML  (replace the 4 JS const lines in place)
# ─────────────────────────────────────────────────────────────────────────────

def _update_html(html_path: pathlib.Path, results: dict):
    if not html_path.exists():
        print(f"  HTML template not found at {html_path} — skipping HTML update.")
        return

    weekly = results["weekly"]
    weekly_list = [
        {"date": str(d.date()),
         "hybrid": round(float(e), 4),
         "bh":     round(float(b), 4)}
        for d, (e, b) in zip(weekly.index, weekly[["equity", "bh"]].values)
    ]

    new_consts = {
        "WEEKLY":  f'const WEEKLY  = {json.dumps(weekly_list, separators=(",",":"))};',
        "ANNUAL":  f'const ANNUAL  = {json.dumps(results["annual"], separators=(",",":"))};',
        "STATS":   f'const STATS   = {json.dumps(results["stats"], separators=(",",":"))};',
        "CURRENT": f'const CURRENT = {json.dumps(results["current"], separators=(",",":"))};',
        "TRADES":  f'const TRADES  = {json.dumps(results["trades"], separators=(",",":"))};',
    }

    lines = html_path.read_text(encoding="utf-8").split("\n")
    new_lines = []
    for line in lines:
        stripped = line.lstrip()
        replaced = False
        for key, new_line in new_consts.items():
            if stripped.startswith(f"const {key}"):
                new_lines.append(new_line)
                replaced = True
                break
        if not replaced:
            new_lines.append(line)

    html_path.write_text("\n".join(new_lines), encoding="utf-8")
    print(f"Updated  {html_path}")


# ─────────────────────────────────────────────────────────────────────────────
# WRITE MARKDOWN SUMMARY
# ─────────────────────────────────────────────────────────────────────────────

def _write_md(md_path: pathlib.Path, results: dict):
    cur  = results["current"]
    st   = results["stats"]
    ann  = sorted(results["annual"], key=lambda x: x["year"], reverse=True)
    sig_label = {"FLAT": "⏸ FLAT — no active trade",
                 "SEASONAL": "🌿 SEASONAL — long EQT",
                 "ZSCORE": "⚡ ZSCORE — long EQT"}[cur["signal"]]

    ann_rows = "\n".join(
        f'| {a["year"]} | {a["hybrid"]:+.1f}% | {a["bh"]:+.1f}% |' for a in ann
    )

    md = f"""\
**Data through {cur["eqt_date"]}** · Generated {datetime.datetime.now():%Y-%m-%d %H:%M}

## EQT Hybrid Strategy

**Signal:** {sig_label}
**HH Z-Score:** {cur["z"]:.3f}σ (entry threshold −0.25σ)
**EQT Last:** ${cur["eqt_last"]:.2f}

---

## Performance (2016 – {cur["eqt_date"][:4]})

| Metric | Hybrid | EQT B&H |
|--------|--------|---------|
| Total Return | **+{st["hybrid"]["ret"]:.1f}%** | +{st["bh"]["ret"]:.1f}% |
| Ann. Sharpe | **{st["hybrid"]["sharpe"]}** | {st["bh"]["sharpe"]} |
| Max Drawdown | **{st["hybrid"]["maxdd"]:.1f}%** | {st["bh"]["maxdd"]:.1f}% |

---

## Annual Returns

| Year | Hybrid | B&H |
|------|--------|-----|
{ann_rows}

---

## Strategy Rules

- **Seasonal (Dec → May):** Buy last trading day of December; sell last trading day of May. TC: 0.40% round-trip.
- **Off-season Z-score (Jun → Nov):** Enter when HH 20-day M2-aware Z-score < −0.25 AND 1-day HH momentum < −$0.20. Exit after 10 consecutive days without signal. TC: 0.20%/side.
- **M2-aware lookback:** Prior-month days in the 20-day window use the M2 (second-month) Henry Hub futures price to avoid roll distortion.

*Backtest results are hypothetical and do not reflect actual trading. Not investment advice.*
"""
    md_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.write_text(md, encoding="utf-8")
    print(f"Wrote    {md_path}")


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Run EQT Hybrid backtest and refresh dashboard files.")
    parser.add_argument("--xlsx", default=str(DEFAULT_XLSX),
                        help=f"Path to HH EQT workbook (default: {DEFAULT_XLSX})")
    parser.add_argument("--html", default=str(DEFAULT_HTML),
                        help=f"HTML dashboard to update in place (default: {DEFAULT_HTML})")
    parser.add_argument("--md",   default=str(DEFAULT_MD),
                        help=f"Markdown summary output path (default: {DEFAULT_MD})")
    args = parser.parse_args()

    results = _read_xlsx(args.xlsx)
    _update_html(pathlib.Path(args.html), results)
    _write_md(pathlib.Path(args.md), results)

    cur = results["current"]
    st  = results["stats"]
    print(f"\nSignal : {cur['signal']}")
    print(f"Z-score: {cur['z']:.3f}σ")
    print(f"EQT    : ${cur['eqt_last']} ({cur['eqt_date']})")
    print(f"\nHybrid : {st['hybrid']['ret']:+.1f}%  Sharpe {st['hybrid']['sharpe']}  MaxDD {st['hybrid']['maxdd']}%")
    print(f"B&H    : {st['bh']['ret']:+.1f}%  Sharpe {st['bh']['sharpe']}  MaxDD {st['bh']['maxdd']}%")
    print("\nDone. Commit eqt_hybrid_dashboard.html + eqt_dashboard_summary.md and push to GitHub.")


if __name__ == "__main__":
    main()
