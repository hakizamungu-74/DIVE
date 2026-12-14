# DIVE — Test Results

**Date:** 14 December 2026
**Version:** 0.1.0

## 1. API Tests

| Test | Result |
|---|---|
| Root endpoint | PASS |
| API-key authentication | PASS |
| Authenticated health endpoint | PASS |
| Docker container startup | PASS |

Root response:

    {"system":"DIVE","status":"online","version":"0.1.0"}

## 2. Carbon Test

**Input:** 100 tonnes of dry biomass.

| Measurement | Result |
|---|---:|
| Carbon fraction | 0.47 |
| Carbon stock | 47 tonnes C |
| CO2 equivalent | 172.33 tonnes CO2e |

**Result:** PASS

Limitation: The calculation uses supplied biomass estimates.
It does not independently measure biomass or verify carbon credits.

## 3. Satellite Test

**Location:** Nyungwe National Park  
**Satellite:** Sentinel-2B

| Measurement | Result |
|---|---:|
| Mean NDVI | 0.4526 |
| Valid pixels | 4,549,590 |
| Scene cloud cover | 12.417629% |
| Analysis endpoint | PASS |
| Map endpoint HTTP status | 200 |
| Map format | PNG |

**Result:** PASS

Limitations:
- Scene cloud cover is not park-level cloud cover.
- SCL cloud masking is preliminary.
- NDVI alone cannot establish biodiversity or deforestation.

## 4. Tests Still Required

- Gemini integration and error handling.
- Voice assistant functionality.
- Additional satellite locations.
- Frontend-to-backend integration.
- Production security and reliability.
- Production hosting.

## 5. DIVE MVP Module Tests

**Date:** 14 December 2026
**Command:** `python -m unittest discover -s tests -v`

| Test area | Result |
|---|---|
| Existing carbon calculator | PASS |
| SQLite project storage foundation | PASS |
| Carbon market storage and valuation | PASS |
| Carbon project lifecycle/history | PASS |
| Biodiversity species and observations | PASS |
| Forest NDVI comparison | PASS |
| Environmental risk rules | PASS |
| Conservation projects/tasks/progress/report | PASS |
| Protected FastAPI MVP integration | PASS |

**Complete suite:** 25 tests passed, 0 failures.

The module tests use temporary SQLite databases and do not modify the
configured application database.

## 6. MVP Limitations

- Carbon market prices are illustrative samples, not live market quotes.
- Valuation does not verify credit eligibility or issuance.
- Carbon project lifecycle tracking does not verify or issue credits.
- Biodiversity records are supplied records; AI predictions are labeled.
- Forest results compare supplied NDVI datasets only.
- Environmental risk results are preliminary rule-based assessments.
- Conservation reports summarize supplied project records.

## 7. Verification Policy

Only tests actually executed and observed should be marked PASS.
New tests must include their input, expected result and actual result.
