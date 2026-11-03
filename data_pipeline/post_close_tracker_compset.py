import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))  # works from any folder
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta

close_dates_df = pd.read_csv("post_close_dates_compset.csv")

def get_price_near_date(ticker_symbol, target_date, window_days=10):
    start = target_date - timedelta(days=window_days)
    end = target_date + timedelta(days=window_days)
    hist = yf.download(ticker_symbol, start=start.strftime("%Y-%m-%d"),
                        end=end.strftime("%Y-%m-%d"), progress=False)
    if isinstance(hist.columns, pd.MultiIndex):
        hist.columns = hist.columns.get_level_values(0)
    if hist.empty:
        return None
    hist["date_diff"] = abs((hist.index - target_date).days)
    closest_idx = hist["date_diff"].idxmin()
    return float(hist.loc[closest_idx, "Close"])

NIFTY_TICKER = "^NSEI"
WINDOWS = {"6mo": 182, "12mo": 365, "24mo": 730}

results = []
for _, row in close_dates_df.iterrows():
    deal = row["deal"]
    ticker_symbol = row["ticker"]
    close_date = datetime.strptime(row["close_date"], "%Y-%m-%d")

    print(f"\nProcessing {deal} ({ticker_symbol})...")
    stock_price_at_close = get_price_near_date(ticker_symbol, close_date)
    nifty_at_close = get_price_near_date(NIFTY_TICKER, close_date)

    print(f"  Close date price - Stock: {stock_price_at_close}, Nifty: {nifty_at_close}")

    row_result = {"deal": deal, "ticker": ticker_symbol, "close_date": row["close_date"],
                   "sector": row["sector"]}

    for window_name, days in WINDOWS.items():
        future_date = close_date + timedelta(days=days)
        if future_date > datetime.now():
            print(f"  {window_name}: future date, skipping")
            row_result[f"stock_return_{window_name}"] = None
            row_result[f"nifty_return_{window_name}"] = None
            row_result[f"relative_return_{window_name}"] = None
            continue

        stock_price_future = get_price_near_date(ticker_symbol, future_date)
        nifty_price_future = get_price_near_date(NIFTY_TICKER, future_date)

        if stock_price_at_close and stock_price_future and nifty_at_close and nifty_price_future:
            stock_return = (stock_price_future - stock_price_at_close) / stock_price_at_close
            nifty_return = (nifty_price_future - nifty_at_close) / nifty_at_close
            relative_return = stock_return - nifty_return

            print(f"  {window_name}: Stock {stock_return:+.1%}, Nifty {nifty_return:+.1%}, "
                  f"Relative {relative_return:+.1%}")

            row_result[f"stock_return_{window_name}"] = round(stock_return, 4)
            row_result[f"nifty_return_{window_name}"] = round(nifty_return, 4)
            row_result[f"relative_return_{window_name}"] = round(relative_return, 4)
        else:
            print(f"  {window_name}: missing price data")
            row_result[f"stock_return_{window_name}"] = None
            row_result[f"nifty_return_{window_name}"] = None
            row_result[f"relative_return_{window_name}"] = None

    results.append(row_result)

df = pd.DataFrame(results)
df.to_csv("../cache/post_close_tracker_compset.csv", index=False)
print("\n\nSaved to cache/post_close_tracker_compset.csv")
print(df.to_string(index=False))