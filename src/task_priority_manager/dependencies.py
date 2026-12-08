"""Dependency handling: executability, topological order, cycle detection."""

from __future__ import annotations

from .models import Task


class CycleError(ValueError):
    """Raised when task dependencies form a cycle."""

    def __init__(self, cycle: list[str]):
        self.cycle = cycle
        super().__init__("circular dependency: " + " -> ".join(cycle))


class UnknownDependencyError(ValueError):
    """Raised when a task depends on an id that does not exist."""


def _index(tasks: list[Task]) -> dict[str, Task]:
    by_id: dict[str, Task] = {}
    for task in tasks:
        if task.id in by_id:
            raise ValueError(f"duplicate task id: {task.id}")
        by_id[task.id] = task
    for task in tasks:
        for dep in task.dependencies:
            if dep not in by_id:
                raise UnknownDependencyError(
                    f"task {task.id} depends on unknown task {dep}"
                )
    return by_id


def find_cycle(tasks: list[Task]) -> list[str] | None:
    """Return one dependency cycle as a list of ids, or None."""
    by_id = _index(tasks)
    WHITE, GRAY, BLACK = 0, 1, 2
    color = {tid: WHITE for tid in by_id}
    stack: list[str] = []

    def dfs(tid: str) -> list[str] | None:
        color[tid] = GRAY
        stack.append(tid)
        for dep in by_id[tid].dependencies:
            if color[dep] == GRAY:
                start = stack.index(dep)
                return stack[start:] + [dep]
            if color[dep] == WHITE:
                found = dfs(dep)
                if found:
                    return found
        stack.pop()
        color[tid] = BLACK
        return None

    for tid in sorted(by_id):
        if color[tid] == WHITE:
            found = dfs(tid)
            if found:
                return found
    return None


def topological_sort(tasks: list[Task]) -> list[Task]:
    """Order tasks so every dependency comes before its dependents.

    Kahn's algorithm with id-sorted ready set for deterministic output.
    Raises CycleError if the graph has a cycle.
    """
    cycle = find_cycle(tasks)
    if cycle:
        raise CycleError(cycle)
    by_id = _index(tasks)
    indegree = {tid: 0 for tid in by_id}
    dependents: dict[str, list[str]] = {tid: [] for tid in by_id}
    for task in tasks:
        for dep in task.dependencies:
            dependents[dep].append(task.id)
            indegree[task.id] += 1
    ready = sorted(tid for tid, deg in indegree.items() if deg == 0)
    order: list[Task] = []
    while ready:
        tid = ready.pop(0)
        order.append(by_id[tid])
        for nxt in sorted(dependents[tid]):
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                ready.append(nxt)
        ready.sort()
    if len(order) != len(tasks):  # defensive; find_cycle already guards
        raise CycleError([t.id for t in tasks if t not in order])
    return order


def blockers(task: Task, tasks: list[Task]) -> list[Task]:
    """Incomplete direct dependencies that block ``task``."""
    by_id = _index(tasks)
    return [by_id[d] for d in task.dependencies if not by_id[d].is_completed]


def is_executable(task: Task, tasks: list[Task]) -> bool:
    if task.is_completed:
        return False
    return len(blockers(task, tasks)) == 0


def executable_tasks(tasks: list[Task]) -> list[Task]:
    by_id = _index(tasks)
    result = []
    for task in tasks:
        if task.is_completed:
            continue
        if all(by_id[d].is_completed for d in task.dependencies):
            result.append(task)
    return result


def blocked_tasks(tasks: list[Task]) -> list[tuple[Task, list[Task]]]:
    by_id = _index(tasks)
    result = []
    for task in tasks:
        if task.is_completed:
            continue
        waiting = [by_id[d] for d in task.dependencies if not by_id[d].is_completed]
        if waiting:
            result.append((task, waiting))
    return result
