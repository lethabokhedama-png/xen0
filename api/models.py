"""
Xen0 (X0) — Pydantic Models
Request/response schemas for the FastAPI layer.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


# ── Scan schemas ──────────────────────────────────────────────────────────────

class ScanCreateRequest(BaseModel):
    tool: str = Field(..., description="Tool name: nmap | sqlmap | ffuf | nikto | nuclei | gobuster | metasploit")
    target: str = Field(..., description="Target IP, hostname, or URL")
    options: dict[str, Any] = Field(default_factory=dict, description="Tool-specific options")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "tool": "nmap",
                    "target": "192.168.1.1",
                    "options": {"profile": "service"},
                },
                {
                    "tool": "nuclei",
                    "target": "https://example.com",
                    "options": {"severity": "high,critical"},
                },
                {
                    "tool": "ffuf",
                    "target": "https://example.com",
                    "options": {"mode": "dir", "threads": 40},
                },
            ]
        }
    }


class ScanResponse(BaseModel):
    id: str
    tool: str
    target: str
    options: dict[str, Any]
    status: str
    created_at: str
    started_at: str | None
    finished_at: str | None
    output_lines: list[str]
    parsed_results: dict[str, Any]
    error: str | None


class ScanSummary(BaseModel):
    id: str
    tool: str
    target: str
    status: str
    created_at: str
    finished_at: str | None
    total_findings: int = 0


# ── Tool schemas ──────────────────────────────────────────────────────────────

class ToolInfo(BaseModel):
    name: str
    display_name: str
    description: str
    category: str
    requires_root: bool


class ToolListResponse(BaseModel):
    tools: list[ToolInfo]
    total: int


# ── Report schemas ────────────────────────────────────────────────────────────

class ReportRequest(BaseModel):
    job_id: str
    format: str = Field(default="json", description="Report format: json | html")


class ReportResponse(BaseModel):
    job_id: str
    format: str
    path: str
    generated_at: str


# ── WebSocket message schemas ─────────────────────────────────────────────────

class WSMessage(BaseModel):
    type: str  # "line" | "status" | "done" | "error"
    payload: Any


class WSLine(BaseModel):
    type: str = "line"
    line: str
    job_id: str


class WSStatus(BaseModel):
    type: str = "status"
    status: str
    job_id: str


class WSDone(BaseModel):
    type: str = "done"
    job_id: str
    status: str
    parsed_results: dict[str, Any]