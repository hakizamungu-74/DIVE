# DIVE — Development Roadmap

## Phase 1: Core Platform
- [x] Build FastAPI application.
- [x] Implement API-key authentication.
- [x] Add request rate limiting.
- [x] Build Docker container.
- [x] Test API inside Docker.

## Phase 2: Environmental Analysis
- [x] Build carbon calculation module.
- [x] Process Sentinel-2 imagery.
- [x] Calculate NDVI.
- [x] Generate Nyungwe NDVI map.
- [ ] Expand satellite analysis to additional locations.
- [ ] Improve cloud and shadow masking.
- [ ] Add more environmental indicators.

## Phase 2A: DIVE MVP Modules
- [x] Implement illustrative carbon market reference storage and valuation.
- [x] Implement carbon project lifecycle tracking and history.
- [x] Implement biodiversity species and observation records.
- [x] Implement supplied NDVI dataset comparison.
- [x] Implement rule-based environmental risk assessments.
- [x] Implement conservation project, task, progress and report records.
- [x] Integrate all six modules with `DIVECore` and protected API routes.
- [x] Add automated tests for every module.
- [ ] Add live external data providers where authorized.
- [ ] Add production-grade validation and persistence operations.

## Phase 3: Intelligence
- [ ] Complete Gemini integration testing.
- [ ] Connect intelligence to environmental analysis.
- [ ] Produce clear explanations of analysis results.
- [ ] Test failure handling and API limits.

## Phase 3A: MVP Data Quality
- [ ] Add source provenance and data-quality workflows.
- [ ] Add model/prediction confidence metadata.
- [ ] Add report and export formats.
- [ ] Add asynchronous processing for heavier analyses.

## Phase 4: Voice Assistant
- [ ] Define voice assistant requirements.
- [ ] Implement speech input.
- [ ] Implement spoken responses.
- [ ] Test voice functionality.

## Phase 5: Website Integration
- [ ] Review the partner's frontend.
- [ ] Define secure backend communication.
- [ ] Connect frontend to DIVE API.
- [ ] Test complete user workflows.

## Phase 6: Production Preparation
- [ ] Select secure hosting.
- [ ] Configure production secrets.
- [ ] Establish access restrictions and account compliance.
- [ ] Test security and reliability.
- [ ] Deploy a controlled release.

## Development Rule

A task is complete only after implementation, testing,
documentation and version-control review.
