
"""
DIVE - Backend API
Version 0.1.0
"""

import json
import os
import secrets
from pathlib import Path

from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    Header,
    Request,
    UploadFile
)
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from intelligence.assistant import (
    MAX_FILES_PER_REQUEST,
    AssistantRequestError,
    assistant_answer_events,
    generate_assistant_answer,
    parse_assistant_request,
    verify_firebase_id_token,
)

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from core.ai_core import DIVECore

app = FastAPI(
    title="DIVE Environmental Intelligence API",
    description="API for DIVE environmental analysis.",
    version="0.1.0"
)
limiter = Limiter(key_func=get_remote_address)

app.state.limiter = limiter
app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)
dive = DIVECore()
API_KEY = os.getenv("DIVE_API_KEY")


class CarbonMarketReferenceRequest(BaseModel):
    market: str
    price: float = Field(gt=0)
    currency: str
    unit: str
    source: str
    reference_date: str


class CarbonMarketValuationRequest(BaseModel):
    eligible_credit_quantity: float = Field(gt=0)
    market_reference_id: str


class CarbonProjectCreateRequest(BaseModel):
    project_name: str
    description: str = ""
    location: str = ""


class CarbonProjectStageRequest(BaseModel):
    stage: str


class CarbonProjectUpdateRequest(BaseModel):
    update: str


class BiodiversitySpeciesRequest(BaseModel):
    common_name: str
    scientific_name: str
    category: str = ""
    conservation_status: str = ""
    source: str = ""


class BiodiversityObservationRequest(BaseModel):
    species_id: str
    location: str
    observation_date: str
    quantity: float = Field(gt=0)
    observer: str = ""
    evidence: str = ""
    observation_type: str = "recorded_observation"
    model_name: str = ""


class BiodiversityObservationSearchRequest(BaseModel):
    location: str | None = None
    species_id: str | None = None
    observation_type: str | None = None
    date_from: str | None = None
    date_to: str | None = None


class ForestAnalysisRequest(BaseModel):
    previous_ndvi: list[list[float]]
    current_ndvi: list[list[float]]
    location: str = ""


class EnvironmentalRiskRequest(BaseModel):
    hazard_type: str
    indicators: dict[str, float]
    location: str = ""
    assessment_date: str | None = None


class ConservationProjectRequest(BaseModel):
    project_name: str
    objective: str
    budget: float = Field(ge=0)
    location: str = ""


class ConservationTaskRequest(BaseModel):
    task_name: str
    description: str = ""
    due_date: str | None = None


class ConservationProgressRequest(BaseModel):
    progress_percent: float = Field(ge=0, le=100)
    note: str = ""
    record_date: str | None = None


def verify_api_key(x_api_key: str = Header(default=None)):

    if not API_KEY:
        raise HTTPException(
            status_code=500,
            detail="API authentication is not configured."
        )

    if not x_api_key or not secrets.compare_digest(
        x_api_key, API_KEY
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing API key."
        )

    return True


def verify_firebase_request(request: Request):
    """Require a valid Firebase ID token for web interface endpoints."""

    auth_header = request.headers.get("authorization", "")
    id_token = auth_header[7:] if auth_header.startswith("Bearer ") else None

    try:
        verify_firebase_id_token(id_token)
    except AssistantRequestError as error:
        raise HTTPException(
            status_code=error.status_code,
            detail={"error": {"message": str(error)}}
        )

    return True


def invoke_dive(component, action, payload):
    response = dive.process_request(
        component,
        {
            "action": action,
            "parameters": payload
        }
    )

    if response["success"]:
        return response

    error_code = response.get("error_code")

    if error_code == "not_found":
        status_code = 404
    elif error_code == "storage_error":
        status_code = 500
    else:
        status_code = 400

    raise HTTPException(
        status_code=status_code,
        detail=response["error"]
    )
MAP_FILE = Path("satellite/results/nyungwe_park_ndvi_map.png")


@app.get("/")
def home():
    index_file = Path(__file__).resolve().parent / "frontend" / "index.html"
    if not index_file.is_file():
        return {
            "system": "DIVE",
            "status": "online",
            "version": "0.1.0",
            "frontend": "not_installed"
        }
    return FileResponse(index_file, media_type="text/html")


@app.get("/health")
def health(
    authenticated: bool = Depends(verify_api_key)
):
    return dive.get_status()


