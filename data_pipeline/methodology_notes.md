# Methodology Notes

## HDFC Bank — Excluded from standard DCF/WACC

HDFC Bank is deliberately excluded from the standard FCFF DCF + WACC framework used for the other 5 flagship deals.

**Reasoning:** For a bank, "debt" in the WACC sense (bonds/loans for financing operations) is not
economically the same as deposits (the bank's core raw material, not financing). A standard
DCF assumes operating cash flow can be cleanly separated from financing cash flow — this
assumption breaks down for banks, where lending IS the operation, not a use of separately-raised capital.

**Standard equity research practice for banks:** valuation is done via a
**Dividend Discount Model (DDM)** or **Excess Return / Residual Income Model**, not FCFF DCF.

**Action:** HDFC Bank will receive DDM-style valuation treatment in Phase 3, tracked separately
from the other 5 flagship deals' standard DCF.

## Adani-Ambuja/ACC — Cost of Debt anomaly, resolved

yfinance's totalDebt field (Rs 866cr) is ~32x higher than the company's actual reported debt
(Rs 26.8cr per FY24-25 annual report; CRISIL AAA-rated, explicitly "debt-free"). Likely cause:
yfinance bundling lease liabilities or other non-core items into totalDebt.

Resolution: since real debt is negligible relative to Rs 63,811cr net worth, D/V is treated as
~0 for this deal's WACC. Cost of Equity (CAPM) alone effectively determines WACC here -
the Cost of Debt computation is not used for this company.