# Deal Team Verdicts

Two questions for each of six flagship Indian M&A deals:

1. **Price:** was the price paid reasonable?
2. **Delivery:** did management deliver what it promised?

A dagger (†) marks a number taken from a project output that should be traced back to a file in `cache/` before
publication. The evidence register at the end lists how well each key input was verified.

---

## How the verdicts were reached

**Price test.** A reverse DCF asks what five-year revenue growth, at a given target margin, the price paid
required (`reverse_dcf.py`). That is compared with the target's own growth before the deal (`price_test.py`). The
premium over the last pre-announcement close is reported alongside. In an all-stock deal the premium measures
relative value (a swap ratio is set close to market), while the reverse DCF measures absolute value, so they can
point in different directions.

**Delivery test.** Every promise is logged in `cache/promise_table.csv` with its deadline, the metric, the outcome
and a status: *met*, *missed*, *not confirmed* (management's own claim), *not delivered so far* (window still
open), *to check*, or *not testable* (no figure was given). Timing promises are checked against close dates.

**Confidence.** High means checked against a primary source. Medium means secondary sources agree. Low means the
verdict depends on my own assumptions or on figures that could not be verified.

**Limits that apply throughout.**
- After a stock-swap merger the target is not reported separately, so post-deal growth uses the combined company as
  a proxy, over different windows.
- WACC, target margins, the exit growth rate and the five-year horizon are assumptions.
- Six deals are too few to generalise from.

---

## Summary

| Deal | Price test | Delivery test | Confidence |
|---|---|---|---|
| LTI / Mindtree | Fair between the two shareholder groups (-0.6%); price needed 31%† growth against 14.5% history | Behind so far: margin fell while 200 bps was promised | Medium |
| PVR / INOX | Only clear premium (+16.7%); needed full recovery and margins well above INOX's own (52-66% growth) | Not checked | Low |
| Zomato / Blinkit | Aggressive bet: 66% implied growth against one year of 18% | Closed on time; break-even about six months late | Low |
| Sun Pharma / Ranbaxy | Needed a margin turnaround (about 3% to 18%) | Synergy claim unconfirmed | Low |
| HDFC / HDFC Bank | Market-priced (+3.2%); price-to-book still to do | Timing met; no synergy figure to test | Low (price), Medium (timing) |
| Adani / Ambuja & ACC | Not tested (EV inputs missing); 27.5x trailing earnings | Timing met; no synergy figure to test | Very low |

---

## 1. LTI / Mindtree

| | |
|---|---|
| Announced | 6 May 2022 |
| Structure | All-stock merger, 73 LTI shares per 100 Mindtree shares |
| Price paid | Rs 3,353 per Mindtree share; equity Rs 55,223 cr; EV Rs 51,622 cr (Mindtree held net cash of about Rs 3,601 cr) |
| Premium | -0.6% against Mindtree's last close |
| Closed | 14 November 2022 |

**Price test**
- L&T controlled both companies, so this was an intra-group swap, not an arm's-length bid. The ratio valued
  Mindtree slightly below its market price, which is the fairness test for minority shareholders.
- The absolute test is harder. At a 19% EBIT margin and a 13.8% WACC the price implied about 31% annual revenue
  growth (34.2% at a 17% margin, 28.5% at 21%). At an 11.5% WACC it falls to about 23%†. Mindtree grew about 14.5%
  a year over FY19-FY22, using a FY19 figure derived from reported FY20 growth.
- The combined company grew about 8.4%† a year over FY23-FY26. That uses a different base year, a different
  scope (LTI is the larger half) and a shorter window than the implied figure, so it shows direction only.

**Delivery test**
- Promised: 200 bps of margin synergy over three to four years. The window closes on **14 November 2026**.
- EBIT margin was 16.2%† in FY23 and 15.4%† in FY26 (15.5% in Q1 FY27). EBITDA margin is about 104 bps below the
  FY23 baseline.
- Peers over a similar window: TCS 24.1% to 24.0% (-10 bps), Infosys 21.0% to 21.1% (+10 bps), HCLTech 18.2% to
  16.9% (-130 bps). The peer median is -10 bps, so the sector slowdown does not explain the whole fall.
- Against a promised +200 bps, the peer-adjusted shortfall is roughly 2.6 to 2.9 percentage points.

