from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
CACHE = HERE.parent / "cache"

# promoter_shareholding.csv has notes with commas in them, so pandas can't read it
# directly. Split each line on the first 7 commas only; the rest is the notes field.
with open(HERE / "promoter_shareholding.csv", encoding="utf-8-sig") as f:
    lines = [ln.rstrip("\n") for ln in f if ln.strip()]
header = lines[0].split(",", 7)
rows = []
for ln in lines[1:]:
    parts = ln.split(",", 7)
    parts += [""] * (8 - len(parts))
    rows.append(dict(zip(header, parts)))
prom = pd.DataFrame(rows)
for c in ["promoter_pct_pre_2q", "promoter_pct_announcement", "promoter_pct_post_2q"]:
    prom[c] = pd.to_numeric(prom[c], errors="coerce")

track = pd.read_csv(CACHE / "post_close_tracker_flagship.csv")
df = prom.merge(
    track[["deal", "relative_return_12mo", "relative_return_24mo"]],
    on="deal", how="left",
)

df["change_pp"] = (df["promoter_pct_post_2q"] - df["promoter_pct_pre_2q"]).round(2)
# Adani held nothing before the deal (Holcim did), so there is no "before" to compare.
df.loc[(df["promoter_pct_pre_2q"] == 0) & (df["promoter_pct_post_2q"] > 0), "change_pp"] = float("nan")
df["rel_12mo_pct"] = (df["relative_return_12mo"] * 100).round(1)
df["rel_24mo_pct"] = (df["relative_return_24mo"] * 100).round(1)

# Hand-written reading of each row. The before/after change is mostly merger
# mechanics (new shares issued, or two companies combined), not insider trading.
READING = {
    "HDFC-HDFC Bank": ("No promoter", "Institutionally held, nothing to track."),
    "Zomato-Blinkit": ("No promoter", "Founder holds about 4%, not classed as promoter."),
    "PVR-INOX": ("Mechanical", "Compares PVR alone with the merged company. Reported later: Bijli family trimmed 0.33% (Aug 2024)."),
    "Sun Pharma-Ranbaxy": ("Mechanical", "Dilution from the all-stock deal. Post figure is an estimate, verify on Screener. Reports say the Shanghvi family later bought Daiichi's exiting stake, not verified."),
    "Adani-Ambuja/ACC": ("Real signal, later", "Stake flat through close, then raised to 70.3% in April 2024, outside the 2-quarter window."),
    "LTI-Mindtree": ("Mechanical", "Compares LTI alone (about 75%) with the merged company. Post figure assumed equal to announcement, verify."),
}
df["type"] = df["deal"].map(lambda d: READING.get(d, ("", ""))[0])
df["reading"] = df["deal"].map(lambda d: READING.get(d, ("", ""))[1])

out = df[[
    "deal", "promoter_pct_pre_2q", "promoter_pct_announcement", "promoter_pct_post_2q",
    "change_pp", "rel_12mo_pct", "rel_24mo_pct", "type", "reading",
]]
out.to_csv(CACHE / "promoter_overlay.csv", index=False)

print(out.drop(columns=["reading"]).to_string(index=False))
print("\nReading notes:")
for _, r in out.iterrows():
    print(f"- {r['deal']}: {r['reading']}")