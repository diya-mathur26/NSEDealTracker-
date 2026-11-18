# Methodology

## 1. Scope and selection

Six flagship transactions were chosen for size, public coverage and the existence of management statements: HDFC Ltd / HDFC Bank, Zomato / Blinkit, PVR / INOX, Sun Pharma / Ranbaxy, Adani / Ambuja and ACC, and L&T Infotech / Mindtree. Fourteen further transactions form a comparison set that receives multiples and a 24-month share-price check. All are completed deals. JSW Steel / Bhushan Power is excluded from price-based tracking because the Supreme Court voided the resolution plan in May 2025 (a legal outcome, not a performance one). Piramal / DHFL has no usable price data. Tata Steel / Bhushan Steel (2018) is a separate transaction and is included.

## 2. Data and verification

Sources: company announcements and results, exchange filings, broker and press coverage, Yahoo Finance price history, and earnings-call transcripts. Every deal input carries its source in `fill_deal.py` and `deal_terms.csv`.

**Price verification (Yahoo, NSE).** Sun Pharma 571.80 (file 571.90), Zomato 70.50 (70.35), PVR 1,821.65 (1,826.70), Ambuja 359.10 (358.80), LTI 4,593.00 (4,593.10), HDFC Bank 1,506.0 after adjusting for the 2025 bonus (1,506.30). All within 0.3%. Four targets are delisted (Ranbaxy, HDFC Ltd, INOX Leisure, Mindtree); their pre-announcement prices are derived from reported percentage moves. The Ranbaxy price agrees with the Rs 457 implied value in the announcement.

**Close dates.** All six agree across `deal_terms.csv` and `post_close_dates.csv`. PVR / INOX (6 February 2023) and Adani (16 September 2022) were corrected against filings.

**Point-in-time.** INOX's and HDFC's FY22 results (published 2 May 2022) post-date their announcements. Mindtree, Zomato and Ambuja inputs were public at announcement.

## 3. Deal terms

