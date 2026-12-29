from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
terms = pd.read_csv(ROOT / "data_pipeline" / "deal_terms.csv").set_index("deal")
calc = pd.read_csv(ROOT / "cache" / "deal_terms_calculated.csv").set_index("deal")
dates = pd.read_csv(ROOT / "data_pipeline" / "post_close_dates.csv").set_index("deal")
promises = pd.read_csv(ROOT / "cache" / "promise_table.csv")


def close(a, b, tol):
    return abs(float(a) - b) <= tol


def test_six_flagship_deals_present():
    assert len(terms) == 6, f"expected 6 deals, found {len(terms)}"


def test_every_deal_has_sources():
    assert terms["sources"].notna().all(), "a deal has no source recorded"


def test_close_after_announcement():
    for deal, r in terms.iterrows():
        assert pd.to_datetime(r["close_date"]) > pd.to_datetime(r["announce_date"]), deal


def test_close_dates_agree_across_files():
    for deal in terms.index:
        a = pd.to_datetime(terms.loc[deal, "close_date"])
        b = pd.to_datetime(dates.loc[deal, "close_date"])
        assert a == b, f"{deal}: deal_terms {a.date()} vs post_close_dates {b.date()}"


def test_sun_pharma_terms():
    r = calc.loc["Sun Pharma-Ranbaxy"]
    assert close(r["calc_price_paid"], 457.5, 0.5)
    assert close(r["calc_equity_cr"], 19389, 10)
    assert close(r["calc_premium_pct"], -0.4, 0.1)


def test_other_premiums():
    assert close(calc.loc["PVR-INOX", "calc_premium_pct"], 16.7, 0.1)
    assert close(calc.loc["LTI-Mindtree", "calc_premium_pct"], -0.6, 0.1)
    assert close(calc.loc["HDFC-HDFC Bank", "calc_premium_pct"], 3.2, 0.1)
    assert close(calc.loc["Adani-Ambuja/ACC", "calc_premium_pct"], 7.3, 0.1)


def test_promise_table_complete():
    assert len(promises) == 10, f"expected 10 promises, found {len(promises)}"
    timing = promises[promises["kind"] == "timing"]
    assert (timing["status"] == "met").all(), "a timing promise is not marked met"


if __name__ == "__main__":
    tests = [f for name, f in sorted(globals().items()) if name.startswith("test_")]
    failed = 0
    for t in tests:
        try:
            t()
            print("PASS", t.__name__)
        except AssertionError as e:
            failed += 1
            print("FAIL", t.__name__, "-", e)
    print(f"\n{len(tests) - failed} passed, {failed} failed")
    raise SystemExit(1 if failed else 0)