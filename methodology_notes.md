# Methodology Notes
## Data, Valuation Framework, Assumptions and Research Controls

*NSEDealTracker | Research status: 5 November 2026*

This document describes the data sources, analytical methods, modelling assumptions, transaction-specific adjustments and limitations underlying NSEDealTracker.

It is intended to provide a transparent record of how the research findings were produced and how key inputs should be interpreted.

The project evaluates six flagship Indian M&A transactions across two dimensions:

1. **Price:** The operating performance implied by the acquisition valuation.
2. **Delivery:** The extent to which management commitments can be tested against subsequent evidence.

The analysis combines transaction valuation, reverse DCF modelling, historical growth comparisons, sensitivity analysis, management-promise tracking, EPS comparisons and post-acquisition share-price analysis.

---

# 1. Research Scope and Transaction Selection

## 1.1 Flagship transaction universe

Six transactions were selected for detailed analysis:

| Transaction | Announcement year | Primary analytical focus |
|---|---:|---|
| Sun Pharma / Ranbaxy | 2014 | Reverse DCF, margin recovery, EPS and synergy commitments |
| LTI / Mindtree | 2022 | Reverse DCF, IT peer comparison and margin synergies |
| Zomato / Blinkit | 2022 | Reverse DCF, growth expectations and break-even commitment |
| PVR / INOX | 2022 | Reverse DCF, acquisition premium and synergy valuation |
| HDFC Ltd / HDFC Bank | 2022 | Price-to-book and EPS accretion |
| Adani / Ambuja & ACC | 2022 | Enterprise value, EBITDA multiples and operating profitability |

Selection was based on transaction size, public coverage, availability of financial information and the presence of identifiable management statements.

The sample consists of completed transactions. It does not represent all Indian M&A activity.

## 1.2 Comparison universe

Fourteen additional transactions form the comparison universe.

These receive transaction-multiple and 24-month post-close share-price analysis. A preliminary management-promise ledger has also been developed for part of this group.

The comparison-set promise research is incomplete: six of the 14 transactions have been searched, with seven still to be searched.

## 1.3 Exclusions and data limitations

Certain transactions were excluded from particular analyses because the available information did not support a consistent valuation or performance test.

- **JSW Steel / Bhushan Power:** Excluded from price-based tracking because the Supreme Court voided the resolution plan in May 2025. The legal outcome is not treated as an operating-performance observation.
- **Piramal / DHFL:** No sufficiently usable price data were available for the relevant analysis.
- Transactions with missing operating inputs are excluded from specific model calculations rather than assigned unsupported estimates.

---

# 2. Data Sources and Verification

## 2.1 Source hierarchy

The research uses the following information sources:

1. Company announcements and transaction disclosures.
2. Stock-exchange filings.
3. Annual reports and quarterly financial results.
4. Earnings-call transcripts.
5. Broker research and valuation references.
6. Reputable financial press coverage.
7. Yahoo Finance historical price data.
8. Secondary data platforms, including screener.in.

Hand-researched transaction inputs are documented in `fill_deal.py` and written to `deal_terms.csv`.

Supporting financial datasets are built through the data pipeline using source data, vendor data and manual overrides.

## 2.2 Price-data cross-checks

Yahoo Finance observations were compared with the corresponding project price inputs.

| Security | Yahoo Finance observation | Project input |
|---|---:|---:|
| Sun Pharma | ₹571.80 | ₹571.90 |
| Zomato | ₹70.50 | ₹70.35 |
| PVR | ₹1,821.65 | ₹1,826.70 |
| Ambuja | ₹359.10 | ₹358.80 |
| LTI | ₹4,593.00 | ₹4,593.10 |
| HDFC Bank | ₹1,506.00 | ₹1,506.30 |

The observations differ by less than approximately 0.3%.

HDFC Bank's price is adjusted for its 2025 bonus issue.

These comparisons provide a data-consistency check; they do not independently validate every historical price or corporate-action adjustment in the dataset.

## 2.3 Delisted target prices

Four flagship targets were delisted following their transactions:

- Ranbaxy Laboratories
- HDFC Ltd
- INOX Leisure
- Mindtree

Where a directly observable pre-announcement market price was unavailable, the relevant price was derived from reported percentage movements and transaction information.

