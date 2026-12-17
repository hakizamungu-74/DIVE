import os
import tempfile
import unittest
from unittest.mock import patch

from biodiversity.store import (
    BiodiversityNotFoundError,
    BiodiversityValidationError,
    create_observation,
    create_species,
    get_observation,
    list_species,
    search_observations
)


class TestBiodiversity(unittest.TestCase):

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

    def test_species_observation_search_and_prediction_label(self):
        species = create_species(
            "African golden cat",
            "Caracal aurata",
            "Mammal",
            "Vulnerable",
            "Illustrative species source"
        )

        recorded = create_observation(
            species["species_id"],
            "Nyungwe",
            "2026-12-14",
            quantity=2,
            observer="Field team",
            evidence="Camera trap"
        )
        prediction = create_observation(
            species["species_id"],
            "Nyungwe",
            "2026-12-14",
            observation_type="ai_prediction",
            model_name="illustrative-model"
        )

        self.assertFalse(recorded["is_ai_prediction"])
        self.assertEqual(
            recorded["observation_type"],
            "recorded_observation"
        )
        self.assertTrue(prediction["is_ai_prediction"])
        self.assertEqual(
            get_observation(recorded["observation_id"]),
            recorded
        )
        self.assertEqual(list_species()[0], species)

        observations = search_observations(
            location="Nyungwe",
            species_id=species["species_id"],
            observation_type="ai_prediction"
        )
        self.assertEqual(observations, [prediction])

    def test_invalid_inputs_and_missing_records(self):
        with self.assertRaises(BiodiversityValidationError):
            create_species("", "Scientific name")

        with self.assertRaises(BiodiversityValidationError):
            create_observation(
                "missing",
                "Location",
                "2026-12-14",
                observation_type="ai_prediction"
            )

        with self.assertRaises(BiodiversityNotFoundError):
            create_observation(
                "missing",
                "Location",
                "2026-12-14"
            )


if __name__ == "__main__":
    unittest.main()
