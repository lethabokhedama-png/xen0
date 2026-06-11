"""
Xen0 (X0) — Scans Router
Create, list, retrieve, cancel scans.
WebSocket endpoint for real-time output streaming.
"""

from __future__ import annotations

import asyncio

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from api.models import ScanCreateRequest, ScanResponse, ScanSummary
from core.engine import engine as x0_engine

router = APIRouter()


# ── Routes ────────────────────────────────────────────────────────────────────

@router.post("/", response_model=ScanResponse, status_code=201)
async def create_scan(body: ScanCreateRequest):
    """Create a new scan job and start it asynchronously."""
    job = x0_engine.create_job(
        tool=body.tool,
        target=body.target,
        options=body.options,
    )
    # Fire and forget — client polls or uses WebSocket
    asyncio.create_task(x0_engine.run_job(job.id))
    return ScanResponse(**job.to_dict())


@router.get("/", response_model=list[ScanSummary])
async def list_scans():
    """List all scan jobs."""
    jobs = x0_engine.list_jobs()
    summaries = []
    for j in jobs:
        results = j.get("parsed_results", {})
        total = (
            results.get("total_findings")
            or results.get("total_open")
            or results.get("total_found")
            or 0
        )
        summaries.append(
            ScanSummary(
                id=j["id"],
                tool=j["tool"],
                target=j["target"],
                status=j["status"],
                created_at=j["created_at"],
                finished_at=j.get("finished_at"),
                total_findings=total,
            )
        )
    return summaries


@router.get("/{job_id}", response_model=ScanResponse)
async def get_scan(job_id: str):
    """Get full details and results for a scan job."""
    job = x0_engine.get_job(job_id)
    return ScanResponse(**job.to_dict())


@router.delete("/{job_id}", status_code=204)
async def cancel_scan(job_id: str):
    """Cancel a running scan job."""
    job = x0_engine.get_job(job_id)
    await job.cancel()


# ── WebSocket ─────────────────────────────────────────────────────────────────

@router.websocket("/{job_id}/stream")
async def stream_scan(websocket: WebSocket, job_id: str):
    """
    WebSocket endpoint — streams real-time output lines as the scan runs.

    Messages sent to client:
      {"type": "line",   "line": "...",  "job_id": "..."}
      {"type": "status", "status": "running", "job_id": "..."}
      {"type": "done",   "status": "completed", "parsed_results": {...}, "job_id": "..."}
      {"type": "error",  "detail": "...", "job_id": "..."}
    """
    await websocket.accept()

    try:
        job = x0_engine.get_job(job_id)
    except KeyError:
        await websocket.send_json({"type": "error", "detail": f"Job '{job_id}' not found.", "job_id": job_id})
        await websocket.close()
        return

    await websocket.send_json({"type": "status", "status": "running", "job_id": job_id})

    try:
        # Already finished — replay buffered output
        if job.status.value in ("completed", "failed", "cancelled"):
            for line in job.output_lines:
                await websocket.send_json({"type": "line", "line": line, "job_id": job_id})
            await websocket.send_json({
                "type": "done",
                "status": job.status.value,
                "parsed_results": job.parsed_results,
                "job_id": job_id,
            })
            return

        # Live stream
        queue: asyncio.Queue[str | None] = asyncio.Queue()

        def on_line(line: str) -> None:
            queue.put_nowait(line)

        job.subscribe(on_line)

        while True:
            try:
                line = await asyncio.wait_for(queue.get(), timeout=0.2)
                if line is None:
                    break
                await websocket.send_json({"type": "line", "line": line, "job_id": job_id})
            except asyncio.TimeoutError:
                if job.status.value in ("completed", "failed", "cancelled"):
                    while not queue.empty():
                        line = queue.get_nowait()
                        await websocket.send_json({"type": "line", "line": line, "job_id": job_id})
                    break
                try:
                    await websocket.send_json({"type": "ping"})
                except Exception:
                    break

        await websocket.send_json({
            "type": "done",
            "status": job.status.value,
            "parsed_results": job.parsed_results,
            "job_id": job_id,
        })

    except WebSocketDisconnect:
        pass
    except Exception as exc:
        try:
            await websocket.send_json({"type": "error", "detail": str(exc), "job_id": job_id})
        except Exception:
            pass
    finally:
        try:
            await websocket.close()
        except Exception:
            pass