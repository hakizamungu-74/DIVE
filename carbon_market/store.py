"""
DIVE - Carbon Market Reference Store

Stores illustrative reference prices and estimates values from supplied
eligible credit quantities. It does not provide live market quotes.
"""

import uuid
import math
from datetime import date, datetime, timezone

from core.database import database_connection


ILLUSTRATIVE_DISCLAIMER = (
    "Illustrative sample price only. Not a live market quote, "
    "financial advice, or confirmation of credit eligibility."
)


class CarbonMarketValidationError(ValueError):
    """Raised when carbon market input is invalid."""


class CarbonMarketReferenceNotFoundError(LookupError):
    """Raised when a carbon market reference does not exist."""


def _utc_timestamp():
    return datetime.now(timezone.utc).isoformat()


def _validate_text(value, field_name):
    if not isinstance(value, str) or not value.strip():
        raise CarbonMarketValidationError(
            f"{field_name} must be a non-empty string."
        )


def _validate_number(value, field_name, minimum=0):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise CarbonMarketValidationError(
            f"{field_name} must be a number."
        )

    if not math.isfinite(float(value)):
        raise CarbonMarketValidationError(
            f"{field_name} must be finite."
        )

    if value < minimum:
        raise CarbonMarketValidationError(
            f"{field_name} must be at least {minimum}."
        )


def _parse_date(value, field_name):
    if isinstance(value, date):
        return value.isoformat()

    if not isinstance(value, str):
        raise CarbonMarketValidationError(
            f"{field_name} must be an ISO date string."
        )

    try:
        return date.fromisoformat(value).isoformat()
    except ValueError as error:
        raise CarbonMarketValidationError(
            f"{field_name} must be a valid ISO date."
        ) from error


def _reference_from_row(row):
    return {
        "reference_id": row["reference_id"],
        "market": row["market"],
        "price": row["price"],
        "currency": row["currency"],
        "unit": row["unit"],
        "source": row["source"],
        "reference_date": row["reference_date"],
        "price_type": row["price_type"],
        "is_live": bool(row["is_live"]),
        "disclaimer": row["disclaimer"],
        "created_at": row["created_at"]
    }


def create_market_reference(
    market,
    price,
    currency,
    unit,
    source,
    reference_date,
    db_path=None
):
    """Create an illustrative carbon market reference record."""

    _validate_text(market, "Market")
    _validate_number(price, "Price", minimum=0)
    if price <= 0:
        raise CarbonMarketValidationError(
            "Price must be greater than 0."
        )
    _validate_text(currency, "Currency")
    _validate_text(unit, "Unit")
    _validate_text(source, "Source")
    reference_date = _parse_date(reference_date, "Reference date")

    reference_id = str(uuid.uuid4())
    created_at = _utc_timestamp()

    with database_connection(db_path) as connection:
        connection.execute(
            """
            INSERT INTO carbon_market_references (
                reference_id,
                market,
                price,
                currency,
                unit,
                source,
                reference_date,
                price_type,
                is_live,
                disclaimer,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, 'illustrative', 0, ?, ?)
            """,
            (
                reference_id,
                market,
                float(price),
                currency,
                unit,
                source,
                reference_date,
                ILLUSTRATIVE_DISCLAIMER,
                created_at
            )
        )

        row = connection.execute(
            """
            SELECT * FROM carbon_market_references
            WHERE reference_id = ?
            """,
            (reference_id,)
        ).fetchone()

    return _reference_from_row(row)


def get_market_reference(reference_id, db_path=None):
    """Retrieve a market reference by ID."""

    _validate_text(reference_id, "Reference ID")

    with database_connection(db_path) as connection:
        row = connection.execute(
            """
            SELECT * FROM carbon_market_references
            WHERE reference_id = ?
            """,
            (reference_id,)
        ).fetchone()

    if row is None:
        raise CarbonMarketReferenceNotFoundError(
            f"Carbon market reference not found: {reference_id}"
        )

    return _reference_from_row(row)


def list_market_references(db_path=None):
    """List market references ordered by reference date and market."""

    with database_connection(db_path) as connection:
        rows = connection.execute(
            """
            SELECT * FROM carbon_market_references
            ORDER BY reference_date DESC, market ASC, reference_id ASC
            """
        ).fetchall()

    return [_reference_from_row(row) for row in rows]


def estimate_valuation(
    eligible_credit_quantity,
    market_reference_id,
    db_path=None
):
    """Estimate value from a supplied eligible credit quantity."""

    _validate_number(
        eligible_credit_quantity,
        "Eligible credit quantity",
        minimum=0
    )
    if eligible_credit_quantity <= 0:
        raise CarbonMarketValidationError(
            "Eligible credit quantity must be greater than 0."
        )

    reference = get_market_reference(market_reference_id, db_path=db_path)
    estimated_value = float(eligible_credit_quantity) * reference["price"]

    return {
        "eligible_credit_quantity": float(eligible_credit_quantity),
        "market_reference_id": reference["reference_id"],
        "market": reference["market"],
        "price": reference["price"],
        "currency": reference["currency"],
        "unit": reference["unit"],
        "estimated_value": estimated_value,
        "valuation_basis": "supplied_eligible_credit_quantity",
        "price_type": "illustrative",
        "is_live": False,
        "disclaimer": (
            "This is an illustrative estimate from supplied eligible credit "
            "quantity. DIVE does not verify credit eligibility or issuance."
        )
    }
