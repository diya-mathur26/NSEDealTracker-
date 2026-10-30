from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
IMPLIED = HERE.parent / "cache" / "reverse_dcf.csv"
ACTUALS = HERE / "actuals.csv"
OUT = HERE.parent / "cache" / "actual_vs_implied.csv"

TEMPLATE = """deal,base_year,latest_year,rev_base_cr,rev_latest_cr,latest_ebit_margin_pct,source
Sun Pharma-Ranbaxy,2013,2016,,,,
Zomato-Blinkit,2022,2026,,,,
LTI-Mindtree,2022,2026,,,,
PVR-INOX,2020,2026,,,,
"""

TOL = 3.0


def verdict(actual, implied):
    if actual >= implied + TOL:
        return "ahead of what the price needed"
    if actual <= implied - TOL:
        return "behind what the price needed"
    return "in line"


def main():
    if not ACTUALS.exists():
        ACTUALS.write_text(TEMPLATE)
        print(f"Created {ACTUALS}. Fill the blank columns, then rerun.")
        return

    imp = pd.read_csv(IMPLIED)
    act = pd.read_csv(ACTUALS).dropna(subset=["rev_base_cr", "rev_latest_cr"])
    if act.empty:
        print("actuals.csv has no filled rows yet.")
        return

    rows = []
    for _, a in act.iterrows():
        years = a["latest_year"] - a["base_year"]
        cagr = ((a["rev_latest_cr"] / a["rev_base_cr"]) ** (1 / years) - 1) * 100
        m = imp[imp["deal"] == a["deal"]]
        if m.empty:
            print(f"{a['deal']}: not in reverse_dcf.csv, skipped")
            continue
        m = m.iloc[0]
        rows.append({
            "deal": a["deal"],
            "years_observed": years,
            "actual_cagr_pct": round(cagr, 1),
            "implied_cagr_base_pct": m["cagr_base_pct"],
            "target_margin_base_pct": m["margin_base_pct"],
            "actual_ebit_margin_pct": a.get("latest_ebit_margin_pct"),
            "growth_verdict": verdict(cagr, m["cagr_base_pct"]) if pd.notna(m["cagr_base_pct"]) else "implied growth out of range",
        })

    out = pd.DataFrame(rows)
    OUT.parent.mkdir(exist_ok=True)
    out.to_csv(OUT, index=False)
    print(out.to_string(index=False))
    print(f"\nSaved to {OUT}")


if __name__ == "__main__":
    main()
