from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parent.parent / "cache" / "accretion_dilution_progress.csv"


def compute_eps(net_profit_crore, shares_mn):
    """EPS in Rs from net profit in Rs crore and shares in millions."""
    return (net_profit_crore * 10) / shares_mn


def eps_from(case, side):
    if f"{side}_eps" in case:
        return case[f"{side}_eps"]
    return compute_eps(case[f"{side}_profit"], case[f"{side}_shares_mn"])


# Each case compares two EPS figures. The "reading" says what the comparison does and does not show.
CASES = [
    dict(
        deal="Sun Pharma-Ranbaxy", basis="Reported EPS",
        pre_label="FY14, Sun alone", post_label="FY15, merged",
        pre_profit=3141.47, pre_shares_mn=2071.2, post_profit=4540.60, post_shares_mn=2406.2,
        claim="Accretive to cash EPS in the first full year (direction only, no figure)",
        reading="EPS change across the merger year, NOT accretion. FY14 profit was cut by a Rs 2,517 cr "
                "Protonix provision, which flatters the change.",
    ),
    dict(
        deal="Sun Pharma-Ranbaxy", basis="FY14 profit adjusted for the Protonix provision (company figure)",
        pre_label="FY14 adjusted, Sun alone", post_label="FY15, merged",
        pre_profit=5722.0, pre_shares_mn=2071.2, post_profit=4540.60, post_shares_mn=2406.2,
        claim="Accretive to cash EPS in the first full year (direction only, no figure)",
        reading="On the adjusted base EPS fell, but FY15 also carried one-offs and merger effects, so this "
                "is not clean either. The base year is distorted, so neither figure measures accretion.",
    ),
    dict(
        deal="HDFC-HDFC Bank", basis="Same-year: FY23 pro-forma vs HDFC Bank consolidated FY23",
        pre_label="FY23, HDFC Bank consolidated", post_label="FY23 pro-forma, merged",
        pre_eps=82.44, post_profit=60348, post_shares_mn=7530,
        claim="Not sourced",
        reading="Like-for-like: same year, merged vs bank alone. About neutral to slightly dilutive.",
    ),
    dict(
        deal="HDFC-HDFC Bank", basis="Same-year: FY23 pro-forma vs HDFC Bank standalone basic EPS FY23",
        pre_label="FY23, HDFC Bank standalone", post_label="FY23 pro-forma, merged",
        pre_eps=79.25, post_profit=60348, post_shares_mn=7530,
        claim="Not sourced",
        reading="Like-for-like on a standalone baseline. About neutral to slightly accretive.",
    ),
    dict(
        deal="HDFC-HDFC Bank", basis="REFERENCE ONLY: FY22 EPS vs FY23 pro-forma (different years)",
        pre_label="FY22, HDFC Bank", post_label="FY23 pro-forma, merged",
        pre_eps=68.6, post_profit=60348, post_shares_mn=7530,
        claim="Not sourced",
        reading="Do NOT report as accretion. HDFC Bank's own standalone EPS rose from 66.80 to 79.25 over "
                "the same year with no merger.",
    ),
    dict(
        deal="PVR-INOX", basis="Reported loss per share, FY22 vs FY24 (different years)",
        pre_label="FY22, PVR standalone (Covid year)", post_label="FY24, merged (first full year)",
        pre_eps=-80.1, post_eps=-3.26,
        claim="Rs 225 cr EBITDA synergy over 12-24 months (broker note, not management)",
        reading="Mostly recovery from Covid between FY22 and FY24, NOT accretion. Percentage change is not "
                "meaningful on a negative base.",
    ),
]

rows = []
for c in CASES:
    pre, post = eps_from(c, "pre"), eps_from(c, "post")
    change = post - pre
    pct = (change / pre * 100) if pre > 0 else None
    print(f"\n{c['deal']} | {c['basis']}")
    print(f"  {c['pre_label']}: Rs {pre:.2f}   ->   {c['post_label']}: Rs {post:.2f}")
    print(f"  Change: Rs {change:+.2f}" + (f"  ({pct:+.1f}%)" if pct is not None else "  (percentage not meaningful)"))
    print(f"  Reading: {c['reading']}")
    rows.append(dict(
        deal=c["deal"], basis=c["basis"], pre_year=c["pre_label"], post_year=c["post_label"],
        pre_eps=round(pre, 2), post_eps=round(post, 2), eps_change=round(change, 2),
        pct_change=None if pct is None else round(pct, 1),
        management_claim=c["claim"], reading=c["reading"],
    ))

OUT.parent.mkdir(exist_ok=True)
pd.DataFrame(rows).to_csv(OUT, index=False)
print(f"\nSaved to {OUT}")