**Verdict:** the price was fair between L&T's two subsidiaries but unsupported by Mindtree's own growth record. The
margin promise is behind so far.

**Confidence: medium.** FY23 may already be a combined-basis year, so the true pre-merger baseline could be higher
and the shortfall larger. The peer set is three companies, and the LTIM figure mixes EBITDA and EBIT definitions.
**Would change this:** the Q2 FY27 results due by 14 November 2026, or a combined FY22 baseline showing a
higher margin.

---

## 2. PVR / INOX

| | |
|---|---|
| Announced | 27 March 2022 |
| Structure | All-stock, 3 PVR shares per 10 INOX shares |
| Price paid | Rs 548 per INOX share; equity about Rs 6,686 cr (reported as Rs 66.9 bn) |
| Premium | +16.7% against INOX's last close, the only clear premium among the six |
| Closed | 6 February 2023 (scheme effective on filing with the Registrar; appointed date 1 January 2023) |

**Price test**
- INOX had negative EBITDA in FY22 (Rs -87 cr before lease accounting), a net loss of Rs 239 cr and almost no
  debt. EV/revenue is the only usable multiple: about 9.8x on FY22 revenue (Rs 684 cr) and about 3.5x on pre-Covid
  FY20 revenue (Rs 1,915 cr).
- Starting the reverse DCF at the price date (FY22 revenue), the price needed about 66% annual revenue growth at a
  14% target margin and about 52% at 18%. At the roughly 10% pre-Covid margin used in the model, no plausible
  growth justifies the price (about 125% a year). Part of that growth is recovery from the Covid trough.
- At an 18% margin the price needed FY27 revenue of about Rs 5,500 cr, about 2.9x FY20 and about 1.2x where INOX's
  pre-Covid 13% growth would have taken it. At a 14% margin it needed about Rs 8,700 cr, about 1.9x that trend.
- An earlier version of the model that started from FY20 gave 26% to 84%, but its clock began two years before the
  price date, so the FY22-based figures are used here. The assumed FY22 start margin changes the answer by only 1
  to 2 points.
- The combined company grew about 3.7%† a year from FY20 to FY26, a window that includes Covid.

**Delivery test**
- The Rs 225 cr EBITDA synergy over 12 to 24 months comes from a broker note, not management. Management pointed to
  breakeven occupancy falling from about 22% to about 20-20.5% on the Q4 FY23 call. Neither has been followed up.
- The per-share loss was about Rs 77 smaller after the merger. A percentage EPS change is not meaningful because
  the company made a loss both before and after.

**Verdict:** the price paid the only real premium of the six, for a loss-making target. It only works if INOX
recovered fully and earned margins well above its own pre-Covid record. The price therefore depended on merger
synergies, which makes the unchecked delivery test the key unknown. Delivery is unchecked.

**Confidence: low.** The model's pre-Covid margin (10%) and the FY22 start margin are approximations, and the
delivery evidence has not been collected. **Would change this:** INOX's actual FY19-FY20 margin and the later
breakeven occupancy figures.

---

## 3. Zomato / Blinkit

| | |
|---|---|
| Announced | 24 June 2022 (after market hours) |
| Structure | All-stock; Rs 4,447 cr for the 91.6% Zomato did not own, at Rs 70.76 per Zomato share |
| Implied 100% value | About Rs 4,855 cr |
| Premium | Not applicable (private target) |
| Closed | 10 August 2022 |

**Price test**
- At a 12% margin and a 15.2% WACC the price implied about 66% annual revenue growth (94% at 8%, 53% at 16%).
  The base is an annualised May 2022 run rate of about Rs 696 cr. Blinkit's only record was one year of 18% growth
  (FY21 Rs 200 cr to FY22 Rs 236 cr).
- Net debt was not found, so EV is proxied by equity value.
- Whether the bet paid off cannot be measured by revenue, because Blinkit's reported revenue changed basis when it
  moved to an inventory model. It now earns positive adjusted EBITDA, but that is a hindsight observation, not a
  test of the price.

**Delivery test**
- Closing came on 10 August 2022, inside my reading of "early August" (15 August).
- Management called adjusted EBITDA break-even within three years an educated guess, not guidance. The deadline was
  24 June 2025. The first positive quarter was Q3 FY26 (Rs 4 cr), then Rs 37 cr in Q4 FY26 and Rs 102 cr in
  Q1 FY27. That is about six months late. The measure is company-defined and unaudited, and one source dates it
  earlier.

