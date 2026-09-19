# NSEDealTracker

India M&A Deal Analyser — RAG Edition. 20 deals (6 flagship, 14 comp-set),
studying valuation multiples, deal premiums, promoter trading behavior, DCF
valuation, and management credibility (claimed vs. delivered synergies).

## Current Status
Phase 1 (Deal Selection & Data) - COMPLETE
Phase 2 (Valuation Multiples) - COMPLETE
Phase 3 (DCF Valuation) - IN PROGRESS (Days 9-12): WACC done, revenue
projections done, margin assumptions done. Next: full FCF build + discounting.

## Pipeline Run Order

### Phase 1 — Data & Promoter Shareholding
1. `data_pipeline/build_dataset.py` -> `cache/deals_raw_data.csv` (core 20-deal financials)
2. `data_pipeline/promoter_shareholding.csv` (manually researched, 6 flagship deals)

### Phase 2 — Valuation Multiples & Premiums
3. `data_pipeline/valuation_multiples.py` -> splits financial/non-financial, computes EV/EBITDA & P/B
4. `data_pipeline/deal_premium.py` -> `cache/deal_premium_raw.csv` (acquirer-side price reactions)
5. `data_pipeline/calculate_premiums.py` -> premium % + flags
6. `data_pipeline/target_premium.py` -> attempts target-side premium (partial success - many targets delisted)
7. `data_pipeline/flagship_premium_final.csv` -> AUTHORITATIVE premium figures, manually verified via press coverage

### Infrastructure
8. `data_pipeline/data_sources.py` -> reusable 3-tier fallback (yfinance -> screener.in -> manual_overrides.csv)

### Phase 3 — DCF / WACC (5 non-bank flagship deals; HDFC Bank excluded, see methodology_notes.md)
9. `data_pipeline/wacc_calc.py` -> DEPRECATED, see file header. Only market_cap/total_debt columns still used.
10. `data_pipeline/beta_calc.py` -> `cache/beta_computed.csv` (CORRECT Beta, via regression vs Nifty 50)
11. `data_pipeline/cost_of_debt.py` -> `cache/cost_of_debt.csv` (includes documented Ambuja debt override)
12. `data_pipeline/final_wacc.py` -> `cache/final_wacc.csv` (final WACC per flagship deal)
13. `data_pipeline/dcf_historicals.py` -> historical revenue/growth rates
14. `data_pipeline/dcf_projections.py` -> `cache/dcf_revenue_projections.csv` (5yr fade-based revenue projections)
15. `data_pipeline/dcf_margins.py` -> `cache/dcf_margins.csv` (historical EBITDA margins)

## Known Data-Quality Notes
See `data_pipeline/methodology_notes.md` for documented exclusions/overrides
(HDFC Bank DCF exclusion, Ambuja debt figure correction).