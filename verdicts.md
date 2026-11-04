# Deal verdicts

For each of the six flagship deals I asked two things. Was the price reasonable? Did management do what it said it would? These are my answers as of 5 November 2026, with a note on how sure I am of each.

One thing to know before reading: I could only test some of the promises, and several of my price checks rest on assumptions I chose (growth, margins, discount rates). Where that matters, I say so.

## The short version

| Deal | Price | Delivery | How sure I am |
|---|---|---|---|
| LTI / Mindtree | Fair between the two sets of shareholders, but Mindtree's own record doesn't support it | Not delivered | Medium |
| PVR / INOX | The only real premium, for a loss-making company, but the synergies management reported would cover it about twice | Largely met, by management's own account | Low on price, low to medium on delivery |
| Zomato / Blinkit | An aggressive bet | Closed on time, profit about six months late | Low |
| Sun Pharma / Ranbaxy | Priced at market, needed a margin turnaround | Claim confirmed as said, can't be verified | Low on price |
| HDFC / HDFC Bank | Market-priced, about 4.0x book against the buyer's 3.6-3.7x | Timing met, EPS promise not clearly met, no synergy figure | Low on price, medium on timing |
| Adani / Ambuja & ACC | About 14x EBITDA, UltraTech's multiple, for lower profit per tonne | Timing met, no synergy figure | Low to medium |

## How I tested them

**Price.** I used a reverse DCF. Instead of asking what a company is worth, it asks what revenue growth the price paid was counting on, given a margin and a discount rate. Then I compared that growth with what the target had actually been doing. I also looked at the premium over the last close before the announcement, and where I could, at price-to-book or EV/EBITDA against peers. In all-stock deals the premium mostly tells you about the swap ratio, which is set close to market, so the checks can disagree.

