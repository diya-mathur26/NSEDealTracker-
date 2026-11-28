
"""
NSEDealTracker — Deal Terms and Valuation Calculations

Purpose:
    Calculate transaction prices, equity values, enterprise values,
    premiums and valuation multiples with explicit data-quality controls.

Units:
    Monetary values: INR crore
    Shares: crore shares
    Per-share prices: INR

Rules:
    - Missing net debt is never assumed to be zero.
    - Negative net debt represents net cash.
    - Financial institutions are excluded from EV-based multiples.
    - Non-positive EBITDA cannot produce EV/EBITDA.
    - Adani EV remains provisional until ACC minority interest
      and net debt are reconciled.
    - Source CSV is never overwritten by calculated outputs.
"""

from pathlib import Path

import numpy as np
import pandas as pd


# ============================================================
# 1. PROJECT PATHS
# ============================================================

HERE = Path(__file__).resolve().parent
PROJECT_ROOT = HERE.parent if HERE.name.lower() == "data_pipeline" else HERE

INPUT_FILE = HERE / "deal_terms.csv"
OUTPUT_DIR = PROJECT_ROOT / "cache"
OUTPUT_FILE = OUTPUT_DIR / "deal_terms_calculated.csv"


# ============================================================
# 2. DEAL CLASSIFICATION
# ============================================================

FINANCIAL_INSTITUTIONS = {
    "HDFC-HDFC Bank",
}

SPECIAL_RECONCILIATION = {
    "Adani-Ambuja/ACC": (
        "EV is provisional: consolidated EBITDA includes ACC, "
        "but the corresponding ACC minority-interest adjustment "
        "has not been reconciled."
    ),
}

REQUIRED_COLUMNS = [
    "deal",
    "acquirer",
    "target",
    "consideration",
    "announce_date",
    "close_date",
    "swap_ratio",
    "acquirer_price_announce",
    "price_paid_per_share",
    "target_shares_cr",
    "equity_value_cr",
    "target_net_debt_cr",
    "unaffected_price",
    "target_fy",
    "target_revenue_cr",
    "target_ebitda_cr",
    "target_pat_cr",
    "cash_pct",
    "stock_pct",
    "debt_pct",
    "sources",
    "notes",
]

NUMERIC_COLUMNS = [
    "swap_ratio",
    "acquirer_price_announce",
    "price_paid_per_share",
    "target_shares_cr",
    "equity_value_cr",
    "target_net_debt_cr",
    "unaffected_price",
    "target_revenue_cr",
    "target_ebitda_cr",
    "target_pat_cr",
    "cash_pct",
    "stock_pct",
    "debt_pct",
]


# ============================================================
# 3. INPUT VALIDATION
# ============================================================

def validate_input(df: pd.DataFrame) -> None:
    missing = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            "deal_terms.csv is missing required columns: "
            + ", ".join(missing)
        )

    if df.empty:
        raise ValueError("deal_terms.csv contains no deal records.")

    if df["deal"].isna().any():
        raise ValueError("Deal names cannot be blank.")

    if df["deal"].duplicated().any():
        duplicates = df.loc[
            df["deal"].duplicated(keep=False), "deal"
        ].tolist()

        raise ValueError(
            f"Duplicate deal names found: {duplicates}"
        )


