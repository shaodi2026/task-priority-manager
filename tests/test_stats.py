import random
import unittest
from datetime import date, timedelta

from task_priority_manager import (
    Quadrant, Status, Task, completion_rate, completions_by_day,
    overdue_rate, render_summary, stats_by_quadrant, summary,
)
from task_priority_manager.classifier import classify

TODAY = date(2026, 12, 9)


def make(tid, importance=3, due_offset=None, status=Status.PENDING, completed_offset=None):
    due = TODAY + timedelta(days=due_offset) if due_offset is not None else None
    done = TODAY + timedelta(days=completed_offset) if completed_offset is not None else None
    return Task(id=tid, title=f"任务{tid}", importance=importance, due_date=due,
                status=status, completed_date=done)


class TestStats(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(completion_rate([]), 0.0)
        self.assertEqual(overdue_rate([], TODAY), 0.0)
        self.assertEqual(completions_by_day([]), {})

    def test_completion_and_overdue_rates(self):
        tasks = [
            make("a", status=Status.COMPLETED, completed_offset=0),
            make("b", due_offset=-2),
            make("c", due_offset=3),
            make("d", due_offset=-1, status=Status.COMPLETED, completed_offset=-1),
        ]
        self.assertEqual(completion_rate(tasks), 0.5)
        self.assertEqual(overdue_rate(tasks, TODAY), 0.5)  # 1 of 2 open

    def test_completions_by_day(self):
        tasks = [
            make("a", status=Status.COMPLETED, completed_offset=0),
            make("b", status=Status.COMPLETED, completed_offset=0),
            make("c", status=Status.COMPLETED, completed_offset=-1),
            make("d"),
        ]
        self.assertEqual(completions_by_day(tasks),
                         {"2026-12-08": 1, "2026-12-09": 2})

    def test_render_summary(self):
        tasks = [make("a", status=Status.COMPLETED, completed_offset=0), make("b")]
        text = render_summary(tasks, TODAY)
        self.assertIn("完成率统计（2026-12-09）", text)
        self.assertIn("Q1", text)

    def test_random_stats_match_brute_force(self):
        """Randomised cross-check against naive counting."""
        rng = random.Random(20261209)
        for trial in range(50):
            tasks = []
            for i in range(rng.randint(0, 30)):
                status = rng.choice([Status.PENDING, Status.IN_PROGRESS, Status.COMPLETED])
                tasks.append(make(
                    f"t{i}", importance=rng.randint(1, 5),
                    due_offset=rng.choice([None, rng.randint(-7, 14)]),
                    status=status,
                    completed_offset=rng.randint(-3, 0) if status == Status.COMPLETED else None,
                ))
            data = summary(tasks, TODAY)
            # brute force
            done = 0
            overdue = 0
            open_count = 0
            per_day = {}
            for t in tasks:
                if t.is_completed:
                    done += 1
                    if t.completed_date:
                        key = t.completed_date.isoformat()
                        per_day[key] = per_day.get(key, 0) + 1
                else:
                    open_count += 1
                    if t.due_date and t.due_date < TODAY:
                        overdue += 1
            self.assertEqual(data["completed"], done, f"trial {trial}")
            self.assertEqual(data["overdue"], overdue, f"trial {trial}")
            self.assertEqual(data["by_day"], dict(sorted(per_day.items())), f"trial {trial}")
            expected_rate = done / len(tasks) if tasks else 0.0
            self.assertAlmostEqual(data["completion_rate"], expected_rate)
            # per-quadrant totals must partition the whole set
            by_q = stats_by_quadrant(tasks, TODAY)
            self.assertEqual(sum(r["total"] for r in by_q.values()), len(tasks))
            self.assertEqual(sum(r["completed"] for r in by_q.values()), done)
            for q in Quadrant:
                members = [t for t in tasks if classify(t, TODAY) == q]
                self.assertEqual(by_q[q]["total"], len(members))


if __name__ == "__main__":
    unittest.main()
