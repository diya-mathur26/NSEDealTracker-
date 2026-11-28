
"""
NSEDealTracker — Verified Deal Input Builder

Purpose:
    Maintain the six flagship deal input records.

Rules:
    1. Unknown financial values remain None.
    2. Never label EBIT as EBITDA.
    3. Preserve source notes and research caveats.
    4. Back up the original CSV before updating.
    5. Never overwrite calculated output files.

All monetary values are INR crore unless otherwise stated.
"""

from pathlib import Path
import shutil
from datetime import datetime

import pandas as pd


# ============================================================
# 1. PATHS
# ============================================================

HERE = Path(__file__).resolve().parent

INPUT_FILE = HERE / "deal_terms.csv"

PROJECT_ROOT = HERE.parent

BACKUP_DIR = PROJECT_ROOT / "_backup_before_rebuild"


# ============================================================
# 2. FLAGSHIP DEAL INPUTS
# ============================================================

# None means unavailable or not sufficiently verified.
# It does NOT mean zero.

DEALS = {

    "Sun Pharma-Ranbaxy": {
        "announce_date": "2014-04-06",
        "close_date": "2015-03-24",

        "swap_ratio": 0.8,
        "acquirer_price_announce": 571.90,
        "unaffected_price": 459.55,

        "target_shares_cr": 42.378,

        "target_net_debt_cr": 4684.4,

        "target_fy": "CY2013",
        "target_revenue_cr": 10604.2,
        "target_ebitda_cr": 824.0,
        "target_ebit_cr": None,
        "target_pat_cr": -1011.6,

        "cash_pct": 0,
        "stock_pct": 100,
        "debt_pct": 0,

        "sources": (
            "Sun Pharma press release 6 Apr 2014; "
            "Business Standard 9 Apr 2014; "
            "Ranbaxy Q4 CY2013 presentation; "
            "Sun BSE filing 24 Mar 2015"
        ),

        "notes": (
            "CY2013 unaudited 12-month financial period. "
            "Net debt converted using assumed INR 61.8/USD. "
            "Headline premium of approximately 18% used a "
            "different reference-price methodology. "
            "Premium versus 4 Apr close is approximately -0.4%."
        ),
    },


    "HDFC-HDFC Bank": {
        "announce_date": "2022-04-04",
        "close_date": "2023-07-01",

        "swap_ratio": 1.68,
        "acquirer_price_announce": 1506.30,
        "unaffected_price": 2450.95,

        "target_shares_cr": 181.0,

        "target_net_debt_cr": None,

        "target_fy": "FY22",
        "target_revenue_cr": None,
        "target_ebitda_cr": None,
        "target_ebit_cr": None,
        "target_pat_cr": 13742.0,

        "cash_pct": 0,
        "stock_pct": 100,
        "debt_pct": 0,

        "sources": (
            "HDFC press releases 4 Apr and 2 May 2022; "
            "IIFL 4 Apr 2022; secondary share-count reference"
        ),

        "notes": (
            "Financial institution. Use price-to-book, "
            "dividend discount or excess-return valuation, "
            "not EV/EBITDA. Share count is approximate and "
            "requires annual-report verification. FY22 results "
            "were published after the announcement date."
        ),
    },


    "Zomato-Blinkit": {
        "announce_date": "2022-06-24",
        "close_date": "2022-08-10",

        "swap_ratio": None,
        "acquirer_price_announce": 70.35,
        "price_paid_per_share": None,

        "target_shares_cr": None,

        "equity_value_cr": 4855.4,

        "target_net_debt_cr": None,

        "target_fy": "FY22",
        "target_revenue_cr": 236.3,
        "target_ebitda_cr": None,
        "target_ebit_cr": None,
        "target_pat_cr": None,

        "cash_pct": 0,
        "stock_pct": 100,
        "debt_pct": 0,

        "sources": (
            "Zomato board filing 24 Jun 2022; "
            "IIFL and Moneycontrol 25-27 Jun 2022"
        ),

        "notes": (
            "INR 4,447.5 crore consideration was for the "
            "91.6% stake not already owned. Implied 100% "
            "equity value is approximately INR 4,855.4 crore. "
            "Private target: unaffected market price premium "
            "is not applicable. Net debt and EBITDA remain "
            "unverified. FY22 revenue is a historical base, "
            "not necessarily representative of acquisition-date "
            "run-rate."
        ),
    },


    "PVR-INOX": {
        "announce_date": "2022-03-27",
        "close_date": "2023-02-06",

        "swap_ratio": 0.30,
        "acquirer_price_announce": 1826.70,
        "unaffected_price": 469.70,

        "target_shares_cr": 12.2,

        "target_net_debt_cr": None,

        "target_fy": "FY22",
        "target_revenue_cr": 683.9,
        "target_ebitda_cr": -87.0,
        "target_ebit_cr": None,
        "target_pat_cr": -239.4,

        "cash_pct": 0,
        "stock_pct": 100,
        "debt_pct": 0,

        "sources": (
            "Sharekhan sector update 28 Mar 2022; "
            "Business Today 28 Mar 2022; "
            "INOX FY22 results release and Board's Report"
        ),

        "notes": (
            "FY22 financial results were published after "
            "the announcement date. EBITDA is negative and "
            "reported before Ind AS 116. Net debt excluding "
            "lease liabilities has not yet been independently "
            "reconciled. Transaction prices require exchange "
            "price verification."
        ),
    },


    "Adani-Ambuja/ACC": {
        "announce_date": "2022-05-15",
        "close_date": "2022-09-16",

        "swap_ratio": None,
        "acquirer_price_announce": None,
        "price_paid_per_share": 385.0,

        "target_shares_cr": 198.57,
        "equity_value_cr": None,

        "target_net_debt_cr": None,

        "unaffected_price": 358.80,

        "target_fy": "CY2021",
        "target_revenue_cr": 28548.0,
        "target_ebitda_cr": 6210.0,
        "target_ebit_cr": None,
        "target_pat_cr": 2780.0,

        "cash_pct": 100,
        "stock_pct": 0,
        "debt_pct": 0,

        "sources": (
            "Business Standard and Telegraph 15-16 May 2022; "
            "Ambuja CY2021 results release"
        ),

        "notes": (
            "Cash acquisition. Ambuja owns approximately "
            "50.05% of ACC. Consolidated EBITDA includes "
            "100% of ACC, so enterprise value must include "
            "the appropriate ACC minority-interest adjustment. "
            "Net debt and minority interest remain unreconciled. "
            "The transaction was reported before the formal "
            "15 May announcement."
        ),
    },


    "LTI-Mindtree": {
        "announce_date": "2022-05-06",
        "close_date": "2022-11-14",

        "swap_ratio": 0.73,
        "acquirer_price_announce": 4593.10,
        "unaffected_price": 3374.65,

        "target_shares_cr": 16.47,

        "target_net_debt_cr": -3601.2,

        "target_fy": "FY22",
        "target_revenue_cr": 10525.3,

        # FY22 EBITDA and EBIT are separate metrics.
        "target_ebitda_cr": 2195.6,
        "target_ebit_cr": 1953.6,

        "target_pat_cr": 1652.9,

        "cash_pct": 0,
        "stock_pct": 100,
        "debt_pct": 0,

        "sources": (
            "LTI/Mindtree joint press release 6 May 2022; "
            "Mindtree FY22 Q4 earnings release and presentation; "
            "Business Standard and Business Today 6-9 May 2022"
        ),

        "notes": (
            "FY22 EBITDA is INR 2,195.6 crore and EBIT is "
            "INR 1,953.6 crore. EBITDA margin is approximately "
            "20.9%. Net debt is negative, indicating net cash. "
            "Lease treatment and net-cash reconciliation "
            "must still be verified."
        ),
    },

}


