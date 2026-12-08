"""Deadline urgency scoring and overall priority ranking."""

from __future__ import annotations

from datetime import date

from .classifier import classify
from .models import Quadrant, Task

# Quadrant bonus keeps Q1 ahead of Q3 at equal raw scores.
_QUADRANT_BONUS = {Quadrant.Q1: 8.0, Quadrant.Q2: 5.0, Quadrant.Q3: 2.0, Quadrant.Q4: 0.0}


def urgency_score(task: Task, today: date) -> float:
    """Score deadline pressure on a 0..100 scale.

    Overdue work scores 100 (plus is capped there so one stale task
    cannot drown out everything else forever; overdue *age* is still
    exposed separately via :func:`overdue_days`). Undated work gets a
    low baseline of 10 so it stays schedulable but never jumps the
    queue ahead of dated work.
    """
    if task.is_completed:
        return 0.0
    days = task.days_until_due(today)
    if days is None:
        return 10.0
    if days < 0:
        return 100.0
    if days == 0:
        return 95.0
    if days == 1:
        return 85.0
    if days == 2:
        return 75.0
    if days == 3:
        return 65.0
    if days <= 7:
        return 65.0 - (days - 3) * 5.0  # 60, 55, 50, 45
    if days <= 14:
        return 45.0 - (days - 7) * 2.0  # 43 .. 31
    return max(5.0, 31.0 - (days - 14) * 1.0)


def overdue_days(task: Task, today: date) -> int:
    days = task.days_until_due(today)
    if days is None or days >= 0 or task.is_completed:
        return 0
    return -days


def priority_score(task: Task, today: date) -> float:
    """Combined priority: importance dominates, urgency breaks ties.

    score = importance * 10 + urgency * 0.5 + quadrant bonus
            + min(overdue_days, 10) * 0.5
    Range is roughly 15..118. Higher is more important to do next.
    """
    if task.is_completed:
        return 0.0
    quadrant = classify(task, today)
    return (
        task.importance * 10.0
        + urgency_score(task, today) * 0.5
        + _QUADRANT_BONUS[quadrant]
        + min(overdue_days(task, today), 10) * 0.5
    )


def rank_tasks(tasks: list[Task], today: date) -> list[Task]:
    """Return open tasks sorted by priority, highest first.

    Tie-breakers (deterministic): earlier due date first (undated
    last), then shorter estimate first (quick wins), then id.
    """
    open_tasks = [t for t in tasks if not t.is_completed]

    def key(task: Task):
        due = task.due_date.toordinal() if task.due_date else 10**9
        return (-priority_score(task, today), due, task.estimated_minutes, task.id)

    return sorted(open_tasks, key=key)
