"""Core data models for task-priority-manager."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import Enum


class Status(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class Quadrant(str, Enum):
    Q1 = "Q1"  # important + urgent: do first
    Q2 = "Q2"  # important, not urgent: schedule
    Q3 = "Q3"  # urgent, not important: delegate / batch
    Q4 = "Q4"  # neither: eliminate / defer

    @property
    def label(self) -> str:
        return {
            Quadrant.Q1: "重要且紧急（立即做）",
            Quadrant.Q2: "重要不紧急（排期做）",
            Quadrant.Q3: "紧急不重要（批量/委托）",
            Quadrant.Q4: "不重要不紧急（延后/删除）",
        }[self]


@dataclass
class Task:
    """A single work task.

    importance: 1 (low) .. 5 (high)
    due_date: deadline, or None for undated work
    estimated_minutes: expected effort, must be positive
    dependencies: ids of tasks that must complete first
    """

    id: str
    title: str
    importance: int = 3
    due_date: date | None = None
    estimated_minutes: int = 30
    dependencies: list[str] = field(default_factory=list)
    status: Status = Status.PENDING
    created_date: date | None = None
    completed_date: date | None = None

    def __post_init__(self) -> None:
        if not self.id or not str(self.id).strip():
            raise ValueError("task id must be non-empty")
        if not self.title or not str(self.title).strip():
            raise ValueError("task title must be non-empty")
        if not (1 <= self.importance <= 5):
            raise ValueError("importance must be between 1 and 5")
        if self.estimated_minutes <= 0:
            raise ValueError("estimated_minutes must be positive")
        if isinstance(self.status, str):
            self.status = Status(self.status)
        # normalise dependencies: strip, dedupe, drop self-reference check later
        seen: list[str] = []
        for dep in self.dependencies or []:
            dep = str(dep).strip()
            if dep and dep not in seen:
                seen.append(dep)
        self.dependencies = seen
        if self.id in self.dependencies:
            raise ValueError(f"task {self.id} cannot depend on itself")

    @property
    def is_completed(self) -> bool:
        return self.status == Status.COMPLETED

    def days_until_due(self, today: date) -> int | None:
        if self.due_date is None:
            return None
        return (self.due_date - today).days

    def is_overdue(self, today: date) -> bool:
        if self.is_completed or self.due_date is None:
            return False
        return self.due_date < today
