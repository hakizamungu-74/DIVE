# DIVE — Unified Environmental Intelligence Platform

DIVE is one application with one Python/FastAPI backend: the environmental
API, its six analysis modules and the DIVE web interface, all served from
`api.py`.

## What is integrated

- DIVE FastAPI environmental API with six environmental modules
  (carbon market, carbon projects, biodiversity, forest, environmental
  risk, conservation).
- The DIVE web interface served from the same FastAPI application:
  homepage, profile page, JavaScript and styles.
- The assistant endpoint `/api/assistant` on the same origin:
  - Firebase ID-token verification with server-side authorization.
  - Gemini generation (`gemini-2.5-flash`) with a sustainability-grounded
    system prompt.
  - NDJSON event responses (`activity`, `delta`, `result`) that the web
    interface already understands.
  - Attachment support (images, text, PDF) sent as multipart form data.
  - Rate limited to 10 requests per minute per client address.

## Environment

Set secrets only in your hosting provider's secret configuration, never in
committed source files.

- `DIVE_API_KEY` — protects the existing environmental API routes
  (`X-API-Key` header). Never put this key in browser JavaScript or HTML.
- `GEMINI_API_KEY` — enables the `/api/assistant` AI responses. Without it
  the endpoint returns HTTP 503 and the web interface shows an
  "AI not connected" state.
- Firebase Admin credentials (`FIREBASE_CREDENTIALS` or
  `GOOGLE_APPLICATION_CREDENTIALS`) — used to verify the web interface's
  sign-in tokens on the server.

## Run locally

    python -m pip install -r requirements.txt
    python -m uvicorn api:app --host 0.0.0.0 --port 8000

Open the served URL. The homepage displays the DIVE interface. The profile
page is available at `/profile.html`.

## Verification

    python -m unittest discover -s tests -v

The suite covers frontend serving, the environmental modules and the
`/api/assistant` contract (authentication, validation, event stream shape
and the missing-Gemini-key case). Assistant tests stub the network calls,
so the suite runs offline.

## Remaining known gaps

The following features are not part of the FastAPI backend yet: Firestore
account/profile sync, subscription entitlements and usage limits, task
scheduling, and live-speech backend routes. The web interface degrades
gracefully when these are absent, and the assistant works without them.
