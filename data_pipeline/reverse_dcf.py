"""Reverse DCF: what 5-year revenue CAGR does the price paid imply?

For each deal we fix margins, WACC and reinvestment, then solve for the growth
rate g that makes the DCF enterprise value equal the EV actually paid.
Output: one row per deal, same columns for every deal.
"""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
TERMS = HERE / "deal_terms.csv"
OUT = HERE.parent / "cache" / "reverse_dcf.csv"

TAX = 0.2517   # India corporate tax rate
TG = 0.05      # terminal growth, nominal
YEARS = 10     # years 1-5 grow at g, years 6-10 fade linearly to TG
RAMP = 5       # margin ramps from start_m to target margin over 5 years

# Search range for implied growth (per year, years 1-5).
G_MIN, G_MAX, G_STEP = -0.05, 1.50, 0.005

# PLACEHOLDER ASSUMPTIONS. Replace wacc with your final_wacc.py output and
# anchor margins on real peers / pre-deal history, then document in methodology_notes.md.
#   margins      = (low, base, high) target EBIT margin
#   s2c          = sales-to-capital ratio (revenue added per Rs of reinvestment)
#   start_m      = EBIT margin in the base year
#   rev_override = base revenue (Rs cr) if the reported year is distorted, else None
ASSUME = {
    "Sun Pharma-Ranbaxy": dict(wacc=0.115, margins=(0.14, 0.18, 0.22), s2c=1.5, start_m=0.03, rev_override=None),
    # INOX FY22 was Covid-depressed: put FY19 or FY20 revenue in rev_override and a
    # matching start_m, otherwise the implied growth is meaningless.
    "PVR-INOX": dict(wacc=0.12, margins=(0.10, 0.14, 0.18), s2c=0.8, start_m=-0.20, rev_override=None),
    "LTI-Mindtree": dict(wacc=0.115, margins=(0.17, 0.19, 0.21), s2c=3.0, start_m=0.189, rev_override=None),
    # Blinkit: May 2022 revenue ~Rs 58 cr/month annualised = Rs 696 cr.
    "Zomato-Blinkit": dict(wacc=0.13, margins=(0.08, 0.12, 0.16), s2c=3.0, start_m=-0.25, rev_override=696.0),
}
SKIP = {
    "HDFC-HDFC Bank": "lender: use P/B or a dividend model, not an EV-based DCF",
    "Adani-Ambuja/ACC": "needs net debt and ACC minority interest before EV is meaningful",
}


def ev_from_growth(g, rev0, start_m, target_m, wacc, s2c):
    """DCF enterprise value (Rs cr) if revenue grows at g for 5 years, then fades to TG."""
    rev_prev, pv = rev0, 0.0
    for t in range(1, YEARS + 1):
        gt = g if t <= 5 else g + (TG - g) * (t - 5) / 5
        rev = rev_prev * (1 + gt)
        m = start_m + (target_m - start_m) * min(t, RAMP) / RAMP
        ebit = rev * m
        nopat = ebit * (1 - TAX) if ebit > 0 else ebit   # no tax shield on losses
        fcff = nopat - (rev - rev_prev) / s2c
        pv += fcff / (1 + wacc) ** t
        rev_prev = rev
    fcff_t = rev_prev * (1 + TG) * target_m * (1 - TAX) - rev_prev * TG / s2c
    tv = fcff_t / (wacc - TG)
    return pv + tv / (1 + wacc) ** YEARS


def implied_growth(ev_target, **kw):
    """Return (growth, status). status is 'ok', 'too_high' or 'too_low'."""
    grid = np.arange(G_MIN, G_MAX + G_STEP / 2, G_STEP)
    vals = np.array([ev_from_growth(g, **kw) for g in grid])
    for i in range(1, len(grid)):
        lo, hi = vals[i - 1], vals[i]
        if (lo - ev_target) * (hi - ev_target) <= 0 and lo != hi:
            g = grid[i - 1] + (ev_target - lo) / (hi - lo) * (grid[i] - grid[i - 1])
            return g, "ok"
    # No crossing: price is above or below everything the grid can produce.
    return None, ("too_high" if ev_target > vals.max() else "too_low")


def fmt(g, status):
    if status == "ok":
        return f"{g * 100:.1f}%"
    return f">{G_MAX * 100:.0f}%" if status == "too_high" else f"<{G_MIN * 100:.0f}%"


def main():
    terms = pd.read_csv(TERMS)
    rows = []
    for _, r in terms.iterrows():
        deal = r["deal"]
        if deal in SKIP:
            print(f"{deal}: skipped, {SKIP[deal]}")
            continue
        if deal not in ASSUME:
            print(f"{deal}: no assumptions defined, skipped")
            continue
        a = ASSUME[deal]
        if a["wacc"] <= TG:
            raise ValueError(f"{deal}: wacc must be above terminal growth")

        ev, note = r.get("calc_ev_cr"), ""
        if pd.isna(ev):
            ev, note = r.get("calc_equity_cr"), "EV proxied by equity value (net debt unknown)"
        rev0 = a["rev_override"] if a["rev_override"] is not None else r.get("target_revenue_cr")
        if pd.isna(ev) or pd.isna(rev0):
            print(f"{deal}: missing EV or revenue in deal_terms.csv, skipped")
            continue

        row = {
            "deal": deal,
            "ev_paid_cr": round(float(ev), 0),
            "rev0_cr": round(float(rev0), 1),
            "ev_to_rev": round(float(ev) / float(rev0), 1),
            "wacc_pct": round(a["wacc"] * 100, 1),
        }
        for label, m in zip(["low", "base", "high"], a["margins"]):
            g, status = implied_growth(
                float(ev), rev0=float(rev0), start_m=a["start_m"],
                target_m=m, wacc=a["wacc"], s2c=a["s2c"],
            )
            row[f"margin_{label}_pct"] = round(m * 100)
            row[f"cagr_{label}_pct"] = None if g is None else round(g * 100, 1)
            row[f"cagr_{label}_txt"] = fmt(g, status)
        row["note"] = note
        rows.append(row)

    out = pd.DataFrame(rows)
    OUT.parent.mkdir(exist_ok=True)
    out.to_csv(OUT, index=False)

    # Readable console view: one block per deal.
    print()
    for _, r in out.iterrows():
        print(f"{r['deal']}  |  EV Rs {r['ev_paid_cr']:,.0f} cr  |  base revenue Rs {r['rev0_cr']:,.0f} cr  "
              f"|  EV/Rev {r['ev_to_rev']}x  |  WACC {r['wacc_pct']}%")
        for label in ["low", "base", "high"]:
            print(f"    margin {r[f'margin_{label}_pct']:>3}% -> implied 5y revenue CAGR {r[f'cagr_{label}_txt']}")
        if r["note"]:
            print(f"    note: {r['note']}")
        print()
    print(f"Saved to {OUT}")


if __name__ == "__main__":
    main()