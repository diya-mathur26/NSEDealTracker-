import yfinance as yf
import pandas as pd

FLAGSHIP_TICKERS = {
    "HDFC-HDFC Bank": "HDFCBANK.NS",
    "Zomato-Blinkit": "ETERNAL.NS",
    "PVR-INOX": "PVRINOX.NS",
    "Sun Pharma-Ranbaxy": "SUNPHARMA.NS",
    "Adani-Ambuja/ACC": "AMBUJACEM.NS",
    "LTI-Mindtree": "LTM.NS",
}

RISK_FREE_RATE = 0.0702   # India 10Y G-Sec, Sep 2026
EQUITY_RISK_PREMIUM = 0.065
TAX_RATE = 0.2517

rows = []
for deal, ticker in FLAGSHIP_TICKERS.items():
    print(f"Pulling {deal} ({ticker})...")
    info = yf.Ticker(ticker).info

    beta = info.get("beta")
    market_cap = info.get("marketCap")
    total_debt = info.get("totalDebt")

    print(f"  Beta: {beta}, Market Cap: {market_cap}, Total Debt: {total_debt}")

    rows.append({
        "deal": deal,
        "ticker": ticker,
        "beta": beta,
        "market_cap": market_cap,
        "total_debt": total_debt,
    })

df = pd.DataFrame(rows)
df.to_csv("../cache/wacc_inputs_raw.csv", index=False)
print("\nSaved to cache/wacc_inputs_raw.csv")
print(df.to_string(index=False))