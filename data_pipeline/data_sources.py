
"""
NSEDealTracker — Centralised Data Source Manager

Purpose:
    Retrieve financial data from:
        1. Yahoo Finance
        2. Screener.in
        3. Manual overrides

Features:
    - Source attribution
    - Retrieval timestamps
    - Error logging
    - Input validation
    - Manual override priority option
    - No silent conversion of missing data to zero
    - Historical-date safety warnings

IMPORTANT:
    Current Yahoo Finance and Screener data must NOT be used
    as historical transaction-date financial data.

    Historical financial inputs must be verified against
    dated company filings, annual reports and exchange disclosures.
"""

from pathlib import Path
from datetime import datetime, timezone
import logging
import math

import pandas as pd


# ============================================================
# 1. PROJECT PATHS
# ============================================================

HERE = Path(__file__).resolve().parent

PROJECT_ROOT = (
    HERE.parent
    if HERE.name.lower() == "data_pipeline"
    else HERE
)

OVERRIDES_PATH = PROJECT_ROOT / "manual_overrides.csv"

LOG_DIR = PROJECT_ROOT / "logs"

LOG_FILE = LOG_DIR / "data_sources.log"


# ============================================================
# 2. LOGGING
# ============================================================

LOG_DIR.mkdir(
    parents=True,
    exist_ok=True
)

logging.basicConfig(
    filename=str(LOG_FILE),
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    encoding="utf-8",
)

logger = logging.getLogger("NSEDealTracker.DataSources")


# ============================================================
# 3. OPTIONAL DEPENDENCIES
# ============================================================

try:
    import yfinance as yf
except ImportError:
    yf = None

try:
    import requests
except ImportError:
    requests = None

try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None


# ============================================================
# 4. SOURCE CONFIGURATION
# ============================================================

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 Chrome/120.0 Safari/537.36"
    )
}

REQUEST_TIMEOUT = 15

FIELD_MAP_YF_TO_SCREENER = {
    "marketCap": "Market Cap",
    "currentPrice": "Current Price",
    "trailingPE": "Stock P/E",
    "bookValue": "Book Value",
    "priceToBook": "Price to book value",
    "returnOnEquity": "ROE",
    "dividendYield": "Dividend Yield",
    "ebitda": "EBITDA",
}


# ============================================================
# 5. METADATA HELPERS
# ============================================================

def retrieval_timestamp():

    return datetime.now(
        timezone.utc
    ).isoformat()


def is_valid_value(value):

    if value is None:
        return False

    if isinstance(value, str):
        return bool(value.strip())

    try:
        if pd.isna(value):
            return False
    except (TypeError, ValueError):
        return False

    if isinstance(value, (int, float)):
        if not math.isfinite(float(value)):
            return False

    return True


def normalise_value(value):

    if not is_valid_value(value):
        return None

    if isinstance(value, str):
        cleaned = value.strip().replace(",", "")

        try:
            return float(cleaned)
        except ValueError:
            return value.strip()

    return value


# ============================================================
# 6. YAHOO FINANCE
# ============================================================

def get_from_yfinance(ticker, field):
    """
    Retrieve a field from Yahoo Finance.

    WARNING:
        Most info fields represent current or latest available
        information, not historical transaction-date information.
    """

    if yf is None:
        logger.warning(
            "yfinance unavailable. Ticker=%s Field=%s",
            ticker,
            field,
        )
        return None

    try:

        stock = yf.Ticker(ticker)

        info = stock.info

        value = info.get(field)

        value = normalise_value(value)

        if value is None:

            logger.info(
                "Yahoo Finance returned no value. "
                "Ticker=%s Field=%s",
                ticker,
                field,
            )

            return None

        logger.info(
            "Yahoo Finance success. Ticker=%s Field=%s",
            ticker,
            field,
        )

        return value

    except Exception as exc:

        logger.exception(
            "Yahoo Finance failed. Ticker=%s Field=%s Error=%s",
            ticker,
            field,
            exc,
        )

        return None


# ============================================================
# 7. SCREENER.IN
# ============================================================

