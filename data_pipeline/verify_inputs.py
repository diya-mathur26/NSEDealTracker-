
"""
NSEDealTracker — Financial Input Verification Engine

Purpose:
    Audit all flagship deal inputs before they enter valuation models.

Checks:
    1. Required columns and missing values
    2. Numeric validity
    3. Date consistency
    4. Negative and zero financial values
    5. EBITDA / EBIT consistency
    6. Net debt availability
    7. Deal-specific reconciliation requirements
    8. Point-in-time data limitations

This script does not invent or modify financial inputs.
It generates a separate audit report.
"""

from pathlib import Path
import pandas as pd
import numpy as np


# ============================================================
# 1. PATHS
# ============================================================

HERE = Path(__file__).resolve().parent

PROJECT_ROOT = (
    HERE.parent
    if HERE.name.lower() == "data_pipeline"
    else HERE
)

INPUT_FILE = HERE / "deal_terms.csv"

OUTPUT_DIR = PROJECT_ROOT / "cache"

OUTPUT_FILE = OUTPUT_DIR / "input_verification_report.csv"


# ============================================================
# 2. REQUIRED FIELDS
# ============================================================

REQUIRED_COLUMNS = [
    "deal",
    "acquirer",
    "target",
    "announce_date",
    "close_date",
    "target_fy",
    "target_revenue_cr",
    "target_ebitda_cr",
    "target_net_debt_cr",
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
    "target_ebit_cr",
    "target_pat_cr",
]


# ============================================================
# 3. DEAL-SPECIFIC RULES
# ============================================================

DEAL_RULES = {

    "Sun Pharma-Ranbaxy": {
        "checks": [
            "CY2013 financial period is unaudited.",
            "USD net debt conversion uses an assumed exchange rate.",
            "Headline premium differs from unaffected-price premium.",
        ]
    },

    "HDFC-HDFC Bank": {
        "checks": [
            "Bank valuation requires P/B, DDM or excess-return methods.",
            "Share count requires annual-report verification.",
            "FY22 financial results were published after announcement.",
        ]
    },

    "Zomato-Blinkit": {
        "checks": [
            "Equity value is an implied 100% value.",
            "Net debt is unavailable.",
            "FY22 revenue may not represent acquisition-date run-rate.",
            "Private-target unaffected-price premium is not applicable.",
        ]
    },

    "PVR-INOX": {
        "checks": [
            "Net debt requires verification.",
            "Lease liabilities require separate treatment.",
            "FY22 results were published after announcement.",
            "EBITDA is negative.",
        ]
    },

    "Adani-Ambuja/ACC": {
        "checks": [
            "Net debt requires reconciliation.",
            "ACC minority interest must be included in EV.",
            "Consolidated EBITDA includes ACC.",
        ]
    },

    "LTI-Mindtree": {
        "checks": [
            "EBITDA and EBIT must remain separate metrics.",
            "Net cash and lease treatment require reconciliation.",
        ]
    },
}


# ============================================================
# 4. LOAD DATA
# ============================================================

def load_data():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Input file not found: {INPUT_FILE}"
        )

    df = pd.read_csv(INPUT_FILE)

    if df.empty:
        raise ValueError(
            "deal_terms.csv is empty."
        )

    return df


# ============================================================
# 5. SCHEMA VALIDATION
# ============================================================

def validate_schema(df):

    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            "Missing required columns: "
            + ", ".join(missing_columns)
        )

    if df["deal"].isna().any():
        raise ValueError(
            "One or more deal names are missing."
        )

    if df["deal"].duplicated().any():
        raise ValueError(
            "Duplicate deal names detected."
        )


# ============================================================
# 6. NUMERIC CONVERSION
# ============================================================

def convert_numeric(df):

    out = df.copy()

    for col in NUMERIC_COLUMNS:

        if col not in out.columns:
            out[col] = np.nan

        out[col] = pd.to_numeric(
            out[col],
            errors="coerce"
        )

    return out


# ============================================================
# 7. DATE VALIDATION
# ============================================================

def validate_dates(row, issues):

    deal = row["deal"]

    announce = pd.to_datetime(
        row.get("announce_date"),
        errors="coerce"
    )

    close = pd.to_datetime(
        row.get("close_date"),
        errors="coerce"
    )

    if pd.isna(announce):
        issues.append(
            f"{deal}: announcement date missing or invalid."
        )

    if pd.isna(close):
        issues.append(
            f"{deal}: closing date missing or invalid."
        )

    if (
        pd.notna(announce)
        and pd.notna(close)
        and close < announce
    ):
        issues.append(
            f"{deal}: closing date precedes announcement date."
        )


# ============================================================
# 8. FINANCIAL VALUE VALIDATION
# ============================================================

def validate_financial_values(row, issues, warnings):

    deal = row["deal"]

    # Revenue must be positive when supplied.
    revenue = row["target_revenue_cr"]

    if pd.notna(revenue) and revenue <= 0:
        issues.append(
            f"{deal}: revenue must be positive."
        )

    # EBITDA may legitimately be negative.
    ebitda = row["target_ebitda_cr"]

    if pd.notna(ebitda) and ebitda <= 0:
        warnings.append(
            f"{deal}: EBITDA is non-positive; "
            "EV/EBITDA should not be calculated."
        )

    # Negative net debt represents net cash.
    net_debt = row["target_net_debt_cr"]

    if pd.notna(net_debt) and net_debt < 0:
        warnings.append(
            f"{deal}: negative net debt indicates net cash."
        )

    # Equity value must not be negative.
    equity = row.get("equity_value_cr")

    if pd.notna(equity) and equity < 0:
        issues.append(
            f"{deal}: equity value cannot be negative."
        )

    # Share count must be positive if supplied.
    shares = row["target_shares_cr"]

    if pd.notna(shares) and shares <= 0:
        issues.append(
            f"{deal}: target share count must be positive."
        )

    # Prices must be positive if supplied.
    for col in [
        "acquirer_price_announce",
        "price_paid_per_share",
        "unaffected_price",
    ]:

        value = row[col]

        if pd.notna(value) and value <= 0:
            issues.append(
                f"{deal}: {col} must be positive."
            )


