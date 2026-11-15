# File guide

Run commands from the project root; the early scripts expect `cd data_pipeline` first.

## Deal terms, price test and promises (what the verdicts use)

| File | Purpose |
|---|---|
| `fill_deal.py` | Hand-researched deal terms with sources, written to `deal_terms.csv` |
| `deal_terms.py` | Price paid, equity value, EV, premium and multiples |
| `reverse_dcf.py` | Five-year revenue growth the price required, at three target margins |
| `price_test.py` | Required growth against the target's prior record |
| `pvr_inox_check.py` | PVR / INOX reverse DCF re-based to the price date (FY22) |
| `adani_ev.py` | Adani EV including the ACC minority, cross-checked to Holcim's published EV |
| `actual_vs_implied.py`, `actuals.csv` | Combined-company outcomes against required growth |
| `accretion_dilution.py` | EPS comparisons, each labelled with the years and what it can show |
| `promise_table.py` | Flagship promise ledger (ten promises) |
| `comp_promise_table.py` | Comp-set promise ledger (preliminary) |
| `peer_check.py` | LTI / Mindtree margin against TCS, Infosys, HCLTech |
| `count_trailing.py` | Share-price count against the Nifty and sign test |
| `make_exhibits.py` | Charts in `exhibits/` |
| `verify_inputs.py`, `fix_close_dates.py`, `pdf_grep.py` | Input checks, date corrections, PDF search |

## Data, multiples and the earlier DCF (supporting analysis)

| File | Purpose |
|---|---|
| `build_dataset.py`, `data_sources.py`, `yahoo_data.py`, `manual_overrides.csv` | Core dataset; yfinance, then screener.in, then manual overrides |
| `valuation_multiples.py` | EV/EBITDA, or price-to-book for financials |
| `deal_premium.py`, `calculate_premiums.py`, `target_premium.py`, `flagship_premium_final.csv` | Acquirer reaction and target premium (hand-verified set) |
| `beta_calc.py`, `cost_of_debt.py`, `final_wacc.py` | Discount rate by deal |
| `dcf_*.py`, `hdfc_ddm.py` | Original FCFF DCF and HDFC dividend model (benchmark: today's price, so context only) |
| `accretion` input: `acquirer_pre_deal_eps.py` | Early pre-deal EPS attempt; figures sourced by hand |

## Post-close, claims and promoters

| File | Purpose |
|---|---|
| `post_close_tracker.py`, `post_close_tracker_compset.py`, `post_close_dates*.csv` | Acquirer share price against the Nifty, 24 months |
| `rag_pipeline.py`, `claim_extraction.py`, `claims_page.py` | PDF index, quote-checked management claims, Streamlit viewer |
| `promoter_overlay.py`, `promoter_shareholding.csv` | Promoter holdings around each deal |
| `synergy_realization.py`, `synergy_manual_rows.py` | Synergy checks; Sun Pharma promise timeline |

`tests/test_pipeline_outputs.py` runs the integrity checks. `run_all.ps1` runs the pipeline in order.