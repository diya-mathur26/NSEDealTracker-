# What I found: six Indian M&A deals, checked against what was promised

*NSEDealTracker write-up, 4 November 2026. The full per-deal reasoning is in [verdicts.md](verdicts.md), and every assumption and correction is in [methodology_notes.md](methodology_notes.md).*

## The short answer

I set out to answer two questions about Indian acquisitions: was the price reasonable, and did management deliver what it promised? The most useful thing I learned is that the second question is mostly unanswerable. Across six deals I logged nine promises. Three were about timing, and all three were met. Of the other six, two never came with a number at all, one rests only on management's own word, and one I haven't followed up. That left two I could actually measure, and both were misses.

On price, the pattern was clearer. In all four deals where I could work out what growth the price was counting on, the target had never grown that fast.

## What I did

I picked six deals: HDFC Ltd / HDFC Bank, Zomato / Blinkit, PVR / INOX, Sun Pharma / Ranbaxy, Adani / Ambuja & ACC, and L&T Infotech / Mindtree. I also ran a lighter check on 14 other deals to see how the buyer's share price did afterwards.

For price, I used a reverse DCF. A normal DCF tells you what a company is worth. A reverse DCF takes the price that was paid and works out what revenue growth, at a given margin and discount rate, it was counting on. Then I compared that with what the target had actually done before the deal. I also looked at the premium over the last share price before the announcement.

For delivery, I wrote down every promise I could find, with its deadline, and checked each against what happened.

## What the deals showed

| Deal | Price | Delivery |
|---|---|---|
| LTI / Mindtree | Fair between the two shareholder groups, but needed far more growth than Mindtree had managed | Margin promise not delivered |
| PVR / INOX | The only real premium (+16.7%), for a loss-making company | Not checked |
| Zomato / Blinkit | An aggressive bet on about 66% a year | Closed on time, profit about six months late |
| Sun Pharma / Ranbaxy | Priced at market, but needed a margin turnaround | Claim confirmed as said, can't be verified |
| HDFC / HDFC Bank | Market-priced, EPS effect about neutral | Timing met, no synergy figure to test |
| Adani / Ambuja & ACC | Partly tested, about 14-16x EBITDA | Timing met, no synergy figure to test |

**The price needed growth the targets hadn't shown.** Sun Pharma's price needed about 11% a year against 7.4% before. LTI-Mindtree needed about 31% against 14.5%, and that stayed above Mindtree's record in every version I tried: between 17% and 34% across discount rates from 10.5% to 13.8% and margins from 17% to 21%. At an 11.5% discount rate, Mindtree on its own would have needed about Rs 29,600 crore of revenue by year five. The whole merged company, LTI included, reported Rs 42,308 crore in FY26. Zomato's price needed about 66% against one year of 18%. PVR / INOX needed 52% to 66% from the price date against 13% before.

**Premiums were small where a swap ratio was set near market.** Sun Pharma, HDFC and LTI-Mindtree were all within -0.6% to +3.2% of the last close. Adani's cash offer was +7.3%. PVR / INOX paid +16.7%.

**The one promise I could check that went wrong was LTI-Mindtree's.** It promised 200 basis points of margin improvement in three to four years. The combined EBIT margin was 17.8% before the merger and 15.6% in the last quarter inside the window. That's about 220 basis points lower, not 200 higher. TCS and Infosys held their margins over the same period, so the sector slowdown doesn't explain all of it. Against a three-company peer median, the shortfall is roughly 250 basis points.

**Share prices.** 13 of 18 buyers trailed the Nifty 50 after 24 months, including 5 of the 6 flagship deals. That sounds damning, but the sign test gives p of about 0.10, the deals overlap in time and sector, and I didn't adjust for risk. Moving Adani's start date by 15 days flipped it from beating the index to trailing it. I'd call it suggestive and no more.

## What surprised me

**How little management ever commits to.** HDFC promised "revenue, operating-efficiency and underwriting synergies" with no figure. Adani never gave a synergy number. Sun Pharma gave one, but it was never clearly defined. The press release said "revenue and operating synergies", the call said both "cumulatively" and "by year three", and an analyst's question about whether it meant EBITDA or profit didn't get a clean answer. I read the May 2017 and May 2018 calls in full. Management did say about two-thirds of the US$300 million was achieved in FY17. At the deadline call a year later, the synergy wasn't in the prepared remarks, and when an analyst asked about the three-year record, management said it was too complex for a call and didn't confirm the target. A promise like that is almost impossible to hold anyone to.

**Premiums that looked big weren't.** Sun Pharma's headline premium was 18%, but that was against a 30-day average. Against Ranbaxy's actual last close, the deal was 0.4% below market. The stock had already run up.

**My own accretion numbers were wrong.** I first reported Sun Pharma at +24.4% and HDFC Bank at +16.8%. Both compared one year against the next. HDFC Bank's own EPS grew from Rs 66.80 to Rs 79.25 that year with no merger, so most of my +16.8% was ordinary growth. Compared like for like, the merged EPS was between -2.8% and +1.1% of what HDFC Bank would have earned alone, which is roughly neutral. Sun Pharma's FY14 profit was cut by a Rs 2,517 crore litigation provision, so its +24.4% was flattered by a weak base year. On the company's adjusted figure, EPS fell about 32%. Neither measures accretion. I rebuilt the script to label what each comparison does and doesn't show.

## What I got wrong along the way

I started with a DCF that compared each deal against today's share price. That can't say whether the price paid was fair, and the gaps it produced (up to -86%) said more about my cautious assumptions than about the companies. I replaced it with the reverse DCF. Two close dates were wrong, which changed the share-price count from 12 to 13 of 18. A counting script dropped one deal because its name contained the word "Bhushan". My first PVR / INOX reverse DCF started two years before the price date. I thought LTI-Mindtree's margin had fallen 104 basis points, but I was mixing an EBITDA starting point with an EBIT figure. All of these are fixed and listed in the methodology notes.

## How much to trust it

**More confidence:** the timing checks (close dates agree across my files and the awkward ones are confirmed against filings), the closing prices I could check against Yahoo (all within 0.3%), the two Sun Pharma calls (read in full), and the LTI-Mindtree margin figures (the company's own, except the latest quarter).

**Less confidence:**
- The reverse DCF depends on discount rates, margins, a five-year horizon and a 5% long-run growth rate that I chose. It's a way of seeing what a price assumed, not a valuation.
- Four of the targets (Ranbaxy, HDFC Ltd, INOX Leisure, Mindtree) are delisted, so their pre-announcement prices are worked out from reported percentage moves.
- After a stock-swap merger the target stops reporting on its own, so "what happened afterwards" uses the merged company as a stand-in, which isn't like for like.
- INOX's pre-Covid operating margin (10%) is my estimate, and INOX's and HDFC's FY22 results came out after their announcements.
- Six deals is too few to say anything general. These are case studies.

## What I'd do with better data

- Get Ambuja's net cash at the deal date and peer cement multiples, so the Adani price could be judged against something. Right now it's a multiple with no yardstick.
- Add a price-to-book comparison for HDFC.
- Follow up PVR / INOX's break-even occupancy and synergy claims in later earnings calls.
- Check Blinkit's break-even quarter and LTI-Mindtree's latest margin in the companies' own documents, not press coverage.
- Build the promise timeline (the same claim tracked across several earnings calls) for every deal. I only did it for Sun Pharma, and it was the part that taught me the most.
- Most of all, find more deals. Six is a handful.