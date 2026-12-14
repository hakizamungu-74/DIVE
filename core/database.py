"""
DIVE - SQLite Database Foundation
Version 1.0.0

Provides a reusable SQLite connection and schema initializer.
"""

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path


DEFAULT_DB_PATH = Path("data/dive.db")


def get_database_path(db_path=None):
    """Return the configured database path."""

    if db_path is not None:
        return Path(db_path).expanduser()

    configured_path = os.getenv("DIVE_DB_PATH")

    if configured_path:
        return Path(configured_path).expanduser()

    return DEFAULT_DB_PATH


def initialize_database(connection):
    """Create the database schema if it does not already exist."""

    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS projects (
            project_id TEXT PRIMARY KEY,
            project_type TEXT NOT NULL
                CHECK (
                    project_type IN (
                        'carbon',
                        'conservation',
                        'biodiversity',
                        'forest',
                        'environmental_risk'
                    )
                ),
            project_name TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            location TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL
                CHECK (
                    status IN (
                        'draft',
                        'active',
                        'paused',
                        'completed',
                        'archived'
                    )
                ),
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS project_history (
            history_id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id TEXT NOT NULL,
            event_type TEXT NOT NULL
                CHECK (
                    event_type IN (
                        'created',
                        'status_changed'
                    )
                ),
            previous_status TEXT
                CHECK (
                    previous_status IS NULL
                    OR previous_status IN (
                        'draft',
                        'active',
                        'paused',
                        'completed',
                        'archived'
                    )
                ),
            new_status TEXT NOT NULL
                CHECK (
                    new_status IN (
                        'draft',
                        'active',
                        'paused',
                        'completed',
                        'archived'
                    )
                ),
            timestamp TEXT NOT NULL,
            FOREIGN KEY (project_id)
                REFERENCES projects(project_id)
                ON DELETE CASCADE
        );

        CREATE INDEX IF NOT EXISTS idx_projects_type
            ON projects(project_type);

        CREATE INDEX IF NOT EXISTS idx_projects_status
            ON projects(status);

        CREATE INDEX IF NOT EXISTS idx_project_history_project
            ON project_history(project_id, timestamp);
        """
    )


def get_connection(db_path=None):
    """Open and initialize a SQLite database connection."""

    database_path = get_database_path(db_path)
    database_path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(str(database_path))
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 5000")

    initialize_database(connection)

    return connection


@contextmanager
def database_connection(db_path=None):
    """Provide a transaction-aware SQLite connection that closes safely."""

    connection = get_connection(db_path)

    try:
        yield connection
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
