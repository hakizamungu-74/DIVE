import os
import tempfile
import unittest
from unittest.mock import patch

from environmental_risk.assessor import (
    EnvironmentalRiskNotFoundError,
    EnvironmentalRiskValidationError,
    HAZARD_RULES,
    assess_environmental_risk,
    get_environmental_risk_assessment
)


class TestEnvironmentalRisk(unittest.TestCase):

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

    def test_assess_all_supported_hazards(self):
        for hazard_type, rules in HAZARD_RULES.items():
            indicators = {
                rule["indicator"]: (
                    rule["threshold"]
                    if rule["direction"] == "above"
                    else rule["minimum"]
                )
                for rule in rules
            }

            assessment = assess_environmental_risk(
                hazard_type,
                indicators,
                location="Test location",
                assessment_date="2026-12-14"
            )

            self.assertEqual(assessment["hazard_type"], hazard_type)
            self.assertEqual(assessment["risk_score"], 100)
            self.assertEqual(assessment["risk_level"], "high")
            self.assertIn("Preliminary", assessment["disclaimer"])
            self.assertEqual(
                get_environmental_risk_assessment(
                    assessment["assessment_id"]
                ),
                assessment
            )

    def test_invalid_inputs_and_missing_assessment(self):
        with self.assertRaises(EnvironmentalRiskValidationError):
            assess_environmental_risk(
                "unknown",
                {}
            )

        with self.assertRaises(EnvironmentalRiskValidationError):
            assess_environmental_risk(
                "wildfire",
                {"temperature_c": 35}
            )

        with self.assertRaises(EnvironmentalRiskNotFoundError):
            get_environmental_risk_assessment("missing-assessment")


if __name__ == "__main__":
    unittest.main()
