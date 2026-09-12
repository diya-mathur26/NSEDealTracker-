import yfinance as yf
import requests
from bs4 import BeautifulSoup
import pandas as pd
import os
import time

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

OVERRIDES_PATH = "manual_overrides.csv"

FIELD_MAP_YF_TO_SCREENER = {
    "marketCap": "Market Cap",
    "currentPrice": "Current Price",
    "trailingPE": "Stock P/E",
    "bookValue": "Book Value",
}

def get_from_yfinance(ticker, field):
    try:
        info = yf.Ticker(ticker).info
        value = info.get(field)
        return value
    except Exception:
        return None

def get_from_screener(ticker_symbol, yf_field):
    screener_symbol = ticker_symbol.replace(".NS", "")
    screener_field = FIELD_MAP_YF_TO_SCREENER.get(yf_field)
    if not screener_field:
        return None

    url = f"https://www.screener.in/company/{screener_symbol}/consolidated/"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(resp.text, "html.parser")
        ratios = soup.find("ul", id="top-ratios")
        if not ratios:
            return None
        for li in ratios.find_all("li"):
            name = li.find("span", class_="name")
            number = li.find("span", class_="number")
            if name and number and screener_field.lower() in name.text.strip().lower():
                return number.text.strip().replace(",", "")
    except Exception as e:
        print(f"    Screener scrape failed: {e}")
    return None

def get_from_manual_overrides(ticker, field):
    if not os.path.exists(OVERRIDES_PATH):
        return None
    df = pd.read_csv(OVERRIDES_PATH)
    match = df[(df["ticker"] == ticker) & (df["field"] == field)]
    if not match.empty:
        return match.iloc[0]["value"]
    return None

def fetch_with_fallback(ticker, field):
    value = get_from_yfinance(ticker, field)
    if value is not None:
        return value, "yfinance"

    print(f"    yfinance missing {field} for {ticker}, trying screener.in...")
    value = get_from_screener(ticker, field)
    if value is not None:
        return value, "screener.in"

    print(f"    screener.in also missing, checking manual overrides...")
    value = get_from_manual_overrides(ticker, field)
    if value is not None:
        return value, "manual_override"

    return None, "NOT FOUND"


if __name__ == "__main__":
    test_ticker = "HDFCBANK.NS"
    for field in ["marketCap", "currentPrice", "trailingPE", "bookValue", "ebitda"]:
        value, source = fetch_with_fallback(test_ticker, field)
        print(f"{field}: {value} (source: {source})")
        time.sleep(1)