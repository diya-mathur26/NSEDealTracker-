from pathlib import Path

import pandas as pd

CACHE = Path(__file__).resolve().parent.parent / "cache"
SYN_PATH = CACHE / "synergy_realization.csv"
TL_PATH = CACHE / "promise_timeline.csv"


def upsert(path, new):
    """Add rows for these deals, replacing any older rows for the same deals."""
    if path.exists():
        try:
            old = pd.read_csv(path)
            new = pd.concat([old[~old["deal"].isin(new["deal"])], new], ignore_index=True)
        except pd.errors.EmptyDataError:
            pass
    new.to_csv(path, index=False)
    return new


def row(deal, promise, measure, verdict, pct=None):
    return {
        "deal": deal,
        "promise": promise,
        "measure": measure,
        "base_year": None,
        "base_value_pct": None,
        "latest_year": None,
        "latest_value_pct": None,
        "change_bps": None,
        "claimed_realization_pct": pct,
        "verdict": verdict,
    }


# ---------- Synergy realization rows researched by hand ----------
ROWS = [
    row(
        "Sun Pharma-Ranbaxy",
        "US$250 million of synergies by the third year after closing (target raised to US$300 million by FY18)",
        "Management statements on earnings calls (no separate synergy line in the financials)",
        "Management claimed about two-thirds of the US$300 million target achieved in FY17 (May 2017 call) and said in Aug 2017 the benefit may not show separately in the financials. At the FY18 deadline call (May 2018) the synergy was not in the prepared remarks, and asked directly, management did not confirm it was achieved. Claimed figure only, not independently checkable.",
        67,
    ),
    row(
        "HDFC-HDFC Bank",
        "Synergies across revenue opportunities, operating efficiencies and underwriting efficiencies (no figure)",
        "Not testable",
        "No testable figure in the sources collected. Qualitative claims only.",
    ),
    row(
        "Zomato-Blinkit",
        "Faster path to profitability for Blinkit once synergies kick in (no synergy figure)",
        "Not testable",
        "No synergy figure. Management gave an estimate that Blinkit could reach adjusted EBITDA break-even in under 3 years and called it an educated guess, not guidance. Not yet checked against the outcome.",
    ),
    row(
        "PVR-INOX",
        "Revenue and cost synergies (no figure in the announcement)",
        "Not testable",
        "No figure in management documents collected. A broker note reported a Rs 225 crore EBITDA synergy over 12-24 months, not confirmed in management's own words. Possible lead: the Q4 FY23 call mentioned breakeven occupancy moving from about 22% to about 20-20.5%.",
    ),
    row(
        "Adani-Ambuja/ACC",
        "No synergy figure given at the Holcim deal in the sources collected",
        "Not testable",
        "Only figure found is a general cost-reduction target of INR 500 per tonne over two years from a secondary write-up of the Q4 FY26 call. It is not a deal synergy, so it was not tested.",
    ),
]

# ---------- Promise timeline: what management said on each call ----------
# Paraphrased from Sun Pharma's transcripts on sunpharma.com. Several rows come from
# partial search extracts, so read the full PDFs before quoting anything in the write-up.
TL = "Sun Pharma-Ranbaxy"
TIMELINE = [
    (TL, "Q4 FY15", "2015-05-29", "US$250 million", "Still targeting US$250 million in the third year after closing", "Earnings-Call-Transcript-19.pdf"),
    (TL, "Q1 FY16", "2015-08-11", "US$300 million", "Said the synergy guidance had been raised to US$300 million. The MD said facility re-certification is not built into the number", "Earnings-Call-Transcript-11.pdf"),
    (TL, "Q2 FY16", "", "FY18 (amount not in extract)", "Integration ahead of track, synergies to come early, full value by FY18", "Earnings-Call-Transcript-13.pdf"),
    (TL, "Q3 FY16", "2016-02-12", "US$300 million by FY18", "Committed to US$300 million by FY18, integration on track", "Earnings-Call-Transcript-14.pdf"),
    (TL, "Q2 FY17", "", "US$300 million by FY18", "Synergies gaining momentum, on track for the target", "Earnings-Call-Transcript-9.pdf"),
    (TL, "Q3 FY17", "2017-02-14", "US$300 million by FY18", "Accrual as per the integration plan, confident of the target", "Earnings-Call-Transcript-10.pdf"),
    (TL, "Q4 FY17", "2017-05-26", "about two-thirds achieved", "Said about two-thirds of the US$300 million was achieved in FY17 and called the synergies recurring (from a search extract, full transcript not read)", "FY17-Q4-Earnings-Call-Transcript.pdf"),
    (TL, "Q1 FY18", "2017-08-11", "US$300 million by FY18", "On track, but said the synergy benefit is funding the specialty business so it may not be visible separately in the financials. One extract also had a line that some benefit is lost to pricing pressure", "Earnings-Call-Transcript-3.pdf"),
    (TL, "Q4 FY18", "2018-05-25", "none given", "Synergy not in the prepared remarks. Asked by an analyst whether the US$300 million was realised, the MD said it was too complex for a call and that some things worked and some did not. No confirmation of the target", "FY18-Q4-Earnings-Call-Transcript.pdf"),
]
timeline = pd.DataFrame(
    TIMELINE,
    columns=["deal", "call", "date", "target_stated", "what_management_said", "source"],
)

syn = upsert(SYN_PATH, pd.DataFrame(ROWS))
tl = upsert(TL_PATH, timeline)

print(syn[["deal", "measure"]].to_string(index=False))
print(f"\n{len(syn)} deals in the synergy table, {len(tl)} timeline rows.")
print(f"Saved to {SYN_PATH}\nSaved to {TL_PATH}")