The derived Ranbaxy price was checked against the implied announcement value of approximately ₹457 per share.

These inputs are identified as derived rather than treated as directly observed market prices.

## 2.4 Transaction dates

Transaction announcement and completion dates were checked against company disclosures and filings.

Particular attention was given to:

- PVR / INOX completion: 6 February 2023.
- Adani / Ambuja and ACC completion: 16 September 2022.

The Adani completion date was corrected against transaction filings.

## 2.5 Point-in-time information

The research distinguishes information available at the announcement date from information published later.

Two important exceptions are:

- INOX FY22 results, published on 2 May 2022, after the 27 March 2022 merger announcement.
- HDFC FY22 results, published after the 4 April 2022 merger announcement.

These figures are used where relevant to the subsequent analytical reconstruction, but they should not be presented as information necessarily available to investors at announcement.

Mindtree, Zomato and Ambuja inputs used in the relevant announcement-date analyses were publicly available at the time.

---

# 3. Transaction Terms and Valuation Inputs

## 3.1 Sun Pharma / Ranbaxy

- Announced on 6 April 2014.
- Announcement occurred on a Sunday; market-price comparisons use the relevant 4 April closing prices.
- The analysis uses unaudited CY2013 financial information.
- Ranbaxy's audited reporting period was 15 months to March 2014.
- Net debt was approximately US$758 million, translated using an assumed exchange rate of ₹61.8 per US dollar.
- Transaction equity value was approximately ₹19,389 crore.
- Enterprise value was approximately ₹24,073 crore.

The difference between the headline premium to the last closing price and the premium to the 30-day and 60-day VWAP is retained in the analysis. These measures use different reference prices and should not be treated as interchangeable.

## 3.2 HDFC Ltd / HDFC Bank

The transaction was announced on 4 April 2022.

The price analysis uses 1 April 2022 closing prices. The share count is approximate at approximately 181 crore HDFC Ltd shares.

Price-to-book calculations use December 2021 net worth:

| Metric | HDFC Ltd | HDFC Bank |
|---|---:|---:|
| Net worth | Approximately ₹1,15,400 crore | ₹2,23,394–2,29,640 crore |
| Book value per share | Approximately ₹638 | ₹403–414 |
| Implied price-to-book | Approximately 4.0x | Approximately 3.6–3.7x |

HDFC Ltd's book value includes its investment in HDFC Bank, which was cancelled in the merger.

A secondary summary of the scheme describes a 50/50 weighting of comparable valuation approaches and fairness opinions from Morgan Stanley and Bank of America. This summary was not independently checked against the complete scheme document.

## 3.3 Zomato / Blinkit

Zomato acquired 91.6% of Blinkit for approximately ₹4,447 crore.

The implied value of 100% of Blinkit was approximately ₹4,855 crore.

The enterprise value is proxied by equity value because standalone net debt information was unavailable.

The revenue base used in the reverse DCF is an annualised May 2022 run-rate of approximately ₹696 crore. FY22 reported turnover of ₹236 crore was considered too stale for the announcement-date valuation base.

This distinction matters because the model is testing the acquisition price against the revenue level relevant to the transaction date, rather than an earlier financial-year figure.

## 3.4 PVR / INOX

The analysis uses prices derived from reported 28 March 2022 market movements, with the PVR price independently checked.

INOX FY22 EBITDA was approximately negative ₹87 crore before leases.

Net debt excludes lease liabilities.

The main reverse DCF model uses FY20 revenue of approximately ₹1,914.6 crore as a pre-COVID reference. However, because FY20 precedes the acquisition price date by two years, a separate FY22-based check is provided.

Pre-COVID EBIT margin is approximately 12%. FY19 revenue was approximately ₹1,707 crore, with a reported operating margin of 17.9% and depreciation of approximately ₹95 crore.

FY20 lease-accounting figures are not directly comparable with earlier periods.

## 3.5 Adani / Ambuja & ACC

The enterprise-value analysis includes ACC's 49.95% minority interest not held by Ambuja.

At the Adani offer price of ₹2,300 per ACC share, the value of the minority stake was estimated at approximately ₹21,633 crore, based on 18.83 crore shares.

The analysis therefore considers the value of the full Ambuja and ACC operating businesses rather than only the equity interest directly held by Ambuja.