def get_from_screener(ticker_symbol, yf_field):
    """
    Retrieve supported fields from Screener.in.

    This is a fallback source, not a substitute for
    historical company filings.
    """

    if requests is None or BeautifulSoup is None:
        logger.warning(
            "requests or BeautifulSoup is unavailable."
        )
        return None

    screener_symbol = (
        str(ticker_symbol)
        .replace(".NS", "")
        .replace(".BO", "")
        .strip()
    )

    screener_field = FIELD_MAP_YF_TO_SCREENER.get(
        yf_field
    )

    if not screener_field:
        return None

    url = (
        f"https://www.screener.in/company/"
        f"{screener_symbol}/consolidated/"
    )

    try:

        response = requests.get(
            url,
            headers=HEADERS,
            timeout=REQUEST_TIMEOUT,
        )

        response.raise_for_status()

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        ratios = soup.find(
            "ul",
            id="top-ratios"
        )

        if ratios is None:
            return None

        for li in ratios.find_all("li"):

            name = li.find(
                "span",
                class_="name"
            )

            number = li.find(
                "span",
                class_="number"
            )

            if name is None or number is None:
                continue

            if (
                screener_field.lower()
                in name.get_text(" ", strip=True).lower()
            ):

                value = number.get_text(
                    " ",
                    strip=True
                )

                value = normalise_value(value)

                logger.info(
                    "Screener success. Symbol=%s Field=%s",
                    screener_symbol,
                    yf_field,
                )

                return value

        return None

    except Exception as exc:

        logger.exception(
            "Screener request failed. Symbol=%s Field=%s Error=%s",
            screener_symbol,
            yf_field,
            exc,
        )

        return None


# ============================================================
# 8. MANUAL OVERRIDES
# ============================================================

def get_from_manual_overrides(ticker, field):
    """
    Retrieve manually researched values.

    Expected CSV columns:
        ticker, field, value, source, date_added
    """

    if not OVERRIDES_PATH.exists():
        return None

    try:

        df = pd.read_csv(
            OVERRIDES_PATH
        )

        required = {
            "ticker",
            "field",
            "value",
        }

        if not required.issubset(df.columns):

            logger.error(
                "manual_overrides.csv has an invalid schema."
            )

            return None

        matches = df[
            (
                df["ticker"].astype(str).str.strip()
                == str(ticker).strip()
            )
            &
            (
                df["field"].astype(str).str.strip()
                == str(field).strip()
            )
        ]

        if matches.empty:
            return None

        # Most recent row is selected when date_added exists.
        if "date_added" in matches.columns:

            matches = matches.sort_values(
                "date_added",
                ascending=False,
                na_position="last",
            )

        value = normalise_value(
            matches.iloc[0]["value"]
        )

        if value is not None:

            logger.info(
                "Manual override used. Ticker=%s Field=%s",
                ticker,
                field,
            )

        return value

    except Exception as exc:

        logger.exception(
            "Manual override lookup failed. "
            "Ticker=%s Field=%s Error=%s",
            ticker,
            field,
            exc,
        )

        return None


# ============================================================
# 9. DETAILED SOURCE RETRIEVAL
# ============================================================

def fetch_with_metadata(
    ticker,
    field,
    manual_first=False,
):
    """
    Fetch a financial field and return its provenance.

    Default order:
        Yahoo Finance
        Screener.in
        Manual override

    If manual_first=True:
        Manual override
        Yahoo Finance
        Screener.in

    Returns a dictionary containing:
        value
        source
        ticker
        field
        retrieved_at
        status
        is_historical
    """

    result = {
        "ticker": ticker,
        "field": field,
        "value": None,
        "source": None,
        "retrieved_at": retrieval_timestamp(),
        "status": "NOT FOUND",
        "is_historical": False,
        "error": None,
    }

    providers = []

    if manual_first:

        providers = [
            (
                "manual_override",
                lambda: get_from_manual_overrides(
                    ticker,
                    field
                ),
            ),
            (
                "yfinance",
                lambda: get_from_yfinance(
                    ticker,
                    field
                ),
            ),
            (
                "screener.in",
                lambda: get_from_screener(
                    ticker,
                    field
                ),
            ),
        ]

    else:

        providers = [
            (
                "yfinance",
                lambda: get_from_yfinance(
                    ticker,
                    field
                ),
            ),
            (
                "screener.in",
                lambda: get_from_screener(
                    ticker,
                    field
                ),
            ),
            (
                "manual_override",
                lambda: get_from_manual_overrides(
                    ticker,
                    field
                ),
            ),
        ]

    for source, provider in providers:

        try:

            value = provider()

            if is_valid_value(value):

                result["value"] = value

                result["source"] = source

                result["status"] = "FOUND"

                # Current market-data providers do not establish
                # historical transaction-date validity.
                result["is_historical"] = False

                return result

        except Exception as exc:

            logger.exception(
                "Provider error. Source=%s Ticker=%s Field=%s",
                source,
                ticker,
                field,
            )

            result["error"] = str(exc)

    return result


