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

        CREATE TABLE IF NOT EXISTS carbon_market_references (
            reference_id TEXT PRIMARY KEY,
            market TEXT NOT NULL,
            price REAL NOT NULL CHECK (price > 0),
            currency TEXT NOT NULL,
            unit TEXT NOT NULL,
            source TEXT NOT NULL,
            reference_date TEXT NOT NULL,
            price_type TEXT NOT NULL
                CHECK (price_type = 'illustrative'),
            is_live INTEGER NOT NULL
                CHECK (is_live = 0),
            disclaimer TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS carbon_projects (
            project_id TEXT PRIMARY KEY,
            project_name TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            location TEXT NOT NULL DEFAULT '',
            lifecycle_stage TEXT NOT NULL
                CHECK (
                    lifecycle_stage IN (
                        'draft',
                        'registration',
                        'monitoring',
                        'verification',
                        'issuance',
                        'sale'
                    )
                ),
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS carbon_project_history (
            history_id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id TEXT NOT NULL,
            event_type TEXT NOT NULL
                CHECK (
                    event_type IN (
                        'created',
                        'stage_changed',
                        'update_recorded'
                    )
                ),
            previous_stage TEXT,
            new_stage TEXT NOT NULL,
            note TEXT NOT NULL DEFAULT '',
            timestamp TEXT NOT NULL,
            FOREIGN KEY (project_id)
                REFERENCES carbon_projects(project_id)
                ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS biodiversity_species (
            species_id TEXT PRIMARY KEY,
            common_name TEXT NOT NULL,
            scientific_name TEXT NOT NULL,
            category TEXT NOT NULL DEFAULT '',
            conservation_status TEXT NOT NULL DEFAULT '',
            source TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS biodiversity_observations (
            observation_id TEXT PRIMARY KEY,
            species_id TEXT NOT NULL,
            location TEXT NOT NULL,
            observation_date TEXT NOT NULL,
            quantity REAL NOT NULL CHECK (quantity > 0),
            observer TEXT NOT NULL DEFAULT '',
            evidence TEXT NOT NULL DEFAULT '',
            observation_type TEXT NOT NULL
                CHECK (
                    observation_type IN (
                        'recorded_observation',
                        'ai_prediction'
                    )
                ),
            model_name TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            FOREIGN KEY (species_id)
                REFERENCES biodiversity_species(species_id)
                ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS forest_analyses (
            analysis_id TEXT PRIMARY KEY,
            location TEXT NOT NULL DEFAULT '',
            previous_mean_ndvi REAL NOT NULL,
            current_mean_ndvi REAL NOT NULL,
            mean_change REAL NOT NULL,
            valid_pixel_count INTEGER NOT NULL CHECK (valid_pixel_count > 0),
            positive_change_pixels INTEGER NOT NULL,
            negative_change_pixels INTEGER NOT NULL,
            unchanged_pixels INTEGER NOT NULL,
            trend TEXT NOT NULL,
            limitation TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS environmental_risk_assessments (
            assessment_id TEXT PRIMARY KEY,
            hazard_type TEXT NOT NULL,
            location TEXT NOT NULL DEFAULT '',
            assessment_date TEXT NOT NULL,
            risk_score REAL NOT NULL
                CHECK (risk_score >= 0 AND risk_score <= 100),
            risk_level TEXT NOT NULL,
            indicators_json TEXT NOT NULL,
            rules_json TEXT NOT NULL,
            summary TEXT NOT NULL,
            disclaimer TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS conservation_projects (
            project_id TEXT PRIMARY KEY,
            project_name TEXT NOT NULL,
            objective TEXT NOT NULL,
            budget REAL NOT NULL CHECK (budget >= 0),
            location TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL
                CHECK (
                    status IN ('active', 'paused', 'completed')
                ),
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS conservation_tasks (
            task_id TEXT PRIMARY KEY,
            project_id TEXT NOT NULL,
            task_name TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            due_date TEXT,
            status TEXT NOT NULL
                CHECK (status IN ('pending', 'completed')),
            created_at TEXT NOT NULL,
            FOREIGN KEY (project_id)
                REFERENCES conservation_projects(project_id)
                ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS conservation_progress (
            progress_id TEXT PRIMARY KEY,
            project_id TEXT NOT NULL,
            progress_percent REAL NOT NULL
                CHECK (
                    progress_percent >= 0
                    AND progress_percent <= 100
                ),
            note TEXT NOT NULL DEFAULT '',
            record_date TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (project_id)
                REFERENCES conservation_projects(project_id)
                ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS conservation_project_history (
            history_id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id TEXT NOT NULL,
            event_type TEXT NOT NULL,
            detail TEXT NOT NULL DEFAULT '',
            timestamp TEXT NOT NULL,
            FOREIGN KEY (project_id)
                REFERENCES conservation_projects(project_id)
                ON DELETE CASCADE
        );

        CREATE INDEX IF NOT EXISTS idx_carbon_projects_stage
            ON carbon_projects(lifecycle_stage);

        CREATE INDEX IF NOT EXISTS idx_carbon_project_history_project
            ON carbon_project_history(project_id, timestamp);

        CREATE INDEX IF NOT EXISTS idx_biodiversity_observations_species
            ON biodiversity_observations(species_id);

        CREATE INDEX IF NOT EXISTS idx_biodiversity_observations_location
            ON biodiversity_observations(location);

        CREATE INDEX IF NOT EXISTS idx_biodiversity_observations_date
            ON biodiversity_observations(observation_date);

        CREATE INDEX IF NOT EXISTS idx_environmental_risk_hazard
            ON environmental_risk_assessments(hazard_type);

        CREATE INDEX IF NOT EXISTS idx_conservation_tasks_project
            ON conservation_tasks(project_id);

        CREATE INDEX IF NOT EXISTS idx_conservation_progress_project
            ON conservation_progress(project_id, record_date);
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
