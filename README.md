# DIVE — Unified Environmental Intelligence Platform

DIVE is being consolidated into one application and one Python/FastAPI backend.

## Current consolidation branch

Branch: `feature/unified-dive-platform`

This branch currently:
- Preserves the existing DIVE FastAPI environmental API and its six environmental modules.
- Imports the SUS/DIVE web interface into `frontend/`.
- Serves the homepage, profile page, JavaScript and styles from the same FastAPI application.
- Changes the assistant endpoint configuration to the same-origin path `/api/assistant`, removing the old Codespaces URL.

## Important: migration is not yet complete

The frontend is now hosted by FastAPI, but the following SUS backend services still need to be migrated from Node/Express into Python/FastAPI before the website is fully functional as one backend:

1. Gemini assistant streaming and request orchestration.
2. Firebase ID-token verification and server-side authorization.
3. Firestore account/profile, consent and notification services.
4. Subscription entitlements and usage limits.
5. Task creation, scheduling, retries and task actions.
6. Voice/live-speech backend routes.
7. Frontend API contract tests and end-to-end tests.

Do not deploy this branch as a completed production migration. The existing environmental API still uses server API-key protection; never put that key in browser JavaScript or HTML.

## Run in GitHub Codespaces

    python -m pip install -r requirements.txt
    python -m uvicorn api:app --host 0.0.0.0 --port 8000

Open the forwarded port 8000 URL. The homepage should display the DIVE interface. The profile page is available at `/profile.html`.

## Environment

Set secrets only in Codespaces Secrets / environment configuration, never in committed source files. Existing DIVE API routes require `DIVE_API_KEY` and the `X-API-Key` header.

The imported interface still requires the SUS Firebase project configuration and backend routes. Those are migration work, not evidence that authentication or Gemini is already connected in this branch.

## Verification

    python -m unittest discover -s tests -v

Frontend-serving smoke tests are in `tests/test_frontend.py`. Full UI-to-backend, Firebase, Gemini and task workflows remain to be verified after their migration.
