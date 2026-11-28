
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "cache"

SYN_PATH = CACHE / "synergy_realization.csv"
TL_PATH = CACHE / "promise_timeline.csv"

CACHE.mkdir(parents=True, exist_ok=True)


def upsert(path, new):
    """Replace rows for researched deals while preserving other deals."""
    if path.exists():
        try:
            old = pd.read_csv(path)
            if "deal" in old.columns:
                old = old[~old["deal"].isin(new["deal"])]
                new = pd.concat([old, new], ignore_index=True, sort=False)
        except (pd.errors.EmptyDataError, pd.errors.ParserError):
            pass

    new.to_csv(path, index=False)
    return new


def synergy_row(deal, promise, measure, verdict, pct=None):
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


# ============================================================
# SYNERGY REALIZATION LEDGER
# ============================================================

ROWS = [
    synergy_row(
        "Sun Pharma-Ranbaxy",
        (
            "Announcement commitment: US$250 million of revenue and "
            "operating synergies by the third year after closing. "
            "Management subsequently discussed a US$300 million target "
            "for FY18."
        ),
        "Management statements in FY17 and FY18 earnings calls. "
        "No independently reconciled synergy line identified.",
        (
            "PARTIALLY REPORTED, NOT INDEPENDENTLY VERIFIED. "
            "In the May 2017 Q4 FY17 call, management said approximately "
            "two-thirds of the US$300 million target had been achieved "
            "in FY17. Management said the benefits helped fund specialty "
            "pipeline investment. In the May 2018 Q4 FY18 call, an analyst "
            "asked whether the US$300 million had been realised. The MD "
            "described the acquisition as complex and said some things "
            "worked and some did not, but did not provide a numerical "
            "confirmation. The two-thirds figure is a management claim, "
            "not an independently verified outcome."
        ),
        66.7,
    ),

    synergy_row(
        "Zomato-Blinkit",
        (
            "No quantified acquisition synergy commitment in the "
            "shareholder Q&A. Management discussed a possible faster "
            "path to Blinkit profitability through operating leverage "
            "and synergies with Zomato."
        ),
        "Shareholder Q&A dated June 2022 and Q1 FY23 earnings call "
        "dated August 2, 2022.",
        (
            "NO QUANTIFIED SYNERGY OUTCOME ESTABLISHED BY THESE SOURCES. "
            "The shareholder Q&A said a meaningful number of dark stores "
            "could reach contribution break-even within about a year. "
            "It also said Blinkit could potentially reach adjusted EBITDA "
            "break-even in less than three years, explicitly describing "
            "this as an educated guess, not guidance. In August 2022, "
            "management revised the estimated total investment required "
            "for Blinkit to reach break-even from US$400 million to "
            "approximately US$320 million, starting January 2022. "
            "The call did not provide a specific break-even quarter."
        ),
    ),

    synergy_row(
        "HDFC-HDFC Bank",
        "Qualitative revenue, operating and underwriting synergies; no quantified target in the sources recorded.",
        "No quantified measure available.",
        "Not testable from the current evidence set. Do not assign a numerical realization percentage.",
    ),

    synergy_row(
        "PVR-INOX",
        "Revenue and cost synergies; no quantified commitment established in the management documents currently recorded.",
        "No quantified management measure available.",
        "Not testable from the current evidence set. Broker estimates must not be represented as management commitments.",
    ),

    synergy_row(
        "Adani-Ambuja/ACC",
        "No quantified deal-specific synergy commitment established in the current evidence set.",
        "No quantified deal-specific measure available.",
        "Not testable. General cost-reduction targets must not be labelled as acquisition synergies without evidence linking them to this transaction.",
    ),
]


# ============================================================
# MANAGEMENT PROMISE TIMELINE
# Only entries grounded in the uploaded primary documents.
# ============================================================

TIMELINE = [
    {
        "deal": "Sun Pharma-Ranbaxy",
        "call": "Acquisition announcement",
        "date": "2014-04-06",
        "target_stated": "US$250 million by third year after closing",
        "what_management_said": (
            "The announcement stated that the combination was expected "
            "to generate US$250 million of revenue and operating synergies "
            "by the third year after closing, primarily through topline "
            "growth, procurement and supply-chain efficiencies."
        ),
        "source": "01_announcement_press_release.pdf",
    },
    {
        "deal": "Sun Pharma-Ranbaxy",
        "call": "Q4 FY17",
        "date": "2017-05-26",
        "target_stated": "US$300 million target; approximately two-thirds achieved",
        "what_management_said": (
            "Management reported that about two-thirds of the US$300 "
            "million synergies had been achieved in FY17. It said the "
            "benefits helped mitigate business challenges and fund "
            "future specialty-pipeline investment. This is a management "
            "reported figure, not an independently verified realization."
        ),
        "source": "04_q4fy17_earnings_call.pdf",
    },
    {
        "deal": "Sun Pharma-Ranbaxy",
        "call": "Q4 FY18",
        "date": "2018-05-25",
        "target_stated": "US$300 million target; numerical outcome not confirmed",
        "what_management_said": (
            "An analyst asked whether the US$300 million synergy target "
            "had been realised after three years. The MD described the "
            "acquisition as complex, said some things worked and some "
            "did not, and did not provide a numerical confirmation "
            "of target achievement."
        ),
        "source": "05_q4fy18_earnings_call.pdf",
    },
    {
        "deal": "Zomato-Blinkit",
        "call": "Shareholder Q&A",
        "date": "2022-06-24",
        "target_stated": (
            "Possible contribution break-even for a meaningful number "
            "of dark stores within about one year; possible adjusted "
            "EBITDA break-even in less than three years"
        ),
        "what_management_said": (
            "Management said a meaningful number of dark stores should "
            "become contribution break-even within the next year or so. "
            "It said Blinkit could potentially become adjusted EBITDA "
            "break-even in less than three years, while explicitly "
            "calling this an educated guess and not guidance."
        ),
        "source": "01_shareholder_qa_letter.pdf",
    },
    {
        "deal": "Zomato-Blinkit",
        "call": "Q1 FY23 earnings call",
        "date": "2022-08-02",
        "target_stated": (
            "Estimated total investment to reach Blinkit break-even "
            "revised from US$400 million to approximately US$320 million"
        ),
        "what_management_said": (
            "Management said the estimated investment required for "
            "Blinkit to reach break-even had been reduced from "
            "US$400 million to approximately US$320 million, measured "
            "from January 2022. It said it did not have enough visibility "
            "to estimate the quarter in which Blinkit would break even."
        ),
        "source": "02_q1fy23_concall_transcript.pdf",
    },
]

timeline = pd.DataFrame(TIMELINE)

# Save the two research tables.
synergy = upsert(SYN_PATH, pd.DataFrame(ROWS))
timeline = upsert(TL_PATH, timeline)

print("=" * 88)
print("NSEDealTracker — MANAGEMENT PROMISE EVIDENCE")
print("=" * 88)

print("\nSYNERGY REALIZATION")
print(
    synergy[["deal", "claimed_realization_pct", "verdict"]]
    .to_string(index=False)
)

print("\nPROMISE TIMELINE")
print(
    timeline[["deal", "call", "date", "target_stated"]]
    .to_string(index=False)
)

print("\n" + "=" * 88)
print(f"Synergy rows: {len(synergy)}")
print(f"Timeline rows: {len(timeline)}")
print(f"Saved: {SYN_PATH}")
print(f"Saved: {TL_PATH}")
print("=" * 88)
