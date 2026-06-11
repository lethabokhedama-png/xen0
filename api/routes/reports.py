"""
Xen0 (X0) — Reports Router
Generate and serve JSON / HTML reports for completed scans.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse, JSONResponse

from api.models import ReportRequest, ReportResponse
from core.engine import engine as x0_engine
from core.reporter import reporter

router = APIRouter()


@router.post("/", response_model=ReportResponse, status_code=201)
async def generate_report(body: ReportRequest):
    """Generate a report for a completed scan job."""
    job = x0_engine.get_job(body.job_id)

    if job.status.value not in ("completed", "failed"):
        return JSONResponse(
            status_code=400,
            content={"detail": f"Job is '{job.status.value}' — reports only available for completed or failed scans."},
        )

    path = reporter.generate(job.to_dict(), fmt=body.format)

    return ReportResponse(
        job_id=body.job_id,
        format=body.format,
        path=str(path),
        generated_at=datetime.now(timezone.utc).isoformat(),
    )


@router.get("/{job_id}/json")
async def download_json_report(job_id: str):
    """Download JSON report for a scan job (generates on demand)."""
    job = x0_engine.get_job(job_id)
    path = reporter.generate(job.to_dict(), fmt="json")
    return FileResponse(path=str(path), media_type="application/json", filename=path.name)


@router.get("/{job_id}/html")
async def download_html_report(job_id: str):
    """Download HTML report for a scan job (generates on demand)."""
    job = x0_engine.get_job(job_id)
    path = reporter.generate(job.to_dict(), fmt="html")
    return FileResponse(path=str(path), media_type="text/html", filename=path.name)


@router.get("/{job_id}/all")
async def download_all_reports(job_id: str):
    """Generate both formats and return their paths."""
    job = x0_engine.get_job(job_id)
    paths = reporter.generate_all_formats(job.to_dict())
    return {
        "job_id": job_id,
        "reports": {fmt: str(p) for fmt, p in paths.items()},
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }