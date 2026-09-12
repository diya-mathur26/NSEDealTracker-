import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import time

df = pd.read_csv("target_premium.csv")

def get_undisturbed_price(ticker, ann_date_str):
    if pd.isna(ticker) or ticker == "":
        return None
    ann_date = datetime.strptime(ann_date_str, "%Y-%m-%d")
    start = ann_date - timedelta(days=15)
    end = ann_date - timedelta(days=1)
    try:
        hist = yf.download(ticker, start=start.strftime("%Y-%m-%d"),
                            end=end.strftime("%Y-%m-%d"), progress=False)
        if isinstance(hist.columns, pd.MultiIndex):
            hist.columns = hist.columns.get_level_values(0)
        if not hist.empty:
            return float(hist["Close"].iloc[0])
    except Exception as e:
        print(f"    FAILED for {ticker}: {e}")
    return None

results = []
for _, row in df.iterrows():
    print(f"Processing {row['deal']}...")
    target_ticker = row["target_ticker"]
    undisturbed = get_undisturbed_price(target_ticker, row["announcement_date"])
    print(f"  Target undisturbed price: {undisturbed}")
    results.append({
        "deal": row["deal"],
        "target_ticker": target_ticker,
        "target_undisturbed_price": undisturbed,
        "swap_ratio": row["swap_ratio"],
        "notes": row["notes"]
    })
    time.sleep(1)

out = pd.DataFrame(results)
out.to_csv("../cache/flagship_target_premium.csv", index=False)
print("\nSaved to cache/flagship_target_premium.csv")
print(out.to_string(index=False))