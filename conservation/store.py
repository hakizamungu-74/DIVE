"""
DIVE - Conservation Project Store

Stores conservation project objectives, budgets, tasks, progress,
and simple reports from supplied records.
"""

import uuid
import math
from datetime import date, datetime, timezone

from core.database import database_connection


class ConservationValidationError(ValueError):
    """Raised when conservation project input is invalid."""


class ConservationNotFoundError(LookupError):
    """Raised when a conservation project or task does not exist."""


def _utc_timestamp():
    return datetime.now(timezone.utc).isoformat()


def _validate_text(value, field_name, allow_empty=False):
    if not isinstance(value, str):
        raise ConservationValidationError(
            f"{field_name} must be a string."
        )

    if not allow_empty and not value.strip():
        raise ConservationValidationError(
            f"{field_name} must not be empty."
        )


def _validate_number(value, field_name, minimum, maximum=None):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ConservationValidationError(
            f"{field_name} must be a number."
        )

    if not math.isfinite(float(value)):
        raise ConservationValidationError(
            f"{field_name} must be finite."
        )

    if value < minimum:
        raise ConservationValidationError(
            f"{field_name} must be at least {minimum}."
        )

    if maximum is not None and value > maximum:
        raise ConservationValidationError(
            f"{field_name} must be at most {maximum}."
        )


def _parse_date(value, field_name, optional=False):
    if value is None and optional:
        return None

    if isinstance(value, date):
        return value.isoformat()

    if not isinstance(value, str):
        raise ConservationValidationError(
            f"{field_name} must be an ISO date string."
        )

    try:
        return date.fromisoformat(value).isoformat()
    except ValueError as error:
        raise ConservationValidationError(
            f"{field_name} must be a valid ISO date."
        ) from error


