import os
import tempfile
import unittest
from unittest.mock import patch

from carbon_market.store import (
    CarbonMarketReferenceNotFoundError,
    CarbonMarketValidationError,
    create_market_reference,
    estimate_valuation,
    list_market_references
)


class TestCarbonMarket(unittest.TestCase):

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

    def test_create_list_and_estimate_valuation(self):
        reference = create_market_reference(
            "Illustrative voluntary market",
            12.50,
            "USD",
            "tCO2e",
            "DIVE illustrative sample",
            "2026-12-14"
        )

        self.assertEqual(reference["price_type"], "illustrative")
        self.assertFalse(reference["is_live"])
        self.assertIn("Not a live market quote", reference["disclaimer"])
        self.assertEqual(list_market_references()[0], reference)

        valuation = estimate_valuation(100, reference["reference_id"])

        self.assertEqual(valuation["estimated_value"], 1250)
        self.assertEqual(
            valuation["valuation_basis"],
            "supplied_eligible_credit_quantity"
        )
        self.assertFalse(valuation["is_live"])

    def test_invalid_inputs_and_missing_reference(self):
        with self.assertRaises(CarbonMarketValidationError):
            create_market_reference(
                "Market",
                0,
                "USD",
                "tCO2e",
                "Source",
                "2026-12-14"
            )

        with self.assertRaises(CarbonMarketValidationError):
            create_market_reference(
                "Market",
                float("nan"),
                "USD",
                "tCO2e",
                "Source",
                "2026-12-14"
            )

        with self.assertRaises(CarbonMarketValidationError):
            create_market_reference(
                "Market",
                10,
                "USD",
                "tCO2e",
                "Source",
                "not-a-date"
            )

        with self.assertRaises(CarbonMarketReferenceNotFoundError):
            estimate_valuation(10, "missing-reference")


if __name__ == "__main__":
    unittest.main()
