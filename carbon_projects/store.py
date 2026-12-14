"""
DIVE - Carbon Project Lifecycle Store

Tracks simple lifecycle stages and project update history.
DIVE does not verify or issue carbon credits.
"""

import uuid
from datetime import datetime, timezone

from core.database import database_connection


LIFECYCLE_STAGES = (
    "draft",
    "registration",
    "monitoring",
    "verification",
    "issuance",
    "sale"
)


class CarbonProjectValidationError(ValueError):
    """Raised when carbon project input is invalid."""


class CarbonProjectNotFoundError(LookupError):
    """Raised when a carbon project does not exist."""


class CarbonProjectStageError(ValueError):
    """Raised when a lifecycle stage transition is invalid."""


def _utc_timestamp():
    return datetime.now(timezone.utc).isoformat()


def _validate_text(value, field_name, allow_empty=False):
    if not isinstance(value, str):
        raise CarbonProjectValidationError(
            f"{field_name} must be a string."
        )

    if not allow_empty and not value.strip():
        raise CarbonProjectValidationError(
            f"{field_name} must not be empty."
        )


def _validate_project_id(project_id):
    _validate_text(project_id, "Project ID")


def _project_from_row(row):
    return {
        "project_id": row["project_id"],
        "project_name": row["project_name"],
        "description": row["description"],
        "location": row["location"],
        "lifecycle_stage": row["lifecycle_stage"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
        "limitation": (
            "DIVE tracks project records only. It does not verify or issue "
            "carbon credits."
        )
    }


def create_carbon_project(
    project_name,
    description="",
    location="",
    db_path=None
):
    """Create a carbon project at the draft lifecycle stage."""

    _validate_text(project_name, "Project name")
    _validate_text(description, "Description", allow_empty=True)
    _validate_text(location, "Location", allow_empty=True)

    project_id = str(uuid.uuid4())
    timestamp = _utc_timestamp()

    with database_connection(db_path) as connection:
        connection.execute(
            """
            INSERT INTO carbon_projects (
                project_id,
                project_name,
                description,
                location,
                lifecycle_stage,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, 'draft', ?, ?)
            """,
            (
                project_id,
                project_name,
                description,
                location,
                timestamp,
                timestamp
            )
        )

        connection.execute(
            """
            INSERT INTO carbon_project_history (
                project_id,
                event_type,
                previous_stage,
                new_stage,
                note,
                timestamp
            )
            VALUES (?, 'created', NULL, 'draft', '', ?)
            """,
            (project_id, timestamp)
        )

        row = connection.execute(
            """
            SELECT * FROM carbon_projects
            WHERE project_id = ?
            """,
            (project_id,)
        ).fetchone()

    return _project_from_row(row)


def get_carbon_project(project_id, db_path=None):
    """Retrieve a carbon project."""

    _validate_project_id(project_id)

    with database_connection(db_path) as connection:
        row = connection.execute(
            """
            SELECT * FROM carbon_projects
            WHERE project_id = ?
            """,
            (project_id,)
        ).fetchone()

    if row is None:
        raise CarbonProjectNotFoundError(
            f"Carbon project not found: {project_id}"
        )

    return _project_from_row(row)


def advance_carbon_project_stage(project_id, stage, db_path=None):
    """Advance a project to the next lifecycle stage."""

    _validate_project_id(project_id)
    _validate_text(stage, "Lifecycle stage")

    if stage not in LIFECYCLE_STAGES:
        raise CarbonProjectValidationError(
            f"Unsupported lifecycle stage: {stage}"
        )

    timestamp = _utc_timestamp()

    with database_connection(db_path) as connection:
        row = connection.execute(
            """
            SELECT lifecycle_stage FROM carbon_projects
            WHERE project_id = ?
            """,
            (project_id,)
        ).fetchone()

        if row is None:
            raise CarbonProjectNotFoundError(
                f"Carbon project not found: {project_id}"
            )

        current_stage = row["lifecycle_stage"]
        current_index = LIFECYCLE_STAGES.index(current_stage)

        if current_index + 1 >= len(LIFECYCLE_STAGES):
            raise CarbonProjectStageError(
                f"Carbon project is already at the final stage: {stage}"
            )

        if stage != LIFECYCLE_STAGES[current_index + 1]:
            raise CarbonProjectStageError(
                f"Invalid lifecycle transition from "
                f"{current_stage} to {stage}."
            )

        connection.execute(
            """
            UPDATE carbon_projects
            SET lifecycle_stage = ?, updated_at = ?
            WHERE project_id = ?
            """,
            (stage, timestamp, project_id)
        )

        connection.execute(
            """
            INSERT INTO carbon_project_history (
                project_id,
                event_type,
                previous_stage,
                new_stage,
                note,
                timestamp
            )
            VALUES (?, 'stage_changed', ?, ?, '', ?)
            """,
            (project_id, current_stage, stage, timestamp)
        )

        updated = connection.execute(
            """
            SELECT * FROM carbon_projects
            WHERE project_id = ?
            """,
            (project_id,)
        ).fetchone()

    return _project_from_row(updated)


def record_project_update(project_id, update, db_path=None):
    """Record a project update and append it to history."""

    _validate_project_id(project_id)
    _validate_text(update, "Project update")
    timestamp = _utc_timestamp()

    with database_connection(db_path) as connection:
        row = connection.execute(
            """
            SELECT lifecycle_stage FROM carbon_projects
            WHERE project_id = ?
            """,
            (project_id,)
        ).fetchone()

        if row is None:
            raise CarbonProjectNotFoundError(
                f"Carbon project not found: {project_id}"
            )

        stage = row["lifecycle_stage"]

        connection.execute(
            """
            UPDATE carbon_projects
            SET updated_at = ?
            WHERE project_id = ?
            """,
            (timestamp, project_id)
        )

        connection.execute(
            """
            INSERT INTO carbon_project_history (
                project_id,
                event_type,
                previous_stage,
                new_stage,
                note,
                timestamp
            )
            VALUES (?, 'update_recorded', ?, ?, ?, ?)
            """,
            (project_id, stage, stage, update, timestamp)
        )

        updated = connection.execute(
            """
            SELECT * FROM carbon_projects
            WHERE project_id = ?
            """,
            (project_id,)
        ).fetchone()

    return _project_from_row(updated)


def get_project_history(project_id, db_path=None):
    """Retrieve carbon project history in chronological order."""

    _validate_project_id(project_id)

    with database_connection(db_path) as connection:
        project = connection.execute(
            """
            SELECT project_id FROM carbon_projects
            WHERE project_id = ?
            """,
            (project_id,)
        ).fetchone()

        if project is None:
            raise CarbonProjectNotFoundError(
                f"Carbon project not found: {project_id}"
            )

        rows = connection.execute(
            """
            SELECT
                history_id,
                event_type,
                previous_stage,
                new_stage,
                note,
                timestamp
            FROM carbon_project_history
            WHERE project_id = ?
            ORDER BY history_id ASC
            """,
            (project_id,)
        ).fetchall()

    return [dict(row) for row in rows]
