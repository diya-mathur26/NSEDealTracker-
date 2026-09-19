import pandas as pd
import yfinance as yf

NON_BANK_FLAGSHIP = {
    "Zomato-Blinkit": "ETERNAL.NS",
    "PVR-INOX": "PVRINOX.NS",
    "Sun Pharma-Ranbaxy": "SUNPHARMA.NS",
    "Adani-Ambuja/ACC": "AMBUJACEM.NS",
    "LTI-Mindtree": "LTM.NS",
}

dcf_df = pd.read_csv("../cache/dcf_final_valuations.csv")
cod_df = pd.read_csv("../cache/cost_of_debt.csv")

rows = []
for _, row in dcf_df.iterrows():
    deal = row["deal"]
    ticker_symbol = NON_BANK_FLAGSHIP[deal]
    print(f"Computing equity value for {deal} ({ticker_symbol})...")

    ticker_obj = yf.Ticker(ticker_symbol)
    info = ticker_obj.info

    shares_outstanding = info.get("sharesOutstanding")
    current_price = info.get("currentPrice")
    cash = info.get("totalCash", 0) or 0

    debt_row = cod_df[cod_df["deal"] == deal]
    total_debt = debt_row.iloc[0]["total_debt"] if not debt_row.empty else 0

    enterprise_value = row["enterprise_value"]
    equity_value = enterprise_value - total_debt + cash

    implied_price = equity_value / shares_outstanding if shares_outstanding else None
    upside_pct = ((implied_price - current_price) / current_price) if implied_price and current_price else None

    print(f"  Enterprise Value: {enterprise_value:,.0f}")
    print(f"  Less Debt: {total_debt:,.0f}, Plus Cash: {cash:,.0f}")
    print(f"  Equity Value: {equity_value:,.0f}")
    print(f"  Shares Outstanding: {shares_outstanding}")
    print(f"  Implied Share Price: {implied_price:,.2f}" if implied_price else "  Implied Share Price: N/A")
    print(f"  Current Market Price: {current_price}")
    print(f"  Implied Upside/(Downside): {upside_pct:.1%}" if upside_pct else "")

    rows.append({
        "deal": deal, "ticker": ticker_symbol,
        "enterprise_value": enterprise_value,
        "equity_value": equity_value,
        "implied_share_price": implied_price,
        "current_market_price": current_price,
        "upside_downside_pct": upside_pct,
    })

df = pd.DataFrame(rows)
df.to_csv("../cache/dcf_equity_value_final.csv", index=False)
print("\nSaved to cache/dcf_equity_value_final.csv")
print(df.to_string(index=False))