import pandas as pd

df = pd.read_csv("../cache/deal_premium_raw.csv")

df["premium_pct"] = ((df["price_at_announcement"] - df["undisturbed_price_10d_prior"])
                      / df["undisturbed_price_10d_prior"]) * 100

def flag_premium(row):
    if pd.isna(row["premium_pct"]):
        return "N/A - data gap"
    elif "NCLT" in str(row["deal_type"]) or "resolution" in str(row["deal_type"]).lower():
        return "N/A - distressed resolution, premium concept doesn't apply"
    elif row["premium_pct"] > 20:
        return "High premium (>20%)"
    elif row["premium_pct"] < 0:
        return "NEGATIVE premium - target fell on announcement"
    else:
        return "Normal premium range"

df["premium_flag"] = df.apply(flag_premium, axis=1)

output = df[["deal", "ticker", "deal_type", "undisturbed_price_10d_prior",
             "price_at_announcement", "premium_pct", "premium_flag"]]
output.to_csv("../cache/deal_premiums_final.csv", index=False)
print(output.to_string(index=False))