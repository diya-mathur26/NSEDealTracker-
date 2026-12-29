# NSEDealTracker — File Guide
## Repository Architecture, Analytical Modules and Data Dependencies

This document provides a technical reference for navigating the NSEDealTracker repository.

It explains the purpose of the principal Python scripts, supporting datasets, research outputs and execution files used in the analysis of six flagship Indian M&A transactions and the wider comparison universe.

The repository is organised around five analytical areas:

1. Transaction terms and valuation.
2. Reverse DCF and implied-growth analysis.
3. Management commitments and synergy assessment.
4. Post-acquisition performance and promoter analysis.
5. Data collection, validation and research reproducibility.

---

## 1. Repository Overview

The project combines hand-researched transaction inputs, financial datasets, Python-based valuation models, management-claim extraction and automated integrity checks.

The principal repository structure is:

```text
NSEDealTracker/
│
├── cache/
│
├── data_pipeline/
│
├── tests/
│
├── .gitignore
├── FILE_GUIDE.md
├── README.md
├── WRITEUP.md
├── verdicts.md
├── methodology_notes.md
├── claims_page.py
├── image.png
├── requirements.txt
└── run_all.ps1
```

### Main directories

| Directory | Purpose |
|---|---|
| `data_pipeline/` | Data preparation, transaction calculations, valuation models, claim extraction and research-output generation |
| `cache/` | Cached and intermediate project outputs |
| `tests/` | Automated integrity checks for pipeline outputs |

### Main documentation files

| File | Purpose |
|---|---|
| `README.md` | Executive overview, key findings, methodology and project navigation |
| `WRITEUP.md` | Main research note and analytical conclusions |
| `verdicts.md` | Detailed transaction-level assessments |
| `methodology_notes.md` | Data sources, assumptions, formulas, limitations and revision history |
| `FILE_GUIDE.md` | Technical documentation of the repository |

---

# 2. Deal Terms, Price Testing and Management Promises

These modules form the core of the transaction-level research.

They establish the acquisition terms, calculate the valuation metrics, estimate implied growth requirements and compare management commitments with subsequent evidence.

| File | Purpose |
|---|---|
| `fill_deal.py` | Hand-researched transaction terms and supporting sources; writes the inputs to `deal_terms.csv` |
| `deal_terms.py` | Calculates transaction consideration, equity value, enterprise value, premiums and valuation multiples |
| `reverse_dcf.py` | Estimates the five-year revenue growth required to justify the acquisition price under selected assumptions and target margins |
| `price_test.py` | Compares reverse DCF growth requirements with the target's historical growth record |
| `pvr_inox_check.py` | Re-bases PVR / INOX reverse DCF analysis to the acquisition-date financial base using FY22 |
| `adani_ev.py` | Calculates Adani's enterprise value, including ACC's minority interest, and cross-checks it against Holcim's published enterprise value |
| `actual_vs_implied.py` | Compares combined-company operating outcomes with the growth requirements implied by the acquisition valuation |
| `actuals.csv` | Supporting financial inputs used in actual-versus-implied analysis |
| `accretion_dilution.py` | Calculates and evaluates EPS comparisons, with financial years and comparison bases explicitly identified |
| `promise_table.py` | Builds the flagship management-promise ledger covering ten commitments |
| `comp_promise_table.py` | Builds the preliminary management-promise ledger for the comparison transaction set |
| `peer_check.py` | Compares LTI / Mindtree margin performance with TCS, Infosys and HCLTech |
| `count_trailing.py` | Calculates the number of acquirers underperforming the Nifty 50 and performs the sign test |
| `make_exhibits.py` | Generates charts and visual exhibits in the `exhibits/` directory |
| `verify_inputs.py` | Checks research inputs and data consistency |
| `fix_close_dates.py` | Applies corrections to transaction completion dates |
| `pdf_grep.py` | Searches PDF documents for relevant text and supporting evidence |

### Analytical sequence

The principal valuation workflow follows this logic:

```text
Hand-researched transaction inputs
              |
              v
         fill_deal.py
              |
              v
         deal_terms.csv
              |
              v
         deal_terms.py
              |
              v
      Transaction valuation
              |
              v
         reverse_dcf.py
              |
              v
         price_test.py
              |
              v
 Historical versus implied growth
```

The actual-versus-implied comparison, peer analysis and transaction-specific checks provide additional context around the primary valuation results.

The management-promise modules operate as a separate analytical stream, evaluating commitments and evidence rather than acquisition valuation.

---

# 3. Data, Multiples and Supporting DCF Analysis

