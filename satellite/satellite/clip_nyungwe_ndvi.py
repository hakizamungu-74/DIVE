
import json
import os
import numpy as np
import rasterio
from rasterio.mask import mask
from rasterio.warp import transform_geom

IMAGE_FILE = "satellite/results/nyungwe_ndvi.tif"
BOUNDARY_FILE = "satellite/results/nyungwe_boundary.geojson"
OUTPUT_FILE = "satellite/results/nyungwe_park_ndvi.tif"

# Load the official park boundary
with open(BOUNDARY_FILE, "r") as file:
    boundary = json.load(file)

features = boundary.get("features", [])

if not features:
    raise ValueError("No boundary features found.")

with rasterio.open(IMAGE_FILE) as src:

    # Convert boundary coordinates to the satellite image CRS
    geometries = [
        transform_geom("EPSG:4326", src.crs, feature["geometry"])
        for feature in features
        if feature.get("geometry")
    ]

    if not geometries:
        raise ValueError("No valid boundary geometries found.")

    # Keep only satellite pixels inside the park boundary
    clipped, transform = mask(
        src,
        geometries,
        crop=True,
        filled=False
    )

    ndvi = clipped[0]
    valid = (~np.ma.getmaskarray(ndvi)) & np.isfinite(ndvi.data)

    if not np.any(valid):
        raise ValueError("No valid NDVI pixels inside the boundary.")

    mean_ndvi = float(np.mean(ndvi.data[valid]))

    # Save the clipped NDVI image
    output_data = np.where(
        valid,
        ndvi.data,
        np.nan
    ).astype("float32")

    profile = src.profile.copy()
    profile.update(
        height=output_data.shape[0],
        width=output_data.shape[1],
        transform=transform,
        dtype="float32",
        count=1,
        nodata=np.nan
    )

    os.makedirs("satellite/results", exist_ok=True)

    with rasterio.open(OUTPUT_FILE, "w", **profile) as dst:
        dst.write(output_data, 1)

print("========== NYUNGWE PARK NDVI ==========")
print("Valid pixels:", int(np.count_nonzero(valid)))
print("Mean NDVI:", round(mean_ndvi, 4))
print("Saved:", OUTPUT_FILE)
