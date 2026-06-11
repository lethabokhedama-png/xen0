"""
Xen0 (X0) — Core Engine
Job runner and tool orchestration layer.
"""

from __future__ import annotations

import asyncio
import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Any, AsyncIterator, Callable

from rich.console import Console

console = Console()


class ScanStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ScanJob:
    """Represents a single scan job with full lifecycle tracking."""

    def __init__(
        self,
        tool: str,
        target: str,
        options: dict[str, Any],
        job_id: str | None = None,
    ) -> None:
        self.id: str = job_id or str(uuid.uuid4())
        self.tool: str = tool
        self.target: str = target
        self.options: dict[str, Any] = options
        self.status: ScanStatus = ScanStatus.PENDING
        self.created_at: datetime = datetime.now(timezone.utc)
        self.started_at: datetime | None = None
        self.finished_at: datetime | None = None
        self.output_lines: list[str] = []
        self.parsed_results: dict[str, Any] = {}
        self.error: str | None = None
        self._process: asyncio.subprocess.Process | None = None
        self._subscribers: list[Callable[[str], None]] = []

    def subscribe(self, callback: Callable[[str], None]) -> None:
        """Subscribe to real-time output lines."""
        self._subscribers.append(callback)

    def _emit(self, line: str) -> None:
        self.output_lines.append(line)
        for cb in self._subscribers:
            try:
                cb(line)
            except Exception:
                pass

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "tool": self.tool,
            "target": self.target,
            "options": self.options,
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "finished_at": self.finished_at.isoformat() if self.finished_at else None,
            "output_lines": self.output_lines,
            "parsed_results": self.parsed_results,
            "error": self.error,
        }

    async def cancel(self) -> None:
        if self._process and self._process.returncode is None:
            self._process.terminate()
            self.status = ScanStatus.CANCELLED


class Engine:
    """
    Central orchestration engine for Xen0.
    Manages job lifecycle, subprocess execution, and real-time streaming.
    """

    def __init__(self) -> None:
        self._jobs: dict[str, ScanJob] = {}
        self._tool_registry: dict[str, Any] = {}
        self._running: int = 0
        self._max_concurrent: int = 5
        self._lock = asyncio.Lock()
        self._load_tools()

    def _load_tools(self) -> None:
        """Lazy-import and register all tool wrappers."""
        from core.tools.ffuf import FfufTool
        from core.tools.gobuster import GobusterTool
        from core.tools.metasploit import MetasploitTool
        from core.tools.nikto import NiktoTool
        from core.tools.nmap import NmapTool
        from core.tools.nuclei import NucleiTool
        from core.tools.sqlmap import SqlmapTool

        tools = [
            NmapTool(),
            SqlmapTool(),
            FfufTool(),
            NiktoTool(),
            NucleiTool(),
            GobusterTool(),
            MetasploitTool(),
        ]
        for tool in tools:
            self._tool_registry[tool.name] = tool

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def list_tools(self) -> list[dict[str, Any]]:
        return [t.info() for t in self._tool_registry.values()]

    def get_tool(self, name: str) -> Any:
        tool = self._tool_registry.get(name)
        if not tool:
            raise ValueError(f"Unknown tool: '{name}'. Available: {list(self._tool_registry)}")
        return tool

    def create_job(self, tool: str, target: str, options: dict[str, Any]) -> ScanJob:
        self.get_tool(tool)  # validate early
        job = ScanJob(tool=tool, target=target, options=options)
        self._jobs[job.id] = job
        return job

    def get_job(self, job_id: str) -> ScanJob:
        job = self._jobs.get(job_id)
        if not job:
            raise KeyError(f"Job '{job_id}' not found.")
        return job

    def list_jobs(self) -> list[dict[str, Any]]:
        return [j.to_dict() for j in self._jobs.values()]

    async def run_job(self, job_id: str) -> ScanJob:
        """Execute a job asynchronously, streaming output in real time."""
        job = self.get_job(job_id)
        tool = self.get_tool(job.tool)

        async with self._lock:
            if self._running >= self._max_concurrent:
                raise RuntimeError("Max concurrent scans reached. Please wait.")
            self._running += 1

        job.status = ScanStatus.RUNNING
        job.started_at = datetime.now(timezone.utc)

        try:
            cmd = tool.build_command(job.target, job.options)
            job._emit(f"[X0] Starting: {' '.join(cmd)}")

            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.STDOUT,
            )
            job._process = process

            assert process.stdout is not None
            async for raw_line in process.stdout:
                line = raw_line.decode(errors="replace").rstrip()
                job._emit(line)

            await process.wait()

            if job.status == ScanStatus.CANCELLED:
                pass
            elif process.returncode == 0:
                job.status = ScanStatus.COMPLETED
                job.parsed_results = tool.parse_output(job.output_lines)
                job._emit("[X0] Scan completed successfully.")
            else:
                job.status = ScanStatus.FAILED
                job.error = f"Process exited with code {process.returncode}"
                job._emit(f"[X0] Scan failed: {job.error}")

        except FileNotFoundError:
            job.status = ScanStatus.FAILED
            job.error = f"Tool binary not found. Is '{tool.name}' installed?"
            job._emit(f"[X0] Error: {job.error}")
        except Exception as exc:
            job.status = ScanStatus.FAILED
            job.error = str(exc)
            job._emit(f"[X0] Unexpected error: {exc}")
        finally:
            job.finished_at = datetime.now(timezone.utc)
            async with self._lock:
                self._running -= 1

        return job

    async def stream_job(self, job_id: str) -> AsyncIterator[str]:
        """
        Async generator that yields output lines as they arrive.
        Run the job concurrently and yield lines until completion.
        """
        job = self.get_job(job_id)
        queue: asyncio.Queue[str | None] = asyncio.Queue()

        def on_line(line: str) -> None:
            queue.put_nowait(line)

        job.subscribe(on_line)

        run_task = asyncio.create_task(self.run_job(job_id))

        while True:
            try:
                line = await asyncio.wait_for(queue.get(), timeout=0.1)
                if line is None:
                    break
                yield line
            except asyncio.TimeoutError:
                if run_task.done():
                    # Drain remaining queued lines
                    while not queue.empty():
                        yield queue.get_nowait()  # type: ignore[arg-type]
                    break

        await run_task


# Singleton engine instance shared across the app
engine = Engine()