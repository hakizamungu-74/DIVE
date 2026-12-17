# DIVE — System Architecture

**Version:** 0.1.0

## 1. System Overview

DIVE is an environmental intelligence platform built around
a Python backend and modular environmental analysis components.

## 2. Technology Stack

| Layer | Technology |
|---|---|
| Backend API | FastAPI |
| Application server | Uvicorn |
| Programming language | Python |
| Containerization | Docker |
| Numerical processing | NumPy |
| Satellite processing | Rasterio |
| Satellite data discovery | PySTAC Client |
| Satellite data provider | Planetary Computer |
| AI integration | Google Gemini |
| Project storage | SQLite |

## 3. Backend Components

### Core
Responsible for coordinating requests and checking component status.

### Project Storage Foundation
The `core/database.py` module provides the reusable SQLite connection,
directory creation, and schema initialization. It uses `DIVE_DB_PATH`
when configured and otherwise defaults to `data/dive.db`.

The `core/project_store.py` module provides validated project creation,
retrieval, listing, and status updates. It stores project records and a
timestamped project history in SQLite. It does not connect to external
services or store API keys or secrets.

The initial project types are `carbon`, `conservation`, `biodiversity`,
`forest`, and `environmental_risk`. Initial statuses are `draft`, `active`,
`paused`, `completed`, and `archived`. Status transitions are validated.
Allowed transitions are `draft` to `active`/`archived`, `active` to
`paused`/`completed`/`archived`, `paused` to `active`/`completed`/`archived`,
and `completed` to `archived`.

### MVP Module Storage
The database initializer also creates tables for:
- Illustrative carbon market references
- Carbon project lifecycle and history
- Biodiversity species and observations
- Forest NDVI analyses
- Environmental risk assessments
- Conservation projects, tasks, progress and history

All module SQL uses parameterized queries. Module storage remains separate
from API routes and external services.

### API
Provides HTTP endpoints, authentication and request handling.

### Carbon
Calculates estimated carbon stock and CO2 equivalent from supplied
biomass values.

### Satellite
Discovers and processes Sentinel-2 imagery, calculates NDVI
and generates satellite maps.

### Carbon Market
Stores illustrative market reference records and estimates values from
supplied eligible credit quantities. It does not provide live quotes.

### Carbon Projects
Tracks ordered project stages from draft through sale and records project
updates/history. It does not verify or issue credits.

### Biodiversity
Stores species information and observations. Recorded observations and AI
predictions are explicitly distinguished.

### Forest
Compares two supplied NDVI datasets and summarizes vegetation-index trends.
NDVI alone does not prove deforestation or recovery.

### Environmental Risk
Applies transparent weighted rules to supplied wildfire, drought, flood and
land-degradation indicators. Results are preliminary assessments.

### Conservation
Stores conservation objectives, budgets, tasks, progress and simple reports.

### Intelligence
Provides the planned AI explanation and environmental reasoning layer.

### Voice
Reserved for future voice input and spoken response functionality.

## 4. Request Flow

1. A client sends an HTTP request.
2. The API receives and validates the request.
3. Authentication is checked for protected endpoints.
4. The request is passed to the appropriate component.
5. The component processes the supplied data.
6. The API returns the result to the client.

## 5. Current API Endpoints

| Method | Endpoint | Function |
|---|---|---|
| GET | / | System status |
| GET | /health | Component status |
| POST | /analyze | Environmental analysis |
| GET | /satellite/nyungwe/map | Nyungwe satellite map |
| POST | /carbon-market/references | Create illustrative reference |
| GET | /carbon-market/references | List references |
| POST | /carbon-market/valuation | Estimate valuation |
| POST | /carbon-projects | Create carbon project |
| GET | /carbon-projects/{project_id} | Retrieve carbon project |
| POST | /carbon-projects/{project_id}/stage | Advance stage |
| POST | /carbon-projects/{project_id}/updates | Record update |
| GET | /carbon-projects/{project_id}/history | Retrieve history |
| POST | /biodiversity/species | Create species |
| GET | /biodiversity/species | List species |
| POST | /biodiversity/observations | Create observation |
| POST | /biodiversity/observations/search | Search observations |
| GET | /biodiversity/observations/{observation_id} | Retrieve observation |
| POST | /forest/analyze | Analyze supplied NDVI datasets |
| POST | /environmental-risk/assess | Assess supplied indicators |
| POST | /conservation/projects | Create conservation project |
| GET | /conservation/projects/{project_id} | Retrieve project |
| POST | /conservation/projects/{project_id}/tasks | Add task |
| POST | /conservation/tasks/{task_id}/complete | Complete task |
| POST | /conservation/projects/{project_id}/progress | Record progress |
| GET | /conservation/projects/{project_id}/summary | Retrieve summary |
| GET | /conservation/projects/{project_id}/report | Generate report |

Protected endpoints require an X-API-Key header.

## 6. Security Principles

- Keep API keys outside source code.
- Store production secrets on the server.
- Never expose backend credentials in browser JavaScript.
- Authenticate protected API requests.
- Apply request rate limits.
- Use HTTPS in production.
- Restrict access according to applicable provider terms.

## 7. Planned Architecture

Future development will connect:
- Website frontend to the backend API.
- Environmental analysis to the intelligence layer.
- Voice input and output to the intelligence layer.
- Additional satellite and environmental datasets.

## 8. Important Limitations

The current architecture is a development system.
It is not yet a fully deployed production platform.

Satellite and carbon outputs must be interpreted
according to their documented scientific limitations.
MVP module outputs are supplied-record or rule-based results. They are not
live market quotes, verified forecasts, external biodiversity data,
credit verification, or proof of deforestation/recovery.

## 9. Project Storage Tests

The project storage tests use temporary SQLite databases and do not modify
the configured application database. Run the complete test suite with:

```bash
python -m unittest discover -s tests -v
```
