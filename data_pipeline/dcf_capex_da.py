import yfinance as yf
import pandas as pd

NON_BANK_FLAGSHIP = {
    "Zomato-Blinkit": "ETERNAL.NS",
    "PVR-INOX": "PVRINOX.NS",
    "Sun Pharma-Ranbaxy": "SUNPHARMA.NS",
    "Adani-Ambuja/ACC": "AMBUJACEM.NS",
    "LTI-Mindtree": "LTM.NS",
}

rows = []
for deal, ticker_symbol in NON_BANK_FLAGSHIP.items():
    print(f"Pulling CapEx/D&A for {deal} ({ticker_symbol})...")
    ticker_obj = yf.Ticker(ticker_symbol)

    try:
        cashflow = ticker_obj.cashflow
        financials = ticker_obj.financials

        capex = None
        for label in ["Capital Expenditure", "Capital Expenditures"]:
            if label in cashflow.index:
                capex = abs(float(cashflow.loc[label].iloc[0]))
                break

        da = None
        for label in ["Depreciation And Amortization", "Reconciled Depreciation"]:
            if label in cashflow.index:
                da = abs(float(cashflow.loc[label].iloc[0]))
                break

        revenue = float(financials.loc["Total Revenue"].iloc[0]) if "Total Revenue" in financials.index else None

        capex_pct_rev = capex / revenue if capex and revenue else None
        da_pct_rev = da / revenue if da and revenue else None

        print(f"  CapEx: {capex} ({capex_pct_rev:.2%} of revenue)" if capex_pct_rev else f"  CapEx: {capex}")
        print(f"  D&A: {da} ({da_pct_rev:.2%} of revenue)" if da_pct_rev else f"  D&A: {da}")

        rows.append({
            "deal": deal, "ticker": ticker_symbol,
            "capex": capex, "capex_pct_revenue": capex_pct_rev,
            "da": da, "da_pct_revenue": da_pct_rev,
        })
    except Exception as e:
        print(f"  FAILED: {e}")
        rows.append({"deal": deal, "ticker": ticker_symbol,
                      "capex": None, "capex_pct_revenue": None,
                      "da": None, "da_pct_revenue": None})

df = pd.DataFrame(rows)
df.to_csv("../cache/dcf_capex_da.csv", index=False)
print("\nSaved to cache/dcf_capex_da.csv")
print(df.to_string(index=False))