def _project_from_row(row):
    return {
        "project_id": row["project_id"],
        "project_name": row["project_name"],
        "objective": row["objective"],
        "budget": row["budget"],
        "location": row["location"],
        "status": row["status"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"]
    }


def _task_from_row(row):
    return {
        "task_id": row["task_id"],
        "project_id": row["project_id"],
        "task_name": row["task_name"],
        "description": row["description"],
        "due_date": row["due_date"],
        "status": row["status"],
        "created_at": row["created_at"]
    }


def _progress_from_row(row):
    return {
        "progress_id": row["progress_id"],
        "project_id": row["project_id"],
        "progress_percent": row["progress_percent"],
        "note": row["note"],
        "record_date": row["record_date"],
        "created_at": row["created_at"]
    }


def _require_project(connection, project_id):
    row = connection.execute(
        """
        SELECT * FROM conservation_projects
        WHERE project_id = ?
        """,
        (project_id,)
    ).fetchone()

    if row is None:
        raise ConservationNotFoundError(
            f"Conservation project not found: {project_id}"
        )

    return row


def create_conservation_project(
    project_name,
    objective,
    budget,
    location="",
    db_path=None
):
    """Create a conservation project."""

    _validate_text(project_name, "Project name")
    _validate_text(objective, "Objective")
    _validate_number(budget, "Budget", minimum=0)
    _validate_text(location, "Location", allow_empty=True)

    project_id = str(uuid.uuid4())
    timestamp = _utc_timestamp()

    with database_connection(db_path) as connection:
        connection.execute(
            """
            INSERT INTO conservation_projects (
                project_id,
                project_name,
                objective,
                budget,
                location,
                status,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, 'active', ?, ?)
            """,
            (
                project_id,
                project_name,
                objective,
                float(budget),
                location,
                timestamp,
                timestamp
            )
        )

        connection.execute(
            """
            INSERT INTO conservation_project_history (
                project_id,
                event_type,
                detail,
                timestamp
            )
            VALUES (?, 'created', ?, ?)
            """,
            (project_id, project_name, timestamp)
        )

        row = connection.execute(
            """
            SELECT * FROM conservation_projects
            WHERE project_id = ?
            """,
            (project_id,)
        ).fetchone()

    return _project_from_row(row)


def get_conservation_project(project_id, db_path=None):
    """Retrieve a conservation project."""

    _validate_text(project_id, "Project ID")

    with database_connection(db_path) as connection:
        row = connection.execute(
            """
            SELECT * FROM conservation_projects
            WHERE project_id = ?
            """,
            (project_id,)
        ).fetchone()

    if row is None:
        raise ConservationNotFoundError(
            f"Conservation project not found: {project_id}"
        )

    return _project_from_row(row)


def add_conservation_task(
    project_id,
    task_name,
    description="",
    due_date=None,
    db_path=None
):
    """Add a pending task to a conservation project."""

    _validate_text(project_id, "Project ID")
    _validate_text(task_name, "Task name")
    _validate_text(description, "Description", allow_empty=True)
    due_date = _parse_date(due_date, "Due date", optional=True)
    timestamp = _utc_timestamp()

    with database_connection(db_path) as connection:
        _require_project(connection, project_id)
        task_id = str(uuid.uuid4())

        connection.execute(
            """
            INSERT INTO conservation_tasks (
                task_id,
                project_id,
                task_name,
                description,
                due_date,
                status,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, 'pending', ?)
            """,
            (
                task_id,
                project_id,
                task_name,
                description,
                due_date,
                timestamp
            )
        )

        connection.execute(
            """
            UPDATE conservation_projects
            SET updated_at = ?
            WHERE project_id = ?
            """,
            (timestamp, project_id)
        )

        connection.execute(
            """
            INSERT INTO conservation_project_history (
                project_id,
                event_type,
                detail,
                timestamp
            )
            VALUES (?, 'task_added', ?, ?)
            """,
            (project_id, task_name, timestamp)
        )

        row = connection.execute(
            """
            SELECT * FROM conservation_tasks
            WHERE task_id = ?
            """,
            (task_id,)
        ).fetchone()

    return _task_from_row(row)


def complete_conservation_task(task_id, db_path=None):
    """Mark a conservation task completed."""

    _validate_text(task_id, "Task ID")
    timestamp = _utc_timestamp()

    with database_connection(db_path) as connection:
        row = connection.execute(
            """
            SELECT * FROM conservation_tasks
            WHERE task_id = ?
            """,
            (task_id,)
        ).fetchone()

        if row is None:
            raise ConservationNotFoundError(
                f"Conservation task not found: {task_id}"
            )

        connection.execute(
            """
            UPDATE conservation_tasks
            SET status = 'completed'
            WHERE task_id = ?
            """,
            (task_id,)
        )

        connection.execute(
            """
            UPDATE conservation_projects
            SET updated_at = ?
            WHERE project_id = ?
            """,
            (timestamp, row["project_id"])
        )

        connection.execute(
            """
            INSERT INTO conservation_project_history (
                project_id,
                event_type,
                detail,
                timestamp
            )
            VALUES (?, 'task_completed', ?, ?)
            """,
            (row["project_id"], row["task_name"], timestamp)
        )

        updated = connection.execute(
            """
            SELECT * FROM conservation_tasks
            WHERE task_id = ?
            """,
            (task_id,)
        ).fetchone()

    return _task_from_row(updated)


def record_conservation_progress(
    project_id,
    progress_percent,
    note="",
    record_date=None,
    db_path=None
):
    """Record conservation project progress."""

    _validate_text(project_id, "Project ID")
    _validate_number(
        progress_percent,
        "Progress percent",
        minimum=0,
        maximum=100
    )
    _validate_text(note, "Note", allow_empty=True)
    record_date = _parse_date(
        record_date or date.today(),
        "Record date"
    )
    timestamp = _utc_timestamp()

    with database_connection(db_path) as connection:
        _require_project(connection, project_id)
        progress_id = str(uuid.uuid4())

        connection.execute(
            """
            INSERT INTO conservation_progress (
                progress_id,
                project_id,
                progress_percent,
                note,
                record_date,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                progress_id,
                project_id,
                float(progress_percent),
                note,
                record_date,
                timestamp
            )
        )

        connection.execute(
            """
            UPDATE conservation_projects
            SET updated_at = ?
            WHERE project_id = ?
            """,
            (timestamp, project_id)
        )

        connection.execute(
            """
            INSERT INTO conservation_project_history (
                project_id,
                event_type,
                detail,
                timestamp
            )
            VALUES (?, 'progress_recorded', ?, ?)
            """,
            (project_id, str(progress_percent), timestamp)
        )

        row = connection.execute(
            """
            SELECT * FROM conservation_progress
            WHERE progress_id = ?
            """,
            (progress_id,)
        ).fetchone()

    return _progress_from_row(row)


def get_conservation_summary(project_id, db_path=None):
    """Retrieve a project summary with tasks and progress."""

    _validate_text(project_id, "Project ID")

    with database_connection(db_path) as connection:
        project_row = _require_project(connection, project_id)
        task_rows = connection.execute(
            """
            SELECT * FROM conservation_tasks
            WHERE project_id = ?
            ORDER BY created_at ASC, task_id ASC
            """,
            (project_id,)
        ).fetchall()
        progress_rows = connection.execute(
            """
            SELECT * FROM conservation_progress
            WHERE project_id = ?
            ORDER BY record_date ASC, created_at ASC
            """,
            (project_id,)
        ).fetchall()

    tasks = [_task_from_row(row) for row in task_rows]
    progress = [_progress_from_row(row) for row in progress_rows]
    completed_tasks = sum(
        task["status"] == "completed" for task in tasks
    )

    return {
        "project": _project_from_row(project_row),
        "tasks": tasks,
        "progress": progress,
        "summary": {
            "budget": project_row["budget"],
            "task_count": len(tasks),
            "completed_task_count": completed_tasks,
            "pending_task_count": len(tasks) - completed_tasks,
            "latest_progress_percent": (
                progress[-1]["progress_percent"] if progress else None
            )
        }
    }


def generate_conservation_report(project_id, db_path=None):
    """Generate a simple textual report from stored project records."""

    summary = get_conservation_summary(project_id, db_path=db_path)
    project = summary["project"]
    totals = summary["summary"]

    report_text = (
        f"Conservation Project: {project['project_name']}\n"
        f"Objective: {project['objective']}\n"
        f"Location: {project['location'] or 'Not supplied'}\n"
        f"Budget: {totals['budget']:.2f}\n"
        f"Tasks: {totals['task_count']} "
        f"({totals['completed_task_count']} completed, "
        f"{totals['pending_task_count']} pending)\n"
        f"Latest progress: "
        f"{totals['latest_progress_percent'] or 0:.1f}%"
    )

    return {
        "project_id": project_id,
        "report_text": report_text,
        "summary": summary,
        "disclaimer": (
            "Simple report generated from supplied project records."
        )
    }