**Verdict:** an aggressive bet at the time. Delivery was on schedule for closing and late for profitability.

**Confidence: low.** **Would change this:** Blinkit's net debt, and confirmation of the break-even quarter in
Eternal's own shareholder letter.

---

## 4. Sun Pharma / Ranbaxy

| | |
|---|---|
| Announced | 6 April 2014 (a Sunday) |
| Structure | All-stock, 0.8 Sun share per Ranbaxy share, about US$3.2 bn of equity |
| Price paid | Rs 457.5 per share; equity about Rs 19,400 cr; EV about Rs 24,100 cr |
| Premium | -0.4% against the 4 April close; the headline 18% was against the 30-day VWAP (24.3% against 60 days) |
| Closed | 24 March 2015 (company filing; the partner announced it on the 25th) |

**Price test**
- The headline premium came entirely from a rise in Ranbaxy's price before the announcement.
- At a 10.6% WACC the price implied about 11% annual revenue growth at an 18% margin (21% at 14%, 5% at 22%). The
  start margin was about 3%, so the price assumed a turnaround, not just growth. Ranbaxy had grown about 7.4% a
  year over CY2010-CY2013, skipping the exclusivity-driven CY2012 peak.
- EV/revenue was 2.3x, in line with the companies' own 2.2x. EV/EBITDA of about 29x is distorted by depressed
  CY2013 earnings.
- EPS accretion was +24.4%, which depends on independently sourced EPS inputs.

**Delivery test**
- The synergy target was US$250 m by the third year after closing, raised to US$300 m by FY18.
- Management claimed about two-thirds delivered at the May 2017 call. At the FY18 deadline call, an analyst asked
  directly and management did not confirm the target. The delivered figure is management's own claim and cannot be
  checked independently.

**Verdict:** the price was set at market but needed a large margin recovery. Delivery is unconfirmed.

**Confidence: low.** The "two-thirds" claim was seen in a search extract, not the full transcript, and Ranbaxy's
price is derived because the stock is delisted. **Would change this:** the full May 2017 transcript.

---

## 5. HDFC Ltd / HDFC Bank

| | |
|---|---|
| Announced | 4 April 2022 |
| Structure | All-stock, 42 HDFC Bank shares per 25 HDFC Ltd shares |
| Price paid | Rs 2,530.6 per HDFC Ltd share; equity about Rs 458,000 cr |
| Premium | +3.2% against HDFC Ltd's last close |
| Closed | 1 July 2023 |

**Price test**
- Market-priced: the swap ratio valued HDFC Ltd slightly above its last close.
- An EV-based reverse DCF is not valid for a lender, so none is reported. A price-to-book comparison is still to be
  done.
- EPS accretion was +16.8%.
- The earlier dividend model gave -30% against today's market price. That compares with a later price, not the
  price paid, so it is not used for this verdict.

**Delivery test**
- Completion within 15 to 18 months was promised, with a deadline of 4 October 2023. It closed about 15 months
  after announcement, so the promise was **met**.
- Revenue, operating-efficiency and underwriting synergies were claimed with no figure, so they are **not
  testable**.

**Verdict:** market-priced, with the promised timeline met. Nothing else can be tested yet.

**Confidence: low on price, medium on timing.** **Would change this:** the price-to-book comparison.

---

## 6. Adani / Ambuja & ACC

| | |
|---|---|
| Announced | 15 May 2022 (a Sunday) |
| Structure | Cash: Rs 385 per Ambuja share (Rs 2,300 per ACC share), plus open offers |
| Value | Equity Rs 76,449 cr on a 100% basis; headline US$10.5 bn including open offers, completed at about US$6.4-6.5 bn because few shares were tendered |
| Premium | +7.3% against Ambuja's 13 May close, and about 4% above the price when the deal was first reported in April |
| Closed | 16 September 2022 |

**Price test: not tested.**
- EV needs Ambuja's net debt and ACC's minority interest. Consolidated EBITDA includes 100% of ACC, so an EV
  without the minority interest would be understated.
- One figure is available without them: the offer price was about 27.5x Ambuja's CY2021 attributable earnings
  (Rs 2,780 cr).
- Because the deal was first reported in April, the market may already have priced part of it before 13 May.

**Delivery test**
- Closing was promised for the second half of calendar 2022 and happened on 16 September, so the promise was
  **met**.
