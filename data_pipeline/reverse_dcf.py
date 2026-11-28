
"""
NSEDealTracker — Reverse DCF Engine

Original methodology preserved:
    Forecast horizon       : 10 years
    Tax rate               : 25.17%
    Terminal growth        : 5%
    Revenue growth         : Constant for years 1–5
    Revenue growth fade    : Years 6–10
    EBIT margin ramp       : Years 1–5
    FCFF                   : NOPAT - incremental revenue / sales-to-capital

Corrections:
    - Derives transaction equity value when missing.
    - Calculates EV using equity value + net debt.
    - Does not silently assume missing net debt is zero.
    - Keeps Zomato EV proxy explicitly provisional.
    - Blocks PVR until historical EV is reconciled.
    - Separates calculation status from research verification status.
"""

from pathlib import Path

import numpy as np
import pandas as pd


# ============================================================
# 1. PATHS
# ============================================================

HERE = Path(__file__).resolve().parent
PROJECT_ROOT = HERE.parent if HERE.name.lower() == "data_pipeline" else HERE

INPUT_FILE = HERE / "deal_terms.csv"
OUTPUT_DIR = PROJECT_ROOT / "cache"
OUTPUT_FILE = OUTPUT_DIR / "reverse_dcf.csv"


# ============================================================
# 2. MODEL CONSTANTS
# ============================================================

TAX_RATE = 0.2517
TERMINAL_GROWTH = 0.05
FORECAST_YEARS = 10
GROWTH_FADE_START = 5

MIN_GROWTH = -0.05
MAX_GROWTH = 1.50

MAX_ITERATIONS = 500
VALUE_TOLERANCE = 0.01
GROWTH_TOLERANCE = 1e-8


# ============================================================
# 3. ORIGINAL DEAL ASSUMPTIONS
# ============================================================

DEAL_ASSUMPTIONS = {

    "Sun Pharma-Ranbaxy": {
        "revenue_override": None,
        "starting_ebit_margin": 0.03,
        "target_margins": [0.14, 0.18, 0.22],
        "sales_to_capital": 1.5,
        "wacc": 0.1058,
        "valuation_method": "Calculated transaction EV",
    },

    "LTI-Mindtree": {
        "revenue_override": None,
        "starting_ebit_margin": 0.189,
        "target_margins": [0.17, 0.19, 0.21],
        "sales_to_capital": 3.0,
        "wacc": 0.1376,
        "valuation_method": "Calculated transaction EV",
    },

    "Zomato-Blinkit": {
        "revenue_override": 696.0,
        "starting_ebit_margin": -0.25,
        "target_margins": [0.08, 0.12, 0.16],
        "sales_to_capital": 3.0,
        "wacc": 0.1518,
        "valuation_method": "Provisional equity-value proxy",
        "provisional": True,
    },

    "PVR-INOX": {
        "revenue_override": 1914.6,
        "starting_ebit_margin": 0.12,
        "target_margins": [0.10, 0.14, 0.18],
        "sales_to_capital": 1.5,
        "wacc": 0.118,
        "valuation_method": "FY20 historical valuation base",
        "provisional": True,
    },
}


# ============================================================
# 4. INPUT HELPERS
# ============================================================

def numeric(value):
    """Convert a value to float; preserve missing values as NaN."""

    return pd.to_numeric(value, errors="coerce")


def load_deal_data():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Deal input file not found: {INPUT_FILE}"
        )

    df = pd.read_csv(INPUT_FILE)

    required = {
        "deal",
        "target_revenue_cr",
        "target_net_debt_cr",
        "equity_value_cr",
        "swap_ratio",
        "acquirer_price_announce",
        "price_paid_per_share",
        "target_shares_cr",
    }

    missing = required - set(df.columns)

    if missing:
        raise ValueError(
            "Missing required columns: "
            + ", ".join(sorted(missing))
        )

    if df["deal"].duplicated().any():
        raise ValueError("Duplicate deal names found.")

    return df


# ============================================================
# 5. TRANSACTION PRICE
# ============================================================

