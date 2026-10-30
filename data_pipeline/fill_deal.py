from pathlib import Path

import pandas as pd

PATH = Path(__file__).resolve().parent / "deal_terms.csv"

DEAL = "Sun Pharma-Ranbaxy"

# Money in Rs crore, shares in crore, prices in Rs.
USDINR_DEC_2013 = 61.8  # approximate year-end rate, used only to convert net debt

VALUES = {
    "announce_date": "2014-04-06",
    "close_date": "2015-03-24",        # merger consummated per Sun's BSE filing; Daiichi announced it on 25 Mar
    "swap_ratio": 0.8,                 # 4 Sun shares per 5 Ranbaxy shares
    "acquirer_price_announce": 571.9,  # Sun close 4 Apr 2014, derived from 587.25 / 1.0268
    "unaffected_price": 459.55,        # Ranbaxy close 4 Apr 2014, derived from 445.20 / (1 - 0.0312)
    "target_shares_cr": 42.378,        # equity capital Rs 211.89 cr / face value Rs 5
    "target_net_debt_cr": round(758 * USDINR_DEC_2013 / 10, 1),  # US$758 mn net debt at Dec 2013
    "target_fy": "CY2013",
    "target_revenue_cr": 10604.2,      # 12m to Dec 2013 sales Rs 106,042 mn
    "target_ebitda_cr": 824.0,         # 12m to Dec 2013 EBITDA Rs 8,240 mn
    "target_pat_cr": -1011.6,          # 12m to Dec 2013 net loss Rs 10,116 mn
    "cash_pct": 0,
    "stock_pct": 100,
    "debt_pct": 0,
    "sources": (
        "Sun Pharma press release 6 Apr 2014 (swap ratio, premiums); "
        "Business Standard 9 Apr 2014 (7 Apr closes, share capital); "
        "Ranbaxy Q4 CY2013 results presentation 5 Feb 2014 (sales, EBITDA, loss, net debt); "
        "Sun BSE filing 24 Mar 2015 (merger completed)"
    ),
    "notes": (
        "Headline premium 18% vs 30-day VWAP and 24.3% vs 60-day VWAP; premium vs 4 Apr close is about -0.4%. "
        "CY2013 figures are unaudited 12 months to Dec 2013 (Ranbaxy's audited year was 15 months to Mar 2014). "
        "EBITDA depressed by Toansa/consent decree costs and loss of exclusivity; CY2012 EBITDA was Rs 1,823 cr. "
        "Net debt converted from USD at an assumed 61.8."
    ),
}

df = pd.read_csv(PATH)
i = df.index[df["deal"] == DEAL][0]
for col, val in VALUES.items():
    if val is not None:
        df[col] = df[col].astype(object)
        df.loc[i, col] = val
df.to_csv(PATH, index=False)
print(f"Updated {DEAL}. Now run: py data_pipeline\\deal_terms.py")