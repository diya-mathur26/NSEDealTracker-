# NSEDealTracker

India M&A deal analyser (RAG edition). It studies 20 Indian M&A deals and asks two questions: **was the price paid reasonable**, and **did management deliver what it promised**.

Six flagship deals get the full treatment: a reverse DCF (what growth and margin did the price need), accretion/dilution, and a check of management's promises against what happened. The other 14 comp-set deals get valuation multiples and a post-close stock check.

**Flagship deals:** HDFC Ltd / HDFC Bank, Zomato / Blinkit, PVR / INOX, Sun Pharma / Ranbaxy, Adani / Ambuja & ACC, L&T Infotech / Mindtree.

Per-deal verdicts, with the evidence and a confidence rating for each, are in [verdicts.md](verdicts.md).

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
| 3 | DCF valuation (5 FCFF DCFs; HDFC Bank by dividend discount model) | Done, kept as supporting context |
| 4 | Accretion/dilution | Done for 3 deals, 3 documented gaps |
| 5 | Post-close stock tracker | Done |
| 6 | Claims versus delivered (claims page, promoter overlay, synergy table, Sun Pharma promise timeline) | Done |
| 7 | Deal terms, reverse DCF, price test, promise table, peer check, input verification | Done |
| 8 | Deal Team Verdicts | Draft done, see [verdicts.md](verdicts.md) |

**Still to do:** HDFC price-to-book check, Adani net debt and ACC minority interest, the full Sun Pharma May 2017 transcript, final write-up (`WRITEUP.md`).

---

## Key findings

- **Few promises could be fully tested.** Nine promises were logged: three on timing (all met) and six on synergies or performance. Two had no figure to check (HDFC, Adani), one is management's own unverifiable claim (Sun Pharma), and one has not been followed up (PVR-INOX). Only two had a testable outcome: Blinkit's break-even was about six months late, and LTI-Mindtree is behind peers on margin with its promise window closing in November 2026.
- **Premiums were small in stock swaps.** For the five deals with a market price, the premium over the last close ranged from about -0.6% to +7.3%. Only PVR-INOX paid a clear premium (+16.7%).
- **In all four deals with a reverse DCF, the price needed faster growth than the target's own record:** Sun Pharma about 11% against 7.4%, LTI-Mindtree about 31% against 14.5%, Zomato about 66% against one year of 18%, and PVR-INOX about 52 to 66% from the FY22 base against 13%. Where the combined company can be used as a proxy (LTI-Mindtree, PVR-INOX), growth fell short, though PVR-INOX's window includes Covid. Six deals are too few to generalise.
- **Accretion:** Sun Pharma +24.4% EPS, HDFC Bank +16.8%. PVR-INOX is loss-making, so only the per-share loss change (about Rs 77 smaller) is reported.
- **Post-close stock performance:** 13 of the 18 deals with usable price data trailed the Nifty 50 at 24 months (5 of 6 flagship, 8 of 12 comp-set). This is descriptive only. A sign test against a coin flip gives p of about 0.10, the deals overlap in time and sector, and the result is sensitive to the start date: moving Adani's start by 15 days flipped it from outperforming to trailing. Returns are not beta-adjusted. JSW Steel / Bhushan Power is excluded because the Supreme Court voided its resolution plan in 2025, and Piramal / DHFL has no price data.
- **Promoters:** HDFC Bank and Zomato have no promoter. For the stock-swap deals the before/after change is mostly merger mechanics. The one real signal is Adani raising its Ambuja stake to 70.3% in April 2024.

---

## Flagship deal summaries

Short versions. The full verdicts, with evidence and confidence, are in [verdicts.md](verdicts.md).

### 1. HDFC Ltd / HDFC Bank
- **Price:** about 3% above the last close, market-priced. An EV-based DCF does not suit a lender, and a price-to-book comparison is still to be done.
- **Accretion:** +16.8% EPS.
- **Delivery:** completion in 15-18 months was promised and met. No synergy figure was given.
- **Promoters:** HDFC Bank has no promoter, so there is no promoter-trading signal.

### 2. Zomato / Blinkit
- **Price:** an aggressive bet. About 66% annual revenue growth was implied, against one year of 18% history. Revenue is not comparable afterwards because Blinkit moved to an inventory model.
- **Delivery:** closed on time. The guess of adjusted EBITDA break-even within three years was missed by about six months.
- **Promoters:** Zomato has no promoter.

### 3. PVR / INOX
- **Price:** a premium of about 16.7%, the only clear premium among the six. From the FY22 base (the price date) the price needed about 52 to 66% annual revenue growth, and no plausible growth at INOX's own pre-Covid margin, so it depended on full recovery and higher margins.
- **Accretion:** the company made a loss both before (PVR alone) and after (the merged company), so a percentage change in EPS is not meaningful. The per-share loss change (about Rs 77 smaller) is reported instead.
- **Delivery:** not yet checked.

