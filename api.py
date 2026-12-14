
"""
DIVE - Backend API
Version 0.1.0
"""

import os
import secrets
from pathlib import Path

from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    Header,
    Request
)
from fastapi.responses import FileResponse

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
MAP_FILE = Path("satellite/results/nyungwe_park_ndvi_map.png")


@app.get("/")
def home():
    return {
        "system": "DIVE",
        "status": "online",
        "version": "0.1.0"
    }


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
