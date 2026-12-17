
"""
DIVE - Sentinel-2 Satellite Image Downloader
Test site: Nyungwe National Park, Rwanda
"""

import planetary_computer
import pystac_client

CATALOG_URL = "https://planetarycomputer.microsoft.com/api/stac/v1"

BBOX = [
    28.977683,
    -2.840067,
    29.444583,
    -2.270333
]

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
    raise RuntimeError("No suitable satellite images found.")

items.sort(
    key=lambda item: item.properties.get(
        "eo:cloud_cover", 100
    )
)

best_image = items[0]

print("========== DIVE SATELLITE DOWNLOAD ==========")
print("Selected image:", best_image.id)
print("Acquisition date:", best_image.datetime)
print(
    "Cloud cover:",
    best_image.properties.get("eo:cloud_cover"),
    "%"
)

print("\nAvailable bands:")

for band in ["B04", "B08"]:
    asset = best_image.assets.get(band)

    if asset is None:
        raise RuntimeError(f"Missing satellite band: {band}")

    print(band, "ready")

print("\nSatellite image selected successfully.")
print("Next: retrieve and analyse the image pixels.")