Holcim published an enterprise value of approximately ₹88,140 crore, equivalent to CHF 11.3 billion at an assumed exchange rate of ₹78 per CHF, and approximately 14.5x LTM EBITDA, net of December 2021 cash.

The difference between this value and the alternative enterprise-value calculation implies net cash of approximately ₹9,942 crore.

This is a derived figure, not an independently disclosed transaction input.

Peer valuation and EBITDA-per-tonne references are drawn from secondary financial reporting.

Three Adani PDFs in `rag_documents` are scanned documents, which limits direct text-based extraction.

## 3.6 LTI / Mindtree

The merger was announced after market close on 6 May 2022.

Mindtree net cash was approximately ₹3,601 crore.

FY22 EBITDA was not found in the available research inputs. The transaction multiple therefore uses the available financial basis documented in the deal calculations.

The merger had been reported before the formal announcement, so pre-announcement share prices may already have reflected some transaction expectations.

---

# 4. Reverse DCF Methodology

## 4.1 Objective

The reverse DCF model estimates the annual revenue growth required to justify the enterprise value paid for a target.

Instead of forecasting enterprise value from a chosen growth rate, the model starts with the acquisition enterprise value and solves for the revenue growth rate that equates discounted future FCFF with the price paid.

The result is an implied growth requirement under specified assumptions.

It is not a forecast of actual revenue growth.

## 4.2 Free Cash Flow to Firm

The model uses the standard FCFF framework:

\[
FCFF = EBIT(1-T)+D\&A-CapEx-\Delta NWC
\]

Where:

- \(EBIT\) = Earnings before interest and tax.
- \(T\) = Corporate tax rate.
- \(D\&A\) = Depreciation and amortisation.
- \(CapEx\) = Capital expenditure.
- \(\Delta NWC\) = Change in net working capital.

FCFF is discounted at WACC to estimate enterprise value.

The reverse DCF solver adjusts the annual revenue growth assumption until the present value of forecast cash flows equals the enterprise value paid.

## 4.3 Common model assumptions

| Assumption | Model treatment |
|---|---|
| Tax rate | 25.17% |
| Terminal growth | 5% |
| Forecast horizon | 10 years |
| Initial growth period | Five years |
| Growth transition | Linear fade towards terminal growth during years 6–10 |
| EBIT margin | Linear transition from starting margin to target margin over five years |
| Growth search range | -5% to 150% |

The model holds the selected target margin at its assumed level after the initial transition period, subject to the implementation in `reverse_dcf.py`.

The sales-to-capital assumption is transaction-specific.

## 4.4 Transaction-specific inputs

| Transaction | WACC | Sales per rupee of reinvestment | Starting EBIT margin |
|---|---:|---:|---:|
| Sun Pharma / Ranbaxy | 10.58% | 1.5 | 3% |
| PVR / INOX | 11.8% | 1.5 | 12% |
| LTI / Mindtree | 13.76% | 3.0 | 18.9% |
| Zomato / Blinkit | 15.18% | 3.0 | -25% |

WACC estimates are produced through `final_wacc.py`.

Other assumptions, including target EBIT margins and reinvestment ratios, are model inputs rather than observed market facts.

## 4.5 LTI / Mindtree sensitivity

At a 19% target EBIT margin:

| WACC | Implied growth |
|---:|---:|
| 13.76% | 31.1% |
| 12.5% | 26.7% |
| 11.5% | 23.0% |
| 10.5% | 19.0% |

Across the tested WACC range of 10.5–13.8% and target EBIT margins of 17–21%, implied growth ranges from approximately 17% to 34%.

Separately, the 25-combination grid uses WACCs of 11.8–15.8% and margins of 15–23%; implied growth there ranged from about 20% to 45%, above Mindtree's historical growth of 14.5% in all 25.

## 4.6 PVR / INOX: acquisition-date re-basing

The principal PVR / INOX model uses FY20 revenue of approximately ₹1,914.6 crore to avoid using the COVID-affected FY22 revenue trough as the sole starting point.

However, this starts the growth calculation two years before the acquisition price date.

A separate FY22-based check uses revenue of approximately ₹683.9 crore and starting EBIT margin assumptions of -15%, -25% and -35%.

The resulting implied growth estimates shift by approximately one to two percentage points under the documented alternative assumptions.

