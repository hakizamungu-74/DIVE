# DIVE — Development Log

## 14 December 2026

### Documentation system
- Created the docs directory.
- Created PROJECT_STATUS.md to record the current project state.
- Started DIVE Development & Documentation System (DIVE-DDS).

### API and deployment preparation
- Built the FastAPI application.
- Added API-key authentication.
- Added request rate limiting.
- Created a Dockerfile for container deployment.
- Tested the API inside Docker.

### Carbon module
- Tested carbon calculations using supplied biomass estimates.
- Confirmed carbon fraction of 0.47.
- Confirmed CO2e conversion using 44/12.

### Satellite module
- Retrieved Sentinel-2 imagery for Nyungwe National Park.
- Processed satellite imagery using Rasterio.
- Calculated NDVI.
- Generated a Nyungwe NDVI map.
- Tested the protected map endpoint.

### Current development priorities
- Organize project documentation.
- Prepare secure frontend integration.
- Continue intelligence integration testing.
- Develop the voice assistant.
- Prepare production deployment.

## 14 December 2026 — MVP Module Implementation

### SQLite foundation
- Added reusable SQLite connection and schema initialization.
- Added project storage and timestamped project history.
- Added module tables for carbon market, carbon projects, biodiversity,
  forest, environmental risk and conservation records.

### MVP modules
- Added illustrative carbon market reference storage and valuation.
- Added carbon project lifecycle tracking and update history.
- Added biodiversity species and observation storage.
- Added supplied NDVI dataset comparison with existing satellite NDVI reuse.
- Added transparent rule-based environmental risk assessments.
- Added conservation project, task, progress and report storage.

### Integration
- Integrated all six modules into `DIVECore`.
- Added protected FastAPI endpoints with Pydantic request validation.
- Preserved existing carbon, satellite, root, health and analyze behavior.

### Verification
- Added automated tests for every module and protected API integration.
- Ran the complete test suite: 25 tests passed.

### Limitations
- Carbon market prices are illustrative samples.
- Carbon project tracking does not verify or issue credits.
- Forest and risk results remain preliminary.
- Biodiversity records are supplied records, not live external data.

