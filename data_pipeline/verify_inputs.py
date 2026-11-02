import re
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

try:
    import yfinance as yf
except ImportError:
    raise SystemExit("yfinance is not installed: py -m pip install yfinance")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
terms = pd.read_csv(HERE / "deal_terms.csv").set_index("deal")

# (deal, role, column in deal_terms.csv, date, tickers to try in order)
CHECKS = [
    ("Sun Pharma-Ranbaxy", "acquirer", "acquirer_price_announce", "2014-04-04", ["SUNPHARMA.NS"]),
    ("Sun Pharma-Ranbaxy", "target", "unaffected_price", "2014-04-04", ["RANBAXY.NS"]),
    ("HDFC-HDFC Bank", "acquirer", "acquirer_price_announce", "2022-04-01", ["HDFCBANK.NS"]),
    ("HDFC-HDFC Bank", "target", "unaffected_price", "2022-04-01", ["HDFC.NS"]),
    ("Zomato-Blinkit", "acquirer", "acquirer_price_announce", "2022-06-24", ["ETERNAL.NS", "ZOMATO.NS"]),
    ("PVR-INOX", "acquirer", "acquirer_price_announce", "2022-03-25", ["PVRINOX.NS", "PVR.NS"]),
    ("PVR-INOX", "target", "unaffected_price", "2022-03-25", ["INOXLEISUR.NS"]),
    ("Adani-Ambuja/ACC", "target", "unaffected_price", "2022-05-13", ["AMBUJACEM.NS"]),
    ("LTI-Mindtree", "acquirer", "acquirer_price_announce", "2022-05-06", ["LTM.NS"]),
    ("LTI-Mindtree", "target", "unaffected_price", "2022-05-06", ["MINDTREE.NS"]),
]


def close_on(ticker, date):
    """Last close on or before date, or (None, None) if there is no data."""
    d = datetime.strptime(date, "%Y-%m-%d")
    try:
        h = yf.Ticker(ticker).history(
            start=(d - timedelta(days=7)).strftime("%Y-%m-%d"),
            end=(d + timedelta(days=1)).strftime("%Y-%m-%d"),
            auto_adjust=False,
        )
    except Exception:
        return None, None
    if h is None or h.empty:
        return None, None
    idx = h.index.tz_localize(None) if h.index.tz is not None else h.index
    h = h[idx <= d]
    if h.empty:
        return None, None
    return float(h["Close"].iloc[-1]), h.index[-1].date()


# ---------- 1. Derived share prices against real history ----------
print("=== 1. Share prices in deal_terms.csv vs Yahoo history ===")
rows = []
for deal, role, col, date, tickers in CHECKS:
    mine = terms.loc[deal, col]
    got, got_date, used = None, None, ""
    for t in tickers:
        got, got_date = close_on(t, date)
        if got is not None:
            used = t
            break
    if got is None:
        verdict, diff = "no data (check BSE/NSE or press by hand)", None
    else:
        ratio = mine / got
        diff = (ratio - 1) * 100
        if abs(diff) <= 1.0:
            verdict = "OK (within 1%)"
        elif ratio >= 2 and abs(ratio - round(ratio)) < 0.03:
            verdict = f"likely split-adjusted by x{round(ratio)}; compare {mine:.1f} with {got * round(ratio):.1f}"
        else:
            verdict = "MISMATCH, check"
    rows.append(dict(deal=deal, role=role, date=date, in_file=round(mine, 2),
                     yahoo=None if got is None else round(got, 2),
                     yahoo_date=got_date, diff_pct=None if diff is None else round(diff, 1),
                     ticker=used, result=verdict))
print(pd.DataFrame(rows).to_string(index=False))

# ---------- 2. Close dates ----------
print("\n=== 2. Close dates ===")
print(terms[["announce_date", "close_date"]].to_string())
pc = HERE / "post_close_dates.csv"
if pc.exists():
    print("\npost_close_dates.csv:")
    print(pd.read_csv(pc).to_string(index=False))
else:
    print("\npost_close_dates.csv not found")

# ---------- 3. Where does Rs 1,915 crore come from? ----------
print("\n=== 3. Search for the PVR-INOX base revenue (1915) ===")
pat = re.compile(r"(?<![\d.])1,?915(?:\.\d+)?(?!\d)")
found = False
for folder in (HERE, ROOT / "cache"):
    for p in folder.rglob("*"):
        if p.is_file() and p.suffix in (".py", ".csv", ".md") and "rag_documents" not in p.parts:
            try:
                lines = p.read_text(encoding="utf-8", errors="ignore").splitlines()
            except Exception:
                continue
            for n, line in enumerate(lines, 1):
                if pat.search(line):
                    found = True
                    print(f"{p.relative_to(ROOT)}:{n}: {line.strip()[:140]}")
if not found:
    print("No match. The value may be computed (for example a sum of two companies' revenue).")
