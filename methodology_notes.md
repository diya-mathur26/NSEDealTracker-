# Methodology Notes

Every exclusion, override and assumption in the project, in the order the phases were built. Figures marked
"derived" or "recalled" are labelled so a reader can see how firmly each number is supported.

---

# Part 1: Exclusions and overrides (Phases 1 to 4)

## HDFC Bank: excluded from the standard DCF and WACC

HDFC Bank is deliberately excluded from the FCFF DCF and WACC framework used for the other five flagship deals.

**Reasoning.** For a bank, "debt" in the WACC sense (bonds or loans that finance operations) is not economically
the same as deposits, which are the bank's raw material and not financing. A standard DCF assumes operating cash
flow can be cleanly separated from financing cash flow. That breaks down for banks, where lending is the
operation, not a use of separately raised capital. Standard practice for banks is a dividend discount model (DDM)
or a residual income model.

**Outcome.** `hdfc_ddm.py` values HDFC Bank with a dividend discount model (-30% against today's market price).
That compares with a later price, not the price paid, so it is supporting context only. The reverse DCF skips HDFC
for the same reason. A price-to-book comparison is still to be done.

## Adani / Ambuja and ACC: cost of debt anomaly, resolved

yfinance's totalDebt field (Rs 866 cr) is about 32 times the company's reported debt (Rs 26.8 cr per the FY24-25
annual report; CRISIL AAA-rated and described as debt-free). The likely cause is yfinance bundling lease
liabilities or other non-core items into totalDebt.

**Resolution.** Because real debt is negligible against Rs 63,811 cr of net worth, D/V is treated as about 0 for
this deal's WACC, so cost of equity (CAPM) alone determines it. The cost-of-debt computation is not used for this
company (`cost_of_debt.py`).

**Limit.** The Rs 26.8 cr figure is from FY24-25, not from 2022, and it is debt, not net debt. It does not give the
December 2021 net debt that the deal-price EV needs (see Part 4, Adani).

## Adani / Ambuja and ACC: excluded from accretion/dilution

Adani, the acquirer, is a private conglomerate vehicle and does not issue its own listed shares in this deal.
AMBUJACEM.NS is the target, not a post-merger combined survivor, so there is no acquirer-side EPS to test. The
transaction is a majority-stake cash purchase, not a share-for-share or debt-financed merger with a continuing
public entity.

## Zomato / Blinkit: no accretion/dilution

The target (Blinkit) was privately held before the deal, so there is no public target EPS to combine with the
acquirer's. Zomato also had little profit to measure per share at the time. Excluded from Phase 4.

## LTI / Mindtree: accretion/dilution marked as a data gap

LTI's standalone FY22 full-year net profit could not be reliably sourced from web search. Only scattered quarterly
figures across different fiscal years were found, without all four FY22 quarters confirmed in one source, and
rebuilding an annual figure from fragments risked an error.

**Confirmed:** the swap ratio (73 LTI shares per 100 Mindtree shares), L&T's resulting 68.73% stake, and LTI's
Q4 FY22 net profit (Rs 637.5 cr) as partial context. **Action:** excluded from the core Phase 4 findings. It needs
LTI's FY22 annual report to complete.

## Phase 4 result

Accretion/dilution was completed for three deals: Sun Pharma (+24.4%), HDFC Bank (+16.8%) and PVR-INOX (loss per
share about Rs 77 smaller; a percentage change is not meaningful because the company made a loss before and after).
EPS figures are hand-sourced inside `accretion_dilution.py`. The Sun Pharma figure matched management's claim, so
check the EPS inputs were sourced independently and not adjusted to match.

## Beta fix and the deprecated `wacc_calc.py`

`wacc_calc.py` produced a wrong beta column and must not be used. `beta_calc.py` regresses each stock against the
Nifty 50, and `final_wacc.py` combines it with the cost of debt to give the WACC for each deal. The file is kept
only so the history is visible.

## Exclusions from the post-close tracker

- **JSW Steel / Bhushan Power.** The deal closed on 30 March 2021 after a contentious NCLT process, but in May 2025
  the Supreme Court rejected the entire resolution plan as illegal under the IBC and ordered liquidation. That is
  not a performance outcome: the deal was legally invalidated years after closing. It is excluded from price-based
  tracking and should be called out in the write-up as the most extreme downside case in the dataset.
- **Piramal / DHFL.** No price data, so it has no 24-month return.
- **Two different Bhushan deals.** Tata Steel / Bhushan Steel (2018) is in the comp-set and has price data. It is a
  separate transaction from JSW / Bhushan Power.

---

# Part 2: Phase 5, post-close tracker

- Flagship close dates were checked against filings and corrected (see Part 5). Some comp-set close dates in
  `post_close_dates_compset.csv` are estimates.
- Adani is tracked through Ambuja (the target), because the acquirer is an unlisted family vehicle. Ambuja's price
  also reflects Adani's later Rs 20,000 crore equity infusion, so it is not the same kind of measure as the other
  five flagship deals, which track the acquirer's own stock.
- Moving Adani's close date from 1 to 16 September 2022 changed its 24-month relative return from +8.0% to
  -22.3%. The flagship count therefore moved from 4 to 5 of 6 trailing, and the total from 12 to 13 of 18.
- Zomato's +338 points is one stock that rose from about Rs 56 to about Rs 267 and would dominate any average, so
  results are reported as counts.
- The sign test uses a fair coin as the null. 13 of 18 gives a two-sided p of about 0.10. The deals overlap in
  time and sector, and returns are not beta-adjusted.
- Both tracker scripts read their CSV by bare filename and must be run from inside `data_pipeline`.
- An early version of `count_trailing.py` dropped Tata Steel / Bhushan by matching the word "Bhushan". That filter
  was removed. Piramal / DHFL drops out only because it has no 24-month data.

---

# Part 3: Phase 6, claims versus delivered

## Claim extraction
A free language model through OpenRouter extracts management claims from the PDFs in `rag_documents`. Every quote
is checked word for word against the source text, and claims that fail are rejected. The confidence label
measures how specific a claim is, not how good the source is. Several claims rest on press write-ups, not
company documents.

## Promise decay timeline
Instead of checking a synergy claim once, track the same claim across successive earnings calls and watch how
management's language changes.

- **Built for Sun Pharma only:** nine calls from Q4 FY15 to Q4 FY18, in `cache/promise_timeline.csv`. The other five
  deals have no timeline.
- Several rows come from partial search extracts, so read the full transcript PDFs before quoting any of them in
  the write-up. The "about two-thirds delivered" statement (May 2017) was seen only in an extract.
- The other differentiators considered (retrieval evaluation, a custom classifier, a full command-line tool, a
  cost and latency write-up) were not built.

## Claims page flags
The HDFC Bank "hedged" flag on the claims page looks like a false positive. The quote it picked appears to concern
the loan book, which shrank, not the merger synergy. This has not been checked against the full call.

---

# Part 4: Phase 7, deal terms, price test and promises

## Where the deal-terms numbers come from
`fill_deal.py` holds hand-researched values. Each has its source in the `sources` and `notes` columns of
`deal_terms.csv`. `deal_terms.py` computes price paid, equity value, EV, premium and multiples from them.

### Sun Pharma / Ranbaxy
- The announcement was on Sunday 6 April 2014, so both prices are the 4 April closes. The Sun price was verified
  against Yahoo (571.80 vs 571.90). The Ranbaxy price (459.55) is derived from the reported 7 April fall of 3.12% to
  Rs 445.20, because the stock is delisted. It is consistent with the Rs 457 implied value in the press release.
- Ranbaxy's financials are the unaudited twelve months to December 2013 from its quarterly presentations. Its
  audited year was a 15-month period to March 2014, so no CY2013 annual report exists.
- Net debt (US$758 mn) is converted at an assumed USD/INR of 61.8.
- Premium: -0.4% against the last close. The headline 18% was against the 30-day VWAP (24.3% against 60 days).

### HDFC Ltd / HDFC Bank
- Prices are 1 April 2022 BSE closes (the announcement was on the morning of 4 April). Yahoo shows the HDFC Bank
  price as 753.00 because it is adjusted for the 2025 bonus. The file's 1,506.30 matches after doubling.
- The HDFC Ltd share count (about 181 crore) is approximate. Net debt, revenue and EBITDA are blank because they
  are not meaningful for a lender, and book value is not yet entered.
- FY22 standalone profit (Rs 13,742 cr) was published on 2 May 2022, after the announcement.

### Zomato / Blinkit
- Rs 4,447 cr was paid for the 91.6% Zomato did not already own. The implied 100% value (about Rs 4,855 cr) is used
  as the equity value. The target was private, so there is no premium.
- Net debt, EBITDA and profit were not found, so EV is proxied by equity value.
- Blinkit's FY22 turnover was Rs 236 cr, but the reverse DCF uses an annualised May 2022 run rate (about Rs 696 cr)
  because the business was changing quickly. Blinkit's later revenue is on a different basis (inventory model).

### PVR / INOX
- Both prices (25 March 2022) are derived from the reported 28 March moves. The PVR price was verified against
  Yahoo (1,821.65 vs 1,826.70). INOX is delisted, so 469.7 is derived.
- EBITDA (Rs -87 cr) is before Ind AS 116 lease accounting, and net debt (zero) excludes lease liabilities. The
  share count (12.2 crore) is approximate.
- FY22 results were published on 2 May 2022, after the announcement.

### Adani / Ambuja and ACC
- The deal is modelled on Ambuja, which holds 50.05% of ACC. Consolidated EBITDA includes 100% of ACC, so an EV
  without ACC's minority interest would be understated.
- The deal was first reported on 13 April 2022, so the pre-announcement price may already include it. The offer
  was about 4% above the April price and 7.3% above the 13 May close.
- Ambuja's net debt is blank in `deal_terms.csv`. It needs the December 2021 balance sheet (the point-in-time
  figure), not the FY24-25 override used for the WACC.
