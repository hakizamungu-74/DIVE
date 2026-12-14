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

### API
Provides HTTP endpoints, authentication and request handling.

### Carbon
Calculates estimated carbon stock and CO2 equivalent from supplied
biomass values.

### Satellite
Discovers and processes Sentinel-2 imagery, calculates NDVI
and generates satellite maps.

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

## 9. Project Storage Tests

The project storage tests use temporary SQLite databases and do not modify
the configured application database. Run the complete test suite with:

```bash
python -m unittest discover -s tests -v
```
