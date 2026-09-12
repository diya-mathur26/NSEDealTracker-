import pandas as pd

df = pd.read_csv("../cache/deals_raw_data.csv")

df["ev_ebitda"] = df["enterprise_value"] / df["ebitda"]
df["pe_ratio"] = df["trailing_pe"]
df["pb_ratio"] = df["current_price"] / df["book_value"]

# Split into two valuation approaches
FINANCIAL_SECTORS = ["Financial Services", "NBFC (Distressed)"]

is_financial = df["sector"].isin(FINANCIAL_SECTORS)

# For non-financials: use EV/EBITDA vs sector
nonfin = df[~is_financial].copy()
nonfin["sector_avg_ev_ebitda"] = nonfin.groupby("sector")["ev_ebitda"].transform("mean")
nonfin["ev_ebitda_vs_sector"] = nonfin["ev_ebitda"] - nonfin["sector_avg_ev_ebitda"]

# For financials: use P/B and P/E vs sector instead
fin = df[is_financial].copy()
fin["sector_avg_pb"] = fin.groupby("sector")["pb_ratio"].transform("mean")
fin["pb_vs_sector"] = fin["pb_ratio"] - fin["sector_avg_pb"]

def flag_nonfin(row):
    threshold = abs(row["ev_ebitda"]) * 0.15 if pd.notna(row["ev_ebitda"]) else 0
    if pd.isna(row["ev_ebitda_vs_sector"]):
        return "N/A - missing EBITDA"
    elif row["ev_ebitda_vs_sector"] > threshold:
        return "Priced ABOVE sector (EV/EBITDA)"
    elif row["ev_ebitda_vs_sector"] < -threshold:
        return "Priced BELOW sector (EV/EBITDA)"
    else:
        return "In line with sector (EV/EBITDA)"

def flag_fin(row):
    threshold = abs(row["pb_ratio"]) * 0.15 if pd.notna(row["pb_ratio"]) else 0
    if pd.isna(row["pb_vs_sector"]):
        return "N/A - missing P/B"
    elif row["pb_vs_sector"] > threshold:
        return "Priced ABOVE sector (P/B)"
    elif row["pb_vs_sector"] < -threshold:
        return "Priced BELOW sector (P/B)"
    else:
        return "In line with sector (P/B)"

nonfin["valuation_flag"] = nonfin.apply(flag_nonfin, axis=1)
fin["valuation_flag"] = fin.apply(flag_fin, axis=1)

nonfin_out = nonfin[["deal","ticker","sector","flagship","ev_ebitda","pe_ratio","valuation_flag"]]
fin_out = fin[["deal","ticker","sector","flagship","pb_ratio","pe_ratio","valuation_flag"]]

nonfin_out.to_csv("../cache/valuation_multiples_nonfinancial.csv", index=False)
fin_out.to_csv("../cache/valuation_multiples_financial.csv", index=False)

print("=== NON-FINANCIAL DEALS (EV/EBITDA basis) ===")
print(nonfin_out.sort_values("sector").to_string(index=False))
print("\n=== FINANCIAL DEALS (P/B basis) ===")
print(fin_out.sort_values("sector").to_string(index=False))