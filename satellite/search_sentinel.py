
"""
DIVE - Real Sentinel-2 Image Search
Test location: Nyungwe National Park, Rwanda
"""

import requests

STAC_URL = "https://planetarycomputer.microsoft.com/api/stac/v1/search"

# Approximate geographical extent of Nyungwe National Park
NYUNGWE_BBOX = [
    28.977683,  # West
    -2.840067,  # South
    29.444583,  # East
    -2.270333   # North
]

search_request = {
    "collections": ["sentinel-2-l2a"],
    "bbox": NYUNGWE_BBOX,
    "datetime": "2026-09-14T00:00:00Z/2026-12-14T23:59:59Z",
    "limit": 100
}

response = requests.post(
    STAC_URL,
    json=search_request,
    timeout=60
)

response.raise_for_status()

data = response.json()
images = data.get("features", [])

print("\n========== DIVE SENTINEL-2 SEARCH ==========")
print("Location: Nyungwe National Park, Rwanda")
print("Satellite: Sentinel-2")
print("Images found:", len(images))

# Display the least cloudy available scenes first.
images.sort(
    key=lambda item: (
        item.get("properties", {}).get("eo:cloud_cover", 100)
    )
)

for item in images[:10]:

    properties = item.get("properties", {})

    print("\nImage ID:", item["id"])
    print("Date:", properties.get("datetime"))
    print(
        "Cloud cover:",
        properties.get("eo:cloud_cover"),
        "%"
    )

    print("Available bands:", [
        band for band in ("B04", "B08")
        if band in item.get("assets", {})
    ])
