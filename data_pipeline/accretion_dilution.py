import pandas as pd

# Sourced from contemporaneous press coverage / annual reports - see chat
# reasoning for each figure's source and any data-quality caveats
AD_DATA = {
    "Sun Pharma-Ranbaxy": {
        "pre_deal_net_profit": 3141.47,       # crore, FY2013-14, Business Standard
        "pre_deal_shares_mn": 2071.2,          # implied from Rs 207.12cr equity capital, Re1 face value
        "post_deal_net_profit": 4540.60,       # crore, FY2014-15, Business Standard
        "post_deal_shares_mn": 2406.2,         # confirmed in Sun Pharma FY15 Annual Report
        "management_claim": "Expected cash EPS accretive within 12 months of closure",
        "note": "Clean, well-sourced figures from press + annual report",
    },
    "HDFC-HDFC Bank": {
        "pre_deal_eps": 68.6,                  # FY22 trailing EPS, pre-merger standalone
        "pre_deal_year": "FY22",
        "post_deal_net_profit": None,          # need pro-forma combined shares to complete - TODO
        "management_claim": "TODO - source from merger announcement",
        "note": "Pre-deal EPS sourced. Post-deal pro-forma EPS needs combined share count - incomplete",
    },
    "PVR-INOX": {
        "pre_deal_eps": -80.1,                 # FY22 trailing EPS, NEGATIVE due to COVID losses
        "pre_deal_year": "FY22",
        "post_deal_net_profit": None,          # TODO
        "management_claim": "TODO",
        "note": "CAUTION: pre-deal EPS is NEGATIVE (COVID-era losses) - standard %-change "
                "A/D math breaks down with a negative base. Report absolute EPS swing instead "
                "of percentage when this is completed.",
    },
}

rows = []
for deal, data in AD_DATA.items():
    print(f"\n{deal}:")
    for k, v in data.items():
        print(f"  {k}: {v}")

    if "pre_deal_net_profit" in data and "pre_deal_shares_mn" in data:
        pre_eps = data["pre_deal_net_profit"] / data["pre_deal_shares_mn"] * 10  # crore/mn -> per share in Rs
        rows.append({"deal": deal, "pre_deal_eps": round(pre_eps, 2), "status": "calculated"})
    elif "pre_deal_eps" in data:
        rows.append({"deal": deal, "pre_deal_eps": data["pre_deal_eps"], "status": "sourced directly"})

    if "post_deal_net_profit" in data and data.get("post_deal_net_profit") and "post_deal_shares_mn" in data:
        post_eps = data["post_deal_net_profit"] / data["post_deal_shares_mn"] * 10
        pct_change = (post_eps - pre_eps) / abs(pre_eps) * 100 if pre_eps else None
        print(f"  Pre-deal EPS: Rs {pre_eps:.2f}")
        print(f"  Post-deal EPS: Rs {post_eps:.2f}")
        print(f"  Accretion/(Dilution): {pct_change:.1f}%" if pct_change else "")

df = pd.DataFrame(rows)
df.to_csv("../cache/accretion_dilution_progress.csv", index=False)
print("\n\nSaved progress to cache/accretion_dilution_progress.csv")
print(df.to_string(index=False))