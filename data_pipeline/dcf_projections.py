import pandas as pd

FADE_ASSUMPTIONS = {
    "Zomato-Blinkit":       {"y1_growth": 0.45, "y5_growth": 0.15, "reasoning": "Early-stage hypergrowth, must decelerate toward maturity"},
    "PVR-INOX":             {"y1_growth": 0.10, "y5_growth": 0.07, "reasoning": "Merger-year spike excluded; mature cinema exhibition sector"},
    "Sun Pharma-Ranbaxy":   {"y1_growth": 0.104, "y5_growth": 0.08, "reasoning": "Stable pharma major, minimal fade needed"},
    "Adani-Ambuja/ACC":     {"y1_growth": 0.091, "y5_growth": 0.07, "reasoning": "Mature cement business, infra-tied"},
    "LTI-Mindtree":         {"y1_growth": 0.085, "y5_growth": 0.07, "reasoning": "Stable IT services, industry-typical fade"},
}

historicals = pd.read_csv("../cache/dcf_historicals.csv")

def build_fade_path(y1, y5, years=5):
    """Linearly interpolate growth rate from y1 down/up to y5 across 5 years."""
    step = (y5 - y1) / (years - 1)
    return [round(y1 + step * i, 4) for i in range(years)]

all_projections = []
for _, row in historicals.iterrows():
    deal = row["deal"]
    if deal not in FADE_ASSUMPTIONS:
        continue

    assumption = FADE_ASSUMPTIONS[deal]
    growth_path = build_fade_path(assumption["y1_growth"], assumption["y5_growth"])

    base_revenue = row["latest_revenue"]
    revenues = [base_revenue]
    for g in growth_path:
        revenues.append(revenues[-1] * (1 + g))
    projected_revenues = revenues[1:]  # drop base year, keep 5 projected years

    print(f"\n{deal}:")
    print(f"  Base revenue (latest actual): {base_revenue:,.0f}")
    print(f"  Growth path (Y1-Y5): {[f'{g:.1%}' for g in growth_path]}")
    print(f"  Reasoning: {assumption['reasoning']}")
    for i, rev in enumerate(projected_revenues, 1):
        print(f"    Year {i} projected revenue: {rev:,.0f}")

    for i, (g, rev) in enumerate(zip(growth_path, projected_revenues), 1):
        all_projections.append({
            "deal": deal,
            "year": i,
            "growth_rate": g,
            "projected_revenue": rev,
        })

df = pd.DataFrame(all_projections)
df.to_csv("../cache/dcf_revenue_projections.csv", index=False)
print("\n\nSaved to cache/dcf_revenue_projections.csv")