### 4. Sun Pharma / Ranbaxy
- **Price:** about 0.4% below the last close. The price needed margins to rise from about 3% to 18%.
- **Accretion:** +24.4% EPS.
- **Delivery:** the synergy target was raised from US$250m to US$300m. Management claimed about two-thirds delivered after two years and did not confirm the figure at the deadline call. The claim cannot be checked independently. A hand-built promise timeline is in `synergy_manual_rows.py`.

### 5. Adani / Ambuja & ACC
- **Price:** not tested. Net debt and ACC minority interest are needed before EV is meaningful. The offer was about 7.3% above the last close. Ambuja's debt figure needed a documented manual correction (see `methodology_notes.md`).
- **Delivery:** timing met. No deal synergy figure was given, and the Rs 500 per tonne cost target found in the claims is not a deal synergy.
- **Promoters:** Adani raised its Ambuja stake to 70.3% in April 2024, the one real promoter signal in the study.

### 6. L&T Infotech / Mindtree
- **Price:** an intra-group swap (L&T controlled both companies), valued about 0.6% below Mindtree's last close. The implied growth of about 31% falls to about 23% at a lower WACC, against 14.5% history.
- **Delivery:** 200 bps of margin synergy was promised over three to four years, with the window closing on 14 November 2026. Margins are behind peers so far. The check starts at FY23, which may already be a combined-basis year, so it is not a true pre-merger baseline.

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
- **Valuation:** `dcf_final_valuation.py` and `dcf_equity_value.py` turn the cash flows into enterprise value, then equity value, then compare with today's market price.
- These DCFs compare against **today's market price**, not the price paid, so they are kept as supporting context only. Their gaps (up to -86%) reflect conservative assumptions and are not a verdict. The price verdicts use Phase 7.
- **Deprecated:** `wacc_calc.py` has a wrong beta column and should not be used.

### Phase 4: Accretion/dilution
- `accretion_dilution.py` compares combined EPS with the acquirer's standalone EPS. EPS figures are hand-sourced inside the script.
- Completed for three deals (Sun Pharma, HDFC Bank, PVR-INOX). The gaps for the remaining flagship deals are documented in `methodology_notes.md`.

### Phase 5: Post-close tracker
- `post_close_tracker.py` (6 flagship deals) and `post_close_tracker_compset.py` (13 comp-set deals; JSW Steel / Bhushan Power is excluded) compare each acquirer's share price against the Nifty 50 after closing, up to 24 months. Adani is tracked through Ambuja (the target), because the acquirer is unlisted.
- Close dates live in `post_close_dates.csv` and `post_close_dates_compset.csv`. The flagship dates were checked against filings and corrected (PVR-INOX, Adani, Sun Pharma). Some comp-set dates are estimates.
- Both scripts read their CSV by bare filename, so run them from inside `data_pipeline`.

### Phase 6: Claims versus delivered
- **Indexing:** `rag_pipeline.py` reads the PDFs in `data_pipeline/rag_documents` and builds a search index with sentence-transformers.
- **Claim extraction:** `claim_extraction.py` uses a free language model through OpenRouter to pull out management claims. Every extracted quote is checked word for word against the source text, and claims that fail the check are rejected.
- **Display:** `claims_page.py` is a Streamlit page that shows the verified claims.
- **Promoter overlay:** `promoter_overlay.py` places promoter shareholding changes alongside the deal timeline.
- **Synergy checks:** `synergy_realization.py` checks LTI-Mindtree margins against the 200 bps promise. `synergy_manual_rows.py` holds hand-researched synergy rows and the Sun Pharma promise timeline.

### Phase 7: Price test and promises
- **Deal terms:** `fill_deal.py` holds hand-researched terms for the six flagship deals (dates, swap ratio or price, prices before announcement, target financials, sources). `deal_terms.py` computes price paid, equity value, EV, premium and multiples into `data_pipeline/deal_terms.csv`.
- **Reverse DCF:** `reverse_dcf.py` solves for the five-year revenue growth the price paid needed, under low, base and high target-margin scenarios, using each deal's WACC. HDFC (a lender) and Adani (no net debt or minority interest yet) are skipped, with the reason printed.
- **Price test:** `price_test.py` compares the implied growth with the target's growth before the deal.
- **Promise table:** `promise_table.py` logs each promise with its deadline, outcome, evidence and status (met, missed, not confirmed, not delivered so far, to check, not testable) into `cache/promise_table.csv`. Timing promises are checked against the close dates in `deal_terms.csv`.
- **Peer check:** `peer_check.py` compares LTI-Mindtree's margin change with TCS, Infosys and HCLTech over a similar window.
- **Input checks:** `verify_inputs.py` checks the closing prices in `deal_terms.csv` against Yahoo history and compares the close dates across files. `fix_close_dates.py` applied the date corrections.
- **PVR-INOX base year:** `reverse_dcf.py` starts from INOX's FY20 revenue to avoid the Covid trough, but the price is March 2022. `pvr_inox_check.py` reruns it from FY22, and those FY22-based figures are used in the verdict.
- **Post-close count:** `count_trailing.py` counts deals trailing the Nifty at 24 months and runs the sign test.