- The only multiple reported without EV is the offer price over CY2021 attributable earnings (about 27.5x).

### LTI / Mindtree
- The deal was announced after market hours on 6 May 2022, so the 6 May closes are the last pre-announcement prices.
  The LTI price was verified against Yahoo (4,593.00 via `LTM.NS`, the company's new ticker). Mindtree is delisted,
  so 3,374.65 is from press coverage.
- L&T controlled both companies, so this was an intra-group swap and the premium (-0.6%) measures fairness between
  the two shareholder groups.
- Net debt is negative (net cash of about Rs 3,601 cr; no borrowings; leases excluded). Mindtree's FY22 EBITDA is
  left blank because only the quarterly figure was found.
- The merger was reported before announcement, so the closing price may already include it.

## Reverse DCF (`reverse_dcf.py`)
The model solves for the five-year revenue growth that makes the discounted cash flows equal the price paid, at
a given target EBIT margin.

- **Common assumptions:** tax 25.17%, terminal growth 5%, ten-year horizon (growth held for five years, then faded
  to terminal growth over years 6 to 10), margin moving linearly from the starting margin to the target over five
  years, growth searched from -5% to 150%.
- **Per deal:** WACC from `final_wacc.py` (Sun Pharma 10.58%, PVR-INOX 11.8%, LTI-Mindtree 13.76%, Zomato 15.18%),
  sales-to-capital ratio (Sun Pharma 1.5, PVR-INOX 1.5, LTI-Mindtree 3.0, Zomato 3.0), starting margin (3%, 10%,
  18.9% and -25%), and three target margins. The ratios, starting margins and target margins are my assumptions,
  not sourced figures.
- **Skipped deals:** HDFC (a lender) and Adani (no net debt or minority interest yet).
- **Sensitivity:** the implied growth depends heavily on WACC. LTI-Mindtree falls from about 31% to about 23% at an
  11.5% WACC.
- **PVR-INOX base year.** The main table starts from INOX's FY20 revenue (Rs 1,914.6 cr) and a 10% FY20 margin to
  avoid the Covid trough, but the price is March 2022, so the model's clock runs two years early. `pvr_inox_check.py`
  reruns it from FY22 revenue (Rs 683.9 cr) with starting margins of -15%, -25% and -35%. The answer moves only 1
  to 2 points across them: about 66% at a 14% target margin and about 52% at 18%. The verdict uses the FY22-based
  figures. The 10% FY20 margin is taken from the script and should be confirmed against INOX's FY20 annual report.

## Price test (`price_test.py`)
Compares the implied growth with the target's own growth before the deal: Ranbaxy CY2010 to CY2013 (about 7.4%,
skipping the exclusivity-driven CY2012 peak), Mindtree FY19 to FY22 (about 14.5%, with FY19 derived from reported
FY20 growth), Blinkit FY21 to FY22 (18%, one year only). PVR-INOX has no entry in the script's history table; its
13% growth over FY16 to FY20 is quoted in the verdict. The 3-point threshold for calling a gap "meaningful" is
arbitrary.