# ============================================================
# 10. BACKWARD-COMPATIBLE FALLBACK FUNCTION
# ============================================================

def fetch_with_fallback(ticker, field):
    """
    Backward-compatible function.

    Existing scripts can continue using:

        value, source = fetch_with_fallback(ticker, field)
    """

    result = fetch_with_metadata(
        ticker,
        field
    )

    return (
        result["value"],
        result["source"] or "NOT FOUND",
    )


# ============================================================
# 11. HISTORICAL DATA SAFETY CHECK
# ============================================================

def validate_historical_source(
    source,
    observation_date=None,
    required_date=None,
):
    """
    Check whether a source can support a historical claim.

    Yahoo Finance and Screener.in retrieval alone do not
    establish the value as-of a historical transaction date.

    A dated filing or archived exchange disclosure should
    be used for historical transaction analysis.
    """

    if source in {
        "yfinance",
        "screener.in",
    }:

        return {
            "valid": False,
            "status": "CURRENT_DATA_ONLY",
            "message": (
                "Current data retrieval does not establish "
                "historical transaction-date validity."
            ),
        }

    if source == "manual_override":

        if (
            observation_date is None
            or required_date is None
        ):

            return {
                "valid": False,
                "status": "DATE_NOT_VERIFIED",
                "message": (
                    "Manual override requires an observation "
                    "date and target historical date."
                ),
            }

        observed = pd.to_datetime(
            observation_date,
            errors="coerce"
        )

        required = pd.to_datetime(
            required_date,
            errors="coerce"
        )

        if pd.isna(observed) or pd.isna(required):

            return {
                "valid": False,
                "status": "INVALID_DATE",
                "message": "Date format is invalid.",
            }

        if observed > required:

            return {
                "valid": False,
                "status": "LOOKAHEAD_BIAS",
                "message": (
                    "The source observation date is later "
                    "than the required historical date."
                ),
            }

        return {
            "valid": True,
            "status": "DATE_CHECK_PASSED",
            "message": (
                "Date check passed. Source document "
                "and underlying value still require verification."
            ),
        }

    return {
        "valid": False,
        "status": "UNVERIFIED_SOURCE",
        "message": "Source type is not recognised.",
    }


# ============================================================
# 12. BATCH RETRIEVAL
# ============================================================

def fetch_multiple(ticker, fields, manual_first=False):
    """
    Fetch several fields for one ticker.

    Returns a DataFrame with source metadata.
    """

    records = []

    for field in fields:

        result = fetch_with_metadata(
            ticker,
            field,
            manual_first=manual_first,
        )

        records.append(result)

    return pd.DataFrame(records)


# ============================================================
# 13. COMMAND-LINE TEST
# ============================================================

def main():

    print("=" * 75)
    print("NSEDealTracker — DATA SOURCE TEST")
    print("=" * 75)

    ticker = "HDFCBANK.NS"

    fields = [
        "marketCap",
        "currentPrice",
        "trailingPE",
        "bookValue",
        "ebitda",
    ]

    report = fetch_multiple(
        ticker,
        fields,
    )

    print(
        report[
            [
                "ticker",
                "field",
                "value",
                "source",
                "status",
                "is_historical",
            ]
        ].to_string(index=False)
    )

    print("\nHistorical-data warning:")
    print(
        "Current market-data retrieval is not proof "
        "of historical transaction-date values."
    )

    print("\nLog file:", LOG_FILE)

    print("=" * 75)


if __name__ == "__main__":
    main()
