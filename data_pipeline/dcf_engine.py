"""Shared reverse-DCF engine for NSEDealTracker.

Model convention intentionally matches the uploaded reverse_dcf.py:
- 10-year forecast; constant growth in years 1-5, linear fade to terminal growth in years 6-10.
- EBIT margin ramps linearly from start margin to target margin over five years.
- Negative EBIT is not tax-effected in forecast years (no assumed tax benefit).
- Terminal FCFF uses the model's existing positive-tax convention. This asymmetry is
  disclosed rather than silently changed; review it as a modelling choice.
All monetary values are in INR crore unless noted.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Optional
import numpy as np

TAX = 0.2517
TERMINAL_GROWTH = 0.05
YEARS = 10
RAMP_YEARS = 5
G_MIN, G_MAX, G_STEP = -0.05, 1.50, 0.005

@dataclass(frozen=True)
class DealCase:
    name: str
    ev_cr: float
    revenue_cr: float
    start_margin: float
    target_margin: float
    wacc: float
    sales_to_capital: float
    prior_growth: float
    source_note: str = ""

CASES = {
    "Sun Pharma–Ranbaxy": DealCase("Sun Pharma–Ranbaxy", 24073.18256, 10604.2, .03, .18, .1058, 1.5, .074,
        "EV from deal_terms.csv; target revenue FY2013; model assumptions from reverse_dcf.py."),
    "LTI–Mindtree": DealCase("LTI–Mindtree", 51622.10061, 10525.3, .189, .19, .1376, 3.0, .145,
        "EV and FY22 revenue from deal_terms.csv; model assumptions from reverse_dcf.py."),
    "Zomato–Blinkit": DealCase("Zomato–Blinkit", 4855.4, 696.0, -.25, .12, .1518, 3.0, .181,
        "Equity value is used as EV proxy because net debt is unavailable; revenue override and assumptions from reverse_dcf.py."),
    "PVR–INOX (FY22 base)": DealCase("PVR–INOX (FY22 base)", 6685.722, 683.9, -.25, .14, .118, 1.5, .131,
        "Equity paid used as EV (net debt about zero); starts from Covid-hit FY22 revenue with an approximate -25% EBIT margin. Assumptions from pvr_inox_check.py."),
    "PVR–INOX (FY20 base)": DealCase("PVR–INOX (FY20 base)", 6685.722, 1914.6, .12, .14, .118, 1.5, .131,
        "FY20 INOX revenue and margin override; transaction value is an EV proxy. Distinct from FY22-base sensitivity."),
}

class ModelInputError(ValueError):
    pass

def validate_inputs(revenue: float, wacc: float, terminal_growth: float, sales_to_capital: float):
    if not np.isfinite(revenue) or revenue <= 0:
        raise ModelInputError("Starting revenue must be a positive finite number.")
    if not np.isfinite(wacc) or wacc <= terminal_growth:
        raise ModelInputError("WACC must be greater than terminal growth.")
    if not np.isfinite(sales_to_capital) or sales_to_capital <= 0:
        raise ModelInputError("Sales-to-capital must be positive.")

def ev_from_growth(growth: float, revenue: float, start_margin: float, target_margin: float,
                   wacc: float, sales_to_capital: float, tax: float = TAX,
                   terminal_growth: float = TERMINAL_GROWTH) -> float:
    validate_inputs(revenue, wacc, terminal_growth, sales_to_capital)
    if growth <= -1:
        raise ModelInputError("Growth must be greater than -100%.")
    prior_revenue, pv_fcff = revenue, 0.0
    for year in range(1, YEARS + 1):
        g_t = growth if year <= RAMP_YEARS else growth + (terminal_growth-growth)*(year-RAMP_YEARS)/(YEARS-RAMP_YEARS)
        current_revenue = prior_revenue * (1 + g_t)
        margin = start_margin + (target_margin-start_margin)*min(year, RAMP_YEARS)/RAMP_YEARS
        ebit = current_revenue * margin
        nopat = ebit*(1-tax) if ebit > 0 else ebit  # preserves original no-tax-benefit convention
        fcff = nopat - (current_revenue-prior_revenue)/sales_to_capital
        pv_fcff += fcff/(1+wacc)**year
        prior_revenue = current_revenue
    terminal_fcff = prior_revenue*(1+terminal_growth)*target_margin*(1-tax) - prior_revenue*terminal_growth/sales_to_capital
    terminal_value = terminal_fcff/(wacc-terminal_growth)
    return float(pv_fcff + terminal_value/(1+wacc)**YEARS)

def solve_implied_growth(ev_target: float, **kwargs) -> dict:
    grid = np.arange(G_MIN, G_MAX + G_STEP/2, G_STEP)
    values = np.array([ev_from_growth(g, **kwargs) for g in grid])
    for i in range(1, len(grid)):
        lo, hi = values[i-1], values[i]
        if (lo-ev_target)*(hi-ev_target) <= 0 and lo != hi:
            g = grid[i-1] + (ev_target-lo)/(hi-lo)*(grid[i]-grid[i-1])
            return {"status":"solved", "growth":float(g), "min_ev":float(values.min()), "max_ev":float(values.max())}
    if ev_target > values.max():
        return {"status":"above_search_bound", "growth":None, "message":f"No solution within +{G_MAX:.0%} growth bound."}
    return {"status":"below_search_bound", "growth":None, "message":f"Price is supported at or below {G_MIN:.0%} growth bound."}

def sensitivity_grid(case: DealCase, wacc_shifts=(-.02,-.01,0,.01,.02), margin_offsets=(-.04,-.02,0,.02,.04)):
    margins = [case.target_margin+x for x in margin_offsets]
    waccs = [case.wacc+x for x in wacc_shifts]
    out = []
    for w in waccs:
        row=[]
        for m in margins:
            result=solve_implied_growth(case.ev_cr, revenue=case.revenue_cr, start_margin=case.start_margin,
                target_margin=m, wacc=w, sales_to_capital=case.sales_to_capital)
            row.append(np.nan if result["growth"] is None else result["growth"]*100)
        out.append(row)
    return waccs, margins, np.array(out)