## Promise table (`promise_table.py`)
Nine promises are logged with deadline, metric, outcome, evidence and status.

- **Statuses:** met, missed, not confirmed (management's own claim), not delivered so far (window still open),
  to check, not testable (no figure given).
- **Deadlines:** HDFC 18 months from announcement (4 October 2023); Zomato "early August 2022" read as 15 August
  2022; Adani "second half of calendar 2022" read as 31 December 2022; LTI-Mindtree four years from the close date
  (14 November 2026); Blinkit three years from announcement (24 June 2025).
- **Blinkit:** adjusted EBITDA is a company-defined, unaudited measure. The first positive quarter was Q3 FY26 per
  two sources and one blog dates it earlier, so confirm it in Eternal's own shareholder letter.
- **PVR-INOX:** the Rs 225 cr synergy comes from a broker note, not management.

## Peer check (`peer_check.py`)
Compares LTI-Mindtree's margin change with TCS (24.1% to 24.0%), Infosys (21.0% to 21.1%) and HCLTech (18.2% to
16.9%), FY23 to Q1 FY27. The comparison mixes definitions: LTI-Mindtree's -104 bps is EBITDA while peers are EBIT.
Wipro is excluded because two sources give conflicting margins. FY23 may already be a combined-basis year, so
the true pre-merger baseline could be higher. The peer-adjusted shortfall is roughly 2.6 to 2.9 percentage points,
and the peer set is three companies.

