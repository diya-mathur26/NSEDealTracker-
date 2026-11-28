from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

try:
    import yfinance as yf
except ImportError:
    raise SystemExit("yfinance is not installed: py -m pip install yfinance")

OUT = Path(__file__).resolve().parent.parent / "cache" / "peer_control.csv"
DATE = "2022-05-06"                 # LTI / Mindtree announcement date
WACCS = (0.10, 0.11, 0.12)          # the same rates for every company
S2C = 3.0                           # same reinvestment ratio as the LTI / Mindtree run
TAX, TG, YEARS, RAMP = 0.2517, 0.05, 10, 5
G_MIN, G_MAX, G_STEP = -0.05, 1.50, 0.005

# Revenue in Rs crore. margin = FY22 operating (EBIT) margin, held flat for the whole forecast.
# shares_cr = shares outstanding in crore around May 2022.
# shares_mult corrects for later bonus issues, because Yahoo has already adjusted old prices for them.
# net_cash is a ROUGH placeholder: replace it with FY22 cash and investments minus borrowings.
PEERS = {
    "TCS":     dict(ticker="TCS.NS",     shares_cr=365.9, shares_mult=1.0, rev19=146463, rev22=191754, margin=0.253,
                    net_cash=40000, note="revenue and margin from company results; shares and net cash approximate"),
    "Infosys": dict(ticker="INFY.NS",    shares_cr=420.0, shares_mult=1.0, rev19=82675,  rev22=121641, margin=0.230,
                    net_cash=30000, note="revenue and margin from company results; shares and net cash approximate"),
    "Wipro":   dict(ticker="WIPRO.NS",   shares_cr=548.0, shares_mult=2.0, rev19=58584,  rev22=79090,  margin=0.177,
                    net_cash=20000, note="FY19 revenue UNVERIFIED; margin is IT services; shares doubled for the Dec 2024 bonus"),
    "HCLTech": dict(ticker="HCLTECH.NS", shares_cr=271.3, shares_mult=1.0, rev19=60427,  rev22=85651,  margin=0.189,
                    net_cash=15000, note="revenue and margin from company results; shares and net cash approximate"),
}
# Mindtree at the deal price (from deal_terms.csv). FY19 revenue is derived from reported FY20 growth.
MINDTREE = dict(ev=51622.1, rev19=7020.0, rev22=10525.3, margin=0.19)


def ev_from_growth(g, rev0, start, target, wacc):
    prev, pv = rev0, 0.0
    for t in range(1, YEARS + 1):
        gt = g if t <= 5 else g + (TG - g) * (t - 5) / 5
        rev = prev * (1 + gt)
        m = start + (target - start) * min(t, RAMP) / RAMP
        ebit = rev * m
        nopat = ebit * (1 - TAX) if ebit > 0 else ebit
        pv += (nopat - (rev - prev) / S2C) / (1 + wacc) ** t
        prev = rev
    f = prev * (1 + TG) * target * (1 - TAX) - prev * TG / S2C
    return pv + f / (wacc - TG) / (1 + wacc) ** YEARS


def implied(ev, rev0, margin, wacc):
    """Five-year revenue CAGR (%) that makes discounted cash flows equal the EV, or None if no solution."""
    grid = np.arange(G_MIN, G_MAX + 1e-9, G_STEP)
    vals = [ev_from_growth(g, rev0, margin, margin, wacc) for g in grid]
    for i in range(1, len(grid)):
        lo, hi = vals[i - 1], vals[i]
        if (lo - ev) * (hi - ev) <= 0 and lo != hi:
            return (grid[i - 1] + (ev - lo) / (hi - lo) * (grid[i] - grid[i - 1])) * 100
    return None


def close_on(ticker, date):
    """Last close on or before date from Yahoo, or None."""
    d = datetime.strptime(date, "%Y-%m-%d")
    try:
        h = yf.Ticker(ticker).history(start=(d - timedelta(days=7)).strftime("%Y-%m-%d"),
                                      end=(d + timedelta(days=1)).strftime("%Y-%m-%d"), auto_adjust=False)
    except Exception:
        return None
    if h is None or h.empty:
        return None
    idx = h.index.tz_localize(None) if h.index.tz is not None else h.index
    h = h[idx <= d]
    return None if h.empty else float(h["Close"].iloc[-1])


# ---------- Build the list of companies to test ----------
subjects = [("Mindtree (deal)", MINDTREE["ev"], MINDTREE["rev19"], MINDTREE["rev22"], MINDTREE["margin"],
             "deal EV from deal_terms.csv; FY19 derived")]
for name, p in PEERS.items():
    price = close_on(p["ticker"], DATE)
    if price is None:
        print(f"{name}: no Yahoo price for {DATE}; skipped")
        continue
    mcap = price * p["shares_cr"] * p["shares_mult"]
    print(f"{name}: price Rs {price:,.1f} x {p['shares_cr'] * p['shares_mult']:,.1f} cr shares = market cap "
          f"Rs {mcap:,.0f} cr (check this against a published figure for {DATE})")
    subjects.append((name, mcap - p["net_cash"], p["rev19"], p["rev22"], p["margin"], p["note"]))

# ---------- Run the reverse DCF at the same WACCs for every company ----------
print("\nSame model and reinvestment ratio for every company; margin held at its FY22 level; same WACC for all.")
print(f"{'':18s}{'EV/Rev':>8s}{'record':>8s}" + "".join(f"{'@' + str(int(w * 100)) + '%':>9s}{'gap':>7s}" for w in WACCS))
gaps = {w: {} for w in WACCS}
rows = []
for name, ev, r19, r22, m, note in subjects:
    rec = ((r22 / r19) ** (1 / 3) - 1) * 100
    line = f"{name:18s}{ev / r22:8.1f}{rec:7.1f}%"
    row = dict(company=name, ev_cr=round(ev), ev_to_revenue=round(ev / r22, 2), prior_record_pct=round(rec, 1), note=note)
    for w in WACCS:
        g = implied(ev, r22, m, w)
        if g is None:
            line += f"{'n/a':>9s}{'':>7s}"
        else:
            line += f"{g:8.1f}%{g - rec:7.1f}"
            gaps[w][name] = g - rec
            row[f"implied_at_{int(w * 100)}pct"] = round(g, 1)
            row[f"gap_at_{int(w * 100)}pct"] = round(g - rec, 1)
    rows.append(row)
    print(line)

OUT.parent.mkdir(exist_ok=True)
pd.DataFrame(rows).to_csv(OUT, index=False)
print(f"\nSaved to {OUT}")

print("\nMindtree's gap against the median peer gap, at the same WACC:")
for w in WACCS:
    peers = [v for k, v in gaps[w].items() if k != "Mindtree (deal)"]
    if peers and "Mindtree (deal)" in gaps[w]:
        print(f"   WACC {w:.0%}: Mindtree {gaps[w]['Mindtree (deal)']:+.1f} points vs peer median {np.median(peers):+.1f}")

print("\nInputs still to verify:")
for k, p in PEERS.items():
    print(f"   {k}: {p['note']}")