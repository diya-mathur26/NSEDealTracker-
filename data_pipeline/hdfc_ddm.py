import yfinance as yf
import pandas as pd

TICKER = "HDFCBANK.NS"
COST_OF_EQUITY = 0.1330  # from final_wacc.csv - HDFC Bank's CAPM cost of equity

ticker_obj = yf.Ticker(TICKER)
info = ticker_obj.info

# Pull dividend history for reference/reporting (not used for g anymore -
# multi-decade dividend history proved too noisy for a single-stage perpetuity
# formula, even after excluding COVID-distorted years - see chat reasoning)
dividends = ticker_obj.dividends
annual_dividends = dividends.resample("YE").sum()
annual_dividends = annual_dividends[annual_dividends > 0]
latest_dividend = annual_dividends.iloc[-1]

print("Annual dividends (last 5 years, for reference only):")
print(annual_dividends.tail(5))

# STANDARD METHOD for mature-company DDM: sustainable growth rate from
# fundamentals, not extrapolated historical dividend growth
roe = info.get("returnOnEquity")
payout_ratio = info.get("payoutRatio")

print(f"\nReturn on Equity (ROE): {roe:.2%}" if roe else f"\nROE: {roe}")
print(f"Payout Ratio: {payout_ratio:.2%}" if payout_ratio else f"Payout Ratio: {payout_ratio}")

if roe and payout_ratio is not None:
    retention_ratio = 1 - payout_ratio
    g_sustainable = roe * retention_ratio
    print(f"Retention Ratio: {retention_ratio:.2%}")
    print(f"Sustainable Growth Rate (g = ROE x Retention): {g_sustainable:.2%}")
else:
    g_sustainable = None
    print("Could not compute - missing ROE or payout ratio from yfinance")

current_price = info.get("currentPrice")

# Cap conservatively below Cost of Equity regardless, as a safety check
# Only cap if g would actually threaten formula stability (within 2pp of Cost of Equity)
if g_sustainable and (COST_OF_EQUITY - g_sustainable) > 0.02:
    g = g_sustainable
else:
    g = COST_OF_EQUITY - 0.02 if g_sustainable else None
    print("  NOTE: growth rate capped - spread to Cost of Equity was too thin for formula stability")

if g:
    d1 = latest_dividend * (1 + g)
    intrinsic_value = d1 / (COST_OF_EQUITY - g)
    upside = (intrinsic_value - current_price) / current_price

    print(f"\nUsed growth rate (g): {g:.2%}")
    print(f"Latest annual dividend: {latest_dividend:.2f}")
    print(f"D1 (next year's expected dividend): {d1:.2f}")
    print(f"Intrinsic Value per Share (DDM): {intrinsic_value:.2f}")
    print(f"Current Market Price: {current_price}")
    print(f"Implied Upside/(Downside): {upside:.1%}")

    result = pd.DataFrame([{
        "deal": "HDFC-HDFC Bank",
        "ticker": TICKER,
        "cost_of_equity": COST_OF_EQUITY,
        "roe": roe,
        "payout_ratio": payout_ratio,
        "dividend_growth_rate": g,
        "latest_annual_dividend": latest_dividend,
        "d1": d1,
        "intrinsic_value_ddm": intrinsic_value,
        "current_market_price": current_price,
        "upside_downside_pct": upside,
    }])
    result.to_csv("../cache/hdfc_ddm_valuation.csv", index=False)
    print("\nSaved to cache/hdfc_ddm_valuation.csv")
else:
    print("\nCould not compute intrinsic value - missing required inputs")