
"""
DIVE - Official Nyungwe Park Boundary
Source: Rwanda national parks geodata service
"""

import json
import requests
import os

QUERY_URL = (
    "https://geodata.rw/server/rest/services/"
    "basemap/National_Parks/FeatureServer/0/query"
)

params = {
    "where": "UPPER(areaname) LIKE '%NYUNGWE%'",
    "outFields": "*",
    "returnGeometry": "true",
    "outSR": "4326",
    "f": "geojson"
}

response = requests.get(
    QUERY_URL,
    params=params,
    timeout=60
)

response.raise_for_status()

data = response.json()

if "error" in data:
    raise RuntimeError(data["error"])

features = data.get("features", [])

if not features:
    raise RuntimeError(
        "No Nyungwe boundary found in the government dataset."
    )

# Keep only features whose name identifies Nyungwe.
nyungwe_features = [
    feature for feature in features
    if "NYUNGWE" in (
        feature.get("properties", {})
        .get("areaname", "")
        .upper()
    )
]

if not nyungwe_features:
    raise RuntimeError(
        "The returned features did not identify Nyungwe."
    )

output = {
    "type": "FeatureCollection",
    "features": nyungwe_features
}

os.makedirs("satellite/results", exist_ok=True)

output_file = (
    "satellite/results/nyungwe_boundary.geojson"
)

with open(output_file, "w") as file:
    json.dump(output, file)

print("========== DIVE OFFICIAL BOUNDARY ==========")
print("Matching features:", len(nyungwe_features))

for feature in nyungwe_features:
    properties = feature.get("properties", {})
    print("Park:", properties.get("areaname"))
    print("Designation:", properties.get("designate"))

print("Boundary saved:", output_file)