---

## File guide

| File | What it does |
|---|---|
| `build_dataset.py` | Builds the core 20-deal dataset |
| `data_sources.py` | Three-tier data fetcher (yfinance, screener.in, manual overrides) |
| `yahoo_data.py` | First exploratory pull for a single ticker |
| `valuation_multiples.py` | EV/EBITDA and P/B, split by company type |
| `deal_premium.py` | Acquirer-side price reaction data |
| `calculate_premiums.py` | Premium percentages and flags |
| `target_premium.py` | Target-side premium (partial coverage) |
| `flagship_premium_final.csv` | Hand-verified premium figures (authoritative) |
| `deal_dates.csv` | Deal dates used by the early pipeline |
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
| `acquirer_pre_deal_eps.py` | Early attempt at pre-deal EPS from yfinance (data was missing, so figures were sourced by hand) |
| `accretion_dilution.py` | EPS accretion/dilution |
| `post_close_tracker.py` | Post-close performance, flagship deals |
| `post_close_tracker_compset.py` | Post-close performance, comp-set deals |
| `rag_pipeline.py` | Reads PDFs and builds the search index |
| `claim_extraction.py` | Extracts and quote-checks management claims |
| `promoter_overlay.py` | Promoter shareholding overlay |
| `synergy_realization.py` | LTI-Mindtree margin check |
| `synergy_manual_rows.py` | Hand-researched synergy rows and Sun Pharma timeline |
| `fill_deal.py` | Hand-researched deal terms, written into `deal_terms.csv` |
| `deal_terms.py` | Price paid, equity value, EV, premium and multiples |
| `reverse_dcf.py` | Growth and margin the price implied |
| `price_test.py` | Implied growth against the target's pre-deal growth |
| `promise_table.py` | Promise log with deadline, outcome and status |
| `peer_check.py` | LTI-Mindtree margin change against peers |
| `verify_inputs.py` | Checks deal-terms prices and close dates against Yahoo and the tracker file |
| `fix_close_dates.py` | Applies the corrected close dates to `post_close_dates.csv` |
| `pvr_inox_check.py` | PVR-INOX reverse DCF from the FY22 base, with sensitivity |
| `count_trailing.py` | Counts deals trailing the Nifty and runs the sign test |
| `methodology_notes.md` | Every exclusion and override, documented |
| `verdicts.md` | The six per-deal verdicts with evidence and confidence |
| `WRITEUP.md` | Final write-up |
| `wacc_calc.py` | Deprecated; do not use |

---

## Folder structure

```
NSEDealTracker/
├── cache/                      # generated CSV outputs
├── data_pipeline/
│   ├── rag_documents/          # source PDFs for claim extraction
│   ├── build_dataset.py
│   ├── data_sources.py
│   ├── yahoo_data.py
│   ├── valuation_multiples.py
│   ├── deal_premium.py
│   ├── calculate_premiums.py
│   ├── target_premium.py
│   ├── beta_calc.py
│   ├── cost_of_debt.py
│   ├── final_wacc.py
│   ├── wacc_calc.py            # deprecated, do not use
│   ├── dcf_*.py
│   ├── hdfc_ddm.py
│   ├── acquirer_pre_deal_eps.py
│   ├── accretion_dilution.py
│   ├── post_close_tracker.py
│   ├── post_close_tracker_compset.py
│   ├── rag_pipeline.py
│   ├── claim_extraction.py
│   ├── promoter_overlay.py
│   ├── synergy_realization.py
│   ├── synergy_manual_rows.py
│   ├── fill_deal.py
│   ├── deal_terms.py
│   ├── reverse_dcf.py
│   ├── price_test.py
│   ├── promise_table.py
│   ├── peer_check.py
│   ├── verify_inputs.py
│   ├── fix_close_dates.py
│   ├── pvr_inox_check.py
│   ├── count_trailing.py
│   ├── promoter_shareholding.csv
│   ├── flagship_premium_final.csv
│   ├── deal_terms.csv
│   ├── deal_dates.csv
│   ├── post_close_dates.csv
│   ├── post_close_dates_compset.csv
│   └── manual_overrides.csv
├── tests/
├── claims_page.py
├── methodology_notes.md
├── requirements.txt
├── run_all.ps1
├── verdicts.md
├── WRITEUP.md
├── .gitignore
└── README.md
```

