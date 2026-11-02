from pathlib import Path

import pandas as pd

p = Path(__file__).resolve().parent / "post_close_dates.csv"
df = pd.read_csv(p)

FIX = {
    "PVR-INOX": "2023-02-06",          # scheme effective on filing with the Registrar
    "Adani-Ambuja/ACC": "2022-09-16",  # completion announced by the company
    "Sun Pharma-Ranbaxy": "2015-03-24",
}
for deal, d in FIX.items():
    df.loc[df["deal"] == deal, "close_date"] = d

df.to_csv(p, index=False)
print(df[["deal", "close_date"]].to_string(index=False))