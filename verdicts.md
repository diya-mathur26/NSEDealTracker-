# Deal Team Verdicts

**Questions:** (1) Was the price reasonable? (2) Did management deliver what it promised?

**Method.** Price: a reverse DCF asks what revenue growth and margin the price needed, then compares that with the
target's record. Delivery: each promise is logged in `cache/promise_table.csv` and scored as met, missed, not
confirmed, not delivered so far, or not testable.

**Limits that apply to every deal.** After a stock-swap merger the target is not reported separately, so post-deal
growth uses the combined company as a proxy, on different windows. WACC and margin inputs are my assumptions.
Several closing prices and close dates were derived or recalled and are listed in `methodology_notes.md`.
"Confidence" means how well the evidence supports the verdict, not how likely the verdict is to be right.

## Summary

| Deal | Price | Delivery | Confidence |
|---|---|---|---|
| LTI / Mindtree | Fair to minority holders; absolute value unproven | Behind peers on margin so far | Medium |
| PVR / INOX | Unproven; needed recovery beyond history | Not checked | Low |
| Zomato / Blinkit | Aggressive bet at the time | Closed on time; break-even about 6 months late | Low |
| Sun Pharma / Ranbaxy | Needed a margin turnaround | Claim unconfirmed | Low |
| HDFC / HDFC Bank | Market-priced; not independently tested | Timing met; no synergy figure | Low (price), Medium (timing) |
| Adani / Ambuja & ACC | Not tested | Timing met; no synergy figure | Very low |

## 1. LTI / Mindtree (May 2022, all-stock merger)

**Price: fair between the two companies' shareholders; absolute value unproven.**
- L&T controlled both companies, so this was an intra-group swap. The ratio valued Mindtree about 0.6% below its
  last close, which is the fairness test for minority holders.
- The absolute test is harder. The price implied about 31% annual revenue growth at a 19% EBIT margin (WACC
  13.8%), falling to about 23% at an 11.5% WACC. Mindtree grew about 14.5% a year over FY19-FY22.
- The combined company grew about 8.4% a year over FY23-FY26. That is a different base year, a different scope
  (LTI is the larger half) and a shorter window, so it indicates direction, not a precise shortfall.

**Delivery: behind so far.**
- Promised: 200 bps of margin synergy over 3-4 years; the window closes on 14 November 2026.
- EBIT margin was 16.2% in FY23 and 15.4% in FY26 (15.5% in Q1 FY27), a fall of about 70-80 bps.
- Over a similar period TCS and Infosys held their operating margins (-10 and +10 bps) and HCLTech fell 130 bps,
  so the sector slowdown does not explain the whole gap. Against a promised +200 bps, the peer-adjusted
  shortfall is roughly 2.5 to 3 percentage points.

**Confidence: medium.** FY23 may already be a combined-basis year, so the true pre-merger baseline could be higher.
The peer set is three companies. Recheck after the Q2 FY27 results.

## 2. PVR / INOX (March 2022, all-stock)

**Price: unproven.**
- The premium over INOX's last close was about 16.7%, the only clear premium among the six deals.
- The price implied about 38% annual revenue growth at a 14% margin, and about 26% even at an 18% margin. INOX grew
  about 13% a year over FY16-FY20.
- The combined company grew about 3.7% a year from FY20 to FY26, but that window includes Covid.
- INOX had negative EBITDA and almost no debt, so EV/revenue (about 9.8x) is the only usable multiple.

**Delivery: not checked.** The Rs 225 cr EBITDA synergy comes from a broker note, not management. Management
pointed to breakeven occupancy falling from about 22% to about 20-20.5%, which has not been followed up. The
per-share loss was about Rs 77 smaller after the merger.

**Confidence: low.** The base revenue in the reverse DCF (Rs 1,915 cr) differs from the deal table (Rs 684 cr)
and its source year is unresolved. The standalone DCF excludes merger synergies and leases.

## 3. Zomato / Blinkit (June 2022, all-stock, Rs 4,447 cr for 91.6%)