At target EBIT margins of 12%, 14% and 18%, the FY22-based model produces approximate growth requirements of 81%, 66% and 52%.

The corresponding year-five revenue requirements are approximately:

| Target EBIT margin | Implied FY27 revenue |
|---|---:|
| 12% | ₹13,300 crore |
| 14% | ₹8,700 crore |
| 18% | ₹5,500 crore |

The FY20-based result and FY22-based result should be reported separately because they use different starting periods and valuation clocks.

## 4.7 Transactions excluded from reverse DCF

**HDFC / HDFC Bank**

Conventional FCFF reverse DCF is not applied because lender valuation requires a different framework. Price-to-book and EPS comparisons are used instead.

**Adani / Ambuja & ACC**

A reverse DCF is not performed because a sufficiently verified starting EBIT margin was unavailable.

## 4.8 Sensitivity construction

The sensitivity analysis varies WACC by ±2 percentage points and tests five target EBIT margin assumptions.

The following variables are held fixed:

- Reinvestment ratio.
- Starting EBIT margin.
- Terminal growth rate of 5%.
- Five-year initial growth horizon.

This produces 25 combinations for each modelled transaction.

The results above the historical benchmark are:

| Transaction | Combinations above historical growth |
|---|---:|
| LTI / Mindtree | 25 / 25 |
| Zomato / Blinkit | 25 / 25 |
| PVR / INOX, FY22-based | 25 / 25 |
| Sun Pharma / Ranbaxy | 16 / 25 |

For Zomato / Blinkit, the sensitivity analysis indicates that no tested growth rate justifies the price at the lowest 4% target margin considered in that specific sensitivity calculation.

The sensitivity grid is a robustness check within the selected model framework, not a probability distribution over future outcomes.

---

# 5. Historical Growth and Peer Comparators

Historical growth benchmarks are used to provide context for the implied revenue growth requirements.

| Target | Historical growth benchmark | Measurement period |
|---|---:|---|
| Ranbaxy | 7.4% | CY2010–CY2013, excluding CY2012 |
| Mindtree | 14.5% | FY19–FY22 |
| Blinkit | 18.1% | FY21–FY22 |
| INOX | 13.1% | FY16–FY20 net revenue |

Mindtree's FY19 revenue is derived from reported FY20 growth.

Blinkit's historical benchmark is based on only one year of growth and is therefore a limited comparator.

INOX's gross-revenue growth series is approximately 9.5%, compared with the 13.1% net-revenue measure used in the main comparison.

The revenue definitions should not be mixed when comparing the growth benchmarks.

## 5.1 Post-merger operating outcomes

Combined-company financials provide additional context but are not direct standalone-target validation.

| Combined business | Starting revenue | Ending revenue | Period | CAGR |
|---|---:|---:|---|---:|
| LTI / Mindtree | ₹33,183 crore | ₹42,308 crore | FY23–FY26 | 8.4% |
| PVR / INOX | ₹5,329 crore | ₹6,646 crore | FY20–FY26 | 3.7% |

These figures include both businesses and are affected by changes in business mix and market conditions.

They should not be treated as like-for-like comparisons with target-only reverse DCF requirements.

---

# 6. Transaction Multiples and Premium Analysis

## 6.1 Valuation measures

The project uses valuation measures according to the nature of the transaction and the availability of financial inputs.

| Measure | Application |
|---|---|
| EV / EBITDA | Operating-company transaction valuation |
| EV / Revenue | Useful where EBITDA is negative or not meaningful |
| Price-to-book | Financial institutions and lending businesses |
| Premium to last close | Market-price reference for acquisition consideration |
| Premium to VWAP | Alternative reference when pre-announcement price movements are significant |

Multiples are calculated using the financial periods and definitions documented in the relevant deal inputs.

Lease-accounting differences, minority interests and unusual financial items can affect comparability.

## 6.2 Acquisition premiums

The premium is calculated using the selected reference market price:

\[
Premium = \left(\frac{Offer\ Price}{Reference\ Price}-1\right)\times100
\]

The reference price may be the last closing price or a specified VWAP.

These measures are not interchangeable.

For transactions involving stock swaps, the implied offer value depends on the exchange ratio and the relevant share prices.

---

# 7. Management Promise Ledger

## 7.1 Objective

The promise ledger converts management statements into individually testable commitments.

Each entry records:

