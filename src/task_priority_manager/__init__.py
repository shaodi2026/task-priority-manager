"""task-priority-manager: Eisenhower-matrix task prioritisation.

Zero-dependency Python toolkit to classify tasks into four quadrants,
score deadline urgency, resolve dependencies, build a daily plan that
fits your available time, and track completion statistics.
"""

from .classifier import classify, group_by_quadrant, is_important, is_urgent
from .dependencies import (
    CycleError,
    UnknownDependencyError,
    blocked_tasks,
    executable_tasks,
    find_cycle,
    is_executable,
    topological_sort,
)
from .importer import export_to_json, import_from_csv, import_from_json, import_tasks
from .models import Quadrant, Status, Task
from .planner import DailyPlan, generate_daily_plan, quadrant_focus
from .scoring import overdue_days, priority_score, rank_tasks, urgency_score
from .stats import (
    completion_rate,
    completions_by_day,
    overdue_rate,
    render_summary,
    stats_by_quadrant,
    summary,
)

__version__ = "0.1.0"

__all__ = [
    "Task",
    "Status",
    "Quadrant",
    "classify",
    "group_by_quadrant",
    "is_important",
    "is_urgent",
    "urgency_score",
    "priority_score",
    "overdue_days",
    "rank_tasks",
    "topological_sort",
    "find_cycle",
    "executable_tasks",
    "blocked_tasks",
    "is_executable",
    "CycleError",
    "UnknownDependencyError",
    "DailyPlan",
    "generate_daily_plan",
    "quadrant_focus",
    "completion_rate",
    "overdue_rate",
    "stats_by_quadrant",
    "completions_by_day",
    "summary",
    "render_summary",
    "import_tasks",
    "import_from_json",
    "import_from_csv",
    "export_to_json",
    "__version__",
]
