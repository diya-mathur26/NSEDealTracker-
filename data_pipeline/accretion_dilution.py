import pandas as pd

def compute_eps(net_profit_crore, shares_mn):
    """EPS in Rs, given net profit in crore and shares outstanding in millions."""
    return (net_profit_crore * 10) / shares_mn  # crore->rupees / mn shares = *1e7/1e6 = *10

# Sourced from contemporaneous press coverage / annual reports - see chat
# reasoning for each figure's source and any data-quality caveats
AD_DATA = {
    "Sun Pharma-Ranbaxy": {
        "pre_deal_net_profit": 3141.47,
        "pre_deal_shares_mn": 2071.2,
        "post_deal_net_profit": 4540.60,
        "post_deal_shares_mn": 2406.2,
        "management_claim": "Expected cash EPS accretive within 12 months of closure",
        "note": "Clean, well-sourced figures from press + annual report",
    },
    "HDFC-HDFC Bank": {
        "pre_deal_eps_direct": 68.6,           # FY22 trailing EPS, pre-merger standalone
        "post_deal_net_profit": 60348,          # crore, FY23 pro-forma, Business Standard
        "post_deal_shares_mn": 7530,             # confirmed combined shares outstanding
        "management_claim": "TODO - source from merger announcement",
        "note": "Pre-deal EPS sourced directly, post-deal computed from pro-forma net profit/shares",
    },
    "PVR-INOX": {
        "pre_deal_eps_direct": -80.1,           # FY22 trailing EPS, PVR standalone, COVID-era losses
        "post_deal_eps_direct": -3.26,          # FY24 loss per share, first full year as merged PVR INOX
        "management_claim": "Guided EBITDA synergy benefit of Rs 225cr over 12-24 months",
        "note": "Both years show a NET LOSS. Per-share loss narrowed sharply due to combined "
                "share-count effects (INOX shareholders received PVR shares via 3:10 swap), "
                "not necessarily full operational turnaround. Report absolute EPS change, "
                "not percentage - negative-to-negative % change is not meaningful.",
    },
}

results = []
for deal, data in AD_DATA.items():
    print(f"\n{deal}:")
    for k, v in data.items():
        print(f"  {k}: {v}")

    # Get pre-deal EPS, either directly given or computed from net profit/shares
    if "pre_deal_eps_direct" in data:
        pre_eps = data["pre_deal_eps_direct"]
    elif "pre_deal_net_profit" in data and "pre_deal_shares_mn" in data:
        pre_eps = compute_eps(data["pre_deal_net_profit"], data["pre_deal_shares_mn"])
    else:
        pre_eps = None

    # Get post-deal EPS, same logic
    if "post_deal_eps_direct" in data:
        post_eps = data["post_deal_eps_direct"]
    elif data.get("post_deal_net_profit") and data.get("post_deal_shares_mn"):
        post_eps = compute_eps(data["post_deal_net_profit"], data["post_deal_shares_mn"])
    else:
        post_eps = None

    if pre_eps is not None and post_eps is not None:
        eps_change = post_eps - pre_eps
        if pre_eps < 0:
            print(f"  Pre-deal EPS: Rs {pre_eps:.2f}  (NEGATIVE BASE)")
            print(f"  Post-deal EPS: Rs {post_eps:.2f}")
            print(f"  Absolute EPS change: Rs {eps_change:+.2f}  (percentage not meaningful vs negative base)")
            pct_change = None
        else:
            pct_change = (eps_change / pre_eps) * 100
            print(f"  Pre-deal EPS: Rs {pre_eps:.2f}")
            print(f"  Post-deal EPS: Rs {post_eps:.2f}")
            print(f"  Accretion/(Dilution): {pct_change:+.1f}%")

        results.append({
            "deal": deal, "pre_deal_eps": round(pre_eps, 2), "post_deal_eps": round(post_eps, 2),
            "eps_change": round(eps_change, 2),
            "pct_change": round(pct_change, 1) if pct_change is not None else None,
            "status": "complete",
        })
    else:
        print(f"  INCOMPLETE - missing post-deal data")
        results.append({
            "deal": deal, "pre_deal_eps": round(pre_eps, 2) if pre_eps is not None else None,
            "post_deal_eps": None, "eps_change": None, "pct_change": None,
            "status": "incomplete - needs post-deal data",
        })

df = pd.DataFrame(results)
df.to_csv("../cache/accretion_dilution_progress.csv", index=False)
print("\n\nSaved progress to cache/accretion_dilution_progress.csv")
print(df.to_string(index=False))