**Price: an aggressive bet at the time.**
- The implied 100% value was about Rs 4,855 cr. The price implied about 66% annual revenue growth at a 12%
  margin, from an annualised May 2022 base of Rs 696 cr. Blinkit's only prior record was one year of 18% growth.
- Whether the bet paid off cannot be measured by revenue growth, because Blinkit's reported revenue changed basis
  with the move to an inventory model. It now earns positive adjusted EBITDA, which is a hindsight observation,
  not a test of the price.

**Delivery: closed on time; break-even about six months late.**
- Closing came on 10 August 2022, inside my reading of "early August".
- Management's guess of adjusted EBITDA break-even within three years was missed. The first positive quarter was
  Q3 FY26 (Rs 4 cr), then Rs 37 cr in Q4 FY26 and Rs 102 cr in Q1 FY27. This is an unaudited, company-defined
  measure, and one source dates it earlier.

**Confidence: low.** EV is proxied by equity value (net debt unknown), and the break-even quarter needs
confirming in Eternal's own shareholder letter.

## 4. Sun Pharma / Ranbaxy (April 2014, all-stock)

**Price: needed a margin turnaround.**
- The swap valued Ranbaxy about 0.4% below its last close. The headline 18% premium was against the 30-day
  average, so the stock had already run up.
- The price implied about 11% annual revenue growth (against 7.4% history) and a margin rising from about 3% to
  18%. EV/EBITDA of about 29x on depressed CY2013 earnings says little.
- EPS accretion was +24.4%, which depends on the EPS inputs being independently sourced.

**Delivery: claim unconfirmed.**
- The synergy target was raised from US$250m to US$300m. Management claimed about two-thirds delivered in May
  2017 and did not confirm it at the FY18 deadline call when asked. The figure is management's own claim and
  cannot be checked independently.

**Confidence: low.** The two-thirds claim was seen in a search extract, not the full transcript. Both closing
prices are derived from reported percentage moves.

## 5. HDFC Ltd / HDFC Bank (April 2022, all-stock)

**Price: market-priced; not independently tested.**
- The swap valued HDFC Ltd about 3% above its last close. EPS accretion was +16.8%.
- An EV-based DCF does not suit a lender. A price-to-book comparison is still to be done.

**Delivery: timing met; synergies not testable.** Completion within 15-18 months was promised and happened in
about 15 months (close date to be verified). Revenue, efficiency and underwriting synergies were claimed with no
figure.

**Confidence: low on price, medium on timing.**

## 6. Adani / Ambuja & ACC (May 2022, cash, Rs 385 per Ambuja share)

**Price: not tested.**
- The offer was about 7.3% above the last close, and about 4% above the price when the deal was first reported
  in April, so the market had partly priced it in.
- EV needs Ambuja's net debt and ACC's minority interest, so no multiple or reverse DCF is reported.

**Delivery: timing met; synergies not testable.** The deal closed in September 2022, inside the promised second
half of calendar 2022 (date to be verified). No deal synergy figure was given. The Rs 500 per tonne cost target
is not a deal synergy. The one promoter signal in the study is Adani raising its Ambuja stake to 70.3% in
April 2024.

**Confidence: very low.**

## Cross-deal findings

1. **Few promises could be tested.** Four of seven synergy promises had no figure to check, so most synergy
   claims cannot be held to account.
2. **Where a promise could be tested, results were mixed.** Three timing promises were met, Blinkit's break-even
   was about six months late, Sun Pharma's claim is unconfirmed, and LTI-Mindtree is behind peers on margin.
3. **Premiums were small in stock swaps.** For the five deals with a market price, the premium over the last close
   ranged from about -0.6% to +7.3%, as expected when a swap ratio is set near market. Only PVR-INOX paid a clear
   premium (+16.7%).
4. **Growth fell short of what the price implied in the two deals where it could be tested** (LTI-Mindtree and
   PVR-INOX). PVR-INOX's window includes Covid. Six deals are too few to generalise.