- No deal synergy figure was given. The Rs 500 per tonne cost target found in the claims is not a deal synergy, so
  it was not tested.
- The one promoter signal in the study is Adani raising its Ambuja stake to 70.3% in April 2024.

**Verdict:** no price verdict is possible yet. The only testable promise, timing, was met.

**Confidence: very low.** **Would change this:** Ambuja's net debt (you already have the corrected figure in
`cost_of_debt.py`) and ACC's minority interest.

---

## What the six deals show together

1. **Few promises could be fully tested.** Nine promises were logged: three on timing, six on synergies or
   performance. All three timing promises were met. Of the six synergy or performance promises, two had no figure
   to check (HDFC, Adani), one is management's own claim (Sun Pharma), and one has not been followed up
   (PVR-INOX). Only two had a testable outcome, and neither was a clear success: Blinkit's break-even was about
   six months late, and LTI-Mindtree is behind peers on margin.
2. **Premiums were small in stock swaps.** For the five deals with a market price, the premium ranged from -0.6%
   to +7.3%, as expected when a swap ratio is set near market. Only PVR-INOX paid a clear premium (+16.7%).
3. **In all four deals with a reverse DCF, the price needed faster growth than the target's own record:** Sun
   Pharma about 11% against 7.4%, LTI-Mindtree about 31%† against 14.5%, Zomato about 66% against one year of 18%,
   and PVR-INOX about 52 to 66% from the FY22 base against 13%†.
4. **Where outcomes can be proxied, they fell short.** The combined LTI-Mindtree grew about 8.4%† against 31%
   implied, and the combined PVR-INOX grew about 3.7%† against 52 to 66% implied from the FY22 base, though that
   window includes Covid. These are proxies for different scopes, not like-for-like tests.
5. **Six deals are too few to generalise.**

---

## Evidence register

| Input | Status |
|---|---|
| Sun Pharma 4 Apr 2014 close (571.9) | Verified against Yahoo (571.80) |
| Zomato, PVR, Ambuja closes | Verified against Yahoo (within 0.3%) |
| HDFC Bank 1 Apr 2022 close (1,506.30) | Verified after adjusting for the 2025 bonus |
| Ranbaxy, HDFC Ltd, INOX, Mindtree prices | Delisted; derived from reported percentage moves or press, not independently checked |
| LTI close (4,593.10) | Not yet verified; ticker is now `LTM.NS` |
| Close dates: HDFC, Zomato, LTI | Agree across `deal_terms.csv` and `post_close_dates.csv` |
| Close dates: PVR-INOX, Adani | Confirmed from the exchange filing and the company announcement; `post_close_dates.csv` needs correcting |
| Close date: Sun Pharma | 24 vs 25 March 2015, one day apart |
| Reverse DCF outputs | From `reverse_dcf.py`; WACC from `final_wacc.py`; target margins, exit growth and horizon are my assumptions |
| PVR-INOX growth figures | Rerun from the FY22 base (the price date) with the model's parameters; the FY22 start margin is approximate but changes the answer by only 1 to 2 points |
| INOX FY20 EBIT margin (10%) | Taken from `reverse_dcf.py`; confirm against INOX's FY20 annual report |
| Peer margins (TCS, Infosys, HCLTech) | Company results; LTIM is EBITDA while peers are EBIT |
| Figures marked † | From project outputs; trace to `cache/` before publication |
| Mindtree FY19 revenue | Derived from reported FY20 revenue and growth |
| Sun Pharma "two-thirds" claim | Seen in a search extract, full transcript not read |
| Blinkit break-even quarter | Two sources agree on Q3 FY26; one blog says earlier; check Eternal's own letter |

## Open items

1. Correct `post_close_dates.csv`, rerun `post_close_tracker.py`, and check whether "12 of 18" still holds.
2. Rerun `verify_inputs.py` with `LTM.NS` to verify the LTI price.
3. Confirm INOX's FY20 EBIT margin against its annual report.
4. Add Ambuja's net debt and ACC's minority interest, then run the Adani price test.
5. Add HDFC's price-to-book comparison.
6. Read the full Sun Pharma May 2017 transcript.
7. Confirm Blinkit's first positive quarter in Eternal's own letter.
8. Recheck LTI-Mindtree after the Q2 FY27 results, due by 14 November 2026.