"""HTTP API for searching the fictional job feed."""
from pathlib import Path

from fastapi import FastAPI, Query

from .feed import load, search

app = FastAPI(title="Beep Job Feed API", version="1.0.0")
DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "jobs.json"


@app.get("/jobs")
def get_jobs(
    city: str | None = Query(default=None, description="Filter by city"),
    q: str | None = Query(default=None, description="Text contained in the job title"),
    fresher_only: bool = Query(default=True),
):
    """Return matching jobs, newest first."""
    return search(load(DATA_FILE), city=city, role_contains=q, fresher_only=fresher_only)


@app.get("/health")
def health():
    return {"status": "ok"}