def convert_numeric_columns(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()

    for col in NUMERIC_COLUMNS:
        out[col] = pd.to_numeric(
            out[col],
            errors="coerce"
        )

    return out


# ============================================================
# 4. TRANSACTION PRICE
# ============================================================

def calculate_transaction_price(df: pd.DataFrame) -> pd.DataFrame:
    """
    Priority:
        1. Direct transaction price.
        2. Stock swap ratio multiplied by acquirer announcement price.

    Missing inputs remain missing.
    """

    out = df.copy()

    implied_stock_price = (
        out["swap_ratio"]
        * out["acquirer_price_announce"]
    )

    out["calc_price_paid"] = (
        out["price_paid_per_share"]
        .combine_first(implied_stock_price)
    )

    return out


# ============================================================
# 5. EQUITY VALUE
# ============================================================

def calculate_equity_value(df: pd.DataFrame) -> pd.DataFrame:
    """
    Priority:
        1. Directly supplied transaction equity value.
        2. Transaction price multiplied by target shares.
    """

    out = df.copy()

    derived_equity = (
        out["calc_price_paid"]
        * out["target_shares_cr"]
    )

    out["calc_equity_cr"] = (
        out["equity_value_cr"]
        .combine_first(derived_equity)
    )

    return out


# ============================================================
# 6. ENTERPRISE VALUE
# ============================================================

def calculate_enterprise_value(df: pd.DataFrame) -> pd.DataFrame:
    """
    EV = Equity Value + Net Debt

    Positive net debt = debt exceeds cash.
    Negative net debt = cash exceeds debt.

    Missing net debt is not treated as zero.
    """

    out = df.copy()

    out["calc_ev_cr"] = (
        out["calc_equity_cr"]
        + out["target_net_debt_cr"]
    )

    bank_mask = out["deal"].isin(
        FINANCIAL_INSTITUTIONS
    )

    out.loc[bank_mask, "calc_ev_cr"] = np.nan

    def ev_basis(row):

        deal = row["deal"]

        if deal in FINANCIAL_INSTITUTIONS:
            return "Not applicable: financial institution"

        if pd.isna(row["calc_equity_cr"]):
            return "Not calculable: equity value unavailable"

        if pd.isna(row["target_net_debt_cr"]):
            return "Equity value only: net debt unavailable"

        if deal in SPECIAL_RECONCILIATION:
            return "Provisional EV: minority interest unresolved"

        return "EV calculated: net debt supplied"

    out["calc_ev_basis"] = out.apply(
        ev_basis,
        axis=1
    )

    return out


# ============================================================
# 7. TRANSACTION PREMIUM
# ============================================================

def calculate_premium(df: pd.DataFrame) -> pd.DataFrame:
    """
    Premium = (Transaction Price / Unaffected Price - 1) × 100
    """

    out = df.copy()

    valid = (
        out["calc_price_paid"].notna()
        & out["unaffected_price"].notna()
        & (out["unaffected_price"] > 0)
    )

    out["calc_premium_pct"] = np.nan

    out.loc[valid, "calc_premium_pct"] = (
        (
            out.loc[valid, "calc_price_paid"]
            / out.loc[valid, "unaffected_price"]
        ) - 1
    ) * 100

    return out


# ============================================================
# 8. VALUATION MULTIPLES
# ============================================================

def calculate_multiples(df: pd.DataFrame) -> pd.DataFrame:
    """
    EV/EBITDA and EV/Revenue.

    Only calculated when:
        - EV is available.
        - Denominator is positive.
        - Deal is not a financial institution.
        - Deal does not have unresolved EV reconciliation.
    """

    out = df.copy()

    excluded = (
        out["deal"].isin(FINANCIAL_INSTITUTIONS)
        | out["deal"].isin(SPECIAL_RECONCILIATION)
    )

    valid_ebitda = (
        out["calc_ev_cr"].notna()
        & out["target_ebitda_cr"].notna()
        & (out["target_ebitda_cr"] > 0)
        & ~excluded
    )

    valid_revenue = (
        out["calc_ev_cr"].notna()
        & out["target_revenue_cr"].notna()
        & (out["target_revenue_cr"] > 0)
        & ~excluded
    )

    out["calc_ev_ebitda"] = np.nan
    out["calc_ev_revenue"] = np.nan

    out.loc[valid_ebitda, "calc_ev_ebitda"] = (
        out.loc[valid_ebitda, "calc_ev_cr"]
        / out.loc[valid_ebitda, "target_ebitda_cr"]
    )

    out.loc[valid_revenue, "calc_ev_revenue"] = (
        out.loc[valid_revenue, "calc_ev_cr"]
        / out.loc[valid_revenue, "target_revenue_cr"]
    )

    return out


# ============================================================
# 9. DATA QUALITY STATUS
# ============================================================

def assign_data_status(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()

    statuses = []

    for _, row in out.iterrows():

        deal = row["deal"]

        if deal in FINANCIAL_INSTITUTIONS:

            status = (
                "Bank: EV multiples not applicable. "
                "Use P/B, DDM or excess-return valuation."
            )

        elif deal in SPECIAL_RECONCILIATION:

            status = (
                "Provisional: "
                + SPECIAL_RECONCILIATION[deal]
            )

        elif pd.isna(row["calc_equity_cr"]):

            status = (
                "Incomplete: transaction equity value unavailable."
            )

        elif pd.isna(row["target_net_debt_cr"]):

            status = (
                "Incomplete: equity value available, "
                "but net debt is unavailable."
            )

        elif (
            pd.notna(row["target_ebitda_cr"])
            and row["target_ebitda_cr"] <= 0
        ):

            status = (
                "EV available; EV/EBITDA is not meaningful "
                "because EBITDA is non-positive."
            )

        elif (
            deal == "LTI-Mindtree"
            and pd.isna(row["target_ebitda_cr"])
        ):

            status = (
                "EV available; EBITDA requires verification."
            )

        else:

            status = (
                "Calculable. Original source verification "
                "is still required."
            )

        statuses.append(status)

    out["calc_data_status"] = statuses

    return out


# ============================================================
# 10. MAIN CALCULATION PIPELINE
# ============================================================

def calculate(df: pd.DataFrame) -> pd.DataFrame:
    validate_input(df)

    out = convert_numeric_columns(df)

    # Remove stale calculation columns.
    out = out.drop(
        columns=[
            col for col in out.columns
            if col.startswith("calc_")
        ],
        errors="ignore",
    )

    out = calculate_transaction_price(out)
    out = calculate_equity_value(out)
    out = calculate_enterprise_value(out)
    out = calculate_premium(out)
    out = calculate_multiples(out)
    out = assign_data_status(out)

    return out


# ============================================================
# 11. LOAD AND SAVE
# ============================================================

def load_deal_terms() -> pd.DataFrame:

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Source file not found: {INPUT_FILE}"
        )

    raw = pd.read_csv(INPUT_FILE)

    return calculate(raw)


def save_calculated_results(
    calculated: pd.DataFrame
) -> None:

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    calculated.to_csv(
        OUTPUT_FILE,
        index=False
    )


# ============================================================
# 12. REPORT
# ============================================================

def print_report(df: pd.DataFrame) -> None:

    print("\n" + "=" * 100)
    print("NSEDealTracker — DEAL VALUATION REPORT")
    print("=" * 100)

    display_cols = [
        "deal",
        "calc_price_paid",
        "calc_equity_cr",
        "target_net_debt_cr",
        "calc_ev_cr",
        "calc_ev_basis",
    ]

    print(
        df[display_cols].round(2).to_string(index=False)
    )

    print("\n" + "-" * 100)
    print("VALUATION MULTIPLES")
    print("-" * 100)

    multiple_cols = [
        "deal",
        "calc_premium_pct",
        "target_ebitda_cr",
        "calc_ev_ebitda",
        "calc_ev_revenue",
    ]

    print(
        df[multiple_cols].round(2).to_string(index=False)
    )

    print("\n" + "-" * 100)
    print("DATA QUALITY STATUS")
    print("-" * 100)

    for _, row in df.iterrows():
        print(f"\n{row['deal']}")
        print(f"  {row['calc_data_status']}")

    print("\n" + "=" * 100)
    print(f"Source: {INPUT_FILE}")
    print(f"Calculated output: {OUTPUT_FILE}")
    print("Original source CSV was not modified.")
    print("=" * 100)


# ============================================================
# 13. EXECUTION
# ============================================================

def main():

    calculated = load_deal_terms()

    save_calculated_results(calculated)

    print_report(calculated)


if __name__ == "__main__":
    main()
