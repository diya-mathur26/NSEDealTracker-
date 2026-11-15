# NSEDealTracker

**Did the price hold up, and did the promises? Six large Indian M&A transactions, 2014-2023.**

The study tests each deal two ways. *Price*: a reverse DCF solves for the revenue growth the price required, at a stated margin and discount rate, and compares it with the target's own record. *Delivery*: a promise ledger records each management commitment with its deadline, outcome and evidence. A further 14 transactions receive multiples and a 24-month share-price check.

## Findings

1. **In all four deals where a reverse DCF could be run, the price required faster growth than the target had delivered.** Sun Pharma / Ranbaxy 11% against 7.4%; LTI / Mindtree 31% against 14.5% (17-34% across WACCs of 10.5-13.8% and margins of 17-21%); Zomato / Blinkit 66% against 18%; PVR / INOX 52-81% against 13%.
2. **Disclosure, not performance, is the binding constraint on testing delivery.** Ten promises were logged. Three were timing commitments, all met. Two carried no figure. Three could be tested against outside numbers: two missed (Blinkit break-even about six months late; LTI / Mindtree margin promise not delivered) and one roughly neutral (HDFC EPS accretion). Two rest on company-reported progress (Sun Pharma two-thirds of US$300m; PVR INOX 80-90% of Rs 225 cr) and cannot be verified.
3. **Stock-swap premiums were small** (-0.6% to +3.2% for Sun Pharma, LTI / Mindtree and HDFC). PVR / INOX (+16.7%) is the exception, and reported synergies would cover that premium about twice if real.
4. **Accretion needs a same-year baseline.** HDFC / HDFC Bank is -3% to +1% on a like-for-like FY23 basis. The +16.8% from an FY22 baseline is HDFC Bank's own growth.
5. **13 of 18 acquirers trailed the Nifty 50 at 24 months** (5 of 6 flagship). Descriptive only: sign test p of about 0.10, overlapping deals, no risk adjustment.

![Growth required vs prior record](exhibits/implied_vs_prior_growth.png)
![Promise outcomes](exhibits/promise_outcomes.png)

| Deal | Structure | Premium to last close | Price required vs prior record | Delivery |
|---|---|---|---|---|
| LTI / Mindtree | All-stock, intra-group | -0.6% | 31% vs 14.5% | +200 bps margin promise not delivered |
| PVR / INOX | All-stock | +16.7% | 52-81% vs 13% | Synergy 80-90% (company-reported) |
| Zomato / Blinkit | All-stock, private target | n/a | 66% vs 18% | Break-even about 6 months late |
| Sun Pharma / Ranbaxy | All-stock | -0.4% | 11% vs 7.4%, margin 3% to 18% | US$300m synergy unverifiable |
| HDFC / HDFC Bank | All-stock | +3.2% | 4.0x book vs buyer's 3.6-3.7x | Timing met; EPS neutral |
| Adani / Ambuja & ACC | Cash | +7.3% | About 14x EBITDA vs UltraTech 15.4x | Timing met; no synergy figure |

## Where to read next

- [WRITEUP.md](WRITEUP.md): the argument, in about five minutes.
- [verdicts.md](verdicts.md): deal-by-deal assessment with terms, price, delivery and confidence.
- [methodology_notes.md](methodology_notes.md): data, assumptions, biases and the revision log.
- [FILE_GUIDE.md](FILE_GUIDE.md): what each script and file does.

## Reproduce

```
py -m pip install -r requirements.txt
.\run_all.ps1 -Phase7Only
```

This rebuilds every output the verdicts use and runs seven integrity checks (under a minute). `.\run_all.ps1` without the flag also refreshes the live-price data behind the older supporting analysis. Claim extraction needs an OpenRouter key in `data_pipeline/api_key.txt` (gitignored).

## Read with care

Six deals; the selection is large, well-covered, completed transactions. Reverse-DCF outputs depend on assumed margins and discount rates. Several synergy figures are company-reported. Four targets are delisted, so their pre-announcement prices are derived. Full discussion in the methodology.