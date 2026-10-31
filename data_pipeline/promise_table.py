from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
TERMS = HERE / "deal_terms.csv"
OUT = HERE.parent / "cache" / "promise_table.csv"

terms = pd.read_csv(TERMS).set_index("deal")


def d(deal, col):
    v = terms.loc[deal, col] if deal in terms.index else None
    return pd.to_datetime(v, errors="coerce")


def row(deal, promise, kind, made, deadline, metric, outcome, evidence, verifiable, status, next_step=""):
    return dict(deal=deal, promise=promise, kind=kind, date_made=made, deadline=deadline, metric=metric,
                outcome=outcome, evidence=evidence, verifiable=verifiable, status=status, next_step=next_step)


def timing(deal, promise, months_text, deadline, source):
    close = d(deal, "close_date")
    if pd.isna(close):
        outcome, status = "close date missing in deal_terms.csv", "to check"
    else:
        outcome = f"Closed {close.date()}"
        status = "met" if close <= deadline else "missed"
    return row(deal, promise, "timing", d(deal, "announce_date").date(), deadline.date(),
               months_text, outcome, f"{source}; close date from deal_terms.csv (verify)", "yes", status)


P = []

# ---- Timing promises (checkable from the dates table) ----
P.append(timing("HDFC-HDFC Bank", "Merger to complete in 15-18 months", "completion by month 18",
                d("HDFC-HDFC Bank", "announce_date") + pd.DateOffset(months=18), "Qatar Tribune / Angel One, Apr 2022"))
P.append(timing("Zomato-Blinkit", "Close in early August 2022", "close by 15 Aug 2022 (my reading of 'early August')",
                pd.Timestamp("2022-08-15"), "Inc42, 24 Jun 2022"))
P.append(timing("Adani-Ambuja/ACC", "Close in the second half of calendar 2022", "close by 31 Dec 2022",
                pd.Timestamp("2022-12-31"), "Groww summary, May 2022"))

# ---- Synergy and performance promises ----
ltim_close = d("LTI-Mindtree", "close_date")
ltim_end = (ltim_close + pd.DateOffset(years=4)).date() if not pd.isna(ltim_close) else None

P.append(row("Sun Pharma-Ranbaxy",
             "US$250m of synergies by year 3 after closing, raised to US$300m by FY18",
             "synergy", "2014-04-06", "2018-03-31", "US$ synergies realised",
             "Management claimed about two-thirds in May 2017. Not confirmed at the FY18 deadline call.",
             "Sun earnings call transcripts (synergy_manual_rows.py); two-thirds seen only in a search extract",
             "no (management claim only)", "not confirmed",
             "Read the full May 2017 transcript before quoting 'two-thirds'"))

P.append(row("LTI-Mindtree",
             "200 bps of margin synergy over 3-4 years",
             "synergy", "2022-05-06", str(ltim_end), "EBITDA margin vs baseline",
             "Q1 FY27 EBITDA margin about 17.75% (EBIT margin 15.5%), about 104 bps below the FY23 baseline in your earlier check. "
             "Q2 FY27 (Sep 2026) results not yet reported when last checked.",
             "Q1 FY27 results via CompoundingAI (EBITDA margin) and DAM Capital note (EBIT margin); Q1 FY26 EBITDA margin 16.8% in the company factsheet. "
             "FY23 may already be a combined-basis year, so the true pre-merger baseline is the combined FY22 margin.",
             "partly (peer benchmark and baseline year needed)", "not delivered so far (window closes Nov 2026)",
             "Compare with TCS, Infosys, HCLTech margin change FY23 to Q1 FY27; compute combined LTI+Mindtree FY22 margin; recheck after Q2 FY27 results"))

P.append(row("Zomato-Blinkit",
             "Blinkit adjusted EBITDA break-even in under 3 years (management called it an educated guess, not guidance)",
             "performance", "2022-06-24", "2025-06-24", "Blinkit adjusted EBITDA",
             "First positive quarter Q3 FY26 (Oct-Dec 2025, Rs 4 cr), about 6 months after the deadline. Rs 37 cr in Q4 FY26, Rs 102 cr in Q1 FY27.",
             "Eternal shareholder letters via Medianama and Moneylife (Jan 2026), Inc42 (Q1 FY27); one blog dates it to Q2 FY25, check the Q3 FY26 letter",
             "yes (company-defined adjusted EBITDA, unaudited)", "missed (about 6 months)",
             "Confirm the quarter in Eternal's own Q3 FY26 shareholder letter"))

P.append(row("PVR-INOX",
             "Rs 225 cr EBITDA synergy over 12-24 months (broker note, not management)",
             "synergy", "2022-03-27", "2025-02-06", "EBITDA synergy",
             "not checked",
             "Source is a broker note; management gave breakeven occupancy falling from about 22% to about 20-20.5% on the Q4 FY23 call",
             "no for the Rs 225 cr; yes for breakeven occupancy", "to check",
             "Check later PVR INOX calls for breakeven occupancy"))

P.append(row("HDFC-HDFC Bank",
             "Revenue, operating-efficiency and underwriting synergies (no figure)",
             "synergy", "2022-04-04", "", "none", "not testable", "No number in the sources collected",
             "no", "not testable", ""))

P.append(row("Adani-Ambuja/ACC",
             "No deal synergy figure; the Rs 500/tonne cost target is not a deal synergy",
             "synergy", "2022-05-15", "", "none", "not testable", "Secondary write-up only; excluded",
             "no", "not testable", ""))

out = pd.DataFrame(P)
OUT.parent.mkdir(exist_ok=True)
out.to_csv(OUT, index=False)
show = ["deal", "kind", "deadline", "outcome", "verifiable", "status"]
print(out[show].to_string(index=False))
print(f"\nSaved to {OUT}")
print("\nStatus counts:\n", out["status"].value_counts().to_string())