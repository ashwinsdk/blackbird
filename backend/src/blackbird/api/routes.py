"""API routes for BlackBird. Personal, educational, and legitimate research use only."""

import asyncio
import csv
import io
import json
import uuid
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import PlainTextResponse, Response

from blackbird.core.config import Settings, get_settings
from blackbird.core.db import Database
from blackbird.core.models import ScrapeRequest
from blackbird.core.security import EncryptionManager
from blackbird.services.crawler import CrawlOrchestrator

router = APIRouter(prefix="/api", tags=["blackbird"])
_progress_store: dict[str, dict[str, Any]] = {}


def get_db(settings: Settings = Depends(get_settings)) -> Database:
    return Database(settings.db_path, EncryptionManager(settings))


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "disclaimer": "Personal, educational, and legitimate research use only."}


@router.post("/scrape")
async def start_scrape(
    request: ScrapeRequest,
    settings: Settings = Depends(get_settings),
    db: Database = Depends(get_db),
) -> dict[str, str]:
    job_id = str(uuid.uuid4())
    db.create_job(job_id, str(request.url))
    _progress_store[job_id] = {
        "pages_crawled": 0,
        "queue_size": 0,
        "visited": 0,
        "memory_used_gb": 0,
        "status": "queued",
    }

    async def run_job() -> None:
        orchestrator = CrawlOrchestrator(settings)
        db.update_job(job_id, "running")
        _progress_store[job_id]["status"] = "running"

        async def hook(payload: dict[str, Any]) -> None:
            _progress_store[job_id] = {**_progress_store[job_id], **payload, "status": "running"}

        try:
            result = await orchestrator.scrape(request, progress_hook=hook)
            db.update_job(job_id, "completed", payload=result)
            _progress_store[job_id]["status"] = "completed"
            _progress_store[job_id]["finished_at"] = datetime.now(tz=timezone.utc).isoformat()
        except Exception as exc:
            db.update_job(job_id, "failed", error=str(exc))
            _progress_store[job_id]["status"] = "failed"
            _progress_store[job_id]["error"] = str(exc)

    asyncio.create_task(run_job())
    return {"job_id": job_id, "status": "queued"}


@router.get("/scrape/{job_id}")
def get_scrape(job_id: str, db: Database = Depends(get_db)) -> dict[str, Any]:
    job = db.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.get("/progress/{job_id}")
def get_progress(job_id: str) -> dict[str, Any]:
    payload = _progress_store.get(job_id)
    if payload is None:
        raise HTTPException(status_code=404, detail="Progress not found")
    return payload


@router.get("/history")
def history(limit: int = 50, db: Database = Depends(get_db)) -> list[dict[str, Any]]:
    return db.list_jobs(limit=limit)


@router.get("/history/search")
def search_history(q: str, limit: int = 50, db: Database = Depends(get_db)) -> list[dict[str, Any]]:
    return db.search_jobs(query=q, limit=limit)


@router.get("/export/{job_id}.json")
def export_json(job_id: str, db: Database = Depends(get_db)) -> Response:
    job = db.get_job(job_id)
    if not job or not job.get("payload"):
        raise HTTPException(status_code=404, detail="No result payload available")
    body = json.dumps(job["payload"], indent=2, ensure_ascii=False)
    return PlainTextResponse(body, media_type="application/json")


@router.get("/export/{job_id}.csv")
def export_csv(job_id: str, db: Database = Depends(get_db)) -> Response:
    job = db.get_job(job_id)
    payload = job.get("payload") if job else None
    if not payload:
        raise HTTPException(status_code=404, detail="No result payload available")

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["url", "title", "depth", "text_preview"])
    for page in payload.get("pages", []):
        writer.writerow([page.get("url"), page.get("title"), page.get("crawl_depth"), page.get("text", "")[:240]])

    return PlainTextResponse(output.getvalue(), media_type="text/csv")


@router.get("/export/{job_id}.md")
def export_markdown(job_id: str, db: Database = Depends(get_db)) -> Response:
    job = db.get_job(job_id)
    payload = job.get("payload") if job else None
    if not payload:
        raise HTTPException(status_code=404, detail="No result payload available")

    chunks = ["# BlackBird Export\n", "\n"]
    for page in payload.get("pages", []):
        chunks.append(f"## {page.get('title') or page.get('url')}\n\n")
        chunks.append(f"Source: {page.get('url')}\n\n")
        chunks.append(page.get("markdown", ""))
        chunks.append("\n\n")

    return PlainTextResponse("".join(chunks), media_type="text/markdown")
