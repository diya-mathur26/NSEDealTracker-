import pandas as pd

TAX_RATE = 0.2517
WC_PCT_OF_INCREMENTAL_REVENUE = 0.03
TERMINAL_GROWTH_RATE = 0.05

# Margin trajectory per deal - matches the judged fade discussed earlier,
# not naive historical averages (see chat reasoning: Zomato investment
# phase, Adani integration friction)
MARGIN_FADE = {
    "Zomato-Blinkit":       {"y1": 0.0478, "y5": 0.10},
    "PVR-INOX":             {"y1": 0.32,   "y5": 0.32},
    "Sun Pharma-Ranbaxy":   {"y1": 0.31,   "y5": 0.31},
    "Adani-Ambuja/ACC":     {"y1": 0.1775, "y5": 0.23},
    "LTI-Mindtree":         {"y1": 0.19,   "y5": 0.19},
}

def build_fade_path(y1, y5, years=5):
    step = (y5 - y1) / (years - 1)
    return [round(y1 + step * i, 4) for i in range(years)]

revenue_df = pd.read_csv("../cache/dcf_revenue_projections.csv")
capex_da_df = pd.read_csv("../cache/dcf_capex_da.csv")
wacc_df = pd.read_csv("../cache/final_wacc.csv")

deals = revenue_df["deal"].unique()

all_results = []
for deal in deals:
    print(f"\n{'='*60}")
    print(f"{deal}")
    print(f"{'='*60}")

    deal_revenue = revenue_df[revenue_df["deal"] == deal].sort_values("year")
    revenues = deal_revenue["projected_revenue"].tolist()

    capex_da_row = capex_da_df[capex_da_df["deal"] == deal].iloc[0]
    capex_pct = capex_da_row["capex_pct_revenue"]
    da_pct = capex_da_row["da_pct_revenue"]

    wacc_row = wacc_df[wacc_df["deal"] == deal].iloc[0]
    wacc = wacc_row["wacc"]

    if pd.isna(wacc):
        print(f"  SKIPPED - no WACC available (see methodology_notes.md)")
        continue

    margins = build_fade_path(MARGIN_FADE[deal]["y1"], MARGIN_FADE[deal]["y5"])

    prev_revenue = revenues[0] / (1 + deal_revenue["growth_rate"].iloc[0])  # back out base year revenue

    fcffs = []
    for year_idx, revenue in enumerate(revenues):
        margin = margins[year_idx]
        ebitda = revenue * margin
        da = revenue * da_pct
        ebit = ebitda - da
        nopat = ebit * (1 - TAX_RATE)
        capex = revenue * capex_pct
        delta_wc = (revenue - prev_revenue) * WC_PCT_OF_INCREMENTAL_REVENUE
        fcff = nopat + da - capex - delta_wc

        print(f"  Year {year_idx+1}: Revenue={revenue:,.0f}, Margin={margin:.1%}, "
              f"EBITDA={ebitda:,.0f}, EBIT={ebit:,.0f}, FCFF={fcff:,.0f}")

        fcffs.append(fcff)
        prev_revenue = revenue

    # Discount each year's FCFF back to present value
    pv_fcffs = [fcff / ((1 + wacc) ** (i + 1)) for i, fcff in enumerate(fcffs)]
    sum_pv_fcff = sum(pv_fcffs)

    # Terminal value (Gordon Growth) at end of Year 5, discounted back
    terminal_value = fcffs[-1] * (1 + TERMINAL_GROWTH_RATE) / (wacc - TERMINAL_GROWTH_RATE)
    pv_terminal_value = terminal_value / ((1 + wacc) ** 5)

    enterprise_value = sum_pv_fcff + pv_terminal_value
    tv_pct_of_ev = pv_terminal_value / enterprise_value

    print(f"\n  WACC used: {wacc:.2%}")
    print(f"  Sum of PV(FCFF Yr1-5): {sum_pv_fcff:,.0f}")
    print(f"  Terminal Value (undiscounted): {terminal_value:,.0f}")
    print(f"  PV of Terminal Value: {pv_terminal_value:,.0f}")
    print(f"  >>> ENTERPRISE VALUE: {enterprise_value:,.0f} <<<")
    print(f"  Terminal Value as % of EV: {tv_pct_of_ev:.1%}")
    if tv_pct_of_ev > 0.80:
        print(f"  WARNING: Terminal value >80% of EV - forecast period may be doing little real work")

    all_results.append({
        "deal": deal,
        "wacc": wacc,
        "sum_pv_fcff": sum_pv_fcff,
        "pv_terminal_value": pv_terminal_value,
        "enterprise_value": enterprise_value,
        "tv_pct_of_ev": tv_pct_of_ev,
    })

results_df = pd.DataFrame(all_results)
results_df.to_csv("../cache/dcf_final_valuations.csv", index=False)
print(f"\n\n{'='*60}")
print("SUMMARY - ALL DEALS")
print(f"{'='*60}")
print(results_df.to_string(index=False))