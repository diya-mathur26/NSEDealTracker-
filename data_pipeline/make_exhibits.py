from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "exhibits"
OUT.mkdir(exist_ok=True)

# ---- Exhibit 1: growth the price required vs the target's prior record ----
pt = pd.read_csv(ROOT / "cache" / "price_test.csv").dropna(subset=["cagr_base_pct", "hist_cagr_pct"])
fig, ax = plt.subplots(figsize=(8, 3.8))
y = range(len(pt))
ax.barh([i + 0.2 for i in y], pt["cagr_base_pct"], height=0.38, label="Required by the price (base margin)", color="#1f3b5c")
ax.barh([i - 0.2 for i in y], pt["hist_cagr_pct"], height=0.38, label="Target's prior record", color="#9aa9b8")
ax.set_yticks(list(y)); ax.set_yticklabels(pt["deal"])
ax.invert_yaxis(); ax.set_xlabel("Revenue CAGR, %")
ax.set_title("Growth the price required vs the target's prior record")
ax.legend(frameon=False, loc="lower right")
fig.text(0.01, 0.01, "PVR / INOX shown on an FY20 base; from FY22 the price required 52-81%. Source: reverse_dcf.py, price_test.py",
         fontsize=7, color="gray")
fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(OUT / "implied_vs_prior_growth.png", dpi=160); plt.close(fig)


# ---- Exhibit 2: promise outcomes (flagship deals) ----
def bucket(s):
    s = str(s).lower()
    if s.startswith("largely met"): return "Largely met (company-reported)"
    if s.startswith("not clearly met"): return "Not clearly met"
    if s.startswith("not confirmed"): return "Unconfirmed (management claim)"
    if s.startswith("not testable"): return "No figure given"
    if s.startswith("not delivered") or s.startswith("missed"): return "Missed / not delivered"
    if s.startswith("met"): return "Met"
    return "Unresolved"


order = ["Met", "Largely met (company-reported)", "Not clearly met", "Unconfirmed (management claim)",
         "Missed / not delivered", "No figure given", "Unresolved"]
pr = pd.read_csv(ROOT / "cache" / "promise_table.csv")
counts = pr["status"].map(bucket).value_counts().reindex(order).fillna(0)
counts = counts[counts > 0]
fig, ax = plt.subplots(figsize=(8, 3.6))
ax.barh(counts.index, counts.values, color="#1f3b5c")
ax.invert_yaxis(); ax.set_xlabel("Number of promises")
ax.set_title("Outcome of the ten promises logged across the six flagship deals")
for i, v in enumerate(counts.values):
    ax.text(v + 0.05, i, int(v), va="center")
fig.text(0.01, 0.01, "Source: promise_table.py", fontsize=7, color="gray")
fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(OUT / "promise_outcomes.png", dpi=160); plt.close(fig)
print("Saved exhibits to", OUT)