@app.post("/analyze")
@limiter.limit("5/minute")
def analyze(
    request: Request,
    payload: dict,
    authenticated: bool = Depends(verify_api_key)
):

    component = payload.get("component")
    data = payload.get("data", {})

    return dive.process_request(component, data)

@app.get("/satellite/nyungwe/map")
def nyungwe_map(
    authenticated: bool = Depends(verify_api_key)
):

    if not MAP_FILE.is_file():
        raise HTTPException(
            status_code=404,
            detail="Nyungwe satellite map is not available."
        )

    return FileResponse(
        path=MAP_FILE,
        media_type="image/png",
        filename="nyungwe_ndvi_map.png"
    )


async def assistant_endpoint_logic(request: Request):
    """Shared handler for the /api/assistant web interface endpoint."""

    auth_header = request.headers.get("authorization", "")
    id_token = auth_header[7:] if auth_header.startswith("Bearer ") else None

    try:
        verify_firebase_id_token(id_token)

        content_type = request.headers.get("content-type", "")
        attachments = []

        if content_type.startswith("multipart/form-data"):
            form = await request.form()
            request_raw = form.get("request")
            if isinstance(request_raw, UploadFile):
                request_payload = json.loads(
                    (await request_raw.read()).decode("utf-8")
                )
            elif isinstance(request_raw, str):
                request_payload = json.loads(request_raw)
            else:
                raise AssistantRequestError(
                    "A 'request' JSON field is required."
                )

            uploads = form.getlist("files")
            if len(uploads) > MAX_FILES_PER_REQUEST:
                raise AssistantRequestError(
                    f"At most {MAX_FILES_PER_REQUEST} files can be attached."
                )
            for upload in uploads:
                if isinstance(upload, UploadFile):
                    attachments.append(
                        (await upload.read(), upload.filename or "")
                    )
        else:
            try:
                request_payload = await request.json()
            except Exception:
                raise AssistantRequestError(
                    "Request body must be valid JSON."
                )

        parsed = parse_assistant_request(request_payload, attachments)

        answer = generate_assistant_answer(parsed)

        events = "\n".join(assistant_answer_events(parsed, answer))
        return Response(
            content=events + "\n",
            media_type="application/x-ndjson"
        )

    except AssistantRequestError as error:
        raise HTTPException(
            status_code=error.status_code,
            detail={"error": {"message": str(error)}}
        )


@app.post("/api/assistant")
@limiter.limit("10/minute")
async def api_assistant(
    request: Request,
    _: None = Depends(verify_firebase_request),
):
    return await assistant_endpoint_logic(request)


@app.post("/carbon-market/references")
def create_carbon_market_reference(
    payload: CarbonMarketReferenceRequest,
    authenticated: bool = Depends(verify_api_key)
):
    return invoke_dive(
        "carbon_market",
        "create_reference",
        payload.model_dump()
    )


@app.get("/carbon-market/references")
def list_carbon_market_references(
    authenticated: bool = Depends(verify_api_key)
):
    return invoke_dive(
        "carbon_market",
        "list_references",
        {}
    )


@app.post("/carbon-market/valuation")
def estimate_carbon_market_valuation(
    payload: CarbonMarketValuationRequest,
    authenticated: bool = Depends(verify_api_key)
):
    return invoke_dive(
        "carbon_market",
        "estimate_valuation",
        payload.model_dump()
    )


@app.post("/carbon-projects")
def create_carbon_project(
    payload: CarbonProjectCreateRequest,
    authenticated: bool = Depends(verify_api_key)
):
    return invoke_dive(
        "carbon_projects",
        "create",
        payload.model_dump()
    )


@app.get("/carbon-projects/{project_id}")
def get_carbon_project(
    project_id: str,
    authenticated: bool = Depends(verify_api_key)
):
    return invoke_dive(
        "carbon_projects",
        "get",
        {"project_id": project_id}
    )


@app.post("/carbon-projects/{project_id}/stage")
def advance_carbon_project_stage(
    project_id: str,
    payload: CarbonProjectStageRequest,
    authenticated: bool = Depends(verify_api_key)
):
    parameters = payload.model_dump()
    parameters["project_id"] = project_id
    return invoke_dive(
        "carbon_projects",
        "advance_stage",
        parameters
    )


@app.post("/carbon-projects/{project_id}/updates")
def record_carbon_project_update(
    project_id: str,
    payload: CarbonProjectUpdateRequest,
    authenticated: bool = Depends(verify_api_key)
):
    parameters = payload.model_dump()
    parameters["project_id"] = project_id
    return invoke_dive(
        "carbon_projects",
        "record_update",
        parameters
    )


