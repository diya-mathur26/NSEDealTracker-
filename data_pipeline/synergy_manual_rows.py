from pathlib import Path

import pandas as pd

CACHE = Path(__file__).resolve().parent.parent / "cache"
out_path = CACHE / "synergy_realization.csv"

ROWS = [
    {
        "deal": "Sun Pharma-Ranbaxy",
        "promise": "US$250 million of synergies by the third year after closing (target later raised to US$300 million by FY18)",
        "measure": "Management disclosures (no separate synergy line in the financials)",
        "base_year": None,
        "base_value_pct": None,
        "latest_year": None,
        "latest_value_pct": None,
        "change_bps": None,
        "verdict": "No realised amount found in the sources checked. Feb 2017 call: as per integration plan, confident of the US$300 million target.",
    },
]

new = pd.DataFrame(ROWS)
if out_path.exists():
    try:
        old = pd.read_csv(out_path)
        new = pd.concat([old[~old["deal"].isin(new["deal"])], new], ignore_index=True)
    except pd.errors.EmptyDataError:
        pass
new.to_csv(out_path, index=False)

print(new[["deal", "verdict"]].to_string(index=False))
print(f"\nSaved to {out_path}")