# NSEDealTracker

India M&A deal analyser (RAG edition). It studies 20 Indian M&A deals and asks two questions: **was the price paid reasonable**, and **did management deliver what it promised**.

Six flagship deals get the full treatment. The other 14 comp-set deals get valuation multiples and a post-close stock check.

## Results at a glance (six flagship deals)

| Deal | Premium over last close | Growth the price implied (reverse DCF, base margin) | What happened | Verdict |
|---|---|---|---|---|
| LTI / Mindtree | -0.6% | ~31% CAGR at 19% margin | Combined company ~8.4% CAGR FY23-26; margin 16.2% to 15.4% | Fair price on headline terms; delivery behind so far (promise window still open) |
| PVR / INOX | +16.7% | ~38% CAGR at 14% margin | Combined company ~3.7% CAGR FY20-26 (includes Covid) | Not supported by INOX's standalone record; synergies not in the model |
| Zomato / Blinkit | n/a (private target) | ~66% CAGR at 12% margin | Revenue basis changed in FY26; Blinkit EBITDA-positive only from Q3 FY26 | Aggressive bet; growth check inconclusive, profitability late |
| Sun Pharma / Ranbaxy | -0.4% | ~11% CAGR, margin 3% to 18% | Ranbaxy not reported separately after merger | Inconclusive; management's synergy claim cannot be verified |
| HDFC Ltd / HDFC Bank | +3% | n/a (lender) | n/a | Inconclusive; needs a P/B check |
| Adani / Ambuja & ACC | +7.3% | n/a (needs net debt and ACC minority interest) | Adani raised Ambuja stake to 70.3% (Apr 2024) | Inconclusive |

Full verdicts: `data_pipeline/verdicts.md`.

## Key findings

- Premiums were small for five of six deals. Only PVR-INOX paid a real premium (+17%). Most were stock swaps priced near market.
- Where the data allows a test (LTI-Mindtree, PVR-INOX), the target grew well below what the price implied. This uses the combined company as a proxy for the target, so treat it as a partial check.
- Post-close: 12 of 18 deals with usable data trailed the Nifty 50 at 24 months. This is descriptive, not statistically significant (small sample, no beta adjustment).
- Accretion: Sun Pharma +24.4% EPS, HDFC Bank +16.8%. PVR-INOX is loss-making on both sides.
- Sun Pharma raised its synergy target from US$250m to US$300m and claimed about two-thirds delivered; this is management's own claim.

## Method

1. **Data and promoters:** `build_dataset.py`, `data_sources.py` (yfinance, then screener.in, then manual overrides), `promoter_shareholding.csv`.
2. **Multiples and premiums:** `valuation_multiples.py`, `flagship_premium_final.csv` (hand-verified premiums).
3. **Deal terms:** `deal_terms.csv`, filled by `fill_deal.py` and computed by `deal_terms.py` (price paid, equity value, premium, EV).
4. **WACC:** `beta_calc.py`, `cost_of_debt.py`, `final_wacc.py`.
5. **Reverse DCF:** `reverse_dcf.py` solves for the revenue CAGR that justifies the price paid, given WACC, margin and reinvestment assumptions. Margins are scenarios (low/base/high), not forecasts. Output: `cache/reverse_dcf.csv`.
6. **Actual vs implied:** `actual_vs_implied.py` compares that growth with reported revenue, using `actuals.csv` (hand-sourced, with sources noted per row).
7. **Forward DCF and DDM:** `dcf_*.py` and `hdfc_ddm.py`. Large gaps against market price reflect assumptions more than a verdict on the deals; the reverse DCF is the primary price test.
8. **Accretion/dilution:** `accretion_dilution.py` (3 deals done; others documented in `methodology_notes.md`).
9. **Post-close tracker:** `post_close_tracker.py`, `post_close_tracker_compset.py`.
10. **Claims vs delivered:** `rag_pipeline.py`, `claim_extraction.py` (every quote checked word for word), `claims_page.py` (Streamlit), `promoter_overlay.py`, `synergy_realization.py`, `synergy_manual_rows.py`.

## Setup and run

- Python 3. Install: `pip install -r requirements.txt`
- Claim extraction needs an OpenRouter key in `data_pipeline/api_key.txt` (gitignored, never commit it).
- Run the numeric pipeline in order: `.\run_all.ps1`
- Claims pipeline (separate, needs PDFs and the API key): `py data_pipeline\rag_pipeline.py`, then `py data_pipeline\claim_extraction.py`, then `py -m streamlit run claims_page.py`

## Known limits

- Reverse DCF assumptions (margins, sales-to-capital) are mine, anchored loosely on history. WACC uses regression betas of the listed company (Eternal for Blinkit, LTIMindtree for Mindtree), which may not match the target.
- Implied growth is sensitive to WACC: LTI-Mindtree moves from about 23% to 31% across an 11.5% to 13.8% WACC.
- Post-merger target revenue is not reported separately, so actuals use the combined company.
- INOX's FY20 margin is distorted by Ind AS 116; the 10% start margin is an approximation, and EV excludes leases.
- Blinkit's FY26 revenue is not comparable with earlier years (marketplace to inventory model).
- Some inputs are derived or recalled: five close dates and four prices are listed in `methodology_notes.md` as needing verification.
- HDFC Bank needs a P/B check, and Adani needs net debt plus ACC minority interest before an EV-based test is meaningful.
- Claim extraction uses a free language model; the quote check proves the words exist, not that they are relevant.
- Sun Pharma's delivered synergy is management's own claim.
- The post-close sample is small (18 deals), so "12 of 18 trailed" is descriptive only.
- See `data_pipeline/methodology_notes.md` for every exclusion and override.

## Still to do

- Final write-up.
- Accretion for LTI-Mindtree, Zomato-Blinkit and Adani.
- HDFC P/B check; Adani net debt and ACC minority interest.
