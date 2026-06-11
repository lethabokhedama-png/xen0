"""
Xen0 (X0) — Tools Router
List available tools and their metadata.
"""

from __future__ import annotations

from fastapi import APIRouter

from api.models import ToolInfo, ToolListResponse
from core.engine import engine as x0_engine

router = APIRouter()


@router.get("/", response_model=ToolListResponse)
async def list_tools():
    """List all available tools with metadata."""
    tools = x0_engine.list_tools()
    return ToolListResponse(
        tools=[ToolInfo(**t) for t in tools],
        total=len(tools),
    )


@router.get("/{tool_name}", response_model=ToolInfo)
async def get_tool(tool_name: str):
    """Get info for a specific tool."""
    tool = x0_engine.get_tool(tool_name)
    return ToolInfo(**tool.info())