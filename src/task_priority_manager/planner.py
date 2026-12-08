"""Daily plan generation: priority-ordered scheduling within a time budget."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

from .classifier import classify
from .dependencies import blocked_tasks, executable_tasks
from .models import Quadrant, Task
from .scoring import priority_score, rank_tasks


@dataclass
class DailyPlan:
    today: date
    available_minutes: int
    scheduled: list[Task] = field(default_factory=list)
    deferred: list[Task] = field(default_factory=list)
    blocked: list[tuple[Task, list[Task]]] = field(default_factory=list)

    @property
    def scheduled_minutes(self) -> int:
        return sum(t.estimated_minutes for t in self.scheduled)

    @property
    def remaining_minutes(self) -> int:
        return self.available_minutes - self.scheduled_minutes

    @property
    def utilization(self) -> float:
        if self.available_minutes <= 0:
            return 0.0
        return self.scheduled_minutes / self.available_minutes

    def render(self) -> str:
        lines = [
            f"每日计划 {self.today.isoformat()}（可用 {self.available_minutes} 分钟）",
            f"已排 {len(self.scheduled)} 项 / {self.scheduled_minutes} 分钟"
            f"（利用率 {self.utilization:.0%}，剩余 {self.remaining_minutes} 分钟）",
        ]
        for i, task in enumerate(self.scheduled, 1):
            quadrant = classify(task, self.today)
            due = task.due_date.isoformat() if task.due_date else "无截止"
            lines.append(
                f"  {i}. [{quadrant.value}] {task.title}"
                f"（{task.estimated_minutes} 分钟，截止 {due}，"
                f"优先级 {priority_score(task, self.today):.1f}）"
            )
        if self.deferred:
            lines.append(f"顺延 {len(self.deferred)} 项（时间不足）：")
            for task in self.deferred:
                lines.append(f"  - {task.title}（{task.estimated_minutes} 分钟）")
        if self.blocked:
            lines.append(f"被依赖阻塞 {len(self.blocked)} 项：")
            for task, waiting in self.blocked:
                names = "、".join(w.title for w in waiting)
                lines.append(f"  - {task.title} ← 等待：{names}")
        return "\n".join(lines)


def generate_daily_plan(
    tasks: list[Task], today: date, available_minutes: int
) -> DailyPlan:
    """Greedily schedule executable tasks by priority within the budget.

    Blocked tasks (unfinished dependencies) never enter the plan.
    A task that does not fit in the remaining budget is deferred, and
    smaller lower-priority tasks may still fill the gap.
    """
    if available_minutes < 0:
        raise ValueError("available_minutes must be non-negative")
    ready = executable_tasks(tasks)
    ranked = rank_tasks(ready, today)
    plan = DailyPlan(today=today, available_minutes=available_minutes)
    remaining = available_minutes
    for task in ranked:
        if task.estimated_minutes <= remaining:
            plan.scheduled.append(task)
            remaining -= task.estimated_minutes
        else:
            plan.deferred.append(task)
    plan.blocked = blocked_tasks(tasks)
    return plan


def quadrant_focus(plan: DailyPlan) -> dict[Quadrant, int]:
    """Minutes scheduled per quadrant — a quick balance check."""
    focus: dict[Quadrant, int] = {q: 0 for q in Quadrant}
    for task in plan.scheduled:
        focus[classify(task, plan.today)] += task.estimated_minutes
    return focus
