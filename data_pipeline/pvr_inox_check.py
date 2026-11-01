import numpy as np

TAX = 0.2517
TG = 0.05
YEARS = 10
RAMP = 5

EV = 6686.0          # equity value paid for INOX, net debt about zero
WACC = 0.118         # from your final_wacc.py output
S2C = 0.8            # PLACEHOLDER: use the s2c in your reverse_dcf.py PVR-INOX entry
MARGINS = (0.10, 0.14, 0.18)

FY20_REV = 1914.6    # INOX FY20 revenue from operations (pre-Covid)
PRE_COVID_G = 0.13   # INOX growth FY16-FY20 from your verdict
TREND_FY27 = FY20_REV * (1 + PRE_COVID_G) ** 7   # FY20 to FY27 at the old trend

CASES = {
    "A: FY20 base (current reverse_dcf.py setup)": dict(rev0=1914.6, start_m=0.10),
    "B: FY22 base (revenue at the price date, Covid-hit)": dict(rev0=683.9, start_m=-0.25),  # -25% is a placeholder
}


def ev_from_growth(g, rev0, start_m, target_m):
    rev_prev, pv = rev0, 0.0
    for t in range(1, YEARS + 1):
        gt = g if t <= 5 else g + (TG - g) * (t - 5) / 5
        rev = rev_prev * (1 + gt)
        m = start_m + (target_m - start_m) * min(t, RAMP) / RAMP
        ebit = rev * m
        nopat = ebit * (1 - TAX) if ebit > 0 else ebit
        fcff = nopat - (rev - rev_prev) / S2C
        pv += fcff / (1 + WACC) ** t
        rev_prev = rev
    fcff_t = rev_prev * (1 + TG) * target_m * (1 - TAX) - rev_prev * TG / S2C
    return pv + fcff_t / (WACC - TG) / (1 + WACC) ** YEARS


def implied_growth(rev0, start_m, target_m):
    grid = np.arange(-0.05, 1.50, 0.005)
    vals = [ev_from_growth(g, rev0, start_m, target_m) for g in grid]
    for i in range(1, len(grid)):
        lo, hi = vals[i - 1], vals[i]
        if (lo - EV) * (hi - EV) <= 0 and lo != hi:
            return grid[i - 1] + (EV - lo) / (hi - lo) * (grid[i] - grid[i - 1])
    return None


print(f"Price paid (EV): Rs {EV:,.0f} cr | WACC {WACC:.1%} | s2c {S2C}")
print(f"INOX FY20 revenue: Rs {FY20_REV:,.0f} cr | FY27 if the 13% pre-Covid trend had continued: Rs {TREND_FY27:,.0f} cr\n")

for label, c in CASES.items():
    print(label)
    for m in MARGINS:
        g = implied_growth(c["rev0"], c["start_m"], m)
        if g is None:
            print(f"   target margin {m:.0%}: no growth rate in 0-150% reaches this EV")
            continue
        rev5 = c["rev0"] * (1 + g) ** 5
        print(f"   target margin {m:.0%}: implied 5y CAGR {g:.1%} -> year-5 revenue Rs {rev5:,.0f} cr "
              f"({rev5 / FY20_REV:.1f}x FY20, {rev5 / TREND_FY27:.1f}x the old-trend FY27)")
    print()