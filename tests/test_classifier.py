import unittest
from datetime import date, timedelta

from task_priority_manager import Quadrant, Status, Task, classify, group_by_quadrant

TODAY = date(2026, 12, 9)


def make(tid, importance, due_offset=None, status=Status.PENDING):
    due = TODAY + timedelta(days=due_offset) if due_offset is not None else None
    return Task(id=tid, title=f"任务{tid}", importance=importance, due_date=due, status=status)


class TestClassifier(unittest.TestCase):
    def test_q1_important_urgent(self):
        self.assertEqual(classify(make("a", 5, 0), TODAY), Quadrant.Q1)
        self.assertEqual(classify(make("b", 3, 2), TODAY), Quadrant.Q1)
        self.assertEqual(classify(make("c", 4, -3), TODAY), Quadrant.Q1)  # overdue

    def test_q2_important_not_urgent(self):
        self.assertEqual(classify(make("a", 5, 10), TODAY), Quadrant.Q2)
        self.assertEqual(classify(make("b", 3, None), TODAY), Quadrant.Q2)

    def test_q3_urgent_not_important(self):
        self.assertEqual(classify(make("a", 1, 1), TODAY), Quadrant.Q3)
        self.assertEqual(classify(make("b", 2, -1), TODAY), Quadrant.Q3)

    def test_q4_neither(self):
        self.assertEqual(classify(make("a", 1, 30), TODAY), Quadrant.Q4)
        self.assertEqual(classify(make("b", 2, None), TODAY), Quadrant.Q4)

    def test_boundary_urgent_days(self):
        self.assertEqual(classify(make("a", 5, 2), TODAY), Quadrant.Q1)
        self.assertEqual(classify(make("b", 5, 3), TODAY), Quadrant.Q2)

    def test_completed_not_urgent(self):
        task = make("a", 5, -5, status=Status.COMPLETED)
        self.assertEqual(classify(task, TODAY), Quadrant.Q2)

    def test_custom_thresholds(self):
        task = make("a", 3, 5)
        self.assertEqual(classify(task, TODAY, importance_threshold=4), Quadrant.Q4)
        self.assertEqual(classify(task, TODAY, urgent_days=7), Quadrant.Q1)

    def test_group_by_quadrant_counts(self):
        tasks = [make("a", 5, 0), make("b", 5, 9), make("c", 1, 0), make("d", 1, 9), make("e", 4, 1)]
        groups = group_by_quadrant(tasks, TODAY)
        self.assertEqual(len(groups[Quadrant.Q1]), 2)
        self.assertEqual(len(groups[Quadrant.Q2]), 1)
        self.assertEqual(len(groups[Quadrant.Q3]), 1)
        self.assertEqual(len(groups[Quadrant.Q4]), 1)
        self.assertEqual(sum(len(v) for v in groups.values()), 5)

    def test_model_validation(self):
        with self.assertRaises(ValueError):
            Task(id="x", title="t", importance=9)
        with self.assertRaises(ValueError):
            Task(id="x", title="t", estimated_minutes=0)
        with self.assertRaises(ValueError):
            Task(id="x", title="t", dependencies=["x"])
        with self.assertRaises(ValueError):
            Task(id="", title="t")


if __name__ == "__main__":
    unittest.main()
