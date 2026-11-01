import numpy as np

# Parameters copied from reverse_dcf.py (PVR-INOX entry)
TAX, TG, YEARS, RAMP = 0.2517, 0.05, 10, 5
G_MIN, G_MAX, G_STEP = -0.05, 1.50, 0.005
WACC, S2C = 0.118, 1.5
EV = 6686.0                      # equity paid for INOX (net debt about zero), March 2022

FY20_REV, FY20_MARGIN = 1914.6, 0.10
FY22_REV = 683.9
PRE_COVID_G = 0.13               # INOX growth FY16-FY20
TREND_FY27 = FY20_REV * (1 + PRE_COVID_G) ** 7
FY22_START_MARGINS = (-0.15, -0.25, -0.35)   # FY22 EBIT margin is approximate; shows sensitivity
TARGET_MARGINS = (0.10, 0.14, 0.18)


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


def implied(rev0, start_m, target_m):
    grid = np.arange(G_MIN, G_MAX + 1e-9, G_STEP)
    vals = [ev_from_growth(g, rev0, start_m, target_m) for g in grid]
    for i in range(1, len(grid)):
        lo, hi = vals[i - 1], vals[i]
        if (lo - EV) * (hi - EV) <= 0 and lo != hi:
            return grid[i - 1] + (EV - lo) / (hi - lo) * (grid[i] - grid[i - 1])
    return None


print(f"EV paid Rs {EV:,.0f} cr | WACC {WACC:.1%} | s2c {S2C}")
print(f"FY20 revenue Rs {FY20_REV:,.0f} cr | FY27 at the old 13% trend: Rs {TREND_FY27:,.0f} cr\n")

print("A. FY20 base (matches reverse_dcf.py; clock starts two years before the price date)")
for m in TARGET_MARGINS:
    g = implied(FY20_REV, FY20_MARGIN, m)
    print(f"   target margin {m:.0%}: " + ("no solution" if g is None else f"implied 5y CAGR {g:.1%}"))

print("\nB. FY22 base (time-consistent: clock starts at the price date)")
for s in FY22_START_MARGINS:
    print(f"   FY22 start margin {s:.0%}")
    for m in TARGET_MARGINS:
        g = implied(FY22_REV, s, m)
        if g is None:
            print(f"      target {m:.0%}: no solution")
            continue
        r5 = FY22_REV * (1 + g) ** 5
        print(f"      target {m:.0%}: CAGR {g:.1%} -> FY27 revenue Rs {r5:,.0f} cr "
              f"({r5 / FY20_REV:.1f}x FY20, {r5 / TREND_FY27:.1f}x old-trend FY27)")