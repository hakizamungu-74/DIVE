"""
DIVE - Biodiversity Species and Observation Store

Stores supplied species information and observations. Observation type
distinguishes recorded observations from AI predictions.
"""

import uuid
import math
from datetime import date, datetime, timezone

from core.database import database_connection


OBSERVATION_TYPES = frozenset({
    "recorded_observation",
    "ai_prediction"
})


class BiodiversityValidationError(ValueError):
    """Raised when biodiversity input is invalid."""


class BiodiversityNotFoundError(LookupError):
    """Raised when a biodiversity record does not exist."""


def _utc_timestamp():
    return datetime.now(timezone.utc).isoformat()


def _validate_text(value, field_name, allow_empty=False):
    if not isinstance(value, str):
        raise BiodiversityValidationError(
            f"{field_name} must be a string."
        )

    if not allow_empty and not value.strip():
        raise BiodiversityValidationError(
            f"{field_name} must not be empty."
        )


def _parse_date(value, field_name):
    if isinstance(value, date):
        return value.isoformat()

    if not isinstance(value, str):
        raise BiodiversityValidationError(
            f"{field_name} must be an ISO date string."
        )

    try:
        return date.fromisoformat(value).isoformat()
    except ValueError as error:
        raise BiodiversityValidationError(
            f"{field_name} must be a valid ISO date."
        ) from error


def _validate_quantity(quantity):
    if isinstance(quantity, bool) or not isinstance(quantity, (int, float)):
        raise BiodiversityValidationError(
            "Quantity must be a number."
        )

    if not math.isfinite(float(quantity)):
        raise BiodiversityValidationError(
            "Quantity must be finite."
        )

    if quantity <= 0:
        raise BiodiversityValidationError(
            "Quantity must be greater than 0."
        )


def _species_from_row(row):
    return {
        "species_id": row["species_id"],
        "common_name": row["common_name"],
        "scientific_name": row["scientific_name"],
        "category": row["category"],
        "conservation_status": row["conservation_status"],
        "source": row["source"],
        "created_at": row["created_at"]
    }


def _observation_from_row(row):
    return {
        "observation_id": row["observation_id"],
        "species_id": row["species_id"],
        "location": row["location"],
        "observation_date": row["observation_date"],
        "quantity": row["quantity"],
        "observer": row["observer"],
        "evidence": row["evidence"],
        "observation_type": row["observation_type"],
        "is_ai_prediction": (
            row["observation_type"] == "ai_prediction"
        ),
        "model_name": row["model_name"],
        "created_at": row["created_at"]
    }