- Transaction.
- Original management commitment.
- Source of the statement.
- Deadline.
- Observed or reported outcome.
- Supporting evidence.
- Delivery classification.

The objective is to avoid treating general strategic statements as measurable financial commitments.

## 7.2 Classification framework

The project uses the following delivery classifications:

| Classification | Meaning |
|---|---|
| Met | The commitment was achieved within the stated period |
| Missed | The commitment was not achieved within the specified period |
| Not delivered | Available evidence indicates that the stated outcome was not achieved |
| Not confirmed | Management reported progress, but final achievement was not independently established |
| Largely met | Most of the stated commitment was reported as achieved |
| Not clearly met | Available evidence does not establish meaningful achievement |
| To check | Further evidence is required |
| Not testable | The commitment lacked a sufficiently specific measurable target |

The classification describes the available evidence. It should not be interpreted as a legal or accounting determination.

## 7.3 Deadline interpretation

Where management used broad timing language, a consistent deadline convention was applied.

| Commitment | Interpreted deadline |
|---|---|
| HDFC / HDFC Bank completion | 18 months from announcement: 4 October 2023 |
| Zomato / Blinkit closing | "Early August 2022" interpreted as 15 August 2022 |
| Adani / Ambuja & ACC closing | "Second half 2022" interpreted as 31 December 2022 |
| Blinkit break-even | Three years from announcement |
| LTI / Mindtree margin synergy | Four years from merger completion: 14 November 2026 |
| PVR / INOX synergies | 24 months from effective date |
| Sun Pharma / Ranbaxy synergies | 31 March 2018 |

These conventions are documented interpretations of management language, not necessarily explicit dates stated in the original announcements.

## 7.4 Evidence collection

Management commitments were identified through transaction announcements, earnings calls and press coverage.

The search was not exhaustive.

For Sun Pharma / Ranbaxy, the Q4 FY17 and Q4 FY18 earnings-call transcripts were read in full to examine the synergy statements and subsequent management responses.

For other commitments, source coverage varies and is recorded in the relevant research files.

## 7.5 Preliminary comparison-set ledger

The comparison-set ledger covers six of the 14 additional transactions.

Examples include:

- UltraTech / Century: completion commitment missed by approximately seven months.
- ICICI Lombard / Bharti AXA: completion approximately four months early.
- HDFC Life / Exide Life: completion approximately six months early.
- Vodafone Idea: annual synergy commitment of approximately ₹14,000 crore; final achievement unconfirmed.
- Airtel / Tata Tele: broad synergy language without a sufficiently specific numerical target.
- Tata Steel / Bhushan: synergy commitment without a sufficiently specific numerical figure.

The ledger is preliminary. Seven comparison-set transactions remain to be searched.

---

# 8. EPS Accretion and Dilution

EPS comparisons are conducted using explicitly labelled financial periods and earnings bases.

The objective is to distinguish acquisition-related changes from changes arising from unusual items, different reporting periods or the acquirer's own earnings growth.

## 8.1 Sun Pharma / Ranbaxy

Reported EPS increased from approximately ₹15.17 in FY14 to ₹18.87 in FY15, an increase of approximately 24.4%.

However, FY14 included a litigation provision of approximately ₹2,517 crore.

The adjusted FY14 profit base implies EPS of approximately ₹27.63.

Compared with FY15 EPS of ₹18.87, this produces an estimated decline of approximately 31.7%.

The adjusted comparison is not a clean measure of merger accretion because it depends on the treatment of the litigation provision and the financial-year comparison.

## 8.2 HDFC / HDFC Bank

The FY23 pro-forma EPS estimate is approximately ₹80.14, calculated using estimated merged earnings of ₹60,348 crore and approximately 7,530 million shares.

The comparison benchmarks are:

- HDFC Bank standalone EPS: approximately ₹79.25.
- HDFC Bank consolidated EPS: approximately ₹82.44.

The pro-forma comparison therefore ranges from approximately +1.1% to -2.8%.

The FY22 standalone EPS of approximately ₹66.80 is not used as evidence of merger-driven accretion because the movement to ₹79.25 reflects the bank's own earnings growth.

## 8.3 PVR / INOX

The loss-per-share comparison moves from approximately ₹80.10 in FY22 to ₹3.26 in FY24.

