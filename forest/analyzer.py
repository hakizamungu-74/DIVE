"""
DIVE - Forest NDVI Dataset Analyzer

Analyzes two supplied NDVI datasets. NDVI alone does not prove
deforestation or forest recovery.
"""

import uuid
from datetime import datetime, timezone

import numpy as np

from core.database import database_connection
from satellite.analyzer import calculate_ndvi


CHANGE_THRESHOLD = 0.01
LIMITATION = (
    "NDVI alone does not prove deforestation or forest recovery."
)


class ForestValidationError(ValueError):
    """Raised when forest analysis input is invalid."""


class ForestAnalysisNotFoundError(LookupError):
    """Raised when a forest analysis does not exist."""


def _utc_timestamp():
    return datetime.now(timezone.utc).isoformat()


def _validate_ndvi_array(values, field_name):
    try:
        array = np.asarray(values, dtype=float)
    except (TypeError, ValueError) as error:
        raise ForestValidationError(
            f"{field_name} must contain numeric values."
        ) from error

    if array.ndim != 2 or array.size == 0:
        raise ForestValidationError(
            f"{field_name} must be a non-empty two-dimensional dataset."
        )

    if not np.all(np.isfinite(array)):
        raise ForestValidationError(
            f"{field_name} contains non-finite values."
        )

    if np.any(array < -1) or np.any(array > 1):
        raise ForestValidationError(
            f"{field_name} values must be between -1 and 1."
        )

    return array


def _analysis_from_row(row):
    return {
        "analysis_id": row["analysis_id"],
        "location": row["location"],
        "previous_mean_ndvi": row["previous_mean_ndvi"],
        "current_mean_ndvi": row["current_mean_ndvi"],
        "mean_change": row["mean_change"],
        "valid_pixel_count": row["valid_pixel_count"],
        "positive_change_pixels": row["positive_change_pixels"],
        "negative_change_pixels": row["negative_change_pixels"],
        "unchanged_pixels": row["unchanged_pixels"],
        "trend": row["trend"],
        "limitation": row["limitation"],
        "created_at": row["created_at"]
    }


def analyze_ndvi_datasets(
    previous_ndvi,
    current_ndvi,
    location="",
    db_path=None
):
    """Compare two supplied NDVI datasets and store a summary."""

    previous = _validate_ndvi_array(previous_ndvi, "Previous NDVI")
    current = _validate_ndvi_array(current_ndvi, "Current NDVI")

    if previous.shape != current.shape:
        raise ForestValidationError(
            "Previous and current NDVI datasets must have the same shape."
        )

    if not isinstance(location, str):
        raise ForestValidationError("Location must be a string.")

    change = current - previous
    previous_mean = float(np.mean(previous))
    current_mean = float(np.mean(current))
    mean_change = float(np.mean(change))

    positive_count = int(np.count_nonzero(change > CHANGE_THRESHOLD))
    negative_count = int(np.count_nonzero(change < -CHANGE_THRESHOLD))
    unchanged_count = int(
        np.count_nonzero(np.abs(change) <= CHANGE_THRESHOLD)
    )

    if mean_change > CHANGE_THRESHOLD:
        trend = "vegetation_index_increase"
    elif mean_change < -CHANGE_THRESHOLD:
        trend = "vegetation_index_decrease"
    else:
        trend = "no_substantial_change"

    analysis_id = str(uuid.uuid4())
    created_at = _utc_timestamp()

    with database_connection(db_path) as connection:
        connection.execute(
            """
            INSERT INTO forest_analyses (
                analysis_id,
                location,
                previous_mean_ndvi,
                current_mean_ndvi,
                mean_change,
                valid_pixel_count,
                positive_change_pixels,
                negative_change_pixels,
                unchanged_pixels,
                trend,
                limitation,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                analysis_id,
                location,
                previous_mean,
                current_mean,
                mean_change,
                int(previous.size),
                positive_count,
                negative_count,
                unchanged_count,
                trend,
                LIMITATION,
                created_at
            )
        )

        row = connection.execute(
            """
            SELECT * FROM forest_analyses
            WHERE analysis_id = ?
            """,
            (analysis_id,)
        ).fetchone()

    return _analysis_from_row(row)


def analyze_band_datasets(
    previous_nir,
    previous_red,
    current_nir,
    current_red,
    location="",
    db_path=None
):
    """Reuse the existing NDVI calculator for supplied band datasets."""

    previous_ndvi = calculate_ndvi(previous_nir, previous_red)
    current_ndvi = calculate_ndvi(current_nir, current_red)

    return analyze_ndvi_datasets(
        previous_ndvi,
        current_ndvi,
        location=location,
        db_path=db_path
    )


def get_forest_analysis(analysis_id, db_path=None):
    """Retrieve a stored forest analysis."""

    if not isinstance(analysis_id, str) or not analysis_id.strip():
        raise ForestValidationError(
            "Analysis ID must be a non-empty string."
        )

    with database_connection(db_path) as connection:
        row = connection.execute(
            """
            SELECT * FROM forest_analyses
            WHERE analysis_id = ?
            """,
            (analysis_id,)
        ).fetchone()

    if row is None:
        raise ForestAnalysisNotFoundError(
            f"Forest analysis not found: {analysis_id}"
        )

    return _analysis_from_row(row)