# ============================================================
# 3. LOAD SOURCE FILE
# ============================================================

def load_source():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Could not find source file: {INPUT_FILE}"
        )

    df = pd.read_csv(INPUT_FILE)

    if "deal" not in df.columns:
        raise ValueError(
            "deal_terms.csv must contain a 'deal' column."
        )

    if df["deal"].duplicated().any():
        raise ValueError(
            "Duplicate deal names exist in deal_terms.csv."
        )

    return df


# ============================================================
# 4. BACKUP SOURCE FILE
# ============================================================

def backup_source():

    BACKUP_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    backup_file = (
        BACKUP_DIR
        / f"deal_terms_before_fill_{timestamp}.csv"
    )

    shutil.copy2(
        INPUT_FILE,
        backup_file
    )

    print(f"Backup created: {backup_file}")


# ============================================================
# 5. UPDATE DEAL INPUTS
# ============================================================

def update_deals(df):

    df = df.copy()

    # Remove stale calculated columns.
    calculated_columns = [
        col for col in df.columns
        if col.startswith("calc_")
    ]

    if calculated_columns:
        df = df.drop(
            columns=calculated_columns
        )

    updated = []

    for deal, values in DEALS.items():

        matches = df.index[
            df["deal"].astype(str).str.strip() == deal
        ]

        if len(matches) == 0:
            print(
                f"WARNING: Deal not found, skipped: {deal}"
            )
            continue

        if len(matches) > 1:
            raise ValueError(
                f"Multiple rows found for {deal}"
            )

        index = matches[0]

        for column, value in values.items():

            if column not in df.columns:
                df[column] = pd.NA

            df.at[index, column] = value

        updated.append(deal)

        print(f"Updated: {deal}")

    return df, updated


# ============================================================
# 6. SAVE SOURCE FILE
# ============================================================

def save_source(df):

    df.to_csv(
        INPUT_FILE,
        index=False
    )

    print(
        f"\nUpdated source file: {INPUT_FILE}"
    )


# ============================================================
# 7. MAIN
# ============================================================

def main():

    print("=" * 75)
    print("NSEDealTracker — DEAL INPUT REBUILD")
    print("=" * 75)

    df = load_source()

    backup_source()

    updated_df, updated = update_deals(df)

    save_source(updated_df)

    print("\nUpdated deals:", len(updated))

    print("\nFinancial input notes:")
    print("- LTI-Mindtree FY22 EBITDA: INR 2,195.6 crore")
    print("- LTI-Mindtree FY22 EBIT: INR 1,953.6 crore")
    print("- PVR net debt: unavailable")
    print("- Zomato-Blinkit net debt: unavailable")
    print("- Adani net debt and ACC minority interest: unresolved")
    print("- HDFC: use bank-appropriate valuation methods")

    print("\nNext calculation:")
    print("python data_pipeline/deal_terms.py")

    print("=" * 75)


if __name__ == "__main__":
    main()
