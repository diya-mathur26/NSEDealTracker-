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
             "Management said about two-thirds of the US$300m was achieved in FY17 (Q4 FY17 call, May 2017, confirmed in the transcript). "
             "At the FY18 deadline call (May 2018) the synergy was not in the prepared remarks, and when an analyst asked about the "
             "three-year record, management declined to give detail and did not confirm the target.",
             "Sun Pharma earnings call transcripts, Q4 FY17 and Q4 FY18 (read in full). The target was never clearly defined: "
             "revenue vs operating synergy, cumulative vs year-3 run rate.",
             "no (management claim only)", "not confirmed",
             "Save the two transcripts in rag_documents; extend the promise timeline"))

P.append(row("LTI-Mindtree",
             "200 bps of margin synergy over 3-4 years",
             "synergy", "2022-05-06", str(ltim_end), "EBIT margin vs pre-merger baseline",
             "Q2 FY27 (reported 16 Oct 2026) EBIT margin 15.6% (15.5% in Q1). The pre-merger combined FY22 margin was 17.8% and FY23 was "
             "16.2%, so the margin is about 220 bps below the pre-merger baseline and about 60 bps below FY23. Management's own "
             "medium-term aspiration was 17-18%.",
             "Company results (FY23 16.2% vs 17.8% in FY22) and Q2 FY27 coverage. Peers over a similar window: TCS -10, Infosys +10, "
             "HCLTech -130 bps, so the sector does not explain the whole fall; peer-adjusted shortfall about 250 bps.",
             "partly (three peers; Q2 FY27 from press, not the company factsheet)",
             "not delivered (last reading inside the window, which closes 14 Nov 2026)",
             "Confirm 15.6% in the company's Q2 FY27 factsheet"))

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