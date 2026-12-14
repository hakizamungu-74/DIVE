import os
import tempfile
import unittest
from unittest.mock import patch

from carbon_projects.store import (
    CarbonProjectNotFoundError,
    CarbonProjectStageError,
    CarbonProjectValidationError,
    advance_carbon_project_stage,
    create_carbon_project,
    get_carbon_project,
    get_project_history,
    record_project_update
)


class TestCarbonProjects(unittest.TestCase):

    def setUp(self):
        self.temp_directory = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(
            self.temp_directory.name,
            "nested",
            "test.db"
        )
        self.environment = patch.dict(
            os.environ,
            {"DIVE_DB_PATH": self.db_path}
        )
        self.environment.start()

    def tearDown(self):
        self.environment.stop()
        self.temp_directory.cleanup()

    def test_create_advance_and_record_history(self):
        project = create_carbon_project(
            "Nyungwe Carbon Project",
            "Monitoring project",
            "Nyungwe, Rwanda"
        )

        self.assertEqual(project["lifecycle_stage"], "draft")
        self.assertIn("does not verify or issue", project["limitation"])

        project = advance_carbon_project_stage(
            project["project_id"],
            "registration"
        )
        project = advance_carbon_project_stage(
            project["project_id"],
            "monitoring"
        )
        project = record_project_update(
            project["project_id"],
            "Monitoring data supplied."
        )

        self.assertEqual(project["lifecycle_stage"], "monitoring")
        self.assertEqual(
            get_carbon_project(project["project_id"]),
            project
        )

        history = get_project_history(project["project_id"])
        self.assertEqual(
            [entry["event_type"] for entry in history],
            ["created", "stage_changed", "stage_changed", "update_recorded"]
        )
        self.assertEqual(history[-1]["note"], "Monitoring data supplied.")

    def test_invalid_stage_and_missing_project(self):
        project = create_carbon_project("Carbon Project")

        with self.assertRaises(CarbonProjectStageError):
            advance_carbon_project_stage(
                project["project_id"],
                "monitoring"
            )

        with self.assertRaises(CarbonProjectValidationError):
            create_carbon_project("")

        with self.assertRaises(CarbonProjectNotFoundError):
            get_carbon_project("missing-project")


if __name__ == "__main__":
    unittest.main()
