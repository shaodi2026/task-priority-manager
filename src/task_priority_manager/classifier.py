"""Eisenhower four-quadrant classification."""

from __future__ import annotations

from datetime import date

from .models import Quadrant, Task

DEFAULT_IMPORTANCE_THRESHOLD = 3
DEFAULT_URGENT_DAYS = 2


def is_important(task: Task, threshold: int = DEFAULT_IMPORTANCE_THRESHOLD) -> bool:
    return task.importance >= threshold


def is_urgent(task: Task, today: date, urgent_days: int = DEFAULT_URGENT_DAYS) -> bool:
    """Urgent when the deadline is within ``urgent_days`` days or overdue.

    Undated tasks are never urgent by deadline alone.
    Completed tasks are not urgent.
    """
    if task.is_completed:
        return False
    days = task.days_until_due(today)
    if days is None:
        return False
    return days <= urgent_days


def classify(
    task: Task,
    today: date,
    importance_threshold: int = DEFAULT_IMPORTANCE_THRESHOLD,
    urgent_days: int = DEFAULT_URGENT_DAYS,
) -> Quadrant:
    important = is_important(task, importance_threshold)
    urgent = is_urgent(task, today, urgent_days)
    if important and urgent:
        return Quadrant.Q1
    if important and not urgent:
        return Quadrant.Q2
    if not important and urgent:
        return Quadrant.Q3
    return Quadrant.Q4


def group_by_quadrant(
    tasks: list[Task],
    today: date,
    importance_threshold: int = DEFAULT_IMPORTANCE_THRESHOLD,
    urgent_days: int = DEFAULT_URGENT_DAYS,
) -> dict[Quadrant, list[Task]]:
    groups: dict[Quadrant, list[Task]] = {q: [] for q in Quadrant}
    for task in tasks:
        groups[classify(task, today, importance_threshold, urgent_days)].append(task)
    return groups
