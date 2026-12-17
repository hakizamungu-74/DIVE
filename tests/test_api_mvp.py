import os
import tempfile
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

import api


class TestAPIMVP(unittest.TestCase):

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
        self.api_key = patch.object(api, "API_KEY", "test-api-key")
        self.environment.start()
        self.api_key.start()
        self.client = TestClient(api.app)
        self.headers = {"X-API-Key": "test-api-key"}

    def tearDown(self):
        self.client.close()
        self.api_key.stop()
        self.environment.stop()
        self.temp_directory.cleanup()

    def test_all_mvp_routes_are_protected_and_work(self):
        response = self.client.post(
            "/carbon-market/references",
            json={
                "market": "Illustrative market",
                "price": 10,
                "currency": "USD",
                "unit": "tCO2e",
                "source": "DIVE sample",
                "reference_date": "2026-12-14"
            }
        )
        self.assertEqual(response.status_code, 401)

        market = self.client.post(
            "/carbon-market/references",
            headers=self.headers,
            json={
                "market": "Illustrative market",
                "price": 10,
                "currency": "USD",
                "unit": "tCO2e",
                "source": "DIVE sample",
                "reference_date": "2026-12-14"
            }
        )
        self.assertEqual(market.status_code, 200)
        reference_id = market.json()["result"]["reference_id"]

        valuation = self.client.post(
            "/carbon-market/valuation",
            headers=self.headers,
            json={
                "eligible_credit_quantity": 20,
                "market_reference_id": reference_id
            }
        )
        self.assertEqual(valuation.status_code, 200)
        self.assertEqual(
            valuation.json()["result"]["estimated_value"],
            200
        )

        carbon_project = self.client.post(
            "/carbon-projects",
            headers=self.headers,
            json={
                "project_name": "Carbon Project",
                "description": "Test",
                "location": "Test"
            }
        )
        self.assertEqual(carbon_project.status_code, 200)
        carbon_project_id = (
            carbon_project.json()["result"]["project_id"]
        )

        stage = self.client.post(
            f"/carbon-projects/{carbon_project_id}/stage",
            headers=self.headers,
            json={"stage": "registration"}
        )
        self.assertEqual(stage.status_code, 200)
        self.assertEqual(
            stage.json()["result"]["lifecycle_stage"],
            "registration"
        )

        species = self.client.post(
            "/biodiversity/species",
            headers=self.headers,
            json={
                "common_name": "Test species",
                "scientific_name": "Testus species",
                "source": "DIVE sample"
            }
        )
        self.assertEqual(species.status_code, 200)
        species_id = species.json()["result"]["species_id"]

        observation = self.client.post(
            "/biodiversity/observations",
            headers=self.headers,
            json={
                "species_id": species_id,
                "location": "Test location",
                "observation_date": "2026-12-14",
                "quantity": 1
            }
        )
        self.assertEqual(observation.status_code, 200)
        self.assertFalse(
            observation.json()["result"]["is_ai_prediction"]
        )

        forest = self.client.post(
            "/forest/analyze",
            headers=self.headers,
            json={
                "previous_ndvi": [[0.2, 0.3]],
                "current_ndvi": [[0.4, 0.5]],
                "location": "Test location"
            }
        )
        self.assertEqual(forest.status_code, 200)
        self.assertEqual(
            forest.json()["result"]["trend"],
            "vegetation_index_increase"
        )

        risk = self.client.post(
            "/environmental-risk/assess",
            headers=self.headers,
            json={
                "hazard_type": "wildfire",
                "indicators": {
                    "temperature_c": 35,
                    "dryness_index": 0.8,
                    "wind_speed_kph": 30
                },
                "location": "Test location",
                "assessment_date": "2026-12-14"
            }
        )
        self.assertEqual(risk.status_code, 200)
        self.assertEqual(risk.json()["result"]["risk_level"], "high")

        conservation = self.client.post(
            "/conservation/projects",
            headers=self.headers,
            json={
                "project_name": "Conservation Project",
                "objective": "Protect habitat",
                "budget": 1000,
                "location": "Test location"
            }
        )
        self.assertEqual(conservation.status_code, 200)
        conservation_id = conservation.json()["result"]["project_id"]

        task = self.client.post(
            f"/conservation/projects/{conservation_id}/tasks",
            headers=self.headers,
            json={
                "task_name": "Survey",
                "description": "Survey habitat"
            }
        )
        self.assertEqual(task.status_code, 200)
        task_id = task.json()["result"]["task_id"]

        complete = self.client.post(
            f"/conservation/tasks/{task_id}/complete",
            headers=self.headers
        )
        self.assertEqual(complete.status_code, 200)

        progress = self.client.post(
            f"/conservation/projects/{conservation_id}/progress",
            headers=self.headers,
            json={
                "progress_percent": 50,
                "note": "Survey complete"
            }
        )
        self.assertEqual(progress.status_code, 200)

        report = self.client.get(
            f"/conservation/projects/{conservation_id}/report",
            headers=self.headers
        )
        self.assertEqual(report.status_code, 200)
        self.assertIn(
            "Conservation Project",
            report.json()["result"]["report_text"]
        )


if __name__ == "__main__":
    unittest.main()
