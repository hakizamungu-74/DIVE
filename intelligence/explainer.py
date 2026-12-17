
"""
DIVE - Environmental Explanation Engine
Version 0.1.0

Produces explanations grounded in DIVE calculations.
"""


def explain_carbon(result):

    carbon = result["carbon_stock_tonnes"]
    co2 = result["co2_equivalent_tonnes"]
    biomass = result["dry_biomass_tonnes"]

    explanation = f"""
CARBON ANALYSIS

The supplied dry biomass is {biomass:.2f} tonnes.

Using a carbon fraction of {result['carbon_fraction']:.2f},
DIVE estimates carbon stock at {carbon:.2f} tonnes of carbon.

This is equivalent to approximately {co2:.2f} tonnes of CO2.

The calculation is based on the supplied biomass estimate.
It does not independently measure biomass or establish
verified carbon credits.
"""

    return explanation


def explain_ndvi(mean_ndvi):

    if not -1 <= mean_ndvi <= 1:
        raise ValueError("NDVI must be between -1 and 1.")

    if mean_ndvi < 0:
        interpretation = (
            "The average value is negative. Water, bare surfaces, "
            "or other non-vegetated surfaces may be present."
        )

    elif mean_ndvi < 0.2:
        interpretation = (
            "The average vegetation index is low. "
            "Sparse vegetation or exposed surfaces may be present."
        )

    elif mean_ndvi < 0.5:
        interpretation = (
            "The average vegetation index is moderate. "
            "Some vegetation is likely present."
        )

    else:
        interpretation = (
            "The average vegetation index is relatively high, "
            "which may indicate substantial green vegetation."
        )

    return (
        f"Mean NDVI: {mean_ndvi:.3f}\n"
        f"Interpretation: {interpretation}\n"
        "Note: NDVI alone cannot confirm forest health, "
        "deforestation, or biodiversity."
    )
