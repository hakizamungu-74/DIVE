import os
import sqlite3
import tempfile
import unittest
import uuid
from unittest.mock import patch

from core.project_store import (
    InvalidStatusTransitionError,
    ProjectNotFoundError,
    ProjectValidationError,
    create_project,
    get_project,
    list_projects,
    update_project_status
)


class TestProjectStore(unittest.TestCase):

    def setUp(self):
        self.temp_directory = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(
            self.temp_directory.name,
            "nested",
            "test_dive.db"
        )
        self.environment = patch.dict(
            os.environ,
            {"DIVE_DB_PATH": self.db_path}
        )
        self.environment.start()

    def tearDown(self):
        self.environment.stop()
        self.temp_directory.cleanup()

    def test_create_and_retrieve_project(self):
        created = create_project(
            "carbon",
            "Nyungwe Carbon Project",
            "Carbon monitoring project",
            "Nyungwe, Rwanda"
        )

        uuid.UUID(created["project_id"])
        self.assertEqual(created["project_type"], "carbon")
        self.assertEqual(created["project_name"], "Nyungwe Carbon Project")
        self.assertEqual(created["description"], "Carbon monitoring project")
        self.assertEqual(created["location"], "Nyungwe, Rwanda")
        self.assertEqual(created["status"], "draft")
        self.assertEqual(created["created_at"], created["updated_at"])

        retrieved = get_project(created["project_id"])
        self.assertEqual(retrieved, created)

    def test_list_projects(self):
        first = create_project("forest", "Forest Project")
        second = create_project(
            "biodiversity",
            "Biodiversity Project"
        )

        projects = list_projects()

        self.assertCountEqual(
            [project["project_id"] for project in projects],
            [first["project_id"], second["project_id"]]
        )

    def test_status_updates_and_history(self):
        project = create_project("conservation", "Conservation Project")

        active = update_project_status(project["project_id"], "active")
        paused = update_project_status(project["project_id"], "paused")
        resumed = update_project_status(project["project_id"], "active")
        completed = update_project_status(project["project_id"], "completed")
        archived = update_project_status(project["project_id"], "archived")

        self.assertEqual(active["status"], "active")
        self.assertEqual(paused["status"], "paused")
        self.assertEqual(resumed["status"], "active")
        self.assertEqual(completed["status"], "completed")
        self.assertEqual(archived["status"], "archived")
        self.assertGreater(
            archived["updated_at"],
            project["updated_at"]
        )

        with sqlite3.connect(self.db_path) as connection:
            history = connection.execute(
                """
                SELECT
                    event_type,
                    previous_status,
                    new_status,
                    timestamp
                FROM project_history
                WHERE project_id = ?
                ORDER BY history_id
                """,
                (project["project_id"],)
            ).fetchall()

        self.assertEqual(
            [
                (event_type, previous_status, new_status)
                for event_type, previous_status, new_status, _ in history
            ],
            [
                ("created", None, "draft"),
                ("status_changed", "draft", "active"),
                ("status_changed", "active", "paused"),
                ("status_changed", "paused", "active"),
                ("status_changed", "active", "completed"),
                ("status_changed", "completed", "archived")
            ]
        )
        self.assertTrue(all(row[3] for row in history))

    def test_invalid_project_inputs(self):
        with self.assertRaises(ProjectValidationError):
            create_project("unknown", "Project")

        with self.assertRaises(ProjectValidationError):
            create_project("carbon", "")

        with self.assertRaises(ProjectValidationError):
            create_project("carbon", "Project", status="unknown")

        with self.assertRaises(ProjectValidationError):
            create_project("carbon", "Project", location=123)

        with self.assertRaises(ProjectValidationError):
            create_project([], "Project")

        with self.assertRaises(ProjectValidationError):
            create_project("carbon", "Project", status=[])

    def test_invalid_status_transition(self):
        project = create_project("forest", "Forest Project")

        with self.assertRaises(InvalidStatusTransitionError):
            update_project_status(project["project_id"], "completed")

        with self.assertRaises(InvalidStatusTransitionError):
            update_project_status(project["project_id"], "draft")

    def test_missing_projects(self):
        missing_id = str(uuid.uuid4())

        with self.assertRaises(ProjectNotFoundError):
            get_project(missing_id)

        with self.assertRaises(ProjectNotFoundError):
            update_project_status(missing_id, "active")

        with self.assertRaises(ProjectValidationError):
            get_project("")


if __name__ == "__main__":
    unittest.main()
