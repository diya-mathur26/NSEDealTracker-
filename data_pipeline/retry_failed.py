import yfinance as yf
import time

RETRY_TICKERS = ["LTIM.NS", "PEL.NS"]

for t in RETRY_TICKERS:
    print(f"Retrying {t}...")
    try:
        ticker = yf.Ticker(t)
        info = ticker.info
        print(f"  OK: {info.get('longName')} - Market Cap: {info.get('marketCap')}")
    except Exception as e:
        print(f"  FAILED again: {e}")
    time.sleep(3)