def create_species(
    common_name,
    scientific_name,
    category="",
    conservation_status="",
    source="",
    db_path=None
):
    """Create a species information record."""

    _validate_text(common_name, "Common name")
    _validate_text(scientific_name, "Scientific name")
    _validate_text(category, "Category", allow_empty=True)
    _validate_text(
        conservation_status,
        "Conservation status",
        allow_empty=True
    )
    _validate_text(source, "Source", allow_empty=True)

    species_id = str(uuid.uuid4())
    created_at = _utc_timestamp()

    with database_connection(db_path) as connection:
        connection.execute(
            """
            INSERT INTO biodiversity_species (
                species_id,
                common_name,
                scientific_name,
                category,
                conservation_status,
                source,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                species_id,
                common_name,
                scientific_name,
                category,
                conservation_status,
                source,
                created_at
            )
        )

        row = connection.execute(
            """
            SELECT * FROM biodiversity_species
            WHERE species_id = ?
            """,
            (species_id,)
        ).fetchone()

    return _species_from_row(row)


def get_species(species_id, db_path=None):
    """Retrieve a species record."""

    _validate_text(species_id, "Species ID")

    with database_connection(db_path) as connection:
        row = connection.execute(
            """
            SELECT * FROM biodiversity_species
            WHERE species_id = ?
            """,
            (species_id,)
        ).fetchone()

    if row is None:
        raise BiodiversityNotFoundError(
            f"Species not found: {species_id}"
        )

    return _species_from_row(row)


def list_species(db_path=None):
    """List species records."""

    with database_connection(db_path) as connection:
        rows = connection.execute(
            """
            SELECT * FROM biodiversity_species
            ORDER BY common_name ASC, scientific_name ASC
            """
        ).fetchall()

    return [_species_from_row(row) for row in rows]


def create_observation(
    species_id,
    location,
    observation_date,
    quantity=1,
    observer="",
    evidence="",
    observation_type="recorded_observation",
    model_name="",
    db_path=None
):
    """Create a recorded observation or explicitly labeled AI prediction."""

    _validate_text(species_id, "Species ID")
    _validate_text(location, "Location")
    observation_date = _parse_date(
        observation_date,
        "Observation date"
    )
    _validate_quantity(quantity)
    _validate_text(observer, "Observer", allow_empty=True)
    _validate_text(evidence, "Evidence", allow_empty=True)
    _validate_text(model_name, "Model name", allow_empty=True)

    if observation_type not in OBSERVATION_TYPES:
        raise BiodiversityValidationError(
            "Observation type must be recorded_observation or ai_prediction."
        )

    if observation_type == "ai_prediction" and not model_name.strip():
        raise BiodiversityValidationError(
            "Model name is required for an AI prediction."
        )

    observation_id = str(uuid.uuid4())
    created_at = _utc_timestamp()

    with database_connection(db_path) as connection:
        species = connection.execute(
            """
            SELECT species_id FROM biodiversity_species
            WHERE species_id = ?
            """,
            (species_id,)
        ).fetchone()

        if species is None:
            raise BiodiversityNotFoundError(
                f"Species not found: {species_id}"
            )

        connection.execute(
            """
            INSERT INTO biodiversity_observations (
                observation_id,
                species_id,
                location,
                observation_date,
                quantity,
                observer,
                evidence,
                observation_type,
                model_name,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                observation_id,
                species_id,
                location,
                observation_date,
                float(quantity),
                observer,
                evidence,
                observation_type,
                model_name,
                created_at
            )
        )

        row = connection.execute(
            """
            SELECT * FROM biodiversity_observations
            WHERE observation_id = ?
            """,
            (observation_id,)
        ).fetchone()

    return _observation_from_row(row)


def get_observation(observation_id, db_path=None):
    """Retrieve an observation by ID."""

    _validate_text(observation_id, "Observation ID")

    with database_connection(db_path) as connection:
        row = connection.execute(
            """
            SELECT * FROM biodiversity_observations
            WHERE observation_id = ?
            """,
            (observation_id,)
        ).fetchone()

    if row is None:
        raise BiodiversityNotFoundError(
            f"Observation not found: {observation_id}"
        )

    return _observation_from_row(row)


def search_observations(
    location=None,
    species_id=None,
    observation_type=None,
    date_from=None,
    date_to=None,
    db_path=None
):
    """Search observations using optional exact or date-range filters."""

    query = "SELECT * FROM biodiversity_observations WHERE 1 = 1"
    parameters = []

    if location is not None:
        _validate_text(location, "Location")
        query += " AND location LIKE ?"
        parameters.append(f"%{location}%")

    if species_id is not None:
        _validate_text(species_id, "Species ID")
        query += " AND species_id = ?"
        parameters.append(species_id)

    if observation_type is not None:
        if observation_type not in OBSERVATION_TYPES:
            raise BiodiversityValidationError(
                "Unsupported observation type."
            )
        query += " AND observation_type = ?"
        parameters.append(observation_type)

    if date_from is not None:
        query += " AND observation_date >= ?"
        parameters.append(_parse_date(date_from, "Date from"))

    if date_to is not None:
        query += " AND observation_date <= ?"
        parameters.append(_parse_date(date_to, "Date to"))

    query += " ORDER BY observation_date DESC, observation_id ASC"

    with database_connection(db_path) as connection:
        rows = connection.execute(query, parameters).fetchall()

    return [_observation_from_row(row) for row in rows]
