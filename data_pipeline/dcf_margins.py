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
    print(f"Pulling margins for {deal} ({ticker_symbol})...")
    ticker_obj = yf.Ticker(ticker_symbol)
    financials = ticker_obj.financials

    try:
        revenue_row = financials.loc["Total Revenue"]
        ebitda_row = financials.loc["EBITDA"] if "EBITDA" in financials.index else None

        if ebitda_row is None:
            print(f"  No EBITDA row found - skipping")
            rows.append({"deal": deal, "ticker": ticker_symbol,
                          "latest_margin": None, "avg_margin_3yr": None})
            continue

        years = revenue_row.index[:3]
        margins = []
        for y in years:
            rev = revenue_row[y]
            ebitda = ebitda_row[y]
            if pd.notna(rev) and pd.notna(ebitda) and rev != 0:
                margin = ebitda / rev
                margins.append(margin)
                print(f"  {str(y)[:10]}: Revenue={rev:,.0f}, EBITDA={ebitda:,.0f}, Margin={margin:.2%}")

        latest_margin = margins[0] if margins else None
        avg_margin = sum(margins) / len(margins) if margins else None
        print(f"  Latest margin: {latest_margin:.2%}" if latest_margin else "  Latest margin: N/A")
        print(f"  3yr avg margin: {avg_margin:.2%}" if avg_margin else "  3yr avg margin: N/A")

        rows.append({"deal": deal, "ticker": ticker_symbol,
                      "latest_margin": latest_margin, "avg_margin_3yr": avg_margin})
    except Exception as e:
        print(f"  FAILED: {e}")
        rows.append({"deal": deal, "ticker": ticker_symbol,
                      "latest_margin": None, "avg_margin_3yr": None})

df = pd.DataFrame(rows)
df.to_csv("../cache/dcf_margins.csv", index=False)
print("\nSaved to cache/dcf_margins.csv")
print(df.to_string(index=False))