import io
import math
import subprocess
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "cache"
FLAG = CACHE / "post_close_tracker_flagship.csv"


def rel24_col(df):
    return next(c for c in df.columns if "relative" in c.lower() and "24" in c)


def sign_test_p(k, n):
    """Two-sided p for k of n against a fair coin."""
    tail = sum(math.comb(n, i) for i in range(max(k, n - k), n + 1)) / 2 ** n
    return min(1.0, 2 * tail)


# ---- flagship: old (last commit) vs new ----
new = pd.read_csv(FLAG)
rc = rel24_col(new)
try:
    old_txt = subprocess.run(["git", "-C", str(ROOT), "show", "HEAD:cache/post_close_tracker_flagship.csv"],
                             capture_output=True, text=True, check=True).stdout
    old = pd.read_csv(io.StringIO(old_txt))
    cmp = new[["deal", rc]].merge(old[["deal", rel24_col(old)]], on="deal", suffixes=("_new", "_old"))
    cmp.columns = ["deal", "new_rel24", "old_rel24"]
    cmp["changed_side"] = (cmp.new_rel24 < 0) != (cmp.old_rel24 < 0)
    print("Flagship 24-month relative return, old vs new:")
    print(cmp.round(3).to_string(index=False))
except Exception as e:
    print("Could not read the old file from git:", e)

flag_trail = int((new[rc] < 0).sum())
print(f"\nFlagship trailing the Nifty at 24 months: {flag_trail} of {len(new)}")

# ---- comp-set ----
others = [p for p in CACHE.glob("post_close_tracker*.csv") if p.name != FLAG.name]
if not others:
    raise SystemExit("No comp-set tracker file found in cache/. Rerun post_close_tracker_compset.py first.")
comp = pd.concat([pd.read_csv(p) for p in others], ignore_index=True)
cc = rel24_col(comp)
comp = comp.dropna(subset=[cc])
comp = comp[~comp["deal"].str.contains("Bhushan|DHFL", case=False, na=False)]
comp_trail = int((comp[cc] < 0).sum())
print(f"Comp-set trailing (excluding Bhushan and DHFL): {comp_trail} of {len(comp)}")

k, n = flag_trail + comp_trail, len(new) + len(comp)
p = sign_test_p(k, n)
print(f"\nTOTAL: {k} of {n} trailed the Nifty at 24 months ({k / n:.0%}); two-sided sign test p = {p:.2f}")
print("\nREADME wording:")
print(f'- Post-close: {k} of the {n} deals with usable price data trailed the Nifty 50 at 24 months.')
print(f'  A sign test against a coin flip gives p of about {p:.2f}, and the deals overlap in time and sector.')