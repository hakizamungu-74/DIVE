
"""
DIVE - Satellite Analysis Engine
Version 0.1.0

Initial vegetation analysis using NDVI.
"""

import numpy as np


def calculate_ndvi(nir, red):

    nir = np.asarray(nir, dtype=float)
    red = np.asarray(red, dtype=float)

    if nir.shape != red.shape:
        raise ValueError("NIR and red images must have the same dimensions.")

    denominator = nir + red

    ndvi = np.divide(
        nir - red,
        denominator,
        out=np.zeros_like(denominator),
        where=denominator != 0
    )

    return np.clip(ndvi, -1, 1)


if __name__ == "__main__":

    nir = np.array([
        [0.80, 0.70],
        [0.20, 0.10]
    ])

    red = np.array([
        [0.10, 0.20],
        [0.30, 0.20]
    ])

    result = calculate_ndvi(nir, red)

    print("========== DIVE SATELLITE ANALYSIS ==========")
    print("NDVI RESULTS:")
    print(result)
