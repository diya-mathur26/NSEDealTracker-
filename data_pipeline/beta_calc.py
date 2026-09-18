import yfinance as yf
import pandas as pd
import numpy as np

FLAGSHIP_TICKERS = {
    "HDFC-HDFC Bank": "HDFCBANK.NS",
    "Zomato-Blinkit": "ETERNAL.NS",
    "PVR-INOX": "PVRINOX.NS",
    "Sun Pharma-Ranbaxy": "SUNPHARMA.NS",
    "Adani-Ambuja/ACC": "AMBUJACEM.NS",
    "LTI-Mindtree": "LTM.NS",
}

print("Pulling Nifty 50 index data (^NSEI)...")
nifty = yf.download("^NSEI", period="2y", interval="1wk", progress=False)
if isinstance(nifty.columns, pd.MultiIndex):
    nifty.columns = nifty.columns.get_level_values(0)
nifty_returns = nifty["Close"].pct_change().dropna()

rows = []
for deal, ticker in FLAGSHIP_TICKERS.items():
    print(f"Computing beta for {deal} ({ticker})...")
    stock = yf.download(ticker, period="2y", interval="1wk", progress=False)
    if isinstance(stock.columns, pd.MultiIndex):
        stock.columns = stock.columns.get_level_values(0)
    stock_returns = stock["Close"].pct_change().dropna()

    aligned = pd.concat([stock_returns, nifty_returns], axis=1, join="inner")
    aligned.columns = ["stock", "market"]

    covariance = aligned["stock"].cov(aligned["market"])
    market_variance = aligned["market"].var()
    beta = covariance / market_variance

    print(f"  Computed Beta: {beta:.3f}")
    rows.append({"deal": deal, "ticker": ticker, "beta_computed": round(beta, 3)})

df = pd.DataFrame(rows)
df.to_csv("../cache/beta_computed.csv", index=False)
print("\nSaved to cache/beta_computed.csv")
print(df.to_string(index=False))