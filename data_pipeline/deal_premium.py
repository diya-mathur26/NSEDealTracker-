import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import time

dates_df = pd.read_csv("deal_dates.csv")

rows = []
for _, row in dates_df.iterrows():
    ticker = row["ticker"]
    ann_date = datetime.strptime(row["announcement_date"], "%Y-%m-%d")
    start = ann_date - timedelta(days=10)
    end = ann_date + timedelta(days=1)

    print(f"Pulling {row['deal']} ({ticker}) around {row['announcement_date']}...")
    try:
        hist = yf.download(ticker, start=start.strftime("%Y-%m-%d"),
                            end=end.strftime("%Y-%m-%d"), progress=False)

        if isinstance(hist.columns, pd.MultiIndex):
            hist.columns = hist.columns.get_level_values(0)

        if not hist.empty:
            undisturbed_price = float(hist["Close"].iloc[0])
            price_at_announcement = float(hist["Close"].iloc[-1])
        else:
            undisturbed_price = None
            price_at_announcement = None
        print(f"  Undisturbed: {undisturbed_price}, At announcement: {price_at_announcement}")
    except Exception as e:
        print(f"  FAILED: {e}")
        undisturbed_price = None
        price_at_announcement = None

    rows.append({
        "deal": row["deal"],
        "ticker": ticker,
        "announcement_date": row["announcement_date"],
        "deal_type": row["deal_type"],
        "undisturbed_price_10d_prior": undisturbed_price,
        "price_at_announcement": price_at_announcement,
        "notes": row["notes"]
    })
    time.sleep(1)

out = pd.DataFrame(rows)
out.to_csv("../cache/deal_premium_raw.csv", index=False)
print("\nSaved to cache/deal_premium_raw.csv")
print(out.to_string(index=False))