import os
import tempfile
import unittest
from unittest.mock import patch

from forest.analyzer import (
    ForestAnalysisNotFoundError,
    ForestValidationError,
    analyze_band_datasets,
    analyze_ndvi_datasets,
    get_forest_analysis
)


class TestForest(unittest.TestCase):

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

    def test_analyze_ndvi_datasets(self):
        previous = [
            [0.2, 0.3],
            [0.4, 0.5]
        ]
        current = [
            [0.4, 0.5],
            [0.6, 0.7]
        ]

        analysis = analyze_ndvi_datasets(
            previous,
            current,
            location="Test area"
        )

        self.assertEqual(analysis["trend"], "vegetation_index_increase")
        self.assertAlmostEqual(analysis["mean_change"], 0.2)
        self.assertEqual(analysis["valid_pixel_count"], 4)
        self.assertEqual(analysis["positive_change_pixels"], 4)
        self.assertIn("does not prove", analysis["limitation"])
        self.assertEqual(
            get_forest_analysis(analysis["analysis_id"]),
            analysis
        )

    def test_reuse_existing_ndvi_calculation(self):
        analysis = analyze_band_datasets(
            [[0.6, 0.4]],
            [[0.2, 0.2]],
            [[0.8, 0.6]],
            [[0.2, 0.2]],
            location="Band test"
        )

        self.assertEqual(analysis["trend"], "vegetation_index_increase")

    def test_invalid_datasets_and_missing_analysis(self):
        with self.assertRaises(ForestValidationError):
            analyze_ndvi_datasets(
                [[0.2]],
                [[0.2], [0.3]]
            )

        with self.assertRaises(ForestValidationError):
            analyze_ndvi_datasets(
                [[1.2]],
                [[0.2]]
            )

        with self.assertRaises(ForestAnalysisNotFoundError):
            get_forest_analysis("missing-analysis")


if __name__ == "__main__":
    unittest.main()
