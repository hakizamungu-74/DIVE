# DIVE — Project Status

**Version:** 0.1.0
**Date:** 14 December 2026
**Project:** DIVE Environmental Intelligence

## 1. Project Overview

DIVE is an environmental intelligence platform designed to support
environmental analysis, conservation research and carbon project work.

## 2. Current Architecture

- API: FastAPI
- Server: Uvicorn
- Containerization: Docker
- Carbon: Python carbon calculator
- Satellite: Sentinel-2 analysis using Rasterio
- Intelligence: Gemini integration under development
- Voice: Under development

## 3. Verified Features

### API
- Root endpoint responds successfully.
- API-key authentication works.
- Health endpoint works with authentication.
- Docker container runs successfully.

### Carbon
- Carbon calculation endpoint works.
- Carbon fraction used: 0.47.
- CO2 equivalent calculated using 44/12.

### Satellite
- Sentinel-2 Nyungwe analysis works in Docker.
- Mean NDVI result: 0.4526.
- Valid pixels: 4,549,590.
- Nyungwe map endpoint returns HTTP 200.
- Satellite map returned as PNG.

## 4. Important Scientific Limitations

- Carbon calculations depend on supplied biomass estimates.
- Carbon calculations do not independently measure biomass.
- NDVI alone cannot establish biodiversity or deforestation.
- Satellite cloud masking is preliminary.
- Scene cloud cover is not park-level cloud cover.

## 5. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | System status |
| GET | /health | Component status |
| POST | /analyze | Environmental analysis |
| GET | /satellite/nyungwe/map | Nyungwe NDVI map |

Protected endpoints require X-API-Key authentication.

## 6. Development Status

- Core API: Tested
- Carbon: Tested
- Nyungwe satellite analysis: Tested
- Satellite map delivery: Tested
- Gemini intelligence: Requires further testing and authorized configuration
- Voice assistant: Under development
- Frontend integration: Pending
- Public deployment: Pending

## 7. Next Priorities

1. Prepare secure backend integration for the frontend.
2. Complete Gemini integration testing under applicable provider terms.
3. Develop and test voice functionality.
4. Prepare secure production hosting.
5. Continue expanding environmental analysis capabilities.

## 8. Development Principle

Every new feature must be implemented, tested, documented and
saved in version control before being considered complete.
