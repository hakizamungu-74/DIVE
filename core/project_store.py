"""
DIVE - Persistent Project Store
Version 1.0.0

Provides validated project storage using the SQLite foundation.
"""

import uuid
from datetime import datetime, timezone

from core.database import database_connection


SUPPORTED_PROJECT_TYPES = frozenset({
    "carbon",
    "conservation",
    "biodiversity",
    "forest",
    "environmental_risk"
})

SUPPORTED_STATUSES = frozenset({
    "draft",
    "active",
    "paused",
    "completed",
    "archived"
})

STATUS_TRANSITIONS = {
    "draft": frozenset({"active", "archived"}),
    "active": frozenset({"paused", "completed", "archived"}),
    "paused": frozenset({"active", "completed", "archived"}),
    "completed": frozenset({"archived"}),
    "archived": frozenset()
}


class ProjectStoreError(Exception):
    """Base exception for project storage errors."""


class ProjectValidationError(ProjectStoreError, ValueError):
    """Raised when project input is invalid."""


class ProjectNotFoundError(ProjectStoreError, LookupError):
    """Raised when a requested project does not exist."""


class InvalidStatusTransitionError(ProjectStoreError, ValueError):
    """Raised when a project status transition is not allowed."""


def _utc_timestamp():
    return datetime.now(timezone.utc).isoformat()


def _validate_project_id(project_id):
    if not isinstance(project_id, str) or not project_id.strip():
        raise ProjectValidationError(
            "Project ID must be a non-empty string."
        )


def _validate_project_type(project_type):
    if (
        not isinstance(project_type, str)
        or project_type not in SUPPORTED_PROJECT_TYPES
    ):
        raise ProjectValidationError(
            "Unsupported project type. "
            f"Expected one of: {', '.join(sorted(SUPPORTED_PROJECT_TYPES))}."
        )


def _validate_status(status):
    if (
        not isinstance(status, str)
        or status not in SUPPORTED_STATUSES
    ):
        raise ProjectValidationError(
            "Unsupported project status. "
            f"Expected one of: {', '.join(sorted(SUPPORTED_STATUSES))}."
        )


def _validate_text(value, field_name, allow_empty=False):
    if not isinstance(value, str):
        raise ProjectValidationError(
            f"{field_name} must be a string."
        )

    if not allow_empty and not value.strip():
        raise ProjectValidationError(
            f"{field_name} must not be empty."
        )


def _project_from_row(row):
    return {
        "project_id": row["project_id"],
        "project_type": row["project_type"],
        "project_name": row["project_name"],
        "description": row["description"],
        "location": row["location"],
        "status": row["status"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"]
    }


def create_project(
    project_type,
    project_name,
    description="",
    location="",
    status="draft",
    db_path=None
):
    """Create a project and return its stored representation."""

    _validate_project_type(project_type)
    _validate_text(project_name, "Project name")
    _validate_text(description, "Description", allow_empty=True)
    _validate_text(location, "Location", allow_empty=True)
    _validate_status(status)

    project_id = str(uuid.uuid4())
    timestamp = _utc_timestamp()

    with database_connection(db_path) as connection:
        connection.execute(
            """
            INSERT INTO projects (
                project_id,
                project_type,
                project_name,
                description,
                location,
                status,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                project_id,
                project_type,
                project_name,
                description,
                location,
                status,
                timestamp,
                timestamp
            )
        )

        connection.execute(
            """
            INSERT INTO project_history (
                project_id,
                event_type,
                previous_status,
                new_status,
                timestamp
            )
            VALUES (?, 'created', NULL, ?, ?)
            """,
            (project_id, status, timestamp)
        )

        row = connection.execute(
            """
            SELECT
                project_id,
                project_type,
                project_name,
                description,
                location,
                status,
                created_at,
                updated_at
            FROM projects
            WHERE project_id = ?
            """,
            (project_id,)
        ).fetchone()

    return _project_from_row(row)


def get_project(project_id, db_path=None):
    """Return a project, or raise ProjectNotFoundError when absent."""

    _validate_project_id(project_id)

    with database_connection(db_path) as connection:
        row = connection.execute(
            """
            SELECT
                project_id,
                project_type,
                project_name,
                description,
                location,
                status,
                created_at,
                updated_at
            FROM projects
            WHERE project_id = ?
            """,
            (project_id,)
        ).fetchone()

    if row is None:
        raise ProjectNotFoundError(
            f"Project not found: {project_id}"
        )

    return _project_from_row(row)


def list_projects(db_path=None):
    """Return all projects ordered by creation timestamp and ID."""

    with database_connection(db_path) as connection:
        rows = connection.execute(
            """
            SELECT
                project_id,
                project_type,
                project_name,
                description,
                location,
                status,
                created_at,
                updated_at
            FROM projects
            ORDER BY created_at ASC, project_id ASC
            """
        ).fetchall()

    return [_project_from_row(row) for row in rows]


def update_project_status(project_id, status, db_path=None):
    """Validate and apply a project status transition."""

    _validate_project_id(project_id)
    _validate_status(status)

    timestamp = _utc_timestamp()

    with database_connection(db_path) as connection:
        row = connection.execute(
            """
            SELECT status
            FROM projects
            WHERE project_id = ?
            """,
            (project_id,)
        ).fetchone()

        if row is None:
            raise ProjectNotFoundError(
                f"Project not found: {project_id}"
            )

        previous_status = row["status"]

        if status not in STATUS_TRANSITIONS[previous_status]:
            raise InvalidStatusTransitionError(
                "Invalid status transition "
                f"from '{previous_status}' to '{status}'."
            )

        connection.execute(
            """
            UPDATE projects
            SET status = ?, updated_at = ?
            WHERE project_id = ?
            """,
            (status, timestamp, project_id)
        )

        connection.execute(
            """
            INSERT INTO project_history (
                project_id,
                event_type,
                previous_status,
                new_status,
                timestamp
            )
            VALUES (?, 'status_changed', ?, ?, ?)
            """,
            (project_id, previous_status, status, timestamp)
        )

        updated_row = connection.execute(
            """
            SELECT
                project_id,
                project_type,
                project_name,
                description,
                location,
                status,
                created_at,
                updated_at
            FROM projects
            WHERE project_id = ?
            """,
            (project_id,)
        ).fetchone()

    return _project_from_row(updated_row)
