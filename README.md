# NSEDealTracker

India M&A Deal Analyser — RAG Edition. 20 deals (6 flagship, 14 comp-set),
studying valuation multiples, deal premiums, promoter trading behavior, DCF
valuation, and management credibility (claimed vs. delivered synergies).

## Current Status
Phase 1 (Deal Selection & Data) - COMPLETE
Phase 2 (Valuation Multiples) - COMPLETE
Phase 3 (DCF Valuation) - IN PROGRESS (Days 9-12): WACC done, revenue
projections done, margin assumptions done. Next: full FCF build + discounting.

## Pipeline Run Order

### Phase 1 — Data & Promoter Shareholding
1. `data_pipeline/build_dataset.py` -> `cache/deals_raw_data.csv` (core 20-deal financials)
2. `data_pipeline/promoter_shareholding.csv` (manually researched, 6 flagship deals)

### Phase 2 — Valuation Multiples & Premiums
3. `data_pipeline/valuation_multiples.py` -> splits financial/non-financial, computes EV/EBITDA & P/B
4. `data_pipeline/deal_premium.py` -> `cache/deal_premium_raw.csv` (acquirer-side price reactions)
5. `data_pipeline/calculate_premiums.py` -> premium % + flags
6. `data_pipeline/target_premium.py` -> attempts target-side premium (partial success - many targets delisted)
7. `data_pipeline/flagship_premium_final.csv` -> AUTHORITATIVE premium figures, manually verified via press coverage

### Infrastructure
8. `data_pipeline/data_sources.py` -> reusable 3-tier fallback (yfinance -> screener.in -> manual_overrides.csv)

### Phase 3 — DCF / WACC (5 non-bank flagship deals; HDFC Bank excluded, see methodology_notes.md)
9. `data_pipeline/wacc_calc.py` -> DEPRECATED, see file header. Only market_cap/total_debt columns still used.
10. `data_pipeline/beta_calc.py` -> `cache/beta_computed.csv` (CORRECT Beta, via regression vs Nifty 50)
11. `data_pipeline/cost_of_debt.py` -> `cache/cost_of_debt.csv` (includes documented Ambuja debt override)
12. `data_pipeline/final_wacc.py` -> `cache/final_wacc.csv` (final WACC per flagship deal)
13. `data_pipeline/dcf_historicals.py` -> historical revenue/growth rates
14. `data_pipeline/dcf_projections.py` -> `cache/dcf_revenue_projections.csv` (5yr fade-based revenue projections)
15. `data_pipeline/dcf_margins.py` -> `cache/dcf_margins.csv` (historical EBITDA margins)

## Known Data-Quality Notes
See `data_pipeline/methodology_notes.md` for documented exclusions/overrides
(HDFC Bank DCF exclusion, Ambuja debt figure correction).

# NSEDealTracker

India M&A deal analyser (RAG edition). It studies 20 Indian M&A deals. Six flagship deals get the full treatment (DCF, accretion/dilution, and a check of what management promised against what happened). The other 14 get valuation multiples and a post-close stock check.

Flagship deals: HDFC Ltd / HDFC Bank, Zomato / Blinkit, PVR / INOX, Sun Pharma / Ranbaxy, Adani / Ambuja & ACC, L&T Infotech / Mindtree.

## Status

- Phase 1, data and promoter shareholding: done
- Phase 2, valuation multiples and deal premiums: done
- Phase 3, DCF valuation (5 FCFF DCFs, HDFC Bank by dividend discount model): done
- Phase 4, accretion/dilution: done for 3 deals, 3 documented gaps
- Phase 5, post-close stock tracker: done
- Phase 6, claims versus delivered: done (claims page, promoter overlay, synergy table, Sun Pharma promise timeline)
- Still to do: Deal Team Verdict for each flagship deal, final write-up

## Findings so far

