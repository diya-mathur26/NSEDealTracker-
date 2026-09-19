import yfinance as yf
import pandas as pd
import time

NON_BANK_FLAGSHIP = {
    "Zomato-Blinkit": "ETERNAL.NS",
    "PVR-INOX": "PVRINOX.NS",
    "Sun Pharma-Ranbaxy": "SUNPHARMA.NS",
    "Adani-Ambuja/ACC": "AMBUJACEM.NS",
    "LTI-Mindtree": "LTM.NS",
}

TAX_RATE = 0.2517

INTEREST_EXPENSE_LABELS = [
    "Interest Expense",
    "Interest Expense Non Operating",
    "Net Interest Income",
]

# Known data-quality overrides: yfinance's totalDebt is unreliable for these tickers.
# Verified against company's own FY24-25 annual report (CRISIL AAA-rated, explicitly "debt-free").
DEBT_OVERRIDES = {
    "AMBUJACEM.NS": {
        "corrected_debt": 268200000,  # Rs 26.82cr, per FY24-25 annual report
        "reason": "yfinance totalDebt (Rs 866cr) was ~32x too high, likely bundling lease "
                  "liabilities/non-core items. Company is CRISIL AAA-rated and explicitly "
                  "debt-free per its own annual report.",
        "treat_as_debt_free": True,
    }
}

def find_interest_expense(ticker_obj):
    try:
        financials = ticker_obj.financials
        for label in INTEREST_EXPENSE_LABELS:
            if label in financials.index:
                value = financials.loc[label].iloc[0]
                if pd.notna(value):
                    return abs(float(value)), label
    except Exception as e:
        print(f"    Error reading financials: {e}")
    return None, None

rows = []
for deal, ticker_symbol in NON_BANK_FLAGSHIP.items():
    print(f"Pulling {deal} ({ticker_symbol})...")
    ticker_obj = yf.Ticker(ticker_symbol)

    interest_expense, label_used = find_interest_expense(ticker_obj)
    total_debt = ticker_obj.info.get("totalDebt")
    data_quality_note = ""

    if ticker_symbol in DEBT_OVERRIDES:
        override = DEBT_OVERRIDES[ticker_symbol]
        print(f"  DATA QUALITY OVERRIDE: {override['reason']}")
        total_debt = override["corrected_debt"]
        data_quality_note = override["reason"]

        if override.get("treat_as_debt_free"):
            print(f"  Treating as effectively debt-free - D/V ~ 0 for WACC purposes")
            print(f"  Corrected debt: {total_debt} (Rs {total_debt/1e7:.2f} cr)")
            pretax_cost_of_debt = None
            aftertax_cost_of_debt = None
            rows.append({
                "deal": deal,
                "ticker": ticker_symbol,
                "interest_expense": interest_expense,
                "total_debt": total_debt,
                "pretax_cost_of_debt": pretax_cost_of_debt,
                "aftertax_cost_of_debt": aftertax_cost_of_debt,
                "data_quality_note": data_quality_note + " | Cost of debt not meaningful given near-zero debt - treat D/V as ~0 in WACC.",
            })
            time.sleep(1)
            continue

    if interest_expense and total_debt and total_debt > 0:
        pretax_cost_of_debt = interest_expense / total_debt
        aftertax_cost_of_debt = pretax_cost_of_debt * (1 - TAX_RATE)
        print(f"  Interest Expense: {interest_expense} (from '{label_used}')")
        print(f"  Total Debt: {total_debt}")
        print(f"  Pre-tax Cost of Debt: {pretax_cost_of_debt:.4f}")
        print(f"  After-tax Cost of Debt: {aftertax_cost_of_debt:.4f}")
    else:
        pretax_cost_of_debt = None
        aftertax_cost_of_debt = None
        print(f"  Could not compute - Interest Expense: {interest_expense}, Total Debt: {total_debt}")

    rows.append({
        "deal": deal,
        "ticker": ticker_symbol,
        "interest_expense": interest_expense,
        "total_debt": total_debt,
        "pretax_cost_of_debt": pretax_cost_of_debt,
        "aftertax_cost_of_debt": aftertax_cost_of_debt,
        "data_quality_note": data_quality_note,
    })
    time.sleep(1)

df = pd.DataFrame(rows)
df.to_csv("../cache/cost_of_debt.csv", index=False)
print("\nSaved to cache/cost_of_debt.csv")
print(df.to_string(index=False))