def get_transaction_price(row):
    """
    Priority:
        1. Direct transaction price.
        2. Swap ratio × acquirer announcement price.

    No price is invented when inputs are unavailable.
    """

    direct_price = numeric(
        row.get("price_paid_per_share")
    )

    if pd.notna(direct_price) and direct_price > 0:
        return float(direct_price)

    swap_ratio = numeric(
        row.get("swap_ratio")
    )

    acquirer_price = numeric(
        row.get("acquirer_price_announce")
    )

    if (
        pd.notna(swap_ratio)
        and pd.notna(acquirer_price)
        and swap_ratio > 0
        and acquirer_price > 0
    ):
        return float(swap_ratio * acquirer_price)

    return np.nan


# ============================================================
# 6. TRANSACTION EQUITY VALUE
# ============================================================

def get_transaction_equity_value(row):
    """
    Priority:
        1. Directly supplied equity value.
        2. Transaction price × target shares.
    """

    direct_equity = numeric(
        row.get("equity_value_cr")
    )

    if pd.notna(direct_equity) and direct_equity > 0:
        return float(direct_equity), "Direct equity value"

    price = get_transaction_price(row)

    shares = numeric(
        row.get("target_shares_cr")
    )

    if (
        pd.notna(price)
        and pd.notna(shares)
        and shares > 0
    ):
        return (
            float(price * shares),
            "Derived from transaction price × target shares",
        )

    return None, "Equity value unavailable"


# ============================================================
# 7. TRANSACTION ENTERPRISE VALUE
# ============================================================

def get_valuation_base(row):
    """
    EV = Transaction Equity Value + Target Net Debt

    Negative net debt represents net cash.

    Special treatment:
        Zomato: equity value is used as a provisional EV proxy.
        PVR: blocked pending historical FY20 EV reconciliation.
        HDFC: not applicable to EV-based DCF.
        Adani: blocked pending net debt and minority-interest reconciliation.
    """

    deal = row["deal"]

    if deal == "HDFC-HDFC Bank":
        return None, "BLOCKED: bank is excluded from EV-based DCF"

    if deal == "PVR-INOX":
        return None, (
            "BLOCKED: FY20 historical EV and net debt "
            "must be reconciled"
        )

    if deal == "Adani-Ambuja/ACC":
        return None, (
            "BLOCKED: net debt and ACC minority interest "
            "must be reconciled"
        )

    equity, equity_basis = get_transaction_equity_value(row)

    if equity is None:
        return None, "BLOCKED: " + equity_basis

    net_debt = numeric(
        row.get("target_net_debt_cr")
    )

    if deal == "Zomato-Blinkit":

        return (
            float(equity),
            "PROVISIONAL: equity value used as EV proxy; net debt unavailable",
        )

    if pd.isna(net_debt):
        return None, (
            "BLOCKED: net debt unavailable; "
            "equity value alone is insufficient for EV"
        )

    ev = equity + float(net_debt)

    if ev <= 0:
        return None, "BLOCKED: calculated EV is not positive"

    return (
        float(ev),
        f"EV calculated: {equity_basis} + net debt",
    )


# ============================================================
# 8. REVENUE BASE
# ============================================================

def get_initial_revenue(row, assumptions):

    override = assumptions.get("revenue_override")

    if override is not None:
        return float(override), "Model override"

    revenue = numeric(
        row.get("target_revenue_cr")
    )

    if pd.isna(revenue) or revenue <= 0:
        return None, "Revenue unavailable"

    return float(revenue), "Source CSV"


# ============================================================
# 9. FORECAST ENGINE
# ============================================================

