from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parent.parent / "cache" / "comp_promise_table.csv"


def row(deal, promise, kind, made, deadline, outcome, evidence, status, next_step=""):
    return dict(deal=deal, promise=promise, kind=kind, date_made=made, deadline=deadline,
                outcome=outcome, evidence=evidence, status=status, next_step=next_step)


R = []

# ---------- UltraTech / Century ----------
made, closed = pd.Timestamp("2018-05-21"), pd.Timestamp("2019-10-01")
R.append(row("UltraTech-Century Cement",
             "Deal to complete within 6-9 months of announcement (company, May 2018)", "timing",
             str(made.date()), str((made + pd.DateOffset(months=9)).date()),
             f"Completed 1 Oct 2019, about {(closed - made).days / 30.44:.0f} months after announcement; NCLT approval came on 8 July 2019.",
             "UltraTech announcement (Business Today, 21 May 2018); Marketscreener completion note",
             "missed (about 7 months late)"))
R.append(row("UltraTech-Century Cement",
             "Overall integration complete by end of Q2 FY21 (company, Dec 2019 results)", "performance",
             "2020-01", "2020-09-30",
             "By May 2020 the company moved the date to end of Q3 FY21, a one-quarter slip. Final outcome not checked.",
             "UltraTech Q3 FY20 release (Jan 2020); Business Standard on Q4 FY20 results (May 2020)",
             "slipped one quarter (final outcome to check)", "Check the FY21 annual report"))

# ---------- Vodafone / Idea ----------
R.append(row("Vodafone-Idea",
             "Rs 14,000 cr a year of cost and capex synergies by the fourth full year after completion, of which Rs 8,400 cr "
             "opex (joint announcement, 2017)", "synergy",
             "2017-03-20", "2022-09",
             "Management said in April 2019 it expected the Rs 8,400 cr of cost synergy in 2020-21, two years early, and "
             "reported about Rs 3,000 cr of it in the December 2018 quarter. Final achievement not confirmed.",
             "Vodafone Group press release; Voice&Data (31 Aug 2018); Business Standard (21 Apr 2019)",
             "to check", "Check FY21-FY23 annual reports"))

# ---------- Tata Steel / Bhushan ----------
R.append(row("Tata Steel-Bhushan",
             "Integration to deliver synergies over the next 24 months (Tata Steel, 13 Aug 2018)", "synergy",
             "2018-08-13", "2020-08-13",
             "No figure given. Turnaround visible: loss before exceptional items fell from Rs 5,791 cr to Rs 1,264 cr in FY19; "
             "EBITDA per tonne Rs 8,616 in FY19.",
             "Tata Steel Q1 FY19 release; CARE Ratings (Dec 2019); Business Today",
             "not testable (no figure)"))

# ---------- Bharti Airtel / Tata Tele ----------
R.append(row("Bharti Airtel-Tata Tele",
             "'Significant synergies' (S. B. Mittal, 12 Oct 2017); no figure or deadline", "synergy",
             "2017-10-12", "",
             "No figure, so it can't be tested. Completion followed about 18 months of regulatory approvals.",
             "Bharti Airtel announcement (12 Oct 2017); Mobile World Live on completion",
             "not testable (no figure)"))

# ---------- ICICI Lombard / Bharti AXA ----------
R.append(row("ICICI Lombard-Bharti AXA",
             "Deal expected to close by Q4 2021 (AXA release, Aug 2020)", "timing",
             "2020-08-21", "2021-12-31",
             "Completed 8 Sep 2021 (IRDAI final approval 3 Sep), about 4 months early.",
             "AXA press release (Aug 2020); Marketscreener completion note (7 Sep 2021)",
             "met (about 4 months early)"))
R.append(row("ICICI Lombard-Bharti AXA",
             "Synergies of about Rs 200 cr (EY case study; no deadline, not a company commitment)", "synergy",
             "2020-08-21", "",
             "No deadline and a secondary source. FY22 combined ratio was 104.5% against 97.9% a year earlier, "
             "with Bharti AXA's at about 120%.",
             "EY case study; ICICI Lombard Q3 FY22 results coverage",
             "not testable (secondary estimate, no deadline)"))

# ---------- HDFC Life / Exide Life ----------
R.append(row("HDFC Life-Exide Life",
             "Acquisition expected to complete before 30 June 2022 (HDFC Life, 3 Sep 2021)", "timing",
             "2021-09-03", "2022-06-30",
             "Acquisition completed 1 Jan 2022, about 6 months early. The later merger of Exide Life into HDFC Life is not "
             "covered here.",
             "HDFC Life announcement (Business Today, 3 Sep 2021); Marketscreener completion note",
             "met (about 6 months early)", "Verify the completion date and the later merger date"))

# ---------- Not yet searched ----------
for d in ["IndusInd-BFIL", "Torrent-Curatio", "Tata Consumer-Capital Foods", "Piramal-DHFL",
          "ONGC-HPCL", "Wipro-Capco", "Reliance-Metro C&C"]:
    R.append(row(d, "", "", "", "", "", "", "not yet searched"))

df = pd.DataFrame(R)
OUT.parent.mkdir(exist_ok=True)
df.to_csv(OUT, index=False)
print(df[["deal", "kind", "deadline", "status"]].to_string(index=False))
print(f"\nSaved to {OUT}")
print(f"\nDeals covered: {df['deal'].nunique()} (JSW Steel / Bhushan Power excluded: the Supreme Court voided the deal)")
print("Status counts:\n", df["status"].value_counts().to_string())