@app.get("/carbon-projects/{project_id}/history")
def get_carbon_project_history(
    project_id: str,
    authenticated: bool = Depends(verify_api_key)
):
    return invoke_dive(
        "carbon_projects",
        "history",
        {"project_id": project_id}
    )


@app.post("/biodiversity/species")
def create_biodiversity_species(
    payload: BiodiversitySpeciesRequest,
    authenticated: bool = Depends(verify_api_key)
):
    return invoke_dive(
        "biodiversity",
        "create_species",
        payload.model_dump()
    )


@app.get("/biodiversity/species")
def list_biodiversity_species(
    authenticated: bool = Depends(verify_api_key)
):
    return invoke_dive(
        "biodiversity",
        "list_species",
        {}
    )


@app.post("/biodiversity/observations")
def create_biodiversity_observation(
    payload: BiodiversityObservationRequest,
    authenticated: bool = Depends(verify_api_key)
):
    return invoke_dive(
        "biodiversity",
        "create_observation",
        payload.model_dump()
    )


@app.post("/biodiversity/observations/search")
def search_biodiversity_observations(
    payload: BiodiversityObservationSearchRequest,
    authenticated: bool = Depends(verify_api_key)
):
    return invoke_dive(
        "biodiversity",
        "search_observations",
        payload.model_dump(exclude_none=True)
    )


@app.get("/biodiversity/observations/{observation_id}")
def get_biodiversity_observation(
    observation_id: str,
    authenticated: bool = Depends(verify_api_key)
):
    return invoke_dive(
        "biodiversity",
        "get_observation",
        {"observation_id": observation_id}
    )


@app.post("/forest/analyze")
def analyze_forest_ndvi(
    payload: ForestAnalysisRequest,
    authenticated: bool = Depends(verify_api_key)
):
    return invoke_dive(
        "forest",
        "analyze",
        payload.model_dump()
    )


@app.post("/environmental-risk/assess")
def assess_environmental_risk(
    payload: EnvironmentalRiskRequest,
    authenticated: bool = Depends(verify_api_key)
):
    return invoke_dive(
        "environmental_risk",
        "assess",
        payload.model_dump(exclude_none=True)
    )


@app.post("/conservation/projects")
def create_conservation_project(
    payload: ConservationProjectRequest,
    authenticated: bool = Depends(verify_api_key)
):
    return invoke_dive(
        "conservation",
        "create",
        payload.model_dump()
    )


@app.get("/conservation/projects/{project_id}")
def get_conservation_project(
    project_id: str,
    authenticated: bool = Depends(verify_api_key)
):
    return invoke_dive(
        "conservation",
        "get",
        {"project_id": project_id}
    )


@app.post("/conservation/projects/{project_id}/tasks")
def add_conservation_task(
    project_id: str,
    payload: ConservationTaskRequest,
    authenticated: bool = Depends(verify_api_key)
):
    parameters = payload.model_dump(exclude_none=True)
    parameters["project_id"] = project_id
    return invoke_dive(
        "conservation",
        "add_task",
        parameters
    )


@app.post("/conservation/tasks/{task_id}/complete")
def complete_conservation_task(
    task_id: str,
    authenticated: bool = Depends(verify_api_key)
):
    return invoke_dive(
        "conservation",
        "complete_task",
        {"task_id": task_id}
    )


@app.post("/conservation/projects/{project_id}/progress")
def record_conservation_progress(
    project_id: str,
    payload: ConservationProgressRequest,
    authenticated: bool = Depends(verify_api_key)
):
    parameters = payload.model_dump(exclude_none=True)
    parameters["project_id"] = project_id
    return invoke_dive(
        "conservation",
        "record_progress",
        parameters
    )


@app.get("/conservation/projects/{project_id}/summary")
def get_conservation_summary(
    project_id: str,
    authenticated: bool = Depends(verify_api_key)
):
    return invoke_dive(
        "conservation",
        "summary",
        {"project_id": project_id}
    )


@app.get("/conservation/projects/{project_id}/report")
def get_conservation_report(
    project_id: str,
    authenticated: bool = Depends(verify_api_key)
):
    return invoke_dive(
        "conservation",
        "report",
        {"project_id": project_id}
    )


# Serve the DIVE web interface from the same FastAPI application.
# This mount is registered after API routes so it cannot shadow them.
FRONTEND_DIR = Path(__file__).resolve().parent / "frontend"
if FRONTEND_DIR.is_dir():
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="dive-frontend")
