from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parent.parent / "cache" / "sensitivity.csv"

TAX, TG, YEARS, RAMP = 0.2517, 0.05, 10, 5
G_MIN, G_MAX, G_STEP = -0.05, 1.50, 0.005

# Parameters copied from reverse_dcf.py and pvr_inox_check.py. margins = target EBIT margins to test.
DEALS = {
    "Sun Pharma-Ranbaxy":   dict(ev=24073.2, rev0=10604.2, start=0.03,  s2c=1.5, wacc=0.1058,
                                 margins=(0.10, 0.14, 0.18, 0.22, 0.26), prior=7.4),
    "LTI-Mindtree":         dict(ev=51622.1, rev0=10525.3, start=0.189, s2c=3.0, wacc=0.1376,
                                 margins=(0.15, 0.17, 0.19, 0.21, 0.23), prior=14.5),
    "Zomato-Blinkit":       dict(ev=4855.4,  rev0=696.0,   start=-0.25, s2c=3.0, wacc=0.1518,
                                 margins=(0.04, 0.08, 0.12, 0.16, 0.20), prior=18.1),
    "PVR-INOX (from FY22)": dict(ev=6685.7,  rev0=683.9,   start=-0.25, s2c=1.5, wacc=0.118,
                                 margins=(0.10, 0.12, 0.14, 0.18, 0.22), prior=13.1),
}
WACC_SHIFTS = (-0.02, -0.01, 0.0, 0.01, 0.02)


def ev_from_growth(g, rev0, start, target, wacc, s2c):
    prev, pv = rev0, 0.0
    for t in range(1, YEARS + 1):
        gt = g if t <= 5 else g + (TG - g) * (t - 5) / 5
        rev = prev * (1 + gt)
        m = start + (target - start) * min(t, RAMP) / RAMP
        ebit = rev * m
        nopat = ebit * (1 - TAX) if ebit > 0 else ebit
        pv += (nopat - (rev - prev) / s2c) / (1 + wacc) ** t
        prev = rev
    f = prev * (1 + TG) * target * (1 - TAX) - prev * TG / s2c
    return pv + f / (wacc - TG) / (1 + wacc) ** YEARS


def implied_growth(ev, rev0, start, target, wacc, s2c):
    """Implied revenue CAGR in %, or 'below' (price is justified even at -5% growth) or
    'unreachable' (no growth rate up to 150% justifies the price at this margin)."""
    grid = np.arange(G_MIN, G_MAX + 1e-9, G_STEP)
    vals = [ev_from_growth(g, rev0, start, target, wacc, s2c) for g in grid]
    for i in range(1, len(grid)):
        lo, hi = vals[i - 1], vals[i]
        if (lo - ev) * (hi - ev) <= 0 and lo != hi:
            return (grid[i - 1] + (ev - lo) / (hi - lo) * (grid[i] - grid[i - 1])) * 100
    return "below" if vals[0] > ev else "unreachable"


rows, summary = [], []
for name, d in DEALS.items():
    print(f"\n{name}  (prior record {d['prior']}%; base WACC {d['wacc']:.2%}, start margin {d['start']:.0%})")
    print("target margin ->".rjust(18) + "".join(f"{m:>9.0%}" for m in d["margins"]))
    above = total = 0
    for s in WACC_SHIFTS:
        w = d["wacc"] + s
        line = f"WACC {w:>6.2%}".rjust(18)
        for m in d["margins"]:
            g = implied_growth(d["ev"], d["rev0"], d["start"], m, w, d["s2c"])
            total += 1
            if g == "below":
                line += f"{'<-5%':>9}"
            elif g == "unreachable":
                above += 1                              # price cannot be justified: far above the record
                line += f"{'>150%':>9}"
            else:
                above += g > d["prior"]
                line += f"{g:>8.1f}%"
            rows.append(dict(deal=name, wacc_pct=round(w * 100, 2), target_margin_pct=round(m * 100, 1),
                             implied_cagr_pct=g if isinstance(g, str) else round(g, 1), prior_record_pct=d["prior"]))
        print(line)
    summary.append((name, above, total))
    print(f"   above the prior record in {above} of {total} cells")

OUT.parent.mkdir(exist_ok=True)
pd.DataFrame(rows).to_csv(OUT, index=False)
print("\nSummary:")
for name, a, t in summary:
    print(f"   {name}: {a}/{t} cells above the prior record")

# ---- PVR / INOX: value of reported synergy against the premium, at several multiples ----
PREMIUM_CR = (548.0 - 469.7) * 12.2        # Rs per share x crore shares, from derived prices
print(f"\nPVR / INOX premium paid: about Rs {PREMIUM_CR:,.0f} cr")
print("Reported FY24 synergy Rs 185-208 cr (company, unaudited):")
for mult in (5, 8, 11):
    lo, hi = 185 * mult, 208 * mult
    print(f"   at {mult:>2}x EBITDA: Rs {lo:,.0f}-{hi:,.0f} cr = {lo / PREMIUM_CR:.1f}-{hi / PREMIUM_CR:.1f}x the premium")