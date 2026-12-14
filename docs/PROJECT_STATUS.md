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
- SQLite: Reusable project and MVP module storage
- MVP modules: Carbon market, carbon projects, biodiversity, forest,
  environmental risk and conservation project management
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

### SQLite Foundation
- `DIVE_DB_PATH` selects the database; default is `data/dive.db`.
- Project records and project history persist in SQLite.
- Module records are stored in separate tables.
- Database directories and tables are created safely.

### DIVE MVP Modules
- Carbon market: stores illustrative reference records and estimates values
  from supplied eligible credit quantities.
- Carbon projects: creates projects, advances ordered lifecycle stages and
  records project updates/history.
- Biodiversity: stores species records and distinguishes recorded observations
  from explicitly labeled AI predictions.
- Forest: compares two supplied NDVI datasets and summarizes change.
- Environmental risk: applies transparent supplied-indicator rules for
  wildfire, drought, flood and land degradation.
- Conservation: stores objectives, budgets, tasks, progress and simple reports.

The module APIs are protected by `X-API-Key` authentication and are
integrated into `DIVECore`.

## 4. Important Scientific Limitations

- Carbon calculations depend on supplied biomass estimates.
- Carbon calculations do not independently measure biomass.
- NDVI alone cannot establish biodiversity or deforestation.
- Satellite cloud masking is preliminary.
- Scene cloud cover is not park-level cloud cover.
- Carbon market prices are illustrative sample values, not live quotes.
- Carbon market valuation does not verify credit eligibility or issuance.
- Carbon project lifecycle tracking does not verify or issue carbon credits.
- Biodiversity records are supplied records; they are not external live data.
- AI predictions are explicitly labeled and are not recorded observations.
- Forest NDVI change alone does not prove deforestation or forest recovery.
- Environmental risk results are preliminary rule-based assessments, not
  verified forecasts or emergency warnings.
- Conservation reports summarize supplied records only.

## 5. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | System status |
| GET | /health | Component status |
| POST | /analyze | Environmental analysis |
| GET | /satellite/nyungwe/map | Nyungwe NDVI map |
| POST | /carbon-market/references | Create illustrative market reference |
| GET | /carbon-market/references | List market references |
| POST | /carbon-market/valuation | Estimate illustrative valuation |
| POST | /carbon-projects | Create carbon project |
| GET | /carbon-projects/{project_id} | Retrieve carbon project |
| POST | /carbon-projects/{project_id}/stage | Advance lifecycle stage |
| POST | /carbon-projects/{project_id}/updates | Record project update |
| GET | /carbon-projects/{project_id}/history | Retrieve project history |
| POST | /biodiversity/species | Create species record |
| GET | /biodiversity/species | List species records |
| POST | /biodiversity/observations | Create observation/prediction |
| POST | /biodiversity/observations/search | Search observations |
| GET | /biodiversity/observations/{observation_id} | Retrieve observation |
| POST | /forest/analyze | Compare two NDVI datasets |
| POST | /environmental-risk/assess | Create preliminary risk assessment |
| POST | /conservation/projects | Create conservation project |
| GET | /conservation/projects/{project_id} | Retrieve conservation project |
| POST | /conservation/projects/{project_id}/tasks | Add task |
| POST | /conservation/tasks/{task_id}/complete | Complete task |
| POST | /conservation/projects/{project_id}/progress | Record progress |
| GET | /conservation/projects/{project_id}/summary | Retrieve summary |
| GET | /conservation/projects/{project_id}/report | Generate report |

Protected endpoints require X-API-Key authentication.

## 6. Development Status

- Core API: Tested
- Carbon: Tested
- Nyungwe satellite analysis: Tested
- Satellite map delivery: Tested
- SQLite foundation: Tested
- Six MVP module operations: Tested
- Protected MVP API routes: Tested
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

## 8. Automated Test Status

The complete test suite currently contains 25 passing tests:

```bash
python -m unittest discover -s tests -v
```

## 9. Development Principle

Every new feature must be implemented, tested, documented and
saved in version control before being considered complete.
