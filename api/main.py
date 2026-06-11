"""
Xen0 (X0) — FastAPI Application Entry Point
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from api.routes import scans, tools, reports


app = FastAPI(
    title="Xen0 (X0)",
    description="Unified penetration testing framework API. Orchestrates nmap, sqlmap, ffuf, nikto, nuclei, gobuster, and Metasploit.",
    version="0.1.0",
    contact={
        "name": "lethabokhedama-png",
        "url": "https://github.com/lethabokhedama-png/xen0",
    },
    license_info={"name": "MIT", "url": "https://opensource.org/licenses/MIT"},
)

# ── CORS ──────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://localhost:4173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(tools.router, prefix="/tools", tags=["Tools"])
app.include_router(scans.router, prefix="/scans", tags=["Scans"])
app.include_router(reports.router, prefix="/reports", tags=["Reports"])


# ── Health ────────────────────────────────────────────────────────────────────
@app.get("/", tags=["Health"])
async def root():
    return {"name": "Xen0 (X0)", "version": "0.1.0", "status": "online"}


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "ok"}


# ── Global error handler ──────────────────────────────────────────────────────
@app.exception_handler(ValueError)
async def value_error_handler(request, exc):
    return JSONResponse(status_code=422, content={"detail": str(exc)})


@app.exception_handler(KeyError)
async def key_error_handler(request, exc):
    return JSONResponse(status_code=404, content={"detail": str(exc)})