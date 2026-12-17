
import os
import json
import numpy as np
import planetary_computer
import pystac_client
import rasterio

from rasterio.enums import Resampling
from rasterio.vrt import WarpedVRT
from rasterio.warp import transform_bounds, transform_geom
from rasterio.windows import from_bounds, Window
from rasterio.mask import mask


CATALOG_URL = "https://planetarycomputer.microsoft.com/api/stac/v1"

BBOX = [
    28.977683, -2.840067,
    29.444583, -2.270333
]


def analyze_nyungwe():

    boundary_file = "satellite/results/nyungwe_boundary.geojson"

    with open(boundary_file, "r") as file:
        boundary = json.load(file)

    geometries_wgs84 = [
        feature["geometry"]
        for feature in boundary["features"]
        if feature.get("geometry")
    ]

    if not geometries_wgs84:
        raise RuntimeError("Nyungwe boundary is empty.")

    catalog = pystac_client.Client.open(
        CATALOG_URL,
        modifier=planetary_computer.sign_inplace
    )

    search = catalog.search(
        collections=["sentinel-2-l2a"],
        bbox=BBOX,
        datetime="2026-09-14/2026-12-14",
        query={"eo:cloud_cover": {"lt": 40}},
        max_items=100
    )

    items = list(search.items())

    if not items:
        raise RuntimeError("No satellite scenes found.")

    items.sort(
        key=lambda item: item.properties.get(
            "eo:cloud_cover", 100
        )
    )

    scene = items[0]

    def read_band(asset_name):

        asset = scene.assets.get(asset_name)

        if asset is None:
            raise RuntimeError(f"Missing band: {asset_name}")

        with rasterio.open(asset.href) as src:

            bounds = transform_bounds(
                "EPSG:4326", src.crs, *BBOX
            )

            window = from_bounds(
                *bounds, transform=src.transform
            )

            window = window.round_offsets().round_lengths()
            window = window.intersection(
                Window(0, 0, src.width, src.height)
            )

            pixels = src.read(1, window=window)

            return (
                pixels,
                src.window_transform(window),
                src.crs
            )

    red, transform, crs = read_band("B04")
    nir, _, _ = read_band("B08")

    if red.shape != nir.shape:
        raise ValueError("Satellite bands have different dimensions.")

    scl_asset = scene.assets.get("SCL")

    if scl_asset is None:
        raise RuntimeError("SCL band is missing.")

    with rasterio.open(scl_asset.href) as scl_src:

        with WarpedVRT(
            scl_src,
            crs=crs,
            transform=transform,
            width=red.shape[1],
            height=red.shape[0],
            resampling=Resampling.nearest
        ) as scl_vrt:

            scl = scl_vrt.read(1)

    excluded_classes = [0, 1, 3, 7, 8, 9, 10, 11]

    cloud_free = ~np.isin(scl, excluded_classes)

    valid = (
        (red > 0)
        & (nir > 0)
        & cloud_free
    )

    denominator = nir.astype(float) + red.astype(float)

    ndvi = np.full(red.shape, np.nan, dtype=np.float32)

    np.divide(
        nir.astype(float) - red.astype(float),
        denominator,
        out=ndvi,
        where=valid & (denominator != 0)
    )

    ndvi = np.clip(ndvi, -1, 1)

    os.makedirs("satellite/results", exist_ok=True)

    # Save the full analysis raster.
    full_file = "satellite/results/nyungwe_ndvi.tif"

    profile = {
        "driver": "GTiff",
        "height": ndvi.shape[0],
        "width": ndvi.shape[1],
        "count": 1,
        "dtype": "float32",
        "crs": crs,
        "transform": transform,
        "nodata": np.nan,
        "compress": "deflate"
    }

    with rasterio.open(full_file, "w", **profile) as dst:
        dst.write(ndvi, 1)

    # Clip analysis to the park boundary.
    with rasterio.open(full_file) as src:

        geometries = [
            transform_geom("EPSG:4326", src.crs, geometry)
            for geometry in geometries_wgs84
        ]

        clipped, clipped_transform = mask(
            src,
            geometries,
            crop=True,
            filled=False
        )

        park_ndvi = clipped[0]

    park_valid = (
        ~np.ma.getmaskarray(park_ndvi)
        & np.isfinite(park_ndvi.data)
    )

    if not np.any(park_valid):
        raise RuntimeError("No valid NDVI pixels inside the park.")

    mean_ndvi = float(np.mean(park_ndvi.data[park_valid]))

    park_data = np.where(
        park_valid,
        park_ndvi.data,
        np.nan
    ).astype("float32")

    clipped_profile = profile.copy()

    clipped_profile.update(
        height=park_data.shape[0],
        width=park_data.shape[1],
        transform=clipped_transform
    )

    park_file = "satellite/results/nyungwe_park_ndvi.tif"

    with rasterio.open(park_file, "w", **clipped_profile) as dst:
        dst.write(park_data, 1)

    return {
        "success": True,
        "park": "Nyungwe National Park",
        "scene_id": scene.id,
        "acquisition_date": scene.datetime.isoformat(),
        "scene_cloud_cover_percent": scene.properties.get(
            "eo:cloud_cover"
        ),
        "mean_ndvi": round(mean_ndvi, 4),
        "valid_pixels": int(np.count_nonzero(park_valid)),
        "raster_file": park_file,
        "limitations": [
            "Scene cloud cover is not the same as park-level cloud cover.",
            "SCL masking is preliminary.",
            "NDVI alone cannot establish biodiversity or deforestation."
        ]
    }


if __name__ == "__main__":
    print(analyze_nyungwe())