def project_cash_flows(
    initial_revenue,
    initial_margin,
    target_margin,
    initial_growth,
    sales_to_capital,
):
    """
    Generate 10-year FCFF forecast.

    Years 1–5:
        Revenue grows at the implied constant growth rate.

    Years 6–10:
        Growth fades linearly to terminal growth.

    EBIT margin:
        Ramps linearly over five years, then remains constant.

    FCFF:
        NOPAT - incremental revenue / sales-to-capital.

    Original tax convention:
        Negative EBIT receives no tax benefit in forecast years.
    """

    if initial_revenue <= 0:
        raise ValueError("Initial revenue must be positive.")

    if sales_to_capital <= 0:
        raise ValueError("Sales-to-capital must be positive.")

    revenues = []
    growth_rates = []
    margins = []
    ebit_values = []
    nopat_values = []
    reinvestment_values = []
    fcff_values = []

    previous_revenue = initial_revenue

    for year in range(1, FORECAST_YEARS + 1):

        if year <= GROWTH_FADE_START:

            growth = initial_growth

        else:

            fade_fraction = (
                (year - GROWTH_FADE_START)
                / (FORECAST_YEARS - GROWTH_FADE_START)
            )

            growth = (
                initial_growth
                + fade_fraction
                * (TERMINAL_GROWTH - initial_growth)
            )

        revenue = previous_revenue * (1 + growth)

        if year <= 5:

            margin = (
                initial_margin
                + (target_margin - initial_margin)
                * year / 5
            )

        else:

            margin = target_margin

        ebit = revenue * margin

        if ebit > 0:
            nopat = ebit * (1 - TAX_RATE)
        else:
            nopat = ebit

        incremental_revenue = (
            revenue - previous_revenue
        )

        reinvestment = (
            incremental_revenue / sales_to_capital
        )

        fcff = nopat - reinvestment

        revenues.append(revenue)
        growth_rates.append(growth)
        margins.append(margin)
        ebit_values.append(ebit)
        nopat_values.append(nopat)
        reinvestment_values.append(reinvestment)
        fcff_values.append(fcff)

        previous_revenue = revenue

    return {
        "revenue": np.array(revenues),
        "growth": np.array(growth_rates),
        "margin": np.array(margins),
        "ebit": np.array(ebit_values),
        "nopat": np.array(nopat_values),
        "reinvestment": np.array(reinvestment_values),
        "fcff": np.array(fcff_values),
    }


# ============================================================
# 10. DCF VALUE
# ============================================================

def calculate_dcf_value(
    initial_revenue,
    initial_margin,
    target_margin,
    growth,
    sales_to_capital,
    wacc,
):
    if wacc <= TERMINAL_GROWTH:
        raise ValueError(
            "WACC must exceed terminal growth."
        )

    forecast = project_cash_flows(
        initial_revenue,
        initial_margin,
        target_margin,
        growth,
        sales_to_capital,
    )

    periods = np.arange(
        1,
        FORECAST_YEARS + 1
    )

    discount_factors = (
        1 + wacc
    ) ** periods

    pv_explicit = np.sum(
        forecast["fcff"] / discount_factors
    )

    final_revenue = forecast["revenue"][-1]

    terminal_revenue = (
        final_revenue * (1 + TERMINAL_GROWTH)
    )

    terminal_ebit = (
        terminal_revenue * target_margin
    )

    terminal_nopat = (
        terminal_ebit * (1 - TAX_RATE)
    )

    terminal_reinvestment = (
        (terminal_revenue - final_revenue)
        / sales_to_capital
    )

    terminal_fcff = (
        terminal_nopat - terminal_reinvestment
    )

    terminal_value = (
        terminal_fcff
        / (wacc - TERMINAL_GROWTH)
    )

    pv_terminal = (
        terminal_value
        / ((1 + wacc) ** FORECAST_YEARS)
    )

    dcf_value = pv_explicit + pv_terminal

    return {
        "dcf_value_cr": float(dcf_value),
        "pv_explicit_fcff_cr": float(pv_explicit),
        "terminal_value_cr": float(terminal_value),
        "pv_terminal_value_cr": float(pv_terminal),
        "terminal_value_share_pct": (
            pv_terminal / dcf_value * 100
            if dcf_value != 0
            else np.nan
        ),
    }


# ============================================================
# 11. SOLVE IMPLIED REVENUE GROWTH
# ============================================================

def solve_implied_growth(
    target_value,
    initial_revenue,
    initial_margin,
    target_margin,
    sales_to_capital,
    wacc,
):
    if target_value is None or not np.isfinite(target_value):
        return None, "Valuation base unavailable"

    if target_value <= 0:
        return None, "Valuation base must be positive"

    def value_at(growth):

        return calculate_dcf_value(
            initial_revenue,
            initial_margin,
            target_margin,
            growth,
            sales_to_capital,
            wacc,
        )["dcf_value_cr"]

    try:

        low = MIN_GROWTH
        high = MAX_GROWTH

        low_value = value_at(low)
        high_value = value_at(high)

        if not (
            min(low_value, high_value)
            <= target_value
            <= max(low_value, high_value)
        ):
            return (
                None,
                "No solution within -5% to +150% growth range",
            )

        for _ in range(MAX_ITERATIONS):

            midpoint = (low + high) / 2

            midpoint_value = value_at(midpoint)

            if abs(midpoint_value - target_value) <= VALUE_TOLERANCE:
                return midpoint, "Converged"

            if midpoint_value < target_value:
                low = midpoint
            else:
                high = midpoint

            if high - low <= GROWTH_TOLERANCE:
                break

        return (low + high) / 2, "Converged within tolerance"

    except (ValueError, OverflowError, ZeroDivisionError) as exc:

        return None, f"Calculation error: {exc}"


