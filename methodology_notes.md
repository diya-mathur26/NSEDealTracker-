# Methodology Notes

## HDFC Bank â€” Excluded from standard DCF/WACC

HDFC Bank is deliberately excluded from the standard FCFF DCF + WACC framework used for the other 5 flagship deals.

**Reasoning:** For a bank, "debt" in the WACC sense (bonds/loans for financing operations) is not
economically the same as deposits (the bank's core raw material, not financing). A standard
DCF assumes operating cash flow can be cleanly separated from financing cash flow â€” this
assumption breaks down for banks, where lending IS the operation, not a use of separately-raised capital.

**Standard equity research practice for banks:** valuation is done via a
**Dividend Discount Model (DDM)** or **Excess Return / Residual Income Model**, not FCFF DCF.

**Action:** HDFC Bank will receive DDM-style valuation treatment in Phase 3, tracked separately
from the other 5 flagship deals' standard DCF.

## Adani-Ambuja/ACC â€” Cost of Debt anomaly, resolved

yfinance's totalDebt field (Rs 866cr) is ~32x higher than the company's actual reported debt
(Rs 26.8cr per FY24-25 annual report; CRISIL AAA-rated, explicitly "debt-free"). Likely cause:
yfinance bundling lease liabilities or other non-core items into totalDebt.

Resolution: since real debt is negligible relative to Rs 63,811cr net worth, D/V is treated as
~0 for this deal's WACC. Cost of Equity (CAPM) alone effectively determines WACC here -
the Cost of Debt computation is not used for this company.

## Adani-Ambuja/ACC â€” Excluded from standard Accretion/Dilution

Adani (the acquirer) is a private conglomerate SPV, not a publicly-traded entity issuing
its own shares in this deal. AMBUJACEM.NS is the TARGET, not a post-merger combined
survivor. There is no acquirer-side EPS to test for accretion/dilution - this transaction
is structurally a majority-stake cash purchase, not a share-for-share or debt-financed
merger with a continuing combined public entity.

**Action:** Excluded from Phase 4. The other 4 clean mergers (HDFC-HDFC Bank, PVR-INOX,
Sun Pharma-Ranbaxy, LTI-Mindtree) plus a best-effort Zomato-Blinkit (private target,
limited data) proceed with standard A/D analysis.

## Phase 6 Addition (forward-looking, not yet built): Promise Decay Timeline

Standard "claimed vs. delivered" checks a synergy claim ONCE at a single post-close point.
Instead, track the SAME claim across multiple concalls over time (announcement -> Q2 -> Q4
-> Year 1 -> Year 2) per flagship deal, watching how management's language evolves -
does a specific number quietly become "on track," then "reassessing," then disappear
entirely from the transcript?

**Why this over other differentiators considered:** reuses data already being collected
for Phase 6 (concall transcripts) rather than requiring a new data source; produces a
narrative finding ("watch the story change in real time") rather than a static table,
which is harder to fake and more memorable in an interview.

**Realistic time budget:** originally estimated +3-4h, but sourcing 3-4 concalls per
flagship deal (6 deals x ~3-4 concalls = 18-24 documents) means +6-8h is more realistic.

**Decision:** other proposed differentiators (retrieval eval, custom classifier, full
CLI automation, RAG cost/latency writeup) are NOT committed to yet - revisit only if
ahead of schedule when Phase 6 actually starts.

## LTI-Mindtree â€” Accretion/Dilution marked as data gap

LTI's own standalone FY22 (pre-merger) full-year net profit could not be reliably sourced
via web search - only scattered quarterly figures across different fiscal years were found,
without all 4 FY22 quarters confirmed together in one source. Reconstructing an annual
figure from partial fragments risked introducing an error.

**What WAS confirmed:** swap ratio (73 LTI shares per 100 Mindtree shares), L&T's resulting
68.73% stake, LTI's Q4FY22 net profit (Rs 637.5cr) as partial context.

**Action:** Excluded from Phase 4's core A/D findings. Would require LTI's actual FY22
Annual Report (not press coverage) to complete properly - flagged as a possible addition
if time allows before write-up.

## JSW Steel-Bhushan Power - Excluded from Post-Close Tracker

Deal closed March 30, 2021 after a contentious NCLT resolution process. However, in
May 2025 the Supreme Court REJECTED the entire resolution plan as illegal (violation of
IBC), ordering liquidation of BPSL and criticizing the NCLT/CoC process. This is not a
performance outcome - the deal itself was legally invalidated years after closing.

**Action:** Excluded from standard price-based post-close tracking. This deal's actual
finding - "the acquisition was later voided by India's Supreme Court" - is more significant
than any stock-return statistic and should be called out explicitly in the write-up as
the most extreme downside case in the dataset.
## Inputs that still need verification

Close dates recalled from memory (not checked against filings): HDFC-HDFC Bank (2023-07-01), Zomato-Blinkit (2022-08-10), PVR-INOX (2023-02-06), Adani-Ambuja/ACC (2022-09-16), LTI-Mindtree (2022-11-14). Check each against `post_close_dates.csv` and the company's completion announcement.

Prices derived from reported percentage moves, not read from NSE/BSE history: PVR price (1826.7), INOX price (469.7). Verified against press reports: Sun Pharma 4 Apr 2014 close (571.9) and Ranbaxy 4 Apr 2014 close (459.55), consistent with the Rs 457 implied value in the Sun press release.

Look-ahead: INOX and HDFC FY22 results were published after the announcement (2 May 2022). Mindtree, Zomato and Ambuja use data public at announcement.

Other open items: HDFC book value not entered; Adani EV excludes ACC minority interest; Mindtree FY22 EBITDA blank; Blinkit net debt, EBITDA and PAT not public; INOX 10% start margin is an approximation (Ind AS 116).

## Verification of deal inputs (verify_inputs.py)

Closing prices in deal_terms.csv were checked against Yahoo (NSE) history on the announcement-eve date.
Matches: Sun Pharma 571.80 (file 571.90), Zomato 70.50 (70.35), PVR 1,821.65 (1,826.70), Ambuja 359.10 (358.80),
HDFC Bank 1,506.0 after adjusting for the 2025 bonus (1,506.30). Ranbaxy, HDFC Ltd, INOX Leisure and Mindtree are
delisted and could not be checked; their prices were derived from reported percentage moves.

Close dates: PVR-INOX (6 Feb 2023, NSE/BSE filing) and Adani (16 Sep 2022, company announcement) were confirmed.
post_close_dates.csv had 1 Feb 2023 and 1 Sep 2022 and was corrected.

