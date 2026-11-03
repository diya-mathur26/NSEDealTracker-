from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
CACHE = HERE.parent / "cache"
RDCF = CACHE / "reverse_dcf.csv"
OUT = CACHE / "price_test.csv"

# Pre-deal growth of the TARGET, in Rs crore. Fill the None rows.
HIST = {
    "Sun Pharma-Ranbaxy": dict(base_label="CY2013", base=10604.2, past_label="CY2010", past=8550.7, years=3,
                               note="CY2012 spike from exclusivity sales ignored; endpoints used"),
    "LTI-Mindtree":       dict(base_label="FY22", base=10525.3, past_label="FY19", past=7020.0, years=3,
                               note="FY19 derived from FY20 Rs 7,764 cr / 1.106; verify"),
    "Zomato-Blinkit":     dict(base_label="FY22", base=236.3, past_label="FY21", past=200.0, years=1,
                               note="one year only; reverse DCF used a May 2022 run rate as base"),
       "PVR-INOX":           dict(base_label="FY20", base=1914.6, past_label="FY16", past=1168.4, years=4,
                               note="Net revenue basis (a gross series gives about 9.5%). Reverse DCF base is FY20; the FY22-based version is in pvr_inox_check.py"),}
GAP_PP = 3  # arbitrary threshold for calling a gap "meaningful"

rd = pd.read_csv(RDCF)
rows = []
for _, r in rd.iterrows():
    h = HIST.get(r["deal"])
    hist = None
    if h and h["past"]:
        hist = ((h["base"] / h["past"]) ** (1 / h["years"]) - 1) * 100
    base = pd.to_numeric(r["cagr_base_pct"], errors="coerce")
    if pd.isna(base) or hist is None:
        flag = "cannot compare (missing implied or historical growth)"
    elif base > hist + GAP_PP:
        flag = "price assumed FASTER growth than recent history"
    elif base < hist - GAP_PP:
        flag = "price assumed SLOWER growth than recent history"
    else:
        flag = "price roughly in line with recent history"
    rows.append({
        "deal": r["deal"],
        "wacc_pct": r["wacc_pct"],
        "margin_low_pct": r["margin_low_pct"], "cagr_low_pct": r["cagr_low_pct"],
        "margin_base_pct": r["margin_base_pct"], "cagr_base_pct": r["cagr_base_pct"],
        "margin_high_pct": r["margin_high_pct"], "cagr_high_pct": r["cagr_high_pct"],
        "hist_cagr_pct": None if hist is None else round(hist, 1),
        "hist_window": f"{h['past_label']} to {h['base_label']}" if h else "",
        "gap_pp": None if hist is None or pd.isna(base) else round(base - hist, 1),
        "reading": flag,
        "caveat": h["note"] if h else "",
    })

out = pd.DataFrame(rows)
out.to_csv(OUT, index=False)
show = ["deal", "cagr_low_pct", "cagr_base_pct", "cagr_high_pct", "hist_cagr_pct", "gap_pp", "reading"]
print(out[show].to_string(index=False))
print(f"\nSaved to {OUT}")