- Post-close: 12 of the 18 deals with usable price data trailed the Nifty 50 at 24 months. JSW Steel / Bhushan Power is excluded because the Supreme Court voided its resolution plan in 2025. Piramal / DHFL has no price data. Some comp-set close dates are estimates.
- DCF against market price: four of the five FCFF DCFs came out below the market price (Zomato -80%, Adani -86%, Sun Pharma -40%, LTI-Mindtree -34%). PVR-INOX came out above (+77%). HDFC Bank's dividend model gave -30%. The growth and margin assumptions are deliberately conservative.
- Accretion: Sun Pharma +24.4% EPS, HDFC Bank +16.8%. PVR-INOX is loss-making on both sides, so only the per-share loss change (about Rs 77 smaller) is reported.
- Promises: Sun Pharma raised its synergy target from US$250m to US$300m, claimed about two-thirds delivered after two years, and did not report it at the deadline call. LTIMindtree promised 200 bps of margin synergy over three to four years. EBITDA margin has fallen about 104 bps since FY23, with the promise window still open.
- Promoters: HDFC Bank and Zomato have no promoter. For the stock-swap deals the before/after change is mostly merger mechanics. The one real signal is Adani raising its Ambuja stake to 70.3% in April 2024.

## Setup

- Python 3 with: yfinance, pandas, numpy, requests, beautifulsoup4, streamlit, scikit-learn, sentence-transformers, pymupdf
- Claim extraction needs an OpenRouter key in data_pipeline/api_key.txt. That file is listed in .gitignore. Never commit it.

## How to run

Run these from the NSEDealTracker folder.

Phase 1 and 2: data, multiples and premiums
- py data_pipeline/build_dataset.py (writes cache/deals_raw_data.csv)
- py data_pipeline/valuation_multiples.py (financial and non-financial split)
- py data_pipeline/deal_premium.py, then py data_pipeline/target_premium.py
- flagship_premium_final.csv is the checked set of premium figures. calculate_premiums.py measures acquirer price reaction, not target premium.
- promoter_shareholding.csv and manual_overrides.csv are researched by hand.
- data_sources.py is the fallback data fetcher (yfinance, then screener.in, then manual overrides).

Phase 3: DCF
- py data_pipeline/beta_calc.py, cost_of_debt.py, final_wacc.py
- py data_pipeline/dcf_historicals.py, dcf_projections.py, dcf_margins.py, dcf_capex_da.py
- py data_pipeline/dcf_final_valuation.py, then dcf_equity_value.py
- py data_pipeline/hdfc_ddm.py (HDFC Bank, dividend discount model)
- wacc_calc.py is deprecated. Its beta column is wrong. Do not use it.

Phase 4: accretion/dilution
- py data_pipeline/accretion_dilution.py (EPS figures are hand-sourced inside the script)

Phase 5: post-close tracker
- py data_pipeline/post_close_tracker.py (6 flagship deals)
- py data_pipeline/post_close_tracker_compset.py (14 comp-set deals)

Phase 6: claims and promises
- py data_pipeline/rag_pipeline.py (reads the PDFs in data_pipeline/rag_documents, builds the search index)
- py data_pipeline/claim_extraction.py (extracts and quote-checks claims; add a deal name to run one, add --force to redo)
- py -m streamlit run claims_page.py (shows the claims)
- py data_pipeline/promoter_overlay.py
- py data_pipeline/synergy_realization.py (LTI-Mindtree margin check)
- py data_pipeline/synergy_manual_rows.py (hand-researched synergy rows and the Sun Pharma promise timeline)

## Known limits

- Financial data comes mostly from yfinance. Wrong values were caught and fixed by hand (beta, Ambuja debt). Treat any number not cross-checked with caution.
- HDFC Bank is valued by a dividend model, not a standard DCF, because bank cash flows do not separate cleanly.
- Delisted companies have no price history in yfinance, so some premiums come from press reports.
- Claim extraction uses a free language model. Every quote is checked word for word against the source text, but the confidence label measures how specific a claim is, not how good the source is.
- Several claims rest on press write-ups, not company documents. The Adani cost figure is not a deal synergy.
- Sun Pharma's delivered synergy is management's own claim and cannot be checked independently.
- The LTIMindtree check is a progress check. The promise window is still open.
- See data_pipeline/methodology_notes.md for each exclusion and override.