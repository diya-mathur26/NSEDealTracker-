# NSEDealTracker

I looked at 20 Indian M&A deals and tried to answer two questions: **was the price paid reasonable**, and **did management deliver what it promised**?

Six of them got the full treatment: HDFC Ltd / HDFC Bank, Zomato / Blinkit, PVR / INOX, Sun Pharma / Ranbaxy, Adani / Ambuja & ACC, and L&T Infotech / Mindtree. The other 14 got valuation multiples and a check of how the buyer's share price did afterwards.

My conclusions for the six are in **[verdicts.md](verdicts.md)**, with a plain-English summary in **[WRITEUP.md](WRITEUP.md)**. Every assumption, exclusion and correction is in **[methodology_notes.md](methodology_notes.md)**.

## What I found

- **Very few promises could be properly tested.** I logged ten. Three were about timing and all three were met. Two never had a number. Three could be checked against outside figures, and the results were two misses (Blinkit's break-even about six months late, LTI-Mindtree's margin promise not delivered) and one roughly neutral (HDFC's EPS accretion). Two rest on management's own reporting and were both positive (Sun Pharma's two-thirds, PVR INOX's 80-90%), but neither can be independently verified.
- **Premiums were small where a stock swap was set near market**: Sun Pharma, HDFC and LTI-Mindtree were between -0.6% and +3.2% over the last close. Adani's cash offer was +7.3%. Only PVR / INOX paid a clear premium (+16.7%), and it paid it for a loss-making company, though the synergies management reported would cover it about twice.
- **In every deal where I ran a reverse DCF, the price needed faster growth than the target had managed.** A reverse DCF asks what growth the price was counting on. Where I could compare with what happened afterwards, growth fell short.
- **Accretion is hard to measure honestly.** HDFC Bank was roughly neutral once I compared the same year. My first Sun Pharma and HDFC figures (+24.4% and +16.8%) both compared different years, so I stopped treating them as accretion.
- **13 of 18 buyers trailed the Nifty 50 after 24 months** (5 of the 6 flagship deals). That's suggestive, not conclusive: the sign test gives p of about 0.10, the deals overlap in time and sector, and moving Adani's start date by 15 days flipped it from outperforming to trailing. I didn't adjust for risk.
- **One real promoter signal:** Adani raised its Ambuja stake to 70.3% in April 2024. HDFC Bank and Zomato have no promoter, and for the stock swaps the before and after change is mostly mechanical.

Six deals are too few to generalise from. Treat this as six case studies.

## Where things stand

Everything runs, the tests pass and the verdicts are written. Still to do: confirm Blinkit's break-even quarter and LTI-Mindtree's latest margin in the companies' own documents, run a reverse DCF for Adani, follow up PVR / INOX's FY25 synergy claims, and give the comp-set deals promise rows.

## How to run it

You need Python 3 and the packages in `requirements.txt`:

```
py -m pip install -r requirements.txt
```

Claim extraction also needs an OpenRouter key in `data_pipeline/api_key.txt`. That file is in `.gitignore`. Never commit it.

**The quick way.** From the project folder:

```
.\run_all.ps1 -Phase7Only
```

That runs everything the verdicts depend on, in order, and ends with the tests. It takes under a minute. `.\run_all.ps1` with no option runs the whole pipeline, including re-downloading live prices, so the older supporting numbers (the market-price DCFs) can change from one run to the next.

**By hand.** The early scripts (data, multiples, premiums, the original DCF) were written to be run from inside the folder, so do `cd data_pipeline` first. The newer ones, and the two post-close trackers, run from anywhere. The order for the part that matters most:

```
py data_pipeline/fill_deal.py
py data_pipeline/deal_terms.py
py data_pipeline/reverse_dcf.py
py data_pipeline/price_test.py
py data_pipeline/promise_table.py
py data_pipeline/peer_check.py
py data_pipeline/count_trailing.py
```

A few things aren't in `run_all.ps1` because they're slow or need a key: `rag_pipeline.py` and `claim_extraction.py` (read the PDFs and pull management claims), `verify_inputs.py` (checks my prices against Yahoo, needs internet), and the claims page:

```
py -m streamlit run claims_page.py
```

`py tests\test_pipeline_outputs.py` runs seven quick checks (six deals present, every deal has a source, close dates agree across files, the premiums come out right, ten promises logged).

## What's in here

```
NSEDealTracker/
├── cache/                 generated CSV outputs
├── data_pipeline/
│   ├── rag_documents/     source PDFs, one folder per flagship deal
│   └── *.py, *.csv        the scripts and hand-built data files
├── tests/                 seven checks on the outputs
├── claims_page.py         Streamlit page showing verified claims
├── methodology_notes.md
├── verdicts.md
├── WRITEUP.md
├── requirements.txt
├── run_all.ps1
└── README.md
```

### The scripts, by what they do

**Data and multiples**

| File | What it does |
|---|---|
| `build_dataset.py` | Builds the starting dataset for all 20 deals |
| `data_sources.py` | Fetches data from yfinance, then screener.in, then my manual overrides |
| `yahoo_data.py` | An early test pull for one ticker |
| `valuation_multiples.py` | EV/EBITDA for normal companies, price-to-book for financials |
| `deal_premium.py`, `calculate_premiums.py` | How the *buyer's* share price reacted (not the premium paid) |
| `target_premium.py` | The target-side premium, only partly works for delisted companies |
| `flagship_premium_final.csv` | Premiums I checked by hand against press coverage |
| `deal_dates.csv` | Deal dates from the early pipeline |

**The original DCF (kept as background, not used for the verdicts)**

| File | What it does |
|---|---|
| `beta_calc.py`, `cost_of_debt.py`, `final_wacc.py` | Discount rate for each deal |
| `dcf_historicals.py`, `dcf_projections.py`, `dcf_margins.py`, `dcf_capex_da.py` | Growth, margin and spending assumptions |
| `dcf_final_valuation.py`, `dcf_equity_value.py` | Enterprise value, equity value, comparison with today's price |
| `hdfc_ddm.py` | A dividend model for HDFC Bank, since a bank doesn't fit a normal DCF |

These compare against *today's* market price, not the price paid, so they can't say whether the deal was a good one. They gave gaps of up to -86%, which says more about my cautious assumptions than about the companies.

**Deal terms, price test and promises (what the verdicts use)**

| File | What it does |
|---|---|
| `fill_deal.py` | My hand-researched deal terms, with sources, written into `deal_terms.csv` |
| `deal_terms.py` | Works out price paid, equity value, enterprise value, premium and multiples |
| `reverse_dcf.py` | The growth the price was counting on |
| `price_test.py` | That growth against what the target had actually done |
| `actual_vs_implied.py`, `actuals.csv` | What the merged company did afterwards, against the implied growth |
| `pvr_inox_check.py` | The PVR / INOX reverse DCF started from FY22 |
| `adani_ev.py` | Adani's enterprise value, including the ACC minority, and the cross-check against Holcim's figure |
| `accretion_dilution.py` | EPS before and after, each labelled with what it does and doesn't show |
| `promise_table.py` | Every promise, deadline, outcome and status |
| `peer_check.py` | LTI-Mindtree's margin against TCS, Infosys and HCLTech |
| `count_trailing.py` | How many buyers trailed the Nifty, and the sign test |
| `verify_inputs.py`, `fix_close_dates.py` | Checks on my prices and dates, and the date corrections |
| `pdf_grep.py` | Searches the PDFs in `rag_documents` |

**Other phases**

| File | What it does |
|---|---|
| `post_close_tracker.py`, `post_close_tracker_compset.py` | Buyer's share price against the Nifty for 24 months after closing |
| `post_close_dates.csv`, `post_close_dates_compset.csv` | The close dates they use |
| `acquirer_pre_deal_eps.py` | An early attempt at pre-deal EPS that came back with missing data, so I sourced EPS by hand |
| `rag_pipeline.py` | Reads the PDFs and builds a search index |
| `claim_extraction.py` | Pulls out management claims with a free language model and checks every quote word for word |
| `promoter_overlay.py`, `promoter_shareholding.csv` | Promoter shareholding around each deal |
| `synergy_realization.py`, `synergy_manual_rows.py` | Synergy checks and the Sun Pharma promise timeline |
| `manual_overrides.csv` | Numbers I fixed by hand |

## What to be careful about

- Most financial data comes from yfinance, which was wrong in places. I caught two by hand (a beta and Ambuja's debt). Anything I didn't cross-check should be treated with caution.
- Four of the targets are delisted (Ranbaxy, HDFC Ltd, INOX Leisure, Mindtree), so their pre-announcement prices are worked out from reported percentage moves and not checked directly.
- The reverse DCF depends on assumptions I chose: discount rates, target margins, a five-year horizon, and the 5% long-run growth rate. LTI-Mindtree's answer moves from 31% to 23% just by changing the discount rate.
- Adani's net cash at the deal date is implied from Holcim's published enterprise value, not read from a balance sheet. INOX's pre-Covid margin (about 12%) is worked out from reported figures.
- INOX's and HDFC's FY22 results were published *after* their deals were announced, so they aren't strictly what an investor would have known on the day.
- After a stock-swap merger, the target stops reporting on its own. I used the combined company as a stand-in for later growth, which isn't a like-for-like comparison.
- Sun Pharma's and PVR INOX's delivered synergies are the companies' own claims and can't be checked independently.
- Claim extraction uses a free language model. Each quote is checked against the source text, but the confidence label measures how specific a claim is, not how good the source is.
- The post-close results aren't adjusted for risk and are sensitive to the start date.

Everything else, including mistakes I made and fixed, is in [methodology_notes.md](methodology_notes.md).