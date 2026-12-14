
"""
DIVE - NDVI Map Generator
Nyungwe, Rwanda
"""

import os
import numpy as np
import rasterio
import matplotlib.pyplot as plt

INPUT_FILE = "satellite/results/nyungwe_ndvi.tif"
OUTPUT_FILE = "satellite/results/nyungwe_ndvi_map.png"

if not os.path.exists(INPUT_FILE):
    raise FileNotFoundError("NDVI raster not found.")

with rasterio.open(INPUT_FILE) as src:

    ndvi = src.read(1)
    bounds = src.bounds

# Hide invalid pixels.
ndvi = np.ma.masked_invalid(ndvi)

# Generate the map.
fig, ax = plt.subplots(figsize=(12, 10))

image = ax.imshow(
    ndvi,
    cmap="RdYlGn",
    vmin=-1,
    vmax=1,
    extent=[
        bounds.left,
        bounds.right,
        bounds.bottom,
        bounds.top
    ]
)

colorbar = fig.colorbar(image, ax=ax)
colorbar.set_label("NDVI value")

ax.set_title(
    "DIVE - Sentinel-2 Vegetation Index\n"
    "Nyungwe Search Area | 23 October 2026"
)

ax.set_xlabel("Easting (metres)")
ax.set_ylabel("Northing (metres)")

plt.tight_layout()

plt.savefig(
    OUTPUT_FILE,
    dpi=200,
    bbox_inches="tight"
)

plt.close()

print("========== DIVE NDVI MAP ==========")
print("Map created successfully.")
print("Output:", OUTPUT_FILE)
