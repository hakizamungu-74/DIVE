
"""
DIVE - Carbon Report Generator
Version 0.1.0
"""


def generate_report(result):

    report = f"""
========== DIVE CARBON REPORT ==========

INPUT DATA
Dry biomass: {result['dry_biomass_tonnes']:.2f} tonnes
Carbon fraction: {result['carbon_fraction']:.2f}
Carbon fraction source: {result['carbon_fraction_source']}

CALCULATION RESULTS
Carbon stock: {result['carbon_stock_tonnes']:.2f} tonnes C
CO2 equivalent: {result['co2_equivalent_tonnes']:.2f} tonnes CO2e

METHODOLOGY
Carbon stock = Dry biomass x Carbon fraction
CO2 equivalent = Carbon stock x (44 / 12)

ASSUMPTIONS AND LIMITATIONS
- Uses the supplied dry biomass estimate.
- Uses the selected carbon fraction.
- Does not independently measure forest biomass.
- Does not calculate verified carbon credits.

========================================
"""

    return report