# ============================================================
# 12. ANALYSE ONE DEAL
# ============================================================

def analyse_deal(row, assumptions):

    deal = row["deal"]

    valuation_base, valuation_status = get_valuation_base(row)

    initial_revenue, revenue_basis = get_initial_revenue(
        row,
        assumptions
    )

    base_record = {
        "deal": deal,
        "initial_revenue_cr": initial_revenue,
        "revenue_basis": revenue_basis,
        "valuation_base_cr": valuation_base,
        "valuation_basis": valuation_status,
        "wacc_pct": assumptions["wacc"] * 100,
        "tax_rate_pct": TAX_RATE * 100,
        "terminal_growth_pct": TERMINAL_GROWTH * 100,
        "sales_to_capital": assumptions["sales_to_capital"],
        "starting_ebit_margin_pct": (
            assumptions["starting_ebit_margin"] * 100
        ),
    }

    records = []

    for target_margin in assumptions["target_margins"]:

        record = base_record.copy()

        record["target_margin_pct"] = target_margin * 100

        if initial_revenue is None:

            record["implied_growth_pct"] = np.nan
            record["status"] = "BLOCKED: revenue unavailable"

        elif valuation_base is None:

            record["implied_growth_pct"] = np.nan
            record["status"] = valuation_status

        else:

            growth, solve_status = solve_implied_growth(
                target_value=valuation_base,
                initial_revenue=initial_revenue,
                initial_margin=assumptions["starting_ebit_margin"],
                target_margin=target_margin,
                sales_to_capital=assumptions["sales_to_capital"],
                wacc=assumptions["wacc"],
            )

            record["implied_growth_pct"] = (
                growth * 100
                if growth is not None
                else np.nan
            )

            if growth is None:
                record["status"] = solve_status

            elif assumptions.get("provisional", False):
                record["status"] = "PROVISIONAL: " + solve_status

            else:
                record["status"] = solve_status

        records.append(record)

    return records


# ============================================================
# 13. RUN ALL DEALS
# ============================================================

def run_all():

    df = load_deal_data()

    records = []

    for deal, assumptions in DEAL_ASSUMPTIONS.items():

        matches = df[
            df["deal"].astype(str).str.strip() == deal
        ]

        if matches.empty:

            print(f"WARNING: Deal not found: {deal}")
            continue

        row = matches.iloc[0]

        records.extend(
            analyse_deal(row, assumptions)
        )

    return pd.DataFrame(records)


# ============================================================
# 14. SAVE OUTPUT
# ============================================================

def save_results(results):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    results.to_csv(
        OUTPUT_FILE,
        index=False
    )


# ============================================================
# 15. PRINT REPORT
# ============================================================

def print_report(results):

    print("\n" + "=" * 110)
    print("NSEDealTracker — REVERSE DCF RESULTS")
    print("=" * 110)

    if results.empty:
        print("No results generated.")
        return

    columns = [
        "deal",
        "initial_revenue_cr",
        "target_margin_pct",
        "wacc_pct",
        "valuation_base_cr",
        "implied_growth_pct",
        "status",
    ]

    print(
        results[columns].round(2).to_string(index=False)
    )

    print("\n" + "-" * 110)
    print("METHODOLOGY DISCLOSURE")
    print("-" * 110)

    print("Forecast horizon: 10 years")
    print("Tax rate: 25.17%")
    print("Terminal growth: 5%")
    print("Revenue growth: constant for years 1–5")
    print("Revenue growth fades to 5% during years 6–10")
    print("EBIT margin ramps over years 1–5")
    print("FCFF = NOPAT - incremental revenue / sales-to-capital")

    print(
        "Negative EBIT receives no forecast tax benefit; "
        "terminal FCFF uses the positive tax convention."
    )

    print(
        "Zomato uses equity value as a provisional EV proxy."
    )

    print(
        "PVR remains blocked pending historical EV reconciliation."
    )

    print("\nOutput:", OUTPUT_FILE)
    print("=" * 110)


# ============================================================
# 16. MAIN
# ============================================================

def main():

    results = run_all()

    save_results(results)

    print_report(results)


if __name__ == "__main__":
    main()