A percentage accretion calculation is not meaningful on a negative earnings base.

The comparison is retained as an observation of the reported financial recovery, not as proof of acquisition-driven accretion.

---

# 9. Post-Close Share-Price Tracker

## 9.1 Method

The post-close tracker compares acquirer share-price performance with the Nifty 50 over 24 months from transaction completion.

The analysis reports whether the acquirer underperformed or outperformed the benchmark.

For transactions where the acquirer was not separately listed, an available listed proxy is used and identified.

## 9.2 Results

| Group | Acquirers underperforming | Observations |
|---|---:|---:|
| Flagship transactions | 5 | 6 |
| Comparison transactions | 8 | 12 |
| **Total** | **13** | **18** |

A two-sided sign test against a fair-coin benchmark produces a p-value of approximately 0.10.

This is descriptive evidence and does not establish causal underperformance.

## 9.3 Special treatment and limitations

Adani's listed proxy is Ambuja because the buyer was not listed as a standalone entity.

Ambuja's subsequent share price also reflects a later equity infusion of approximately ₹20,000 crore.

The Adani observation is sensitive to the selected close date. Moving the start date from 1 September to 16 September 2022 changes the 24-month relative return from approximately +8.0% to -22.3%.

The analysis is not risk-adjusted and does not control for sector or market exposure.

Zomato's substantial positive return also affects average-return calculations, which is why the research emphasises the count of outperformers and underperformers.

---

# 10. Data Quality, Biases and Limitations

## 10.1 Selection bias

The research focuses on large, listed, well-covered and completed transactions.

This excludes smaller transactions, abandoned deals and transactions with limited public information.

The resulting sample may overrepresent transactions with better disclosure and cannot be treated as representative of the entire Indian M&A market.

## 10.2 Hindsight bias

Some post-transaction outcomes are used to assess commitments and operating performance.

These outcomes were not necessarily available at the time the original acquisition price was determined.

Blinkit's subsequent profitability and business-model changes are particularly important examples.

## 10.3 Small sample

The flagship analysis covers six transactions and ten management commitments.

The evidence is insufficient to establish a broad statistical relationship between acquisition valuation, synergy delivery and shareholder returns.

## 10.4 Assumption dependence

Reverse DCF results depend on:

- WACC.
- Starting and target EBIT margins.
- Revenue-growth assumptions.
- Reinvestment ratios.
- Forecast horizon.
- Terminal growth.

Sensitivity analysis tests selected alternative assumptions but does not eliminate model risk.

## 10.5 Combined-company proxies

Post-merger financial performance includes both acquirer and target operations.

These figures are not directly comparable with standalone-target historical performance or reverse DCF requirements.

## 10.6 Company-reported synergies

The Sun Pharma / Ranbaxy and PVR / INOX synergy assessments rely on management-reported figures that were not independently verified.

## 10.7 Derived inputs

Certain values depend on estimates or indirect calculations:

- Pre-announcement prices for delisted targets.
- Adani's implied net cash.
- HDFC consolidated EPS and share-count calculations.
- ACC minority interest at the offer price.
- Some peer valuation references from secondary reporting.

These should not be represented as directly disclosed company figures.

## 10.8 Vendor-data limitations

Yahoo Finance data were found to contain inaccuracies in some fields, including beta and Ambuja debt.

Manual overrides were applied where required.

The data pipeline uses vendor information as an input source, not as an unquestioned source of truth.

## 10.9 Automated claim extraction

The LLM-based claim extraction process identifies potential management statements.

Extracted quotations are checked word-for-word against the underlying source.

The extraction confidence label measures the specificity of the claim, not the reliability or authority of the source.

A high extraction-confidence score must therefore not be interpreted as independent verification of the underlying management statement.

---

# 11. Reproducibility and Pipeline Controls

The project contains separate scripts for transaction inputs, valuation models, price comparisons, management commitments and post-close tracking.

The main pipeline is orchestrated through `run_all.ps1`.

## 11.1 Installation

Run from the project root:

```bash
py -m pip install -r requirements.txt
```

## 11.2 Rebuild verdict outputs

```powershell
.\run_all.ps1 -Phase7Only
```

This rebuilds the outputs used in the verdicts and runs seven integrity checks.

Running the script without `-Phase7Only` also refreshes live-price data used in supporting analysis.

