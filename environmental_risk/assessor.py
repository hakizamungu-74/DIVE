"""
DIVE - Preliminary Environmental Risk Assessor

Uses transparent weighted rules and supplied indicators.
Results are preliminary assessments, not verified forecasts.
"""

import json
import math
import uuid
from datetime import date, datetime, timezone

from core.database import database_connection


HAZARD_RULES = {
    "wildfire": [
        {
            "indicator": "temperature_c",
            "weight": 0.40,
            "threshold": 30,
            "direction": "above",
            "minimum": -50,
            "maximum": 60,
            "unit": "degrees C"
        },
        {
            "indicator": "dryness_index",
            "weight": 0.35,
            "threshold": 0.60,
            "direction": "above",
            "minimum": 0,
            "maximum": 1,
            "unit": "index"
        },
        {
            "indicator": "wind_speed_kph",
            "weight": 0.25,
            "threshold": 25,
            "direction": "above",
            "minimum": 0,
            "maximum": 300,
            "unit": "kph"
        }
    ],
    "drought": [
        {
            "indicator": "precipitation_deficit_percent",
            "weight": 0.40,
            "threshold": 40,
            "direction": "above",
            "minimum": 0,
            "maximum": 100,
            "unit": "percent"
        },
        {
            "indicator": "soil_moisture_percent",
            "weight": 0.35,
            "threshold": 20,
            "direction": "below",
            "minimum": 0,
            "maximum": 100,
            "unit": "percent"
        },
        {
            "indicator": "days_without_rain",
            "weight": 0.25,
            "threshold": 21,
            "direction": "above",
            "minimum": 0,
            "maximum": 365,
            "unit": "days"
        }
    ],
    "flood": [
        {
            "indicator": "rainfall_mm",
            "weight": 0.40,
            "threshold": 100,
            "direction": "above",
            "minimum": 0,
            "maximum": 1000,
            "unit": "mm"
        },
        {
            "indicator": "river_level_m",
            "weight": 0.35,
            "threshold": 3,
            "direction": "above",
            "minimum": 0,
            "maximum": 100,
            "unit": "m"
        },
        {
            "indicator": "soil_saturation_percent",
            "weight": 0.25,
            "threshold": 80,
            "direction": "above",
            "minimum": 0,
            "maximum": 100,
            "unit": "percent"
        }
    ],
    "land_degradation": [
        {
            "indicator": "vegetation_loss_percent",
            "weight": 0.40,
            "threshold": 25,
            "direction": "above",
            "minimum": 0,
            "maximum": 100,
            "unit": "percent"
        },
        {
            "indicator": "soil_eroded_percent",
            "weight": 0.35,
            "threshold": 15,
            "direction": "above",
            "minimum": 0,
            "maximum": 100,
            "unit": "percent"
        },
        {
            "indicator": "land_use_pressure_index",
            "weight": 0.25,
            "threshold": 0.70,
            "direction": "above",
            "minimum": 0,
            "maximum": 1,
            "unit": "index"
        }
    ]
}

PRELIMINARY_DISCLAIMER = (
    "Preliminary assessment from supplied indicators only. "
    "Not a verified forecast or emergency warning."
)


class EnvironmentalRiskValidationError(ValueError):
    """Raised when environmental risk input is invalid."""


class EnvironmentalRiskNotFoundError(LookupError):
    """Raised when an environmental risk assessment does not exist."""


def _utc_timestamp():
    return datetime.now(timezone.utc).isoformat()


def _parse_date(value):
    if value is None:
        return date.today().isoformat()

    if isinstance(value, date):
        return value.isoformat()

    if not isinstance(value, str):
        raise EnvironmentalRiskValidationError(
            "Assessment date must be an ISO date string."
        )

    try:
        return date.fromisoformat(value).isoformat()
    except ValueError as error:
        raise EnvironmentalRiskValidationError(
            "Assessment date must be a valid ISO date."
        ) from error


def _normalised_contribution(value, rule):
    if rule["direction"] == "above":
        normalized = value / rule["threshold"]
    else:
        normalized = (
            rule["threshold"] - value
        ) / rule["threshold"]

    return min(1.0, max(0.0, normalized))


