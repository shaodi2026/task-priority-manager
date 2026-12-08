"""Import tasks from dicts, JSON text, or CSV text."""

from __future__ import annotations

import csv
import io
import json
from datetime import date

from .models import Status, Task


def _parse_date(value) -> date | None:
    if value is None or value == "":
        return None
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value).strip())


def task_from_dict(record: dict) -> Task:
    deps = record.get("dependencies") or []
    if isinstance(deps, str):
        deps = [d.strip() for d in deps.replace(";", ",").split(",") if d.strip()]
    return Task(
        id=str(record["id"]),
        title=str(record["title"]),
        importance=int(record.get("importance", 3)),
        due_date=_parse_date(record.get("due_date")),
        estimated_minutes=int(record.get("estimated_minutes", 30)),
        dependencies=list(deps),
        status=Status(record.get("status", "pending")),
        created_date=_parse_date(record.get("created_date")),
        completed_date=_parse_date(record.get("completed_date")),
    )


def import_tasks(records: list[dict]) -> list[Task]:
    tasks = [task_from_dict(r) for r in records]
    ids = [t.id for t in tasks]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate task ids in import")
    return tasks


def import_from_json(text: str) -> list[Task]:
    data = json.loads(text)
    if isinstance(data, dict):
        data = data.get("tasks", [])
    if not isinstance(data, list):
        raise ValueError("JSON must be a list of tasks or an object with 'tasks'")
    return import_tasks(data)


def import_from_csv(text: str) -> list[Task]:
    reader = csv.DictReader(io.StringIO(text))
    return import_tasks([dict(row) for row in reader])


def export_to_json(tasks: list[Task]) -> str:
    records = [
        {
            "id": t.id,
            "title": t.title,
            "importance": t.importance,
            "due_date": t.due_date.isoformat() if t.due_date else None,
            "estimated_minutes": t.estimated_minutes,
            "dependencies": t.dependencies,
            "status": t.status.value,
            "created_date": t.created_date.isoformat() if t.created_date else None,
            "completed_date": t.completed_date.isoformat() if t.completed_date else None,
        }
        for t in tasks
    ]
    return json.dumps(records, ensure_ascii=False, indent=2)
