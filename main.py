"""FastAPI entry point for the Repo Health Checker REST API."""

import os
import uuid
from pathlib import Path
from threading import Lock

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field

from scan_service import build_report


class ScanRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    path: str = Field(min_length=1, max_length=4096)


def configured_root() -> Path:
    value = os.environ.get("REPOCHECK_ALLOWED_ROOT")
    return Path(value).expanduser().resolve() if value else Path(__file__).resolve().parent


app = FastAPI(title="Repo Health Checker API", version="1.0.0")
app.state.allowed_root = configured_root()
app.state.scans = {}
app.state.scans_lock = Lock()

origins = [item.strip() for item in os.environ.get("REPOCHECK_CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000,http://localhost:8501").split(",") if item.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=False, allow_methods=["GET", "POST"], allow_headers=["Content-Type"])


@app.get("/")
def status():
    return {"status": "ok", "service": "Repo Health Checker API"}


@app.get("/health")
def health():
    return {"status": "healthy"}


def resolve_scan_path(raw_path: str, allowed_root: Path) -> Path:
    try:
        root = allowed_root.resolve(strict=True)
        candidate = Path(raw_path).expanduser().resolve(strict=True)
    except (OSError, RuntimeError):
        raise HTTPException(status_code=400, detail="Repository path does not exist or cannot be resolved.") from None
    if not candidate.is_dir():
        raise HTTPException(status_code=400, detail="Repository path must be a directory.")
    try:
        candidate.relative_to(root)
    except ValueError:
        raise HTTPException(status_code=403, detail="Repository path is outside the configured allowed root.") from None
    return candidate


@app.post("/scan", status_code=201)
def scan_repository(body: ScanRequest, request: Request):
    root = resolve_scan_path(body.path, request.app.state.allowed_root)
    try:
        report = build_report(root)
    except OSError:
        raise HTTPException(status_code=422, detail="The repository could not be read safely.") from None
    except Exception:
        # Do not return local paths, file contents, or internal tracebacks to API callers.
        raise HTTPException(status_code=500, detail="The repository scan failed safely.") from None
    scan_id = str(uuid.uuid4())
    result = {"scan_id": scan_id, "report": report}
    with request.app.state.scans_lock:
        request.app.state.scans[scan_id] = result
    return result


def stored_scan(scan_id: str, request: Request) -> dict:
    with request.app.state.scans_lock:
        result = request.app.state.scans.get(scan_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Scan not found.")
    return result


@app.get("/scan/{scan_id}")
def get_scan(scan_id: str, request: Request):
    return stored_scan(scan_id, request)


@app.get("/scan/{scan_id}/report")
def get_report(scan_id: str, request: Request):
    result = stored_scan(scan_id, request)
    return {"scan_id": scan_id, "report": result["report"]}