# ============================================================
# 9. EBITDA / EBIT VALIDATION
# ============================================================

def validate_ebitda_ebit(row, warnings):

    deal = row["deal"]

    if (
        pd.notna(row["target_ebitda_cr"])
        and pd.notna(row["target_ebit_cr"])
    ):

        ebitda = row["target_ebitda_cr"]
        ebit = row["target_ebit_cr"]

        if ebitda < ebit:
            warnings.append(
                f"{deal}: EBITDA is lower than EBIT. "
                "Check definitions and source periods."
            )

    if deal == "LTI-Mindtree":

        if pd.isna(row["target_ebitda_cr"]):
            warnings.append(
                "LTI-Mindtree: FY22 EBITDA is missing."
            )

        if pd.isna(row["target_ebit_cr"]):
            warnings.append(
                "LTI-Mindtree: FY22 EBIT is missing."
            )


# ============================================================
# 10. NET DEBT VALIDATION
# ============================================================

def validate_net_debt(row, warnings):

    deal = row["deal"]

    if deal == "HDFC-HDFC Bank":
        return

    if pd.isna(row["target_net_debt_cr"]):

        warnings.append(
            f"{deal}: net debt unavailable; "
            "enterprise value cannot be calculated."
        )


# ============================================================
# 11. SOURCE VALIDATION
# ============================================================

def validate_sources(row, warnings):

    deal = row["deal"]

    source = row.get("sources")

    if pd.isna(source) or not str(source).strip():

        warnings.append(
            f"{deal}: source references are missing."
        )

    notes = row.get("notes")

    if pd.isna(notes) or not str(notes).strip():

        warnings.append(
            f"{deal}: methodology or research notes are missing."
        )


# ============================================================
# 12. DEAL-SPECIFIC WARNINGS
# ============================================================

def deal_specific_checks(deal, warnings):

    rules = DEAL_RULES.get(
        deal,
        {}
    )

    for check in rules.get("checks", []):

        warnings.append(
            f"{deal}: {check}"
        )


# ============================================================
# 13. BUILD AUDIT REPORT
# ============================================================

def build_report(df):

    records = []

    for _, row in df.iterrows():

        issues = []
        warnings = []

        deal = row["deal"]

        validate_dates(
            row,
            issues
        )

        validate_financial_values(
            row,
            issues,
            warnings
        )

        validate_ebitda_ebit(
            row,
            warnings
        )

        validate_net_debt(
            row,
            warnings
        )

        validate_sources(
            row,
            warnings
        )

        deal_specific_checks(
            deal,
            warnings
        )

        if issues:
            status = "FAIL"

        elif warnings:
            status = "REVIEW REQUIRED"

        else:
            status = "PASS"

        records.append({

            "deal": deal,

            "verification_status": status,

            "issue_count": len(issues),

            "warning_count": len(warnings),

            "issues": " | ".join(issues),

            "warnings": " | ".join(warnings),

            "source_available": (
                pd.notna(row.get("sources"))
                and bool(str(row.get("sources")).strip())
            ),

            "revenue_available": pd.notna(
                row["target_revenue_cr"]
            ),

            "ebitda_available": pd.notna(
                row["target_ebitda_cr"]
            ),

            "ebit_available": pd.notna(
                row.get("target_ebit_cr")
            ),

            "net_debt_available": pd.notna(
                row["target_net_debt_cr"]
            ),

            "equity_value_available": pd.notna(
                row.get("equity_value_cr")
            ),

        })

    return pd.DataFrame(records)


# ============================================================
# 14. PRINT SUMMARY
# ============================================================

def print_summary(report):

    print("\n" + "=" * 90)
    print("NSEDealTracker — INPUT VERIFICATION REPORT")
    print("=" * 90)

    print(
        report[
            [
                "deal",
                "verification_status",
                "issue_count",
                "warning_count",
            ]
        ].to_string(index=False)
    )

    print("\n" + "-" * 90)
    print("DETAILED FINDINGS")
    print("-" * 90)

    for _, row in report.iterrows():

        print(f"\n{row['deal']}")

        if row["issues"]:
            print("  ISSUES:")
            for issue in row["issues"].split(" | "):
                print(f"    - {issue}")

        if row["warnings"]:
            print("  WARNINGS:")
            for warning in row["warnings"].split(" | "):
                print(f"    - {warning}")

        if not row["issues"] and not row["warnings"]:
            print("  No validation issues found.")

    print("\n" + "=" * 90)

    print(
        "PASS:",
        (report["verification_status"] == "PASS").sum()
    )

    print(
        "REVIEW REQUIRED:",
        (report["verification_status"] == "REVIEW REQUIRED").sum()
    )

    print(
        "FAIL:",
        (report["verification_status"] == "FAIL").sum()
    )

    print("=" * 90)


# ============================================================
# 15. MAIN
# ============================================================

def main():

    df = load_data()

    validate_schema(df)

    df = convert_numeric(df)

    report = build_report(df)

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    report.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print_summary(report)

    print(
        f"\nAudit report saved to: {OUTPUT_FILE}"
    )


if __name__ == "__main__":
    main()
