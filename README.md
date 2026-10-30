# NSEDealTracker

India M&A deal analyser (RAG edition). It studies 20 Indian M&A deals and asks two questions: **was the price paid reasonable**, and **did management deliver what it promised**.

Six flagship deals get the full treatment: DCF valuation, accretion/dilution, and a check of management's claims against what happened. The other 14 comp-set deals get valuation multiples and a post-close stock check.

**Flagship deals:** HDFC Ltd / HDFC Bank, Zomato / Blinkit, PVR / INOX, Sun Pharma / Ranbaxy, Adani / Ambuja & ACC, L&T Infotech / Mindtree.

---

## Contents

1. [Project status](#project-status)
2. [Key findings](#key-findings)
3. [Flagship deal summaries](#flagship-deal-summaries)
4. [Methodology by phase](#methodology-by-phase)
5. [File guide](#file-guide)
6. [Folder structure](#folder-structure)
7. [Setup](#setup)
8. [How to run](#how-to-run)
9. [Known limits](#known-limits)

---

## Project status

| Phase | Scope | Status |
|---|---|---|
| 1 | Data and promoter shareholding | Done |
| 2 | Valuation multiples and deal premiums | Done |
| 3 | DCF valuation (5 FCFF DCFs; HDFC Bank by dividend discount model) | Done |
| 4 | Accretion/dilution | Done for 3 deals, 3 documented gaps |
| 5 | Post-close stock tracker | Done |
| 6 | Claims versus delivered (claims page, promoter overlay, synergy table, Sun Pharma promise timeline) | Done |

**Still to do:** Deal Team Verdict for each flagship deal, and the final write-up.

---

## Key findings

- **Post-close performance:** 12 of the 18 deals with usable price data trailed the Nifty 50 at 24 months. JSW Steel / Bhushan Power is excluded because the Supreme Court voided its resolution plan in 2025. Piramal / DHFL has no price data. Some comp-set close dates are estimates.
- **DCF against market price:** four of the five FCFF DCFs came out below the market price (Zomato -80%, Adani -86%, Sun Pharma -40%, LTI-Mindtree -34%). PVR-INOX came out above (+77%). HDFC Bank's dividend model gave -30%. The growth and margin assumptions are deliberately conservative.
- **Accretion:** Sun Pharma +24.4% EPS, HDFC Bank +16.8%. PVR-INOX is loss-making on both sides, so only the per-share loss change (about Rs 77 smaller) is reported.
- **Promises:** Sun Pharma raised its synergy target from US$250m to US$300m, claimed about two-thirds delivered after two years, and did not report it at the deadline call. LTIMindtree promised 200 bps of margin synergy over three to four years. EBITDA margin has fallen about 104 bps since FY23, with the promise window still open.
- **Promoters:** HDFC Bank and Zomato have no promoter. For the stock-swap deals the before/after change is mostly merger mechanics. The one real signal is Adani raising its Ambuja stake to 70.3% in April 2024.

---

## Flagship deal summaries

### 1. HDFC Ltd / HDFC Bank
- **Valuation:** valued with a dividend discount model, not a standard DCF, because bank cash flows do not separate cleanly into operating and financing. Result: -30% against market price.
- **Accretion:** +16.8% EPS.
- **Promoters:** HDFC Bank has no promoter, so there is no promoter-trading signal.

### 2. Zomato / Blinkit
- **Valuation:** FCFF DCF came out 80% below market price. Assumptions are deliberately conservative, and this is a high-growth company, so the gap says more about the assumptions than the business.
- **Promoters:** Zomato has no promoter.

### 3. PVR / INOX
- **Valuation:** the only FCFF DCF above market price (+77%).
- **Accretion:** both companies are loss-making, so EPS accretion is not meaningful. The per-share loss change (about Rs 77 smaller) is reported instead.

### 4. Sun Pharma / Ranbaxy
- **Valuation:** FCFF DCF 40% below market price.
- **Accretion:** +24.4% EPS.
- **Promises:** the synergy target was raised from US$250m to US$300m. Management claimed about two-thirds delivered after two years and did not report the figure at the deadline call. The delivered figure is management's own claim and cannot be checked independently. A hand-built promise timeline is in `synergy_manual_rows.py`.

### 5. Adani / Ambuja & ACC
- **Valuation:** FCFF DCF 86% below market price, the largest gap of the set. Ambuja's debt figure needed a documented manual correction (see `methodology_notes.md`).
- **Promoters:** Adani raised its Ambuja stake to 70.3% in April 2024, the one real promoter signal in the study.
- **Claims caveat:** the Adani cost figure found in the claims is not a deal synergy.

### 6. L&T Infotech / Mindtree
- **Valuation:** FCFF DCF 34% below market price.
- **Promises:** 200 bps of margin synergy was promised over three to four years. EBITDA margin has fallen about 104 bps since FY23. This is a progress check only, because the promise window is still open.
- The LTIMindtree margin check starts at FY23, the first year yfinance returns. If FY23 was already reported on a combined basis, it is not a true before-the-merger baseline.

---

## Methodology by phase

### Phase 1: Data and promoter shareholding
- `build_dataset.py` assembles core financials for all 20 deals into `cache/deals_raw_data.csv`.
- Promoter shareholding for the six flagship deals was researched by hand and stored in `promoter_shareholding.csv`.
- `data_sources.py` is a reusable three-tier fallback: yfinance first, then screener.in, then `manual_overrides.csv`.

### Phase 2: Valuation multiples and premiums
- `valuation_multiples.py` splits companies into financial and non-financial. Non-financials use EV/EBITDA, financials use P/B.
- `deal_premium.py` and `calculate_premiums.py` measure the **acquirer-side** price reaction, not the target premium.
- `target_premium.py` tries to compute the target-side premium. It only partly works because many targets are delisted and have no yfinance price history.
- `flagship_premium_final.csv` holds the authoritative premium figures, verified by hand against press coverage.

### Phase 3: DCF valuation
- **Scope:** five non-bank flagship deals use a free cash flow to the firm (FCFF) DCF. HDFC Bank uses a dividend discount model.
- **WACC:** `beta_calc.py` regresses each stock against the Nifty 50 to get beta. `cost_of_debt.py` estimates cost of debt (including the documented Ambuja debt override). `final_wacc.py` combines them into the final WACC per deal.
- **Revenue projections:** `dcf_historicals.py` computes historical revenue growth. `dcf_projections.py` builds five-year fade-based projections, where growth fades from recent levels toward a lower long-run rate.
- **Margins and reinvestment:** `dcf_margins.py` computes historical EBITDA margins. `dcf_capex_da.py` handles capex and depreciation.
- **Valuation:** `dcf_final_valuation.py` and `dcf_equity_value.py` turn the cash flows into enterprise value, then equity value, then compare with market price.
- **Deprecated:** `wacc_calc.py` has a wrong beta column and should not be used.

### Phase 4: Accretion/dilution
- `accretion_dilution.py` compares combined EPS with the acquirer's standalone EPS. EPS figures are hand-sourced inside the script.
- Completed for three deals (Sun Pharma, HDFC Bank, PVR-INOX). The gaps for the remaining flagship deals are documented in `methodology_notes.md`.

### Phase 5: Post-close tracker
- `post_close_tracker.py` (6 flagship deals) and `post_close_tracker_compset.py` (14 comp-set deals) compare each acquirer's share price against the Nifty 50 after closing, up to 24 months.
- Close dates live in `post_close_dates.csv` and `post_close_dates_compset.csv`. Some comp-set dates are estimates.

### Phase 6: Claims versus delivered
- **Indexing:** `rag_pipeline.py` reads the PDFs in `data_pipeline/rag_documents` and builds a search index with sentence-transformers.
- **Claim extraction:** `claim_extraction.py` uses a free language model through OpenRouter to pull out management claims. Every extracted quote is checked word for word against the source text, and claims that fail the check are rejected.
- **Display:** `claims_page.py` is a Streamlit page that shows the verified claims.
- **Promoter overlay:** `promoter_overlay.py` places promoter shareholding changes alongside the deal timeline.
- **Synergy checks:** `synergy_realization.py` checks LTI-Mindtree margins against the 200 bps promise. `synergy_manual_rows.py` holds hand-researched synergy rows and the Sun Pharma promise timeline.

---

## File guide

| File | What it does |
|---|---|
| `build_dataset.py` | Builds the core 20-deal dataset |
| `data_sources.py` | Three-tier data fetcher (yfinance, screener.in, manual overrides) |
| `valuation_multiples.py` | EV/EBITDA and P/B, split by company type |
| `deal_premium.py` | Acquirer-side price reaction data |
| `calculate_premiums.py` | Premium percentages and flags |
| `target_premium.py` | Target-side premium (partial coverage) |
| `flagship_premium_final.csv` | Hand-verified premium figures (authoritative) |
| `beta_calc.py` | Beta by regression against Nifty 50 |
| `cost_of_debt.py` | Cost of debt, with the Ambuja override |
| `final_wacc.py` | Final WACC per flagship deal |
| `dcf_historicals.py` | Historical revenue and growth |
| `dcf_projections.py` | Five-year fade-based revenue projections |
| `dcf_margins.py` | Historical EBITDA margins |
| `dcf_capex_da.py` | Capex and depreciation assumptions |
| `dcf_final_valuation.py` | Enterprise value from projected cash flows |
| `dcf_equity_value.py` | Equity value and comparison with market price |
| `hdfc_ddm.py` | HDFC Bank dividend discount model |
| `accretion_dilution.py` | EPS accretion/dilution |
| `post_close_tracker.py` | Post-close performance, flagship deals |
| `post_close_tracker_compset.py` | Post-close performance, comp-set deals |
| `rag_pipeline.py` | Reads PDFs and builds the search index |
| `claim_extraction.py` | Extracts and quote-checks management claims |
| `promoter_overlay.py` | Promoter shareholding overlay |
| `synergy_realization.py` | LTI-Mindtree margin check |
| `synergy_manual_rows.py` | Hand-researched synergy rows and Sun Pharma timeline |
| `methodology_notes.md` | Every exclusion and override, documented |
| `wacc_calc.py` | Deprecated; do not use |

---

## Folder structure

```
NSEDealTracker/
├── cache/                      # generated CSV outputs
├── data_pipeline/
│   ├── rag_documents/          # source PDFs for claim extraction
│   ├── methodology_notes.md
│   ├── build_dataset.py
│   ├── data_sources.py
│   ├── valuation_multiples.py
│   ├── deal_premium.py
│   ├── calculate_premiums.py
│   ├── target_premium.py
│   ├── beta_calc.py
│   ├── cost_of_debt.py
│   ├── final_wacc.py
│   ├── dcf_*.py
│   ├── hdfc_ddm.py
│   ├── accretion_dilution.py
│   ├── post_close_tracker.py
│   ├── post_close_tracker_compset.py
│   ├── rag_pipeline.py
│   ├── claim_extraction.py
│   ├── promoter_overlay.py
│   ├── synergy_realization.py
│   ├── synergy_manual_rows.py
│   ├── promoter_shareholding.csv
│   ├── flagship_premium_final.csv
│   └── manual_overrides.csv
├── tests/
├── claims_page.py
├── .gitignore
└── README.md
```

---

## Setup

- Python 3 with: yfinance, pandas, numpy, requests, beautifulsoup4, streamlit, scikit-learn, sentence-transformers, pymupdf
- Claim extraction needs an OpenRouter key in `data_pipeline/api_key.txt`. That file is listed in `.gitignore`. **Never commit it.**

---

## How to run

Run these from the NSEDealTracker folder.

**Phase 1 and 2: data, multiples and premiums**
- `py data_pipeline/build_dataset.py` (writes `cache/deals_raw_data.csv`)
- `py data_pipeline/valuation_multiples.py` (financial and non-financial split)
- `py data_pipeline/deal_premium.py`, then `py data_pipeline/target_premium.py`
- `flagship_premium_final.csv` is the checked set of premium figures. `calculate_premiums.py` measures acquirer price reaction, not target premium.
- `promoter_shareholding.csv` and `manual_overrides.csv` are researched by hand.
- `data_sources.py` is the fallback data fetcher (yfinance, then screener.in, then manual overrides).

**Phase 3: DCF**
- `py data_pipeline/beta_calc.py`, `cost_of_debt.py`, `final_wacc.py`
- `py data_pipeline/dcf_historicals.py`, `dcf_projections.py`, `dcf_margins.py`, `dcf_capex_da.py`
- `py data_pipeline/dcf_final_valuation.py`, then `dcf_equity_value.py`
- `py data_pipeline/hdfc_ddm.py` (HDFC Bank, dividend discount model)
- `wacc_calc.py` is deprecated. Its beta column is wrong. Do not use it.

**Phase 4: accretion/dilution**
- `py data_pipeline/accretion_dilution.py` (EPS figures are hand-sourced inside the script)

**Phase 5: post-close tracker**
- `py data_pipeline/post_close_tracker.py` (6 flagship deals)
- `py data_pipeline/post_close_tracker_compset.py` (14 comp-set deals)

**Phase 6: claims and promises**
- `py data_pipeline/rag_pipeline.py` (reads the PDFs in `data_pipeline/rag_documents`, builds the search index)
- `py data_pipeline/claim_extraction.py` (extracts and quote-checks claims; add a deal name to run one, add `--force` to redo)
- `py -m streamlit run claims_page.py` (shows the claims)
- `py data_pipeline/promoter_overlay.py`
- `py data_pipeline/synergy_realization.py` (LTI-Mindtree margin check)
- `py data_pipeline/synergy_manual_rows.py` (hand-researched synergy rows and the Sun Pharma promise timeline)

---

## Known limits

- Financial data comes mostly from yfinance. Wrong values were caught and fixed by hand (beta, Ambuja debt). Treat any number not cross-checked with caution.
- HDFC Bank is valued by a dividend model, not a standard DCF, because bank cash flows do not separate cleanly.
- Delisted companies have no price history in yfinance, so some premiums come from press reports.
- Claim extraction uses a free language model. Every quote is checked word for word against the source text, but the confidence label measures how specific a claim is, not how good the source is.
- Several claims rest on press write-ups, not company documents. The Adani cost figure is not a deal synergy.
- Sun Pharma's delivered synergy is management's own claim and cannot be checked independently.
- The LTIMindtree check is a progress check. The promise window is still open.
- The DCF gaps are large (up to -86%), which reflects conservative assumptions more than a verdict on the companies. Read them as "what you would have to believe", not fair values.
- The post-close sample is small (18 deals), so the "12 of 18 trailed the Nifty" result is descriptive, not statistically significant.
- See `data_pipeline/methodology_notes.md` for each exclusion and override.