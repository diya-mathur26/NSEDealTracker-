import yfinance as yf
import json

def explore_ticker(ticker_symbol):
    ticker = yf.Ticker(ticker_symbol)
    info = ticker.info  # if this errors or comes back empty, try ticker.get_info() instead

    print(f"\n{'='*50}")
    print(f"TICKER: {ticker_symbol}")
    print(f"{'='*50}\n")

    print(f"Company Name     : {info.get('longName')}")
    print(f"Market Cap       : {info.get('marketCap')}")
    print(f"Total Revenue    : {info.get('totalRevenue')}")
    print(f"EBITDA           : {info.get('ebitda')}")
    print(f"Sector           : {info.get('sector')}")
    print(f"Industry         : {info.get('industry')}")
    print(f"Current Price    : {info.get('currentPrice')}")

    print(f"\n--- All available .info keys ({len(info)} total) ---")
    for key in sorted(info.keys()):
        print(f"  {key}")

    return info

if __name__ == "__main__":
    data = explore_ticker("HDFCBANK.NS")