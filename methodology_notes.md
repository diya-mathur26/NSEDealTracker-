# Methodology notes

A running record of every choice, exclusion and correction in this project, so someone reading the verdicts can see where each number came from and what I got wrong along the way. Last updated 5 November 2026.

## Part 1: Things I left out, and why

### HDFC Bank: no standard DCF
For a bank, deposits aren't really financing. They're the raw material, and lending is the operation itself. A normal DCF assumes you can separate operating cash flow from financing cash flow, and that doesn't work for a lender. So HDFC Bank got a dividend discount model (`hdfc_ddm.py`), which gave -30% against today's price. That compares with a later price, not the price paid, so I don't use it for the verdict. The reverse DCF skips HDFC for the same reason, and I used price-to-book instead (Part 2).

### Adani / Ambuja: debt override
yfinance reported Ambuja's total debt as Rs 866 crore, about 32 times the Rs 26.8 crore in the FY24-25 annual report (the company is rated AAA and describes itself as debt-free). yfinance probably counted lease liabilities. Since real debt was tiny against Rs 63,811 crore of net worth, I treated debt as about zero for the discount rate, so cost of equity alone sets it. That override uses FY24-25 data, not the 2022 deal date, and it's debt, not net debt.

### Accretion/dilution: left out for some deals
- **Adani:** the buyer is a private vehicle that doesn't issue shares in this deal, and Ambuja is the target. There's no buyer EPS to test.
- **Zomato / Blinkit:** the target was private, and Zomato had little profit per share at the time.
- **LTI / Mindtree:** I couldn't find LTI's FY22 full-year profit in one reliable source, and rebuilding it from scattered quarters risked errors. What I did confirm: the swap ratio (73 for 100), L&T's resulting 68.73% stake, and LTI's Q4 FY22 profit of Rs 637.5 crore.

### Post-close tracker: two deals out
- **JSW Steel / Bhushan Power.** The deal closed in March 2021, but in May 2025 the Supreme Court rejected the whole resolution plan as illegal and ordered liquidation. The deal was legally undone, which is a bigger finding than any return figure.
- **Piramal / DHFL.** No price data.
- Tata Steel / Bhushan Steel (2018) is a *different* deal. It is in the comp-set and has price data.

### Things I didn't build
I planned a promise timeline (tracking the same claim over several earnings calls) for every flagship deal, but built it only for Sun Pharma. I also considered a retrieval evaluation, a custom classifier and a command-line tool, and didn't build any of them. I deleted `wacc_calc.py`, an early script that produced a wrong beta column.

## Part 2: Where the deal numbers come from

Every deal's inputs are in `fill_deal.py`, with a source and a note, and `deal_terms.py` turns them into price paid, equity value, enterprise value, premium and multiples.

**Sun Pharma / Ranbaxy.** The announcement was on a Sunday (6 April 2014), so both prices are the 4 April closes. Sun's price matches Yahoo (571.80 against my 571.90). Ranbaxy is delisted, so its price (459.55) comes from the reported 7 April fall of 3.12% to Rs 445.20, and it agrees with the Rs 457 implied value in the press release. Ranbaxy's figures are the unaudited twelve months to December 2013, because its audited year was a 15-month period to March 2014. Net debt of US$758 million is converted at an assumed 61.8 to the dollar. Premium: -0.4% against the last close, though the headline 18% was against the 30-day average.

**HDFC Ltd / HDFC Bank.** Prices are the 1 April 2022 closes, because the announcement came on the morning of the 4th. Yahoo shows HDFC Bank at 753.00 because it has adjusted for a later bonus issue. Doubled, that matches my 1,506.30. The HDFC Ltd share count (about 181 crore) is approximate. Net debt, revenue and EBITDA are blank, since they don't mean much for a lender. FY22 profit (Rs 13,742 crore) was published after the announcement.

*Price-to-book.* HDFC Ltd's net worth at December 2021 was Rs 1,15,400 crore (about Rs 638 a share) and HDFC Bank's was Rs 2,23,394 to 2,29,640 crore (Rs 403-414 a share, depending on the source). At the swap-implied Rs 2,530.6, HDFC Ltd was bought at about 4.0 times book, against 3.6 to 3.7 times for HDFC Bank at Rs 1,506.30. HDFC Ltd's book includes its stake in HDFC Bank, which the merger cancels, so the book value actually acquired is lower. A summary of the scheme says the ratio used half comparable-company multiples and half market price, with fairness opinions from Morgan Stanley and Bank of America. I haven't checked that against the scheme document.

