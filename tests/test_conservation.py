import os
import tempfile
import unittest
from unittest.mock import patch

from conservation.store import (
    ConservationNotFoundError,
    ConservationValidationError,
    add_conservation_task,
    complete_conservation_task,
    create_conservation_project,
    generate_conservation_report,
    get_conservation_project,
    get_conservation_summary,
    record_conservation_progress
)


class TestConservation(unittest.TestCase):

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

    def test_create_tasks_progress_summary_and_report(self):
        project = create_conservation_project(
            "Nyungwe Habitat Project",
            "Protect habitat",
            25000,
            "Nyungwe"
        )
        task = add_conservation_task(
            project["project_id"],
            "Survey habitat",
            "Complete field survey",
            "2026-12-31"
        )
        task = complete_conservation_task(task["task_id"])
        progress = record_conservation_progress(
            project["project_id"],
            45,
            "Survey complete",
            "2026-12-14"
        )

        self.assertEqual(task["status"], "completed")
        self.assertEqual(progress["progress_percent"], 45)
        retrieved = get_conservation_project(project["project_id"])
        self.assertEqual(retrieved["project_id"], project["project_id"])
        self.assertEqual(retrieved["project_name"], project["project_name"])
        self.assertGreater(
            retrieved["updated_at"],
            project["updated_at"]
        )

        summary = get_conservation_summary(project["project_id"])
        self.assertEqual(summary["summary"]["task_count"], 1)
        self.assertEqual(summary["summary"]["completed_task_count"], 1)
        self.assertEqual(
            summary["summary"]["latest_progress_percent"],
            45
        )

        report = generate_conservation_report(project["project_id"])
        self.assertIn("Nyungwe Habitat Project", report["report_text"])
        self.assertIn("45.0%", report["report_text"])
        self.assertIn("supplied project records", report["disclaimer"])

    def test_invalid_inputs_and_missing_project(self):
        with self.assertRaises(ConservationValidationError):
            create_conservation_project(
                "Project",
                "Objective",
                -1
            )

        with self.assertRaises(ConservationNotFoundError):
            get_conservation_project("missing-project")

        with self.assertRaises(ConservationNotFoundError):
            add_conservation_task(
                "missing-project",
                "Task"
            )


if __name__ == "__main__":
    unittest.main()