**Delivery.** Every promise went into one table (`cache/promise_table.csv`) with its deadline and outcome. A promise is *met*, *missed*, *not confirmed* (only management's word), *not delivered*, *to check*, or *not testable* (no number was ever given).

## 1. LTI / Mindtree

*Announced 6 May 2022. All-stock merger, 73 LTI shares for every 100 Mindtree shares. Mindtree was valued at about Rs 55,200 crore of equity and Rs 51,600 crore of enterprise value, after counting its net cash. Closed 14 November 2022.*

**Price.** L&T controlled both companies, so this wasn't two sides haggling. The ratio valued Mindtree 0.6% below its last close, which is the fair-to-minority-shareholders test, and it passes.

The harder question is whether the price made sense on its own. At a 13.8% discount rate and a 19% margin it needed about 31% revenue growth a year. That is sensitive to the discount rate, so I reran it: 23% at 11.5% and 19% at 10.5%. Across discount rates from 10.5% to 13.8% and margins from 17% to 21%, the answer stayed between 17% and 34%. Mindtree had grown about 14.5% a year over FY19 to FY22, so every version asks for more than it had done.

One way to see how big the ask was: at an 11.5% discount rate, Mindtree alone would have needed about Rs 29,600 crore of revenue by year five. The whole merged company, LTI included, reported Rs 42,308 crore in FY26.

The combined company actually grew about 8.4% a year from FY23 to FY26. That isn't a fair match for the 31% (different scope, different years), but it points the same way.

**Delivery.** The promise was 200 basis points (2 percentage points) of margin improvement within three to four years. That window closes on 14 November 2026, and Q2 FY27, reported on 16 October, is the last reading inside it.

The combined EBIT margin was 17.8% in FY22, before the merger. It was 16.2% in FY23, which carried integration costs. It was 15.4% in FY26 and 15.6% in Q2 FY27. So it's about 220 basis points below where it started, not 200 above. Management's own aspiration was 17-18%.

Was it just the sector? Over a similar period TCS held its margin (-10 basis points), Infosys did too (+10), and HCLTech fell 130. The median was -10. Against that, the shortfall is roughly 250 basis points, though three peers is a small sample.

**My verdict.** The price was fair between L&T's two companies but not supported by Mindtree's own growth. The margin promise wasn't delivered. Medium confidence: the peer set is small, the peers' numbers are a quarter older than LTI's, and the 15.6% comes from press coverage, not the company's factsheet.

## 2. PVR / INOX

*Announced 27 March 2022. All-stock, 3 PVR shares for every 10 INOX shares. About Rs 6,686 crore of equity. Closed 6 February 2023.*

**Price.** This is the only deal that paid a clear premium over the last close, about 16.7%, and it paid it for a company losing money. INOX's EBITDA in FY22 was negative (about Rs -87 crore before lease accounting), with a net loss of Rs 239 crore and almost no debt. With no profit to anchor on, revenue is the only multiple that works: about 9.8x on FY22 revenue and 3.5x on pre-Covid FY20 revenue.

INOX's pre-Covid operating margin was about 12% (12.3% in FY19, from its reported margin and depreciation). I first guessed 10%, which was too low. Its FY20 figure on lease-accounting terms looks like 18%, but that isn't comparable.

I ran the reverse DCF two ways. My first version started from FY20 revenue (Rs 1,915 crore) to avoid the Covid trough, and it gave about 38% growth a year at a 14% margin and 26% at 18%. But the price is from March 2022, so that version starts the clock two years early. Starting from FY22 instead, the price needed about 81% growth a year at INOX's own 12% margin, 66% at 14% and 52% at 18%.

Part of that is recovering from Covid. A cleaner way to say it: at an 18% margin, which is about one and a half times INOX's own, the price needed about Rs 5,500 crore of revenue by FY27, roughly 1.2 times where its pre-Covid 13% growth would have taken it. At its own 12% margin it needed about Rs 13,300 crore, which isn't realistic. The combined company grew only about 3.7% a year from FY20 to FY26, though that window includes Covid.

So the premium only makes sense through synergies. It came to about Rs 955 crore (Rs 78 a share on 12.2 crore shares, using my derived prices). Management says it delivered Rs 185-208 crore a year of synergy (see below). At about 11 times EBITDA, the multiple one broker used for PVR in March 2023, that would be worth roughly Rs 2,100 to 2,400 crore, about twice the premium. That's an illustration, not a valuation, and it depends entirely on the synergies being real.

**Delivery.** I first called the Rs 225 crore synergy a broker's number. That was wrong. PVR's managing director said after the merger that the company aimed for Rs 225 crore a year of cost and revenue synergies within 12 to 24 months, and the company repeated it on an investor call.

In May 2024 the company reported that it had achieved Rs 185-208 crore of EBITDA-level synergy in FY24: Rs 89-97 crore from box office, Rs 34-40 crore from food and beverage, and Rs 62-71 crore from manpower and overheads. The managing director put it at 80-90% of the target within about a year, and said more would come in FY25. That's company-reported and unaudited, and the business was still losing money (the June 2024 quarter loss widened to Rs 179 crore). I haven't followed up FY25.

The loss per share did fall from Rs 80.10 to Rs 3.26. That compares a Covid year with a recovery year, so it mostly shows Covid recovery.

**My verdict.** A real premium for a loss-making company. It needed a full recovery and margins above INOX's own, so the price rode on synergies, and management says most of them arrived. Low confidence on price, because the synergy value is illustrative. Low to medium on delivery, because it's the company's own unaudited figure.

## 3. Zomato / Blinkit

*Announced 24 June 2022. All-stock: Rs 4,447 crore for the 91.6% Zomato didn't already own, which puts the whole company at about Rs 4,855 crore. Closed 10 August 2022.*

**Price.** Blinkit was private, so there's no premium to look at. At a 12% margin and a 15.2% discount rate the price needed about 66% revenue growth a year (94% at 8%, 53% at 16%), starting from about Rs 696 crore a year in May 2022. Its only track record was one year of 18% growth. That's a big bet.

I can't say whether it paid off using revenue, because Blinkit later switched to an inventory model and its reported revenue stopped being comparable. It does earn money now, but that's looking back with hindsight, and it doesn't tell you the price was right at the time. Blinkit's net debt wasn't available, so I used equity value as a stand-in for enterprise value.

**Delivery.** The deal closed on 10 August, within "early August". Management said it expected Blinkit to reach break-even on adjusted EBITDA within three years but called it an educated guess, not guidance. The deadline was 24 June 2025. The first profitable quarter was Q3 FY26 (October to December 2025, Rs 4 crore), then Rs 37 crore and Rs 102 crore in the next two. That's about six months late. Adjusted EBITDA is the company's own unaudited measure, and one source puts the first positive quarter earlier.

**My verdict.** An aggressive bet. Closing was on time and profitability was late. Low confidence, until I've checked the break-even quarter in Eternal's own shareholder letter.

## 4. Sun Pharma / Ranbaxy

*Announced Sunday 6 April 2014. All-stock, 0.8 Sun share per Ranbaxy share, about US$3.2 billion. Equity about Rs 19,400 crore. Closed 24 March 2015.*

**Price.** The headline premium was 18%, but that was against the 30-day average. Against Ranbaxy's actual last close the deal was 0.4% *below* market. Ranbaxy had already run up before the announcement.

The reverse DCF needed about 11% revenue growth at an 18% margin (21% at 14%, 5% at 22%). Ranbaxy had grown about 7.4% a year before. The bigger point is the margin: Ranbaxy was earning about 3%, so the price assumed a turnaround. Management said on the announcement call that the deal was about 2.2 times sales, which matches my 2.3x.

The accretion figures were a trap. Management only promised that the deal would be accretive to cash EPS in the first full year, with no number. My +24.4% compared Sun's FY14 EPS with the merged company's FY15 EPS, but FY14 profit was cut by a Rs 2,517 crore litigation provision. On the company's adjusted FY14 profit, EPS fell about 32%. Neither number really measures accretion.

**Delivery.** The target was US$250 million of synergies by year three, later raised to US$300 million by FY18. It was never clearly defined. The press release says "revenue and operating synergies", the call said both "cumulatively" and "by year three", and an analyst's question about whether it meant EBITDA or profit didn't get a clean answer.

At the May 2017 call, management said about two-thirds of the US$300 million was achieved in FY17 and called the synergies recurring. I read the full transcript and that is confirmed. It's management's own claim, and they also said the benefit was being spent on specialty investment, so it didn't show up as extra profit.

At the May 2018 deadline call, the synergy wasn't in the prepared remarks. An analyst asked about the three-year record, and management said it was too complex for a call, that some things worked and some didn't, and didn't confirm the target. FY18 revenue and margins fell sharply, but management put that on other things, so I can't say the synergy failed.

**My verdict.** Priced at market but dependent on a big margin recovery. Delivery can't be confirmed, because the one substantive statement is management's own and the target was too loose to test. Low confidence on price. Medium on what was said, since I read both calls in full.

## 5. HDFC Ltd / HDFC Bank

*Announced 4 April 2022. All-stock, 42 HDFC Bank shares for every 25 HDFC Ltd shares. Equity about Rs 458,000 crore. Closed 1 July 2023.*

**Price.** The ratio valued HDFC Ltd 3.2% above its last close, so basically market price. A reverse DCF doesn't suit a lender, so I used price-to-book instead. HDFC Ltd's net worth at December 2021 was Rs 1,15,400 crore, about Rs 638 a share, so the swap-implied price of Rs 2,530.6 is about 4.0 times book. HDFC Bank, whose shares paid for it, traded at about 3.6 to 3.7 times (Rs 1,506.30 against book of Rs 403-414). So the deal paid a multiple 8-10% higher than the buyer's own. One caution: HDFC Ltd's book value includes its stake in HDFC Bank, which the merger cancels, so the book value actually acquired is lower than Rs 638.

According to a summary of the scheme, the ratio was set by valuers using half comparable-company multiples and half market price, with fairness opinions from Morgan Stanley (for HDFC Bank) and Bank of America (for HDFC). I haven't checked that against the scheme document.

My original accretion number was +16.8%, and it was wrong. It compared HDFC Bank's FY22 EPS with the merged company's FY23 EPS, but HDFC Bank's own EPS rose from Rs 66.80 to Rs 79.25 over that year with no merger at all. Done properly, same year against same year, the merged EPS of Rs 80.14 compares with Rs 82.44 for HDFC Bank's consolidated EPS (-2.8%) or Rs 79.25 for its standalone EPS (+1.1%). That's roughly neutral. The Rs 82.44 is my own arithmetic.

**Delivery.** Management promised completion in 15 to 18 months, which meant by 4 October 2023. It closed after about 15 months, so that was met. HDFC's chief executive also said the merger would be accretive to EPS from year one. On my same-year comparison that's roughly neutral, so I call it not clearly met, though it's a pro-forma figure and not an audited year. The promised revenue, efficiency and underwriting synergies came with no figures, so there's nothing to test.

**My verdict.** Market-priced, at a higher book multiple than the buyer's own, with timing met and accretion roughly neutral. Low confidence on price, medium on timing.

## 6. Adani / Ambuja and ACC

*Announced Sunday 15 May 2022. Cash: Rs 385 per Ambuja share and Rs 2,300 per ACC share, with open offers for 26% of each. Equity Rs 76,449 crore on a 100% basis. Closed 16 September 2022.*

**Price.** The offer was 7.3% above Ambuja's last close, and about 4% above the price when the deal was first reported in April, so some of it was already in the share price.

Ambuja's consolidated EBITDA includes all of ACC, so the enterprise value has to include the 49.95% of ACC that Ambuja doesn't own. At Adani's offer price that's about Rs 21,633 crore. That makes enterprise value about Rs 98,082 crore before net debt, which is 15.8 times CY2021 EBITDA and 27.5 times earnings.

The seller helps with the missing piece. Holcim's own transaction factsheet put the enterprise value of Ambuja and ACC together at Rs 88,140 crore, or 14.5 times the last twelve months of EBITDA, net of the cash they held at December 2021. The gap to my figure implies net cash of about Rs 9,940 crore, which is derived, not read from a balance sheet. On that basis the deal was about 14.2 times CY2021 EBITDA.

For comparison, UltraTech traded at about 15.4 times at the time, and Ambuja's own five-year average was about 13.1 times. Per tonne of capacity the deal was about US$163, against US$150 in UltraTech's 2018 Binani deal and US$206 when Holcim first bought in. Profit per tonne was lower than the leaders': roughly Rs 835 to 1,000 of EBITDA per tonne against about Rs 1,300 at UltraTech. Analysts at Kotak thought Rs 125-150 a tonne from merging the two companies, plus Rs 50-60 from ending royalty payments to Holcim, could close that gap. One press report said JSW had offered about US$7 billion against Adani's US$6.5 billion, but I haven't verified it.

I haven't run a reverse DCF for Adani, because I don't have a verified starting margin.

**Delivery.** The company said it would close in the second half of 2022 and it did. No synergy figure was ever given. The Rs 500 per tonne cost target I found in the claims isn't a deal synergy, so I left it out. The one promoter signal in the whole study is Adani raising its Ambuja stake to 70.3% in April 2024.

**My verdict.** Adani paid about UltraTech's multiple for companies that earned less per tonne, so the price already assumed an improvement. That makes it fair if the merger savings arrive and full if they don't. Not clearly overpaid. Low to medium confidence: the net cash is implied, and the peer multiples come from press coverage.

## What the six deals show together

1. **Very few promises can be properly tested.** I logged ten. Three were about timing and all three were met. Of the other seven, two never had a number (HDFC's synergies and Adani's). Three could be checked against outside figures: Blinkit's break-even (missed by about six months), LTI-Mindtree's margin (not delivered) and HDFC's EPS accretion (roughly neutral). Two rest on management's own reporting: Sun Pharma's two-thirds and PVR INOX's 80-90%, both positive and neither independently verifiable. Where management reported its own progress it was positive, and where an outside number existed it wasn't. Five cases can't prove that, but it's the pattern.
2. **Premiums were small where a stock swap was set near market.** Sun Pharma (-0.4%), LTI-Mindtree (-0.6%) and HDFC (+3.2%) were all within a few percent of the last close. Adani's cash offer was +7.3%. PVR / INOX paid +16.7%, and Zomato / Blinkit was private.
3. **In all four deals where I ran a reverse DCF, the price needed faster growth than the target had managed.** Sun Pharma 11% against 7.4%, LTI-Mindtree about 31% against 14.5%, Zomato about 66% against 18% from one year, and PVR-INOX about 38% from the FY20 base or 52 to 81% from the FY22 base, against 13.1%.
4. **Where I could check what happened, growth fell short.** The merged LTI-Mindtree grew 8.4% against 31% implied, and the merged PVR INOX grew 3.7% against 38% implied from the same starting year, though that window includes Covid. These are rough comparisons because the scopes differ.
5. **I couldn't measure accretion properly.** HDFC was roughly neutral, Sun Pharma's number came from a distorted base year, and PVR-INOX's smaller loss is mostly Covid recovery.
6. **The share prices were weak but not conclusive.** 13 of 18 deals trailed the Nifty 50 after 24 months (5 of 6 flagship). The sign test gives p of about 0.10, the deals overlap in time and sector, and I didn't adjust for risk. Moving Adani's start date by 15 days flipped it from beating the index to trailing it.
7. **Six deals is too few to generalise.**

## What I'd still do

- Check Blinkit's break-even quarter and LTI-Mindtree's Q2 FY27 margin in the companies' own documents.
- Run a reverse DCF for Adani once I have a starting margin.
- Check PVR INOX's FY25 synergy and break-even occupancy claims.
- Give the 14 comp-set deals promise rows, to widen the sample beyond six.

## Where the numbers came from

Closing prices for Sun Pharma, Zomato, PVR, Ambuja, LTI and HDFC Bank are checked against Yahoo price history. Ranbaxy, HDFC Ltd, INOX and Mindtree are delisted, so their prices are worked out from reported percentage moves. All six close dates agree across my two files and the awkward ones (PVR-INOX, Adani) are checked against filings. Everything else, including every assumption in the reverse DCF, is explained in `methodology_notes.md`.