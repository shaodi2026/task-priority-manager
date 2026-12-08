import random
import unittest

from task_priority_manager import (
    CycleError, Status, Task, UnknownDependencyError,
    blocked_tasks, executable_tasks, find_cycle, is_executable, topological_sort,
)


def make(tid, deps=None, status=Status.PENDING):
    return Task(id=tid, title=f"任务{tid}", dependencies=deps or [], status=status)


class TestDependencies(unittest.TestCase):
    def test_executable_only_when_deps_done(self):
        a = make("a")
        b = make("b", ["a"])
        self.assertTrue(is_executable(a, [a, b]))
        self.assertFalse(is_executable(b, [a, b]))
        a.status = Status.COMPLETED
        self.assertTrue(is_executable(b, [a, b]))
        self.assertFalse(is_executable(a, [a, b]))  # completed tasks are not executable

    def test_blocked_lists_waiting(self):
        a, b, c = make("a"), make("b", ["a"]), make("c", ["a", "b"])
        blocked = dict((t.id, [w.id for w in w]) for t, w in blocked_tasks([a, b, c]))
        self.assertEqual(blocked, {"b": ["a"], "c": ["a", "b"]})
        self.assertEqual([t.id for t in executable_tasks([a, b, c])], ["a"])

    def test_topological_order_chain_and_diamond(self):
        tasks = [make("d", ["b", "c"]), make("c", ["a"]), make("b", ["a"]), make("a")]
        order = [t.id for t in topological_sort(tasks)]
        self.assertLess(order.index("a"), order.index("b"))
        self.assertLess(order.index("a"), order.index("c"))
        self.assertLess(order.index("b"), order.index("d"))
        self.assertLess(order.index("c"), order.index("d"))

    def test_cycle_detection(self):
        tasks = [make("a", ["c"]), make("b", ["a"]), make("c", ["b"])]
        cycle = find_cycle(tasks)
        self.assertIsNotNone(cycle)
        self.assertEqual(cycle[0], cycle[-1])
        with self.assertRaises(CycleError):
            topological_sort(tasks)

    def test_no_cycle_returns_none(self):
        self.assertIsNone(find_cycle([make("a"), make("b", ["a"])]))

    def test_unknown_dependency(self):
        with self.assertRaises(UnknownDependencyError):
            topological_sort([make("a", ["ghost"])])

    def test_duplicate_ids_rejected(self):
        with self.assertRaises(ValueError):
            topological_sort([make("a"), make("a")])

    def test_random_dag_topology_is_legal(self):
        """Random DAGs: every dependency must precede its dependent."""
        rng = random.Random(20261209)
        for trial in range(50):
            n = rng.randint(2, 30)
            tasks = []
            for i in range(n):
                # deps only on lower indices -> guaranteed acyclic
                deps = [f"t{j}" for j in range(i) if rng.random() < 0.25]
                tasks.append(make(f"t{i}", deps))
            rng.shuffle(tasks)
            order = topological_sort(tasks)
            position = {t.id: idx for idx, t in enumerate(order)}
            self.assertEqual(len(order), n)
            for task in tasks:
                for dep in task.dependencies:
                    self.assertLess(position[dep], position[task.id],
                                    f"trial {trial}: {dep} before {task.id}")
            self.assertIsNone(find_cycle(tasks))


if __name__ == "__main__":
    unittest.main()