**Zomato / Blinkit.** Rs 4,447 crore bought the 91.6% Zomato didn't own, so I use about Rs 4,855 crore as the value of 100%. The target was private, so there's no premium. Net debt, EBITDA and profit weren't available, so enterprise value is proxied by equity value. I used an annualised May 2022 run rate (about Rs 696 crore) as the base revenue, because FY22's Rs 236 crore was stale and the business was changing fast.

**PVR / INOX.** Both prices come from the reported 28 March moves. PVR matches Yahoo (1,821.65 against my 1,826.70). INOX is delisted. EBITDA (Rs -87 crore) is before lease accounting and net debt (zero) leaves leases out. The share count (12.2 crore) is approximate. FY22 results came out on 2 May 2022, after the announcement. The premium over INOX's last close, in rupees, is about Rs 955 crore (Rs 78.3 a share on 12.2 crore shares), from my derived prices.

*INOX's pre-Covid margin.* FY19 revenue was Rs 1,707 crore with a reported operating margin of 17.9% and depreciation of about Rs 95 crore, which gives an EBIT margin of about 12.3%. FY20 on lease-accounting terms (a reported 31.5% operating margin, about 18% after depreciation and lease interest) is not comparable, because lease costs sit below the line. I first used 10%, which was a guess because I couldn't find the depreciation.

**Adani / Ambuja and ACC.** I modelled Ambuja, which owns 50.05% of ACC. Because Ambuja's EBITDA includes all of ACC, enterprise value has to include the 49.95% of ACC Ambuja doesn't own. I valued that at Adani's Rs 2,300 offer, using 18.83 crore ACC shares (from the open offer: 4,89,56,419 shares is 26%). That gives about Rs 21,633 crore, and an enterprise value of about Rs 98,082 crore before net debt, or 15.8 times CY2021 EBITDA.

*Net cash.* Holcim's transaction factsheet (15 May 2022) puts the enterprise value of Ambuja and ACC at Rs 88,140 crore (CHF 11.3 billion at 78), or 14.5 times last-twelve-months EBITDA, net of the cash they held at December 2021. The difference from my figure implies net cash of about Rs 9,942 crore. That's derived, not read from a balance sheet. It puts the deal at about 14.2 times CY2021 EBITDA. The deal was first reported on 13 April 2022, so the pre-announcement price may already reflect it. The three Adani PDFs in `rag_documents` are scanned images with no searchable text.

*Peers.* UltraTech traded at about 15.4 times and Ambuja's own five-year average was about 13.1 times (BloombergQuint). EV per tonne was about US$163, against US$150 in UltraTech's 2018 Binani deal and US$206 when Holcim first bought in (IIFL). EBITDA per tonne was roughly Rs 835 to 1,000 for the combined company against about Rs 1,300 for UltraTech (sources disagree on the first figure). Kotak estimated Rs 125-150 a tonne of merger synergy plus Rs 50-60 of royalty savings. All of these are press coverage.

**LTI / Mindtree.** The deal was announced after the market closed on 6 May 2022, so the 6 May prices are the last before it. LTI's price matches Yahoo (4,593.00 under its new ticker, `LTM.NS`). Mindtree is delisted. L&T controlled both companies, so the -0.6% premium is a fairness measure between the two shareholder groups. Mindtree held net cash of about Rs 3,601 crore. Its FY22 EBITDA is blank because I only found the quarterly figure. The merger was reported before it was announced, so prices may already include it.

## Part 3: The reverse DCF

`reverse_dcf.py` solves for the five-year revenue growth that makes the discounted cash flows equal the price paid, at a chosen target margin.

**Settings for every deal:** tax rate 25.17%, long-run growth 5%, a ten-year horizon (growth held for five years, then faded to 5% over the next five), margin moving in a straight line from the starting margin to the target over five years, and growth searched between -5% and 150%.

**Settings by deal** (discount rate from `final_wacc.py`; the other two columns are my assumptions):

| Deal | Discount rate | Sales per rupee of reinvestment | Starting margin |
|---|---|---|---|
| Sun Pharma | 10.58% | 1.5 | 3% |
| PVR / INOX | 11.8% | 1.5 | 12% (FY20) |
| LTI / Mindtree | 13.76% | 3.0 | 18.9% |
| Zomato / Blinkit | 15.18% | 3.0 | -25% |

