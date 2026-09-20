import yfinance as yf
import pandas as pd

AD_DEALS = {
    "HDFC-HDFC Bank":     {"ticker": "HDFCBANK.NS", "announcement_year": 2022, "yfinance_covers_predeal": True},
    "PVR-INOX":           {"ticker": "PVRINOX.NS",  "announcement_year": 2022, "yfinance_covers_predeal": False},
    "Sun Pharma-Ranbaxy": {"ticker": "SUNPHARMA.NS","announcement_year": 2014, "yfinance_covers_predeal": False},
    "LTI-Mindtree":       {"ticker": "LTM.NS",       "announcement_year": 2022, "yfinance_covers_predeal": False},
    "Zomato-Blinkit":     {"ticker": "ETERNAL.NS",   "announcement_year": 2022, "yfinance_covers_predeal": True},
}

rows = []
for deal, info in AD_DEALS.items():
    ticker_symbol = info["ticker"]
    print(f"Processing {deal} ({ticker_symbol})...")

    if not info["yfinance_covers_predeal"]:
        print(f"  yfinance's earliest data doesn't reach back far enough - needs Part 2 (press-sourced)")
        rows.append({"deal": deal, "ticker": ticker_symbol,
                      "pre_deal_net_income": None, "pre_deal_eps": None,
                      "source": "NEEDS_PART_2_MANUAL_RESEARCH"})
        continue

    ticker_obj = yf.Ticker(ticker_symbol)
    try:
        financials = ticker_obj.financials
        net_income_row = None
        for label in ["Net Income", "Net Income Common Stockholders"]:
            if label in financials.index:
                net_income_row = financials.loc[label]
                break

        if net_income_row is None:
            print(f"  Could not find Net Income row")
            rows.append({"deal": deal, "ticker": ticker_symbol,
                          "pre_deal_net_income": None, "pre_deal_eps": None, "source": "MISSING_DATA"})
            continue

        # Earliest available year = oldest column = last position
        earliest_ni = float(net_income_row.iloc[-1])
        earliest_year = net_income_row.index[-1]

        shares_out = ticker_obj.info.get("sharesOutstanding")
        pre_deal_eps = earliest_ni / shares_out if shares_out else None

        print(f"  Earliest available FY (ending): {earliest_year}")
        print(f"  Pre-deal Net Income: {earliest_ni:,.0f}")
        print(f"  Pre-deal EPS (approx, using current share count): {pre_deal_eps}")

        rows.append({
            "deal": deal, "ticker": ticker_symbol,
            "pre_deal_net_income": earliest_ni,
            "pre_deal_eps": pre_deal_eps,
            "source": f"yfinance FY ending {earliest_year}"
        })
    except Exception as e:
        print(f"  FAILED: {e}")
        rows.append({"deal": deal, "ticker": ticker_symbol,
                      "pre_deal_net_income": None, "pre_deal_eps": None, "source": str(e)})

df = pd.DataFrame(rows)
df.to_csv("../cache/acquirer_pre_deal_eps.csv", index=False)
print("\nSaved to cache/acquirer_pre_deal_eps.csv")
print(df.to_string(index=False))