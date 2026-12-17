# Project memory

## Product intent & audience

- **DIVE**: a web app with an AI assistant (text chat + voice) and camera-based AI vision features ("Analyze" and "Live Vision").
- Goal is a publishable, production-ready app; user wants to ship now.
- End users sign in to access AI features; assistant usage is gated behind authentication.

## Brand personality & voice

- App brand: "DIVE". No explicit brand guidance recorded yet.

## Visual design & UX direction

- Existing chat/voice assistant UI and camera vision UI are final; backend was built to match the frontend's expected streaming response format (no frontend redesign needed).

## Decisions, constraints & rationale

- Stack: Python/FastAPI backend, frontend served by the same app. Supabase skill patterns do **not** apply (no database changes needed).
- Auth: Firebase — frontend issues Firebase ID tokens; backend verifies them via `verify_firebase_id_token` before AI calls. Firebase Admin credentials required as hosting secrets (store securely; never commit or paste keys into chat).
- AI: Gemini via API, with `GEMINI_API_KEY` as a required hosting secret. Without it, the site loads but the assistant shows "AI not connected".
- Added `/api/assistant` endpoint: accepts JSON and multipart bodies (single route), verifies the Firebase token, forwards conversation to Gemini, streams responses back. Rate-limited to control AI costs.
- Fixed `requirements.txt`: original pins referenced nonexistent versions (deployment blocker); replaced with installable ranges, added `firebase-admin` and the Gemini client dependency.
- Test suite: 34 tests total (27 pre-existing + 7 assistant tests covering auth rejection, request validation, and stubbed Gemini flow). Test stubbing must patch names in `api`'s namespace (import-into-namespace pattern), not the source module.
- README updated to describe the finished app rather than warn it is incomplete.
- **Hosting constraint (verified)**: Bolt's Publish button only supports JavaScript backends — Python apps are not compatible. Deployment must go through an external host.
- Recommended deployment paths: Render or Railway (easiest, free tier, GitHub import, secrets via dashboard) or Google Cloud Run / Fly.io (project has a Dockerfile they accept as-is). Next steps agreed: download project → push to GitHub → import into chosen host → set secrets in host's dashboard. Agent cannot press publish or handle credentials on the user's behalf.

## Open questions & assumptions

- Assistant conversation history/persistence not stored (no database); may be wanted later.
- Unconfirmed: hosting provider choice (Render/Railway/Cloud Run/Fly.io), Gemini model choice/tuning, usage quotas beyond basic rate limiting.
- Assumed Firebase Admin credentials and `GEMINI_API_KEY` will be set in the chosen host's secret manager before go-live.