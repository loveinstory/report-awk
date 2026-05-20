"""异步任务状态管理 + SSE 事件队列"""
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