def _assessment_from_row(row):
    return {
        "assessment_id": row["assessment_id"],
        "hazard_type": row["hazard_type"],
        "location": row["location"],
        "assessment_date": row["assessment_date"],
        "risk_score": row["risk_score"],
        "risk_level": row["risk_level"],
        "indicators": json.loads(row["indicators_json"]),
        "rules": json.loads(row["rules_json"]),
        "summary": row["summary"],
        "disclaimer": row["disclaimer"],
        "created_at": row["created_at"]
    }


def assess_environmental_risk(
    hazard_type,
    indicators,
    location="",
    assessment_date=None,
    db_path=None
):
    """Assess one supported hazard using transparent supplied rules."""

    if hazard_type not in HAZARD_RULES:
        raise EnvironmentalRiskValidationError(
            "Hazard type must be wildfire, drought, flood, "
            "or land_degradation."
        )

    if not isinstance(indicators, dict):
        raise EnvironmentalRiskValidationError(
            "Indicators must be a dictionary."
        )

    if not isinstance(location, str):
        raise EnvironmentalRiskValidationError(
            "Location must be a string."
        )

    rules = HAZARD_RULES[hazard_type]
    evaluations = []
    score = 0.0

    for rule in rules:
        indicator_name = rule["indicator"]

        if indicator_name not in indicators:
            raise EnvironmentalRiskValidationError(
                f"Missing required indicator: {indicator_name}"
            )

        value = indicators[indicator_name]

        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise EnvironmentalRiskValidationError(
                f"{indicator_name} must be a number."
            )

        if not math.isfinite(float(value)):
            raise EnvironmentalRiskValidationError(
                f"{indicator_name} must be finite."
            )

        if value < rule["minimum"] or value > rule["maximum"]:
            raise EnvironmentalRiskValidationError(
                f"{indicator_name} must be between "
                f"{rule['minimum']} and {rule['maximum']}."
            )

        normalized = _normalised_contribution(float(value), rule)
        contribution = normalized * rule["weight"]
        score += contribution

        evaluations.append({
            "indicator": indicator_name,
            "observed_value": float(value),
            "threshold": rule["threshold"],
            "direction": rule["direction"],
            "weight": rule["weight"],
            "normalized_contribution": round(normalized, 4),
            "weighted_contribution": round(contribution, 4),
            "unit": rule["unit"]
        })

    risk_score = round(score * 100, 2)

    if risk_score < 30:
        risk_level = "low"
    elif risk_score < 60:
        risk_level = "moderate"
    else:
        risk_level = "high"

    assessment_date = _parse_date(assessment_date)
    assessment_id = str(uuid.uuid4())
    created_at = _utc_timestamp()
    summary = (
        f"Preliminary {hazard_type.replace('_', ' ')} risk is "
        f"{risk_level} with a rule-based score of {risk_score}."
    )

    indicators_json = json.dumps(
        indicators,
        sort_keys=True
    )
    rules_json = json.dumps(
        {
            "hazard_type": hazard_type,
            "evaluations": evaluations,
            "score_scale": "0-100",
            "levels": {
                "low": "0 to under 30",
                "moderate": "30 to under 60",
                "high": "60 to 100"
            }
        },
        sort_keys=True
    )

    with database_connection(db_path) as connection:
        connection.execute(
            """
            INSERT INTO environmental_risk_assessments (
                assessment_id,
                hazard_type,
                location,
                assessment_date,
                risk_score,
                risk_level,
                indicators_json,
                rules_json,
                summary,
                disclaimer,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                assessment_id,
                hazard_type,
                location,
                assessment_date,
                risk_score,
                risk_level,
                indicators_json,
                rules_json,
                summary,
                PRELIMINARY_DISCLAIMER,
                created_at
            )
        )

        row = connection.execute(
            """
            SELECT * FROM environmental_risk_assessments
            WHERE assessment_id = ?
            """,
            (assessment_id,)
        ).fetchone()

    return _assessment_from_row(row)


def get_environmental_risk_assessment(assessment_id, db_path=None):
    """Retrieve a stored environmental risk assessment."""

    if not isinstance(assessment_id, str) or not assessment_id.strip():
        raise EnvironmentalRiskValidationError(
            "Assessment ID must be a non-empty string."
        )

    with database_connection(db_path) as connection:
        row = connection.execute(
            """
            SELECT * FROM environmental_risk_assessments
            WHERE assessment_id = ?
            """,
            (assessment_id,)
        ).fetchone()

    if row is None:
        raise EnvironmentalRiskNotFoundError(
            f"Environmental risk assessment not found: {assessment_id}"
        )

    return _assessment_from_row(row)