- **Sun Pharma / Ranbaxy.** Announced on a Sunday; prices are 4 April closes. Financials are unaudited CY2013 (Ranbaxy's audited period was 15 months to March 2014). Net debt of US$758 m converted at an assumed 61.8.
- **HDFC.** Prices are 1 April 2022 closes. Share count (about 181 crore) approximate. Price-to-book uses December 2021 net worth: HDFC Ltd Rs 1,15,400 cr (about Rs 638 a share); HDFC Bank Rs 2,23,394-2,29,640 cr (Rs 403-414), depending on source. A secondary summary of the scheme describes a 50/50 comparable-companies and market-price method with fairness opinions from Morgan Stanley and Bank of America; not checked against the scheme document.
- **Zomato / Blinkit.** Rs 4,447 cr for 91.6%, so about Rs 4,855 cr for 100%. EV proxied by equity (net debt unavailable). Base revenue is an annualised May 2022 run rate (about Rs 696 cr), because FY22 turnover (Rs 236 cr) was stale.
- **PVR / INOX.** Prices derived from reported 28 March moves (PVR verified). EBITDA is before lease accounting; net debt excludes leases. Reported FY24 synergy of Rs 185-208 cr, valued at 5x, 8x and 11x EBITDA, is Rs 925-1,040 cr, Rs 1,480-1,664 cr and Rs 2,035-2,288 cr, or 1.0-1.1x, 1.5-1.7x and 2.1-2.4x the premium (sensitivity.py). The 11x approximates a March 2023 broker multiple for PVR (about 11.4x EV/EBITDA before lease accounting); 5x and 8x are for comparison.. Pre-Covid EBIT margin about 12%: FY19 revenue Rs 1,707 cr, reported operating margin 17.9%, depreciation about Rs 95 cr. FY20 on lease-accounting terms is not comparable.
- **Adani / Ambuja and ACC.** Modelled on Ambuja (50.05% owner of ACC). Consolidated EBITDA includes all of ACC, so EV adds the 49.95% minority at Adani's Rs 2,300 offer on 18.83 crore ACC shares (from the open offer: 4,89,56,419 shares = 26%), about Rs 21,633 cr. Holcim's transaction factsheet puts EV at Rs 88,140 cr (CHF 11.3 bn at 78; 14.5x LTM EBITDA), net of December 2021 cash; the difference implies net cash of about Rs 9,942 cr (derived, not a balance-sheet figure). Peer figures (UltraTech 15.4x; Ambuja five-year average 13.1x; EV per tonne; EBITDA per tonne) are from press. The three Adani PDFs in `rag_documents` are scanned images.
- **LTI / Mindtree.** Announced after market close on 6 May 2022. Mindtree net cash about Rs 3,601 cr. FY22 EBITDA not found. The merger was reported before announcement, so prices may reflect it.

## 4. Reverse DCF

`reverse_dcf.py` solves for the five-year revenue CAGR at which discounted FCFF equals the EV paid. Common settings: tax 25.17%; terminal growth 5%; ten-year horizon (growth held five years, then faded to terminal over years six to ten); margin linear from the starting margin to the target over five years; search range -5% to 150%.

| Deal | WACC | Sales per rupee of reinvestment | Starting margin |
|---|---|---|---|
| Sun Pharma | 10.58% | 1.5 | 3% |
| PVR / INOX | 11.8% | 1.5 | 12% (FY20) |
| LTI / Mindtree | 13.76% | 3.0 | 18.9% |
| Zomato / Blinkit | 15.18% | 3.0 | -25% |

WACC is from `final_wacc.py`; the other columns and the three target margins per deal are assumptions. **Sensitivity (LTI / Mindtree, 19% margin):** 31.1% at 13.76%, 26.7% at 12.5%, 23.0% at 11.5%, 19.0% at 10.5%; 17-34% across WACCs of 10.5-13.8% and margins of 17-21%.

**PVR / INOX base year.** The main table starts from FY20 revenue (Rs 1,914.6 cr) to avoid the Covid trough, but the price is from March 2022, so its clock starts two years early (38% at 14%; 26% at 18%). `pvr_inox_check.py` starts from FY22 revenue (Rs 683.9 cr) with FY22 starting margins of -15%, -25% and -35%; the answer moves by 1-2 points. Results: about 81% at 12%, 66% at 14% and 52% at 18%, with year-five revenue of about Rs 13,300 cr, Rs 8,700 cr and Rs 5,500 cr.

**Not run:** HDFC (a lender; price-to-book used instead) and Adani (no verified starting margin).

**Sensitivity (`sensitivity.py`).** For each deal, WACC ±2 points and five target margins (25 combinations). Held fixed: reinvestment ratio, starting margin, 5% terminal growth, five-year horizon. Results against each deal's prior record: LTI / Mindtree 25 of 25 cells above; Zomato / Blinkit 25 of 25 (no growth rate justifies the price at a 4% margin); PVR / INOX from FY22 25 of 25; Sun Pharma 16 of 25 (at the base WACC: 21.0% at 14%, 11.2% at 18%, 5.3% at 22%, 1.0% at 26%). The 11x multiple for PVR INOX's synergy is one broker's March 2023 EV/EBITDA for PVR; 5x and 8x are shown for comparison.

## 5. Price-test comparators

Prior growth: Ranbaxy 7.4% (CY2010-CY2013, excluding CY2012); Mindtree 14.5% (FY19-FY22, FY19 derived from reported FY20 growth); Blinkit 18.1% (one year); INOX 13.1% (FY16-FY20 net revenue; a gross series gives about 9.5%). Post-deal outcomes (`actuals.csv`): LTI / Mindtree combined Rs 33,183 cr (FY23) to Rs 42,308 cr (FY26), 8.4% a year; PVR INOX combined Rs 5,329 cr (FY20; PVR 3,414 + INOX 1,915) to Rs 6,646 cr (FY26), 3.7% a year. These are proxies, not like-for-like with target-only requirements.

## 6. Promise ledger

Each promise is classified as *met*, *missed*, *not delivered*, *not confirmed* (company claim), *largely met (company-reported)*, *not clearly met*, *to check*, or *not testable* (no figure). Deadlines: HDFC 18 months from announcement (4 October 2023); Zomato "early August 2022" read as 15 August; Adani "second half of 2022" read as 31 December; Blinkit three years from announcement; LTI / Mindtree four years from close (14 November 2026); PVR INOX 24 months from the effective date; Sun Pharma 31 March 2018.

Promises were located through announcements, calls and press; the search was not exhaustive. Two transcripts (Sun Pharma Q4 FY17 and Q4 FY18) were read in full.

**Comp-set ledger (preliminary; 6 of 13 deals searched).**

| Deal | Promise | Status |
|---|---|---|
| UltraTech / Century | Complete in 6-9 months | Missed (about 16 months; NCLT) |
| UltraTech / Century | Integration by Q2 FY21 | Slipped one quarter |
| Vodafone Idea | Rs 14,000 cr a year by year four | To check |
| Tata Steel / Bhushan | Synergies over 24 months | Not testable (no figure) |
| Airtel / Tata Tele | "Significant synergies" | Not testable (no figure) |
| ICICI Lombard / Bharti AXA | Close by Q4 2021 | Met (about 4 months early) |
| ICICI Lombard / Bharti AXA | About Rs 200 cr synergies (EY) | Not testable |
| HDFC Life / Exide Life | Complete before 30 June 2022 | Met (about 6 months early; acquisition) |

Not yet searched: IndusInd / BFIL, Torrent / Curatio, Tata Consumer / Capital Foods, Piramal / DHFL, ONGC / HPCL, Wipro / Capco, Reliance / Metro.

## 7. Accretion

Each comparison is labelled with its years. Sun Pharma: FY14 (Sun alone) Rs 15.17 to FY15 (merged) Rs 18.87, +24.4%; on the company's adjusted FY14 profit of Rs 5,722 cr, Rs 27.63 to Rs 18.87, -31.7%. Management promised only cash-EPS accretion in the first full year, with no figure. HDFC: FY23 pro-forma Rs 80.14 (Rs 60,348 cr over 7,530 m shares) against Rs 82.44 consolidated (Rs 45,997 cr over about 5,580 m shares; derived) and Rs 79.25 standalone. PVR / INOX: loss per share Rs 80.10 (PVR, FY22) to Rs 3.26 (merged, FY24); percentage not meaningful on a negative base.

## 8. Post-close tracker

Acquirer share price against the Nifty 50 for 24 months from the close date; not risk-adjusted. Adani is tracked through Ambuja (the buyer is unlisted); Ambuja's price also reflects Adani's later Rs 20,000 cr equity infusion. 13 of 18 trailed (5 of 6 flagship, 8 of 12 comp-set); two-sided sign test against a fair coin p of about 0.10. Moving Adani's close date from 1 to 16 September 2022 changed its 24-month relative return from +8.0% to -22.3%. Zomato's +338 points would dominate any average, so counts are reported.

## 9. Known biases and limitations

- **Selection.** Large, listed, well-covered, completed deals; no abandoned transactions.
- **Hindsight.** Blinkit's profitability and later revenue are observed after the fact.
- **Sample size.** Six flagship deals; ten promises.
- **Assumption dependence.** Margins, WACC, horizon and terminal growth are chosen.
- **Proxies.** The combined company stands in for the target after stock-swap mergers.
- **Company-reported synergies** (Sun Pharma, PVR INOX) are unaudited.
- **Derived inputs.** Delisted prices; Adani net cash; HDFC consolidated EPS baseline; ACC minority at the offer price.
- **Vendor data.** yfinance was wrong in places (a beta and Ambuja's debt were corrected by hand).
- **Language-model claim extraction.** Quotes are verified word for word, but the confidence label measures specificity, not source quality.

## 10. Revision log

1. Benchmark: the original DCF compared with today's share price; replaced by the reverse DCF, which benchmarks against the price paid.
2. Two close dates corrected (PVR / INOX, Adani); post-close count moved from 12 to 13 of 18.
3. Accretion: cross-year comparisons replaced by labelled, same-year comparisons.
4. A counting filter that excluded Tata Steel / Bhushan by name was removed.
5. PVR / INOX reverse DCF re-based from FY20 to FY22; pre-Covid EBIT margin restated from 10% to about 12%.
6. LTI / Mindtree margin restated on an EBIT basis with the FY22 combined baseline (17.8%); earlier -104 bps mixed EBITDA and EBIT definitions.
7. PVR INOX's Rs 225 cr synergy reclassified from broker estimate to management guidance.
8. Adani: ACC share count taken from the open offer; net cash implied from Holcim's published EV.
9. HDFC: price-to-book added; the year-one EPS-accretion promise added to the ledger.

## 11. Open items

Complete the comp-set ledger; confirm Blinkit's break-even quarter and LTI / Mindtree's Q2 FY27 margin in company documents; verified starting margin and reverse DCF for Adani; PVR INOX FY25 synergy reporting; Mindtree FY22 EBITDA and Blinkit net debt; HDFC Bank "hedged" flag on the claims page and any claims from the scanned Adani PDFs; save the Sun Pharma FY17 and FY18 transcripts in `rag_documents`.