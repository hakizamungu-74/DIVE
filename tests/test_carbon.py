
import unittest

from carbon.calculator import calculate_carbon


class TestCarbonCalculator(unittest.TestCase):

    def test_standard_calculation(self):
        result = calculate_carbon(100)

        self.assertEqual(result["carbon_stock_tonnes"], 47)
        self.assertAlmostEqual(
            result["co2_equivalent_tonnes"], 172.3333333333
        )

    def test_different_biomass(self):
        result = calculate_carbon(200)

        self.assertEqual(result["carbon_stock_tonnes"], 94)

    def test_zero_biomass(self):
        result = calculate_carbon(0)

        self.assertEqual(result["carbon_stock_tonnes"], 0)
        self.assertEqual(result["co2_equivalent_tonnes"], 0)

    def test_negative_biomass(self):
        with self.assertRaises(ValueError):
            calculate_carbon(-100)

    def test_invalid_carbon_fraction(self):
        with self.assertRaises(ValueError):
            calculate_carbon(100, 1.5)


if __name__ == "__main__":
    unittest.main()
