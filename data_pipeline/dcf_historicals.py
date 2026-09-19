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
    print(f"Pulling historicals for {deal} ({ticker_symbol})...")
    ticker_obj = yf.Ticker(ticker_symbol)
    financials = ticker_obj.financials

    try:
        revenue_row = financials.loc["Total Revenue"]
        ebitda_row = financials.loc["EBITDA"] if "EBITDA" in financials.index else None

        years = revenue_row.index[:4]  # most recent 4 years available
        revenues = [float(revenue_row[y]) if pd.notna(revenue_row[y]) else None for y in years]

        print(f"  Years: {[str(y)[:10] for y in years]}")
        print(f"  Revenues: {revenues}")

        # Year-over-year growth rates
        growth_rates = []
        for i in range(len(revenues) - 1):
            if revenues[i] and revenues[i+1]:
                growth = (revenues[i] - revenues[i+1]) / revenues[i+1]
                growth_rates.append(round(growth, 4))
        avg_growth = sum(growth_rates) / len(growth_rates) if growth_rates else None
        print(f"  YoY growth rates: {growth_rates}")
        print(f"  Avg historical growth: {avg_growth}")

        rows.append({
            "deal": deal,
            "ticker": ticker_symbol,
            "latest_revenue": revenues[0],
            "growth_rates": str(growth_rates),
            "avg_historical_growth": avg_growth,
        })
    except Exception as e:
        print(f"  FAILED: {e}")
        rows.append({
            "deal": deal,
            "ticker": ticker_symbol,
            "latest_revenue": None,
            "growth_rates": None,
            "avg_historical_growth": None,
        })

df = pd.DataFrame(rows)
df.to_csv("../cache/dcf_historicals.csv", index=False)
print("\nSaved to cache/dcf_historicals.csv")
print(df.to_string(index=False))