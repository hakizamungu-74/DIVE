
import numpy as np
import rasterio
import matplotlib.pyplot as plt

INPUT_FILE = "satellite/results/nyungwe_park_ndvi.tif"
OUTPUT_FILE = "satellite/results/nyungwe_park_ndvi_map.png"

with rasterio.open(INPUT_FILE) as src:
    ndvi = src.read(1, masked=True)
    bounds = src.bounds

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

ax.set_title("DIVE - Nyungwe National Park NDVI Map")
ax.set_xlabel("Easting")
ax.set_ylabel("Northing")

colorbar = plt.colorbar(image, ax=ax)
colorbar.set_label("NDVI")

plt.tight_layout()
plt.savefig(OUTPUT_FILE, dpi=200)
plt.close()

print("NDVI map created:", OUTPUT_FILE)