These modules support the financial dataset, transaction comparisons and discount-rate calculations.

| File | Purpose |
|---|---|
| `build_dataset.py` | Builds the core financial dataset |
| `data_sources.py` | Defines and manages financial-data sources |
| `yahoo_data.py` | Retrieves financial and historical market data through yfinance |
| `manual_overrides.csv` | Stores manually corrected or overridden data inputs |
| `valuation_multiples.py` | Calculates valuation multiples, including EV / EBITDA and price-to-book for financial institutions |
| `deal_premium.py` | Analyses deal-related premiums and market reactions |
| `calculate_premiums.py` | Performs acquisition-premium calculations |
| `target_premium.py` | Analyses target-company premiums |
| `flagship_premium_final.csv` | Hand-verified premium dataset for the flagship transactions |
| `beta_calc.py` | Estimates beta inputs used in discount-rate calculations |
| `cost_of_debt.py` | Estimates cost-of-debt inputs |
| `final_wacc.py` | Calculates the transaction-specific WACC used in valuation models |
| `dcf_*.py` | Earlier FCFF DCF models retained as supporting valuation analysis |
| `hdfc_ddm.py` | Dividend Discount Model for HDFC |
| `acquirer_pre_deal_eps.py` | Earlier pre-deal EPS analysis using manually sourced figures |

### Financial data workflow

The core dataset uses multiple information sources.

The documented hierarchy is:

1. Yahoo Finance through yfinance.
2. screener.in.
3. Manual overrides where vendor data are unavailable or inaccurate.

The manual override file is important because automated financial datasets may contain incorrect values, inconsistent reporting periods or incomplete corporate-action adjustments.

Vendor data should therefore be treated as inputs requiring validation, not as unquestioned ground truth.

### Valuation methodology

The valuation modules support different analytical purposes:

- `valuation_multiples.py` provides transaction and peer valuation measures.
- `final_wacc.py` provides discount rates for reverse DCF analysis.
- `reverse_dcf.py` solves for the growth required to support the acquisition price.
- `dcf_*.py` contains earlier forward DCF analysis using alternative valuation references.
- `hdfc_ddm.py` applies a dividend-based valuation approach to HDFC.

The earlier DCF models use today's market price as a benchmark and are retained for context. They should not be confused with the primary reverse DCF framework, which tests the price paid at the time of the acquisition.

---

# 4. Post-Close Performance, Claims and Promoter Analysis

These modules extend the transaction analysis beyond the acquisition announcement and valuation date.

They examine market performance, management statements and promoter ownership.

| File | Purpose |
|---|---|
| `post_close_tracker.py` | Tracks acquirer share-price performance against the Nifty 50 over 24 months after transaction completion |
| `post_close_tracker_compset.py` | Performs equivalent post-close tracking for comparison-set transactions |
| `post_close_dates*.csv` | Stores transaction completion dates used by the post-close tracking modules |
| `rag_pipeline.py` | Indexes supporting PDF documents for retrieval and research |
| `claim_extraction.py` | Extracts potential management claims from indexed source documents |
| `claims_page.py` | Provides the Streamlit interface for reviewing extracted management claims |
| `promoter_overlay.py` | Analyses promoter shareholding around transaction dates |
| `promoter_shareholding.csv` | Supporting promoter ownership dataset |
| `synergy_realization.py` | Analyses synergy commitments and reported achievement |
| `synergy_manual_rows.py` | Handles manually researched synergy observations and supporting entries |

## 4.1 Post-close performance

The post-close tracking modules compare acquirer performance with the Nifty 50 over a 24-month observation period.

The output supports:

- Relative share-price comparisons.
- Outperformance and underperformance classification.
- Summary counts across flagship and comparison transactions.
- Sign-test analysis.

For transactions where the acquiring entity is not separately listed, an identified listed proxy may be used.

The methodology and proxy limitations are documented in `methodology_notes.md`.

## 4.2 Management-claim extraction

The claim-extraction workflow combines document retrieval with automated identification of potential management statements.

The principal components are:

- `rag_pipeline.py`: prepares and indexes supporting PDF documents.
- `claim_extraction.py`: identifies relevant claims and their supporting text.
- `claims_page.py`: presents extracted claims through a Streamlit interface.

Automated extraction is intended to support research discovery and organisation.

Extracted quotations must be checked against the original documents before being treated as verified evidence.

The extraction confidence label concerns the specificity of the identified claim, not the authority or reliability of its source.

## 4.3 Synergy analysis

The synergy modules support the assessment of management commitments involving operating efficiencies and financial benefits.