Each deal gets three target margins, and I report all three.

**Sensitivity.** LTI-Mindtree: 31.1% at 13.76%, 26.7% at 12.5%, 23.0% at 11.5%, 19.0% at 10.5% (all at a 19% margin). Across 10.5% to 13.8% and margins from 17% to 21%, 17% to 34%.

**PVR / INOX base year.** The main table starts from INOX's FY20 revenue (Rs 1,914.6 crore) to avoid the Covid trough, but the price is from March 2022, so the clock starts two years early. It gives about 38% at a 14% target margin and 26% at 18%. `pvr_inox_check.py` starts from FY22 revenue (Rs 683.9 crore) with starting margins of -15%, -25% and -35%. The answer barely moves with the start margin: about 81% at a 12% target (the margin INOX earned before Covid), 66% at 14% and 52% at 18%, with year-five revenue of about Rs 13,300 crore, Rs 8,700 crore and Rs 5,500 crore. The verdict uses these.

**Skipped:** HDFC (a lender, so price-to-book instead) and Adani (no verified starting margin).

## Part 4: The price test and the promise table

**Price test (`price_test.py`).** Each target's growth before the deal: Ranbaxy 7.4% (CY2010 to CY2013, skipping the exclusivity-inflated CY2012), Mindtree 14.5% (FY19 to FY22, with FY19 worked out from reported FY20 growth), Blinkit 18.1% (one year), INOX 13.1% (FY16 to FY20, on net revenue; a gross series would give about 9.5%). My "meaningful gap" threshold of 3 points is arbitrary.

**What happened afterwards (`actuals.csv`).** LTI-Mindtree combined revenue went from Rs 33,183 crore (FY23) to Rs 42,308 crore (FY26), 8.4% a year, with EBIT margin 15.4% in FY26. PVR INOX combined went from Rs 5,329 crore (FY20, PVR 3,414 plus INOX 1,915) to Rs 6,646 crore (FY26), 3.7% a year. These aren't like-for-like with the implied figures.

**Promise table (`promise_table.py`).** Ten promises, each with a deadline, outcome, evidence and status.
- HDFC: completion within 18 months, so 4 October 2023. Also: EPS accretion from year one (Keki Mistry, April 2022), checked against the same-year pro-forma comparison.
- Zomato: "early August 2022", which I read as 15 August.
- Adani: "second half of 2022", read as 31 December.
- Blinkit: three years from announcement, so 24 June 2025.
- LTI-Mindtree: four years from the close, so 14 November 2026.
- PVR INOX: Rs 225 crore of annual EBITDA-level synergy within 12 to 24 months, guided by management in March 2023. The company reported Rs 185-208 crore achieved in FY24, which is 80-90%. It's company-reported and unaudited.
- Sun Pharma: US$250 million of synergies by year three, raised to US$300 million.

**LTI-Mindtree peer check (`peer_check.py`).** EBIT margin, FY23 to the latest quarter: TCS 24.1% to 24.0%, Infosys 21.0% to 21.1%, HCLTech 18.2% to 16.9%, LTI 16.2% to 15.6%. The peers' latest quarter is Q1 FY27 and LTI's is Q2 FY27. I left Wipro out because two sources disagreed about its margin. LTI's FY22 combined margin (the real pre-merger baseline) was 17.8%.

## Part 5: Accretion

`accretion_dilution.py` now labels each comparison with the years it uses and what it can and can't show.

- **Sun Pharma:** FY14 (Sun alone) to FY15 (merged): Rs 15.17 to Rs 18.87, +24.4%. But FY14 profit was cut by a Rs 2,517 crore provision. On the company's adjusted FY14 profit (Rs 5,722 crore), EPS goes from Rs 27.63 to Rs 18.87, -31.7%. FY15 has its own one-offs, so neither is clean. Management promised only that the deal would be accretive to *cash* EPS in the first full year, with no figure. I originally wrote that my number "matched management's claim", and that was wrong.
- **HDFC Bank:** my first figure was FY22 against FY23, +16.8%, which is mostly HDFC Bank's own growth (Rs 66.80 to Rs 79.25). Same year against same year: Rs 80.14 against Rs 82.44 consolidated (-2.8%) or Rs 79.25 standalone (+1.1%). The Rs 82.44 is my arithmetic from Rs 45,997 crore of profit and about 5,580 million shares.
- **PVR / INOX:** the loss per share went from Rs 80.10 (PVR, FY22) to Rs 3.26 (merged, FY24). That compares a Covid year with a recovery year, so it mostly shows Covid recovery.

