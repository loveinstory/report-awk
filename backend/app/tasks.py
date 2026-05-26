"""Async task state management + SSE event queues"""
import asyncio
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional


@dataclass
class GenerateTask:
    task_id: str
    output_dir: Path
    status: str = "pending"
    error: Optional[str] = None
    pages: List[dict] = field(default_factory=list)
    pdf_filename: Optional[str] = None
    queue: asyncio.Queue = field(default_factory=asyncio.Queue)


_tasks: Dict[str, GenerateTask] = {}


def create_task(base_output_dir: Path) -> GenerateTask:
    task_id = uuid.uuid4().hex[:12]
    output_dir = base_output_dir / task_id
    output_dir.mkdir(parents=True, exist_ok=True)
    task = GenerateTask(task_id=task_id, output_dir=output_dir)
    _tasks[task_id] = task
    return task


def get_task(task_id: str) -> Optional[GenerateTask]:
    return _tasks.get(task_id)


async def emit(task: GenerateTask, event: dict):
    await task.queue.put(event)


async def emit_done(task: GenerateTask):
    await task.queue.put(None)


# ─── Parse task (SSE progress for OCR) ───────────────────────────────────────

@dataclass
class ParseTask:
    task_id: str
    tmp_path: str = ""
    log_dir: Optional[Path] = None
    total: int = 0
    current: int = 0
    message: str = ""
    status: str = "pending"  # pending | running | done | error
    result: Optional[dict] = None
    error: Optional[str] = None
    _params: Optional[dict] = None  # arbitrary params from /parse/start
    queue: asyncio.Queue = field(default_factory=asyncio.Queue)


_parse_tasks: Dict[str, ParseTask] = {}


def create_parse_task() -> ParseTask:
    task_id = uuid.uuid4().hex[:12]
    task = ParseTask(task_id=task_id)
    _parse_tasks[task_id] = task
    return task


def get_parse_task(task_id: str) -> Optional[ParseTask]:
    return _parse_tasks.get(task_id)


async def emit_parse_progress(task: ParseTask, total: int, current: int, message: str):
    task.total = total
    task.current = current
    task.message = message
    await task.queue.put({"total": total, "current": current, "message": message})


async def emit_parse_done(task: ParseTask, result: dict):
    task.status = "done"
    task.result = result
    await task.queue.put({"type": "done", "result": result})
    await task.queue.put(None)


async def emit_parse_error(task: ParseTask, error: str):
    task.status = "error"
    task.error = error
    await task.queue.put({"type": "error", "error": error})
    await task.queue.put(None)
    _parse_tasks.pop(task.task_id, None)