`synergy_realization.py` handles the analytical checks, while `synergy_manual_rows.py` contains manually researched observations.

The Sun Pharma / Ranbaxy synergy timeline receives specific treatment because the original target definition and subsequent management disclosures were not sufficiently clear to establish independent achievement.

---

# 5. Testing and Data Integrity

The project includes automated checks intended to identify inconsistencies in generated outputs.

### Test file

```text
tests/test_pipeline_outputs.py
```

This file runs the pipeline-output integrity checks.

The main execution script also includes seven integrity checks when the verdict-output phase is run.

### Input-validation scripts

| File | Purpose |
|---|---|
| `verify_inputs.py` | Checks the validity and consistency of research inputs |
| `fix_close_dates.py` | Applies documented transaction-date corrections |
| `pdf_grep.py` | Supports document-level text searches |

### Why integrity checks matter

The project combines information from company disclosures, financial datasets, manually researched transaction terms and model-generated outputs.

An incorrect date, share count, financial period or transaction input can affect several downstream calculations.

Input validation and output checks therefore form part of the research methodology, not merely software maintenance.

---

# 6. Pipeline Execution

Run commands from the project root unless an early-stage script specifically requires entering `data_pipeline` first.

## 6.1 Install dependencies

```bash
py -m pip install -r requirements.txt
```

This installs the Python packages listed in `requirements.txt`.

## 6.2 Rebuild verdict outputs

```powershell
.\run_all.ps1 -Phase7Only
```

This rebuilds the outputs used in the verdicts and runs seven integrity checks.

## 6.3 Run the complete pipeline

```powershell
.\run_all.ps1
```

Running the script without the `-Phase7Only` flag also refreshes live-price data used in the supporting analysis.

The complete pipeline should be used when the supporting financial and market datasets need to be refreshed, rather than only rebuilding the final verdict outputs.

## 6.4 Claim-extraction API dependency

Claim extraction requires an OpenRouter API key stored in:

```text
data_pipeline/api_key.txt
```

The key is excluded from version control through `.gitignore`.

Do not commit API keys, passwords or other credentials to the repository.

---

# 7. Important Data and Modelling Considerations

The following distinctions are important when interpreting repository outputs.

### Transaction inputs versus calculated outputs

Hand-researched transaction terms are stored separately from derived valuation metrics.

For example, enterprise value, acquisition premiums and valuation multiples are calculated from underlying transaction inputs rather than treated as independent source observations.

### Observed values versus manual overrides

Financial data retrieved from external providers may be incomplete or inaccurate.

`manual_overrides.csv` records selected corrections and should be considered when reproducing calculations.

### Historical versus post-merger financials

Standalone target financials and combined-company financials are not interchangeable.

Post-merger operating outcomes provide context but do not necessarily validate the standalone target's original implied growth requirement.

### Model assumptions versus company disclosures

WACC, target EBIT margins, terminal growth and reinvestment ratios are valuation assumptions.

They should not be presented as management guidance or directly observed financial facts.

### Automated claims versus verified evidence

An extracted management statement is a candidate research observation.

It becomes usable evidence only after checking its wording and context against the original source.

---

# 8. Supporting Research Documents

The repository includes four research-facing documents.

| Document | Role |
|---|---|
| `README.md` | Introduces the project and summarises its principal findings |
| `WRITEUP.md` | Presents the full research argument |
| `verdicts.md` | Provides detailed transaction-level conclusions |
| `methodology_notes.md` | Documents the analytical methods, assumptions and research limitations |

This separation keeps the public-facing research narrative distinct from the technical implementation.

---

# 9. Reproducibility and Research Maintenance

For reproducible research, the following practices should be maintained:

1. Preserve original transaction disclosures and supporting source documents.
2. Record the source and financial period for manually researched inputs.
3. Keep manual overrides visible rather than silently changing vendor data.
4. Document transaction-date and corporate-action corrections.
5. Label derived values and estimates separately from directly disclosed figures.
6. Re-run integrity checks after changing core inputs or analytical scripts.
7. Update the research note and deal verdicts when a material input or conclusion changes.
8. Preserve the revision history when methodology changes affect previously reported findings.

The repository should allow another analyst to trace a research conclusion back to its relevant inputs, calculation modules and supporting documentation.

---

## Final Repository Principle

**Every research conclusion should be traceable to an input, a calculation or a documented source.**

NSEDealTracker is designed to make transaction analysis reproducible by separating source information, financial calculations, valuation assumptions, management claims and research interpretation.

The repository is therefore both a financial research project and a documented analytical pipeline.