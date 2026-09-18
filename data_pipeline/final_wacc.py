import pandas as pd

RISK_FREE_RATE = 0.0702
EQUITY_RISK_PREMIUM = 0.065
TAX_RATE = 0.2517

BANK_EXCLUSIONS = ["HDFC-HDFC Bank"]

beta_df = pd.read_csv("../cache/beta_computed.csv")
inputs_df = pd.read_csv("../cache/wacc_inputs_raw.csv")
cod_df = pd.read_csv("../cache/cost_of_debt.csv")

merged = beta_df.merge(inputs_df[["deal", "market_cap"]], on="deal", how="left")
merged = merged.merge(
    cod_df[["deal", "total_debt", "aftertax_cost_of_debt", "data_quality_note"]],
    on="deal", how="left"
)

def compute_wacc(row):
    cost_of_equity = RISK_FREE_RATE + row["beta_computed"] * EQUITY_RISK_PREMIUM

    E = row["market_cap"]
    D = row["total_debt"] if pd.notna(row["total_debt"]) else 0
    V = E + D

    if V == 0:
        return None, cost_of_equity

    equity_weight = E / V
    debt_weight = D / V

    cost_of_debt_at = row["aftertax_cost_of_debt"] if pd.notna(row["aftertax_cost_of_debt"]) else 0

    wacc = (equity_weight * cost_of_equity) + (debt_weight * cost_of_debt_at)
    return wacc, cost_of_equity

results = []
for _, row in merged.iterrows():
    if row["deal"] in BANK_EXCLUSIONS:
        results.append({
            "deal": row["deal"],
            "beta": row["beta_computed"],
            "cost_of_equity": None,
            "market_cap": row["market_cap"],
            "total_debt": row["total_debt"],
            "wacc": None,
            "note": "EXCLUDED from FCFF/WACC framework - bank requires DDM/Excess Return valuation instead. See methodology_notes.md.",
        })
        continue

    wacc, cost_of_equity = compute_wacc(row)
    results.append({
        "deal": row["deal"],
        "beta": row["beta_computed"],
        "cost_of_equity": round(cost_of_equity, 4) if cost_of_equity else None,
        "market_cap": row["market_cap"],
        "total_debt": row["total_debt"],
        "wacc": round(wacc, 4) if wacc else None,
        "note": row["data_quality_note"] if pd.notna(row["data_quality_note"]) else "",
    })

final_df = pd.DataFrame(results)
final_df.to_csv("../cache/final_wacc.csv", index=False)
print(final_df.to_string(index=False))

print("\n--- HDFC Bank ---")
print("Excluded from WACC/DCF - see methodology_notes.md. Requires DDM/Excess Return valuation.")