---

# Part 5: Verification status

## Closing prices (`verify_inputs.py`, against Yahoo NSE history)

| Input | File | Yahoo | Status |
|---|---|---|---|
| Sun Pharma, 4 Apr 2014 | 571.90 | 571.80 | Verified |
| HDFC Bank, 1 Apr 2022 | 1,506.30 | 753.00 (x2 = 1,506.0) | Verified, bonus-adjusted |
| Zomato, 24 Jun 2022 | 70.35 | 70.50 | Verified |
| PVR, 25 Mar 2022 | 1,826.70 | 1,821.65 | Verified (0.3% apart) |
| Ambuja, 13 May 2022 | 358.80 | 359.10 | Verified |
| LTI, 6 May 2022 | 4,593.10 | 4,593.00 | Verified (`LTM.NS`) |
| Ranbaxy, HDFC Ltd, INOX Leisure, Mindtree | derived | none | Delisted, not independently checked |

## Close dates

| Deal | Date | Status |
|---|---|---|
| HDFC / HDFC Bank | 2023-07-01 | Agrees across `deal_terms.csv` and `post_close_dates.csv` |
| Zomato / Blinkit | 2022-08-10 | Agrees across both files |
| LTI / Mindtree | 2022-11-14 | Agrees across both files |
| PVR / INOX | 2023-02-06 | Confirmed from the exchange filing. `post_close_dates.csv` had 2023-02-01 and was corrected |
| Adani / Ambuja | 2022-09-16 | Confirmed from the company announcement. `post_close_dates.csv` had 2022-09-01 and was corrected |
| Sun Pharma / Ranbaxy | 2015-03-24 | Company BSE filing. The partner announced it on the 25th, and both files now use the 24th |

## Look-ahead
INOX's and HDFC's FY22 results were published on 2 May 2022, after the announcements, so they are not strictly
point-in-time. Mindtree, Zomato and Ambuja use data public at announcement.

---

# Part 6: Open items

1. Add Ambuja's December 2021 net debt and ACC's minority interest, then run the Adani price test.
2. Add HDFC's book value and a price-to-book comparison.
3. Read the full Sun Pharma May 2017 transcript to check the "two-thirds" claim.
4. Confirm INOX's FY20 EBIT margin (the 10% in `reverse_dcf.py`) and its share count.
5. Confirm Blinkit's first positive adjusted EBITDA quarter in Eternal's own letter.
6. Find Mindtree's FY22 EBITDA and combine it with a combined LTI-Mindtree FY22 margin baseline.
7. Check the HDFC Bank "hedged" flag against the full call.
8. Recheck LTI-Mindtree after the Q2 FY27 results, due before the window closes on 14 November 2026.
9. Fix the two post-close tracker scripts to build their file paths from `__file__`.