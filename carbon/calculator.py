
"""
DIVE - Carbon Calculation Engine
Version 0.1.0

Initial model for converting dry forest biomass
into carbon stock and CO2 equivalent.
"""

# IPCC default for above-ground forest biomass
DEFAULT_CARBON_FRACTION = 0.47

CARBON_FRACTION_SOURCE = (
    "IPCC 2006 Guidelines - default for above-ground forest biomass"
)

# Molecular mass ratio: CO2 / carbon
CO2_TO_CARBON_RATIO = 44 / 12



def calculate_carbon(
    dry_biomass_tonnes,
    carbon_fraction=DEFAULT_CARBON_FRACTION
):
    """Calculate carbon stock and CO2 equivalent."""

    if dry_biomass_tonnes < 0:
        raise ValueError("Biomass cannot be negative.")

    if not 0 < carbon_fraction <= 1:
        raise ValueError("Carbon fraction must be above 0 and at most 1.")

    carbon_tonnes = dry_biomass_tonnes * carbon_fraction

    co2_equivalent = carbon_tonnes * CO2_TO_CARBON_RATIO

    return {
        "dry_biomass_tonnes": dry_biomass_tonnes,
        "carbon_fraction": carbon_fraction,
        "carbon_fraction_source": CARBON_FRACTION_SOURCE,
        "carbon_stock_tonnes": carbon_tonnes,
        "co2_equivalent_tonnes": co2_equivalent
    }




if __name__ == "__main__":

    from carbon.report import generate_report

    result = calculate_carbon(100)

    print(generate_report(result))