## 11.3 Integrity tests

The integrity checks are implemented in:

```text
tests/test_pipeline_outputs.py
```

The project also includes input-validation and correction scripts such as:

- `verify_inputs.py`
- `fix_close_dates.py`
- `pdf_grep.py`

## 11.4 Claim extraction dependency

Claim extraction requires an OpenRouter API key stored at:

```text
data_pipeline/api_key.txt
```

The key is excluded from version control through `.gitignore`.

## 11.5 Script documentation

A full description of the pipeline, data files and script purposes is provided in `FILE_GUIDE.md`.

---

# 12. Revision History

The research has undergone several methodological changes to improve consistency and reduce misleading comparisons.

| Revision | Change |
|---|---|
| Valuation framework | Replaced comparison with today's market price with reverse DCF analysis against the acquisition price |
| Transaction dates | Corrected PVR / INOX and Adani completion dates |
| Post-close tracker | Updated underperforming-acquirer count from 12 to 13 of 18 |
| EPS methodology | Replaced cross-year accretion claims with explicitly labelled same-year comparisons |
| Comparison universe | Removed a deal-counting filter that excluded Tata Steel / Bhushan by name |
| PVR valuation | Added FY22 acquisition-date reverse DCF alongside the FY20 pre-COVID model |
| PVR margin | Restated pre-COVID EBIT margin from 10% to approximately 12% |
| LTI margin | Restated margin analysis on an EBIT basis using FY22 combined baseline of 17.8% |
| PVR synergies | Reclassified the ₹225 crore synergy figure from a broker estimate to management guidance |
| Adani valuation | Added ACC minority interest using open-offer share count |
| 29 December 2026 | LTI / Mindtree peer comparison moved to the FY22 baseline (shortfall about 230 bps, previously 250); FY22-baseline HDFC accretion restated as +20.0%; timing commitments recounted as seven |
| Adani net cash | Added the implied net-cash bridge from Holcim's published enterprise value |
| HDFC valuation | Added relative price-to-book analysis and the first-year EPS commitment |

The revision history is intended to make important methodological changes visible rather than silently replacing earlier calculations.

---

# 13. Open Research Items

The following items remain incomplete or require additional primary-source confirmation.

| Research item | Reason for follow-up |
|---|---|
| Complete comparison-set promise ledger | Seven of 14 comparison transactions remain to be searched |
| Confirm Blinkit break-even quarter | Verify timing against company disclosures |
| Confirm LTI / Mindtree Q2 FY27 margin | Confirm the latest in-window margin using company documents |
| Adani reverse DCF | Requires a sufficiently verified starting EBIT margin |
| PVR / INOX FY25 synergy reporting | Additional evidence required on reported synergy achievement |
| Mindtree FY22 EBITDA | Input was not found in the available research |
| Blinkit net debt | Standalone net debt information unavailable |
| HDFC Bank hedged flag | Claims-page classification requires confirmation |
| Adani scanned PDFs | Extract and verify relevant claims from scanned source documents |
| Sun Pharma earnings-call transcripts | Save the FY17 and FY18 transcripts in `rag_documents` for reproducible source access |

These items are open research tasks, not assumed completed work.

---

# 14. Interpretation

The methodology is designed to distinguish four different types of information:

1. **Observed facts:** Disclosed transaction terms, published financial results and documented dates.
2. **Calculated outputs:** Enterprise values, valuation multiples, implied growth rates and EPS comparisons.
3. **Management-reported outcomes:** Claimed synergies, integration progress and operating targets.
4. **Research judgements:** Price assessments, delivery classifications and confidence levels.

These categories should not be conflated.

A reverse DCF requirement above historical growth indicates that the price depended on a higher performance level under the chosen assumptions. It does not establish that the acquisition was necessarily overpriced.

A company-reported synergy figure establishes that management reported progress. It does not, without supporting evidence, establish independent verification.

Similarly, post-acquisition share-price underperformance does not establish that the acquisition caused the decline.

The research is therefore designed to make its assumptions and evidential limitations visible alongside its conclusions.

---

## Final Methodological Principle

**A defensible M&A assessment requires a clear distinction between the price paid, the performance required to justify it, the commitments made by management and the evidence available to verify delivery.**

NSEDealTracker applies this distinction consistently across its six flagship transactions and the wider comparison universe.