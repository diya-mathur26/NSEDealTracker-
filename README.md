# NSEDealTracker

**Did the price hold up, and did the promises? Six large Indian M&A transactions, 2014-2023.**

The study tests each deal two ways. *Price*: a reverse DCF solves for the revenue growth the price required, at a stated margin and discount rate, and compares it with the target's own record. *Delivery*: a promise ledger records each management commitment with its deadline, outcome and evidence. A further 14 transactions receive multiples and a 24-month share-price check.

## Findings

1. **In three of the four deals where a reverse DCF could be run, the price required more growth than the target had delivered under every assumption tested; the fourth depends on the margin assumed.** LTI / Mindtree needed 31% against 14.5%, Zomato / Blinkit 66% against 18%, and PVR / INOX 52-81% against 13%, and in each case the requirement exceeded the prior record in all 25 combinations of WACC (±2 points) and target margin. Sun Pharma / Ranbaxy needed 11% against 7.4% at an 18% margin, but only 5.3% at 22%, so its price was a bet on a margin recovery, not on growth beyond the record (16 of 25 combinations above the record).
2. **Disclosure, not performance, is the binding constraint on testing delivery.** Ten promises were logged. Three were timing commitments, all met. Two carried no figure. Three could be tested against outside numbers: two missed (Blinkit break-even about six months late; LTI / Mindtree margin promise not delivered) and one roughly neutral (HDFC EPS accretion). Two rest on company-reported progress (Sun Pharma two-thirds of US$300m; PVR INOX 80-90% of Rs 225 cr) and cannot be verified.
3. **Stock-swap premiums were small** (-0.6% to +3.2% for Sun Pharma, LTI / Mindtree and HDFC). PVR / INOX (+16.7%) is the exception, and the synergies the company reported would cover that premium between about once and about twice, depending on the multiple applied (1.0x at 5x EBITDA to 2.4x at 11x), if they are real.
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