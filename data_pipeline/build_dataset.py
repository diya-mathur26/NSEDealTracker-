import yfinance as yf
import pandas as pd
import time

DEALS = [
    {"deal": "HDFC-HDFC Bank",          "ticker": "HDFCBANK.NS",   "sector": "Financial Services",   "flagship": True},
    {"deal": "IndusInd-BFIL",           "ticker": "INDUSINDBK.NS", "sector": "Financial Services",   "flagship": False},
    {"deal": "ICICI Lombard-Bharti AXA","ticker": "ICICIGI.NS",    "sector": "Financial Services",   "flagship": False},
    {"deal": "HDFC Life-Exide Life",    "ticker": "HDFCLIFE.NS",   "sector": "Financial Services",   "flagship": False},
    {"deal": "Zomato-Blinkit",          "ticker": "ETERNAL.NS",    "sector": "Consumer/Internet",    "flagship": True},
    {"deal": "PVR-INOX",                "ticker": "PVRINOX.NS",    "sector": "Consumer/Internet",    "flagship": True},
    {"deal": "Sun Pharma-Ranbaxy",      "ticker": "SUNPHARMA.NS",  "sector": "Pharma",                "flagship": True},
    {"deal": "Torrent-Curatio",         "ticker": "TORNTPHARM.NS", "sector": "Pharma",                "flagship": False},
    {"deal": "Adani-Ambuja/ACC",        "ticker": "AMBUJACEM.NS",  "sector": "Metals/Industrials",   "flagship": True},
    {"deal": "Tata Steel-Bhushan",      "ticker": "TATASTEEL.NS",  "sector": "Metals/Industrials",   "flagship": False},
    {"deal": "LTI-Mindtree",            "ticker": "LTM.NS",       "sector": "IT",                    "flagship": True},
    {"deal": "Vodafone-Idea",           "ticker": "IDEA.NS",       "sector": "Telecom",               "flagship": False},
    {"deal": "JSW Steel-Bhushan Power", "ticker": "JSWSTEEL.NS",   "sector": "Metals/Industrials",   "flagship": False},
    {"deal": "UltraTech-Century Cement","ticker": "ULTRACEMCO.NS", "sector": "Cement",                "flagship": False},
    {"deal": "Tata Consumer-Capital Foods","ticker": "TATACONSUM.NS","sector": "FMCG",                "flagship": False},
    {"deal": "Piramal-DHFL",            "ticker": "PIRAMALFIN.NS",        "sector": "NBFC (Distressed)",    "flagship": False},
    {"deal": "ONGC-HPCL",               "ticker": "ONGC.NS",       "sector": "Energy",                "flagship": False},
    {"deal": "Bharti Airtel-Tata Tele", "ticker": "BHARTIARTL.NS", "sector": "Telecom",               "flagship": False},
    {"deal": "Wipro-Capco",             "ticker": "WIPRO.NS",      "sector": "IT Consulting",         "flagship": False},
    {"deal": "Reliance-Metro C&C",      "ticker": "RELIANCE.NS",   "sector": "Retail",                "flagship": False},
]

def pull_deal_data(deal_info):
    ticker = yf.Ticker(deal_info["ticker"])
    info = ticker.info

    return {
        "deal": deal_info["deal"],
        "ticker": deal_info["ticker"],
        "sector": deal_info["sector"],
        "flagship": deal_info["flagship"],
        "company_name": info.get("longName"),
        "market_cap": info.get("marketCap"),
        "total_revenue": info.get("totalRevenue"),
        "ebitda": info.get("ebitda"),
        "trailing_pe": info.get("trailingPE"),
        "enterprise_value": info.get("enterpriseValue"),
        "current_price": info.get("currentPrice"),
        "book_value": info.get("bookValue"),
    }

def main():
    rows = []
    for deal in DEALS:
        print(f"Pulling: {deal['deal']} ({deal['ticker']})...")
        try:
            row = pull_deal_data(deal)
            rows.append(row)
            print(f"  OK {row['company_name']} - Market Cap: {row['market_cap']}")
        except Exception as e:
            print(f"  FAILED: {e}")
        time.sleep(1)

    df = pd.DataFrame(rows)
    df.to_csv("../cache/deals_raw_data.csv", index=False)
    print(f"\nSaved {len(df)} deals to cache/deals_raw_data.csv")
    print(df)

if __name__ == "__main__":
    main()