from pathlib import Path

import pandas as pd
import yfinance as yf

HERE = Path(__file__).resolve().parent
CACHE = HERE.parent / "cache"

DEAL = "LTI-Mindtree"
TICKER = "LTM.NS"
PROMISE_BPS = 200
PROMISE_TEXT = "Margin synergy of 200 basis points, over the next three to four years"

fin = yf.Ticker(TICKER).financials
if "EBITDA" not in fin.index or "Total Revenue" not in fin.index:
    raise SystemExit("yfinance has no EBITDA or revenue rows for this ticker right now.")

m = pd.DataFrame({
    "revenue": fin.loc["Total Revenue"],
    "ebitda": fin.loc["EBITDA"],
}).dropna()
m.index = [d.year for d in m.index]
m = m.sort_index()
m["ebitda_margin_pct"] = (m["ebitda"] / m["revenue"] * 100).round(2)

print(f"{DEAL}: EBITDA margin by fiscal year (March year-end)")
print(m[["ebitda_margin_pct"]].to_string())

base_year, latest_year = int(m.index[0]), int(m.index[-1])
base = float(m["ebitda_margin_pct"].iloc[0])
latest = float(m["ebitda_margin_pct"].iloc[-1])
change_bps = round((latest - base) * 100)

if change_bps <= 0:
    verdict = "No improvement visible so far"
else:
    verdict = f"{change_bps / PROMISE_BPS:.0%} of the promised 200 bps visible so far"

print(f"\nFY{base_year}: {base}%  ->  FY{latest_year}: {latest}%   change: {change_bps:+d} bps")
print(f"Promised: +{PROMISE_BPS} bps")
print(f"Verdict: {verdict}")
print("\nCaveats:")
print("- yfinance EBITDA includes depreciation add-back; the company may have meant EBIT margin.")
print("- The quote gives no baseline year, so the first available year is used.")
print("- The 3-4 year window runs to about late 2026 or 2027, so this is a check so far, not final.")
print("- Margin moves also reflect demand, wages and rupee moves, not only synergies.")

row = {
    "deal": DEAL,
    "promise": PROMISE_TEXT,
    "measure": "EBITDA margin (yfinance)",
    "base_year": base_year,
    "base_value_pct": base,
    "latest_year": latest_year,
    "latest_value_pct": latest,
    "change_bps": change_bps,
    "verdict": verdict,
}
out_path = CACHE / "synergy_realization.csv"
new = pd.DataFrame([row])
if out_path.exists():
    try:
        old = pd.read_csv(out_path)
        new = pd.concat([old[old["deal"] != DEAL], new], ignore_index=True)
    except pd.errors.EmptyDataError:
        pass
new.to_csv(out_path, index=False)
print(f"\nSaved to {out_path}")