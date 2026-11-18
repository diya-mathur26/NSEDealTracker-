from pathlib import Path

import pandas as pd

PATH = Path(__file__).resolve().parent / "deal_terms.csv"

USDINR_DEC_2013 = 61.8

ALL = {
    "Sun Pharma-Ranbaxy": {
        "announce_date": "2014-04-06",
        "close_date": "2015-03-24",
        "swap_ratio": 0.8,
        "acquirer_price_announce": 571.9,
        "unaffected_price": 459.55,
        "target_shares_cr": 42.378,
        "target_net_debt_cr": round(758 * USDINR_DEC_2013 / 10, 1),
        "target_fy": "CY2013",
        "target_revenue_cr": 10604.2,
        "target_ebitda_cr": 824.0,
        "target_pat_cr": -1011.6,
        "cash_pct": 0, "stock_pct": 100, "debt_pct": 0,
        "sources": "Sun press release 6 Apr 2014; Business Standard 9 Apr 2014; Ranbaxy Q4 CY2013 presentation; Sun BSE filing 24 Mar 2015",
        "notes": "Headline premium 18% vs 30-day VWAP; vs 4 Apr close about -0.4%. CY2013 unaudited 12m. Net debt converted at assumed 61.8.",
    },
    "HDFC-HDFC Bank": {
        "announce_date": "2022-04-04",
        "close_date": "2023-07-01",        # recollection, verify
        "swap_ratio": 1.68,                # 42 HDFC Bank shares per 25 HDFC Ltd shares
        "acquirer_price_announce": 1506.30,  # HDFC Bank BSE close 1 Apr 2022
        "unaffected_price": 2450.95,       # HDFC Ltd BSE close 1 Apr 2022
        "target_shares_cr": 181.0,         # approximate, verify in HDFC Ltd annual report
        "target_net_debt_cr": None,        # not meaningful for a lender
        "target_fy": "FY22",
        "target_revenue_cr": None,
        "target_ebitda_cr": None,
        "target_pat_cr": 13742.0,          # standalone FY22 profit after tax
        "cash_pct": 0, "stock_pct": 100, "debt_pct": 0,
        "sources": "IIFL 4 Apr 2022 (1 Apr closes); HDFC press releases 4 Apr and 2 May 2022; Elite Wealth summary (share count)",
        "notes": "Financial company: use P/B, not EV/EBITDA. Book value not yet entered. Premium vs 1 Apr close about 3%. FY22 results were published 2 May 2022, after the announcement. Standalone PAT; consolidated attributable PAT was Rs 22,595 cr. Close date is a recollection.",
    },
    "Zomato-Blinkit": {
        "announce_date": "2022-06-24",     # announced after market hours
        "close_date": "2022-08-10",        # recollection, verify
        "acquirer_price_announce": 70.35,  # Zomato BSE close 24 Jun 2022
        "equity_value_cr": 4855.4,         # implied 100%: Rs 4,447.5 cr paid for 91.6% / 0.916
        "target_net_debt_cr": None,
        "target_fy": "FY22",
        "target_revenue_cr": 236.3,        # Blinkit FY22 turnover
        "target_ebitda_cr": None,
        "target_pat_cr": None,
        "cash_pct": 0, "stock_pct": 100, "debt_pct": 0,
        "sources": "Zomato board filing 24 Jun 2022 (Rs 4,447 cr, 62.85 cr shares at Rs 70.76); IIFL and Moneycontrol 25-27 Jun 2022 (turnover, 8.4% prior holding)",
        "notes": "Private target, so no premium. Headline Rs 4,447 cr bought the 91.6% Zomato did not already own; implied 100% value is about Rs 4,855 cr. FY22 turnover Rs 236 cr, but May 2022 revenue was about Rs 58 cr a month, so EV/revenue on FY22 overstates. Shares issued at Rs 70.76, so dollar value fell from about $700m to $568m as the price dropped. Net debt, EBITDA and PAT not found. Close date is a recollection.",
    },
    "PVR-INOX": {
        "announce_date": "2022-03-27",
        "close_date": "2023-02-06",
        "swap_ratio": 0.3,
        "acquirer_price_announce": 1826.7,
        "unaffected_price": 469.7,
        "target_shares_cr": 12.2,
        "target_net_debt_cr": 0.0,
        "target_fy": "FY22",
        "target_revenue_cr": 683.9,
        "target_ebitda_cr": -87.0,
        "target_pat_cr": -239.4,
        "cash_pct": 0, "stock_pct": 100, "debt_pct": 0,
        "sources": "Sharekhan sector update 28 Mar 2022; Business Today 28 Mar 2022; INOX FY22 results press release 2 May 2022 and Board's Report FY22",
        "notes": "Prices derived from reported % moves, verify on NSE. EBITDA ex-Ind AS 116 and negative, so EV/EBITDA blank. Net debt excludes leases. FY22 results came after announcement. Close date is a recollection.",
    },
    "Adani-Ambuja/ACC": {
        "announce_date": "2022-05-15",     # Sunday evening announcement
        "close_date": "2022-09-16",        # recollection, verify
        "price_paid_per_share": 385.0,     # Ambuja; ACC was Rs 2,300
        "unaffected_price": 358.80,        # Ambuja BSE close Fri 13 May 2022
        "target_shares_cr": 198.57,        # derived: Rs 71,245 cr market cap / 358.80
        "target_net_debt_cr": None,        # FILL from your corrected Ambuja figure in cost_of_debt.py
        "target_fy": "CY2021",
        "target_revenue_cr": 28548.0,      # consolidated net sales CY2021
        "target_ebitda_cr": 6210.0,        # consolidated EBITDA CY2021
        "target_pat_cr": 2780.0,           # net income attributable to Ambuja
        "cash_pct": 100, "stock_pct": 0,
        "sources": "Business Standard and Telegraph 15-16 May 2022 (offer prices, 13 May close and market cap); Ambuja CY2021 results release 17 Feb 2022",
        "notes": "Cash deal. Modelled on Ambuja, which owns 50.05% of ACC. Consolidated EBITDA includes 100% of ACC, but EV here excludes ACC minority interest, so EV/EBITDA is understated until minorities are added. Deal was first reported on 13 April 2022, so the 13 May price may already include it; the offer was about 4% above the 13 April price. Open offer was for 26% more at the same price. Close date is a recollection.",
    },
    "LTI-Mindtree": {
        "announce_date": "2022-05-06",
        "close_date": "2022-11-14",
        "swap_ratio": 0.73,
        "acquirer_price_announce": 4593.10,
        "unaffected_price": 3374.65,
        "target_shares_cr": 16.47,
        "target_net_debt_cr": -3601.2,
        "target_fy": "FY22",
        "target_revenue_cr": 10525.3,        "target_ebitda_cr": 2195.7,        # FY22 operating profit (20.86% of Rs 10,525 cr; company quotes 20.9%) "target_ebitda_cr": None,          # FILL: Mindtree FY22 EBITDA from the Q4 FY22 fact sheet
        "target_pat_cr": 1652.9,
        "cash_pct": 0, "stock_pct": 100, "debt_pct": 0,
        "sources": "LTI/Mindtree joint press release 6 May 2022; Business Standard and Business Today 6-9 May 2022; Mindtree Q4 FY22 earnings release and investor presentation; BusinessWire 14 Nov 2022",
        "notes": "Intra-group swap: L&T owned about 61% of Mindtree and 75% of LTI. Ratio valued Mindtree about -0.6% vs last close. Merger was reported before announcement. Net debt negative means net cash; leases excluded.",
    },
}

df = pd.read_csv(PATH)
for deal, vals in ALL.items():
    hit = df.index[df["deal"] == deal]
    if len(hit) == 0 or not vals:
        continue
    i = hit[0]
    for col, val in vals.items():
        if val is not None:
            df[col] = df[col].astype(object)
            df.loc[i, col] = val
    print(f"Updated {deal}")
df.to_csv(PATH, index=False)
print("Now run: py data_pipeline\\deal_terms.py")