## Part 6: The post-close tracker

- Each buyer's share price is compared with the Nifty 50 for 24 months after the close date. Returns aren't adjusted for risk.
- **13 of 18 trailed** (5 of 6 flagship, 8 of 12 comp-set). Two-sided sign test against a coin flip: p of about 0.10. The deals overlap in time and sector.
- Adani is tracked through Ambuja, because the buyer is unlisted. Ambuja's price also reflects Adani's later Rs 20,000 crore equity infusion.
- Moving Adani's close date from 1 to 16 September 2022 changed its 24-month relative return from +8.0% to -22.3%, which moved the flagship count from 4 to 5 of 6.
- Zomato's +338 points is one stock rising from about Rs 56 to about Rs 267, and it would dominate any average, so I report counts, not averages.

## Part 7: Claims and promises from documents

- **Claim extraction.** A free language model through OpenRouter pulls claims from the PDFs. Each quote is checked word for word against the source text, and anything that fails is thrown out.
- **Sun Pharma promise timeline.** Nine earnings calls from Q4 FY15 to Q4 FY18, in `cache/promise_timeline.csv`. I read the Q4 FY17 (May 2017) and Q4 FY18 (May 2018) transcripts in full and confirmed the two-thirds statement and the deadline-call exchange. The other rows came from search extracts and should be checked before I quote them.
- **Possible false positive:** the HDFC Bank "hedged" flag on the claims page may be about the loan book, not the merger. I haven't checked it against the full call.

## Part 8: What I checked, and what I got wrong

**Verified against Yahoo (NSE):** Sun Pharma 571.80, Zomato 70.50, PVR 1,821.65, Ambuja 359.10, LTI 4,593.00, HDFC Bank 1,506.0 after the bonus adjustment. All within 0.3% of mine.

**Close dates.** All six now agree across `deal_terms.csv` and `post_close_dates.csv`. PVR / INOX (6 February 2023) and Adani (16 September 2022) were wrong in the tracker file (1 February and 1 September) and I corrected them against filings. Sun Pharma is 24 March 2015, the day of the company filing, and the partner announced it on the 25th.

**Mistakes I made and fixed**
1. The old DCF compared with today's share price, which can't say whether the price paid was fair. I replaced it with the reverse DCF.
2. Two close dates were wrong, which changed the post-close count from 12 to 13 of 18.
3. The accretion numbers compared different years. I rebuilt them.
4. An early version of the counting script dropped Tata Steel / Bhushan by matching the word "Bhushan", which made the total look like 12 of 17.
5. The PVR / INOX reverse DCF started two years before the price date. I added the FY22-based version.
6. I thought the LTI-Mindtree margin fall was -104 basis points, but that mixed an EBITDA baseline with a later EBIT figure. The company's own numbers give about -220 against the pre-merger baseline and -60 against FY23.
7. I called PVR INOX's Rs 225 crore synergy a broker's number. It was management's own guidance, and the company later reported most of it as achieved.
8. I guessed INOX's pre-Covid margin at 10%. It was about 12%.
9. I described the "price-to-book still to do" for HDFC and "no peer yardstick" for Adani. Both are now done, to the extent the sources allow.

**Look-ahead.** INOX's and HDFC's FY22 results were published after the announcements, so they aren't strictly what an investor knew on the day.

## Part 9: Still open

1. Blinkit's first positive quarter, in Eternal's own shareholder letter.
2. LTI-Mindtree's Q2 FY27 margin, in the company's factsheet.
3. A reverse DCF for Adani, once I have a verified starting margin.
4. PVR / INOX's FY25 synergy and break-even occupancy claims.
5. Mindtree's FY22 EBITDA; Blinkit's net debt.
6. The HDFC Bank "hedged" flag, and whether the scanned Adani PDFs produced any claims.
7. Promise rows for the 14 comp-set deals.
8. Save the Sun Pharma FY17 and FY18 transcripts into `rag_documents`.