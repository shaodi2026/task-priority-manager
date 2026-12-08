"""Completion statistics: overall, per-quadrant, per-day, overdue rate."""

from __future__ import annotations

from collections import Counter
from datetime import date

from .classifier import classify
from .models import Quadrant, Task


def completion_rate(tasks: list[Task]) -> float:
    if not tasks:
        return 0.0
    return sum(1 for t in tasks if t.is_completed) / len(tasks)


def overdue_rate(tasks: list[Task], today: date) -> float:
    """Share of open tasks that are past their deadline."""
    open_tasks = [t for t in tasks if not t.is_completed]
    if not open_tasks:
        return 0.0
    return sum(1 for t in open_tasks if t.is_overdue(today)) / len(open_tasks)


def stats_by_quadrant(
    tasks: list[Task], today: date
) -> dict[Quadrant, dict[str, float | int]]:
    result: dict[Quadrant, dict[str, float | int]] = {}
    for quadrant in Quadrant:
        members = [t for t in tasks if classify(t, today) == quadrant]
        done = sum(1 for t in members if t.is_completed)
        result[quadrant] = {
            "total": len(members),
            "completed": done,
            "rate": (done / len(members)) if members else 0.0,
        }
    return result


def completions_by_day(tasks: list[Task]) -> dict[str, int]:
    """Count completed tasks per completion date (ISO string keys)."""
    counter: Counter[str] = Counter()
    for task in tasks:
        if task.is_completed and task.completed_date is not None:
            counter[task.completed_date.isoformat()] += 1
    return dict(sorted(counter.items()))


def summary(tasks: list[Task], today: date) -> dict:
    open_tasks = [t for t in tasks if not t.is_completed]
    return {
        "total": len(tasks),
        "completed": sum(1 for t in tasks if t.is_completed),
        "open": len(open_tasks),
        "completion_rate": completion_rate(tasks),
        "overdue": sum(1 for t in open_tasks if t.is_overdue(today)),
        "overdue_rate": overdue_rate(tasks, today),
        "by_quadrant": stats_by_quadrant(tasks, today),
        "by_day": completions_by_day(tasks),
    }


def render_summary(tasks: list[Task], today: date) -> str:
    data = summary(tasks, today)
    lines = [
        f"完成率统计（{today.isoformat()}）：共 {data['total']} 项，"
        f"已完成 {data['completed']} 项，未完成 {data['open']} 项",
        f"  总体完成率 {data['completion_rate']:.0%}；"
        f"逾期 {data['overdue']} 项，逾期率 {data['overdue_rate']:.0%}",
        "  按象限：",
    ]
    for quadrant in Quadrant:
        row = data["by_quadrant"][quadrant]
        lines.append(
            f"    {quadrant.value} {quadrant.label}："
            f"{row['completed']}/{row['total']}（{row['rate']:.0%}）"
        )
    if data["by_day"]:
        lines.append("  按日完成：")
        for day, count in data["by_day"].items():
            lines.append(f"    {day}：{count} 项")
    return "\n".join(lines)
