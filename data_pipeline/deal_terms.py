from pathlib import Path

import numpy as np
import pandas as pd

PATH = Path(__file__).resolve().parent / "deal_terms.csv"

# Money in Rs crore, shares in crore, prices in Rs.
INPUT_COLS = [
    "deal", "acquirer", "target", "consideration",   # consideration: stock / cash / mixed
    "announce_date", "close_date",
    "swap_ratio",                  # acquirer shares per 1 target share (stock deals)
    "acquirer_price_announce",     # acquirer close on announcement date
    "price_paid_per_share",        # enter directly for cash deals
    "target_shares_cr",
    "equity_value_cr",             # enter directly if press-reported (e.g. unlisted target)
    "target_net_debt_cr",
    "unaffected_price",            # target close before announcement; blank if unlisted
    "target_fy",                   # last full fiscal year before announcement
    "target_revenue_cr", "target_ebitda_cr", "target_pat_cr",
    "cash_pct", "stock_pct", "debt_pct",
    "sources", "notes",
]

DEALS = [
    ("Sun Pharma-Ranbaxy", "Sun Pharma", "Ranbaxy", "stock"),
    ("HDFC-HDFC Bank", "HDFC Bank", "HDFC Ltd", "stock"),
    ("Zomato-Blinkit", "Zomato", "Blinkit", "stock"),
    ("PVR-INOX", "PVR", "INOX Leisure", "stock"),
    ("Adani-Ambuja/ACC", "Adani", "Ambuja/ACC", "cash"),
    ("LTI-Mindtree", "LTI", "Mindtree", "stock"),
]

# Fields that must be filled before a deal row counts as done
REQUIRED = ["announce_date", "close_date", "target_net_debt_cr",
            "target_revenue_cr", "target_ebitda_cr", "sources"]


def make_template():
    rows = [{c: None for c in INPUT_COLS} | dict(zip(["deal", "acquirer", "target", "consideration"], d))
            for d in DEALS]
    return pd.DataFrame(rows, columns=INPUT_COLS)


def calc(df):
    df = df.drop(columns=[c for c in df.columns if c.startswith("calc_")])
    text = ["deal", "acquirer", "target", "consideration", "announce_date",
            "close_date", "target_fy", "sources", "notes"]
    for c in INPUT_COLS:
        if c not in text:
            df[c] = pd.to_numeric(df[c], errors="coerce")

    df["calc_price_paid"] = df["price_paid_per_share"].fillna(
        df["swap_ratio"] * df["acquirer_price_announce"])
    df["calc_equity_cr"] = df["equity_value_cr"].fillna(
        df["calc_price_paid"] * df["target_shares_cr"])
    df["calc_ev_cr"] = df["calc_equity_cr"] + df["target_net_debt_cr"]
    df["calc_premium_pct"] = (df["calc_price_paid"] / df["unaffected_price"] - 1) * 100
    df["calc_ev_ebitda"] = np.where(df["target_ebitda_cr"] > 0,
                                    df["calc_ev_cr"] / df["target_ebitda_cr"], np.nan)
    df["calc_ev_revenue"] = np.where(df["target_revenue_cr"] > 0,
                                     df["calc_ev_cr"] / df["target_revenue_cr"], np.nan)
    return df


if PATH.exists():
    terms = pd.read_csv(PATH)
else:
    terms = make_template()
    print("Created a blank template. Fill it in and run again.")

terms = calc(terms)
terms.to_csv(PATH, index=False)

print("\nMissing required fields per deal:")
for _, r in terms.iterrows():
    missing = [c for c in REQUIRED if pd.isna(r[c])]
    print(f"  {r['deal']}: {'complete' if not missing else ', '.join(missing)}")

show = ["deal", "calc_price_paid", "calc_equity_cr", "calc_ev_cr",
        "calc_premium_pct", "calc_ev_ebitda", "calc_ev_revenue"]
print("\n", terms[show].round(1).to_string(index=False))