---

## Setup

- Python 3. Install the packages with `py -m pip install -r requirements.txt`. Main ones: yfinance, pandas, numpy, requests, beautifulsoup4, streamlit, scikit-learn, sentence-transformers, pymupdf.
- Claim extraction needs an OpenRouter key in `data_pipeline/api_key.txt`. That file is listed in `.gitignore`. **Never commit it.**

---

## How to run

Run these from the NSEDealTracker folder, except the two post-close trackers (see Phase 5).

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

**Phase 5: post-close tracker** (run from inside `data_pipeline`)
- `py post_close_tracker.py` (6 flagship deals)
- `py post_close_tracker_compset.py` (13 comp-set deals)

**Phase 6: claims and promises**
- `py data_pipeline/rag_pipeline.py` (reads the PDFs in `data_pipeline/rag_documents`, builds the search index)
- `py data_pipeline/claim_extraction.py` (extracts and quote-checks claims; add a deal name to run one, add `--force` to redo)
- `py -m streamlit run claims_page.py` (shows the claims)
- `py data_pipeline/promoter_overlay.py`
- `py data_pipeline/synergy_realization.py` (LTI-Mindtree margin check)
- `py data_pipeline/synergy_manual_rows.py` (hand-researched synergy rows and the Sun Pharma promise timeline)

**Phase 7: price test and promises** (run in this order)
- `py data_pipeline/fill_deal.py`, then `py data_pipeline/deal_terms.py`
- `py data_pipeline/reverse_dcf.py`, then `py data_pipeline/price_test.py`
- `py data_pipeline/promise_table.py`
- `py data_pipeline/peer_check.py`
- `py data_pipeline/verify_inputs.py`, `py data_pipeline/pvr_inox_check.py`
- `py data_pipeline/count_trailing.py` (after both trackers have run)

---

## Known limits

- Financial data comes mostly from yfinance. Wrong values were caught and fixed by hand (beta, Ambuja debt). Treat any number not cross-checked with caution.
- HDFC Bank is valued by a dividend model, not a standard DCF, because bank cash flows do not separate cleanly. The reverse DCF skips it, and a price-to-book check is still to be done.
- Delisted companies have no price history in yfinance, so some premiums come from press reports.
- **Deal terms:** closing prices for Sun Pharma, HDFC Bank, Zomato, PVR, Ambuja and LTI were verified against Yahoo history. The four delisted companies (Ranbaxy, HDFC Ltd, INOX Leisure, Mindtree) could not be checked, so their prices are derived from reported percentage moves. Five of the six flagship close dates are confirmed from filings or agree across files, and Sun Pharma's is one day apart (24 vs 25 March 2015). INOX's and HDFC's FY22 figures were published after their announcements, so they are not strictly point-in-time. Each item is marked in the `notes` and `sources` columns of `deal_terms.csv`.
- **Reverse DCF:** the target-margin scenarios, the exit growth rate and the five-year horizon are assumptions, and the implied growth is sensitive to WACC (LTI-Mindtree falls from about 31% to about 23% at a lower WACC). Zomato's base is an annualised run rate and its EV is proxied by equity value. PVR-INOX's main table starts from FY20 revenue and a 10% margin taken from the script, which should be confirmed against INOX's annual report. The FY22-based version is in `pvr_inox_check.py`.
- **After a stock-swap merger the target is not reported separately,** so post-deal growth uses the combined company as a proxy, over different windows.
- **Promise checks:** Sun Pharma's delivered synergy is management's own claim and cannot be checked independently, and the "two-thirds" figure was seen in a search extract, not the full transcript. Blinkit's break-even uses a company-defined, unaudited adjusted EBITDA, and one source dates it earlier than the quarter used.
- **LTI-Mindtree:** the margin check starts at FY23, which may already be a combined-basis year. The peer comparison uses three companies and mixes EBITDA and EBIT, so the shortfall is an approximate size, not a precise one. The promise window closes on 14 November 2026.
- Claim extraction uses a free language model. Every quote is checked word for word against the source text, but the confidence label measures how specific a claim is, not how good the source is.
- Several claims rest on press write-ups, not company documents. The Adani cost figure is not a deal synergy.
- The post-close sample is small (18 deals), so the "13 of 18 trailed the Nifty" result is descriptive, not statistically significant (sign test p about 0.10). It uses the share-price return minus the Nifty return with no beta adjustment, and it is sensitive to the start date.
- See [methodology_notes.md](methodology_notes.md) for each exclusion and override.