import random
import unittest
from datetime import date, timedelta

from task_priority_manager import Status, Task, priority_score, rank_tasks, urgency_score

TODAY = date(2026, 12, 9)


def make(tid, importance=3, due_offset=None, minutes=30, status=Status.PENDING):
    due = TODAY + timedelta(days=due_offset) if due_offset is not None else None
    return Task(id=tid, title=f"任务{tid}", importance=importance, due_date=due,
                estimated_minutes=minutes, status=status)


class TestUrgencyScore(unittest.TestCase):
    def test_overdue_is_max(self):
        self.assertEqual(urgency_score(make("a", due_offset=-1), TODAY), 100.0)
        self.assertEqual(urgency_score(make("b", due_offset=-30), TODAY), 100.0)

    def test_known_points(self):
        self.assertEqual(urgency_score(make("a", due_offset=0), TODAY), 95.0)
        self.assertEqual(urgency_score(make("b", due_offset=1), TODAY), 85.0)
        self.assertEqual(urgency_score(make("c", due_offset=2), TODAY), 75.0)
        self.assertEqual(urgency_score(make("d", due_offset=3), TODAY), 65.0)
        self.assertEqual(urgency_score(make("e", due_offset=None), TODAY), 10.0)

    def test_completed_scores_zero(self):
        self.assertEqual(urgency_score(make("a", due_offset=-1, status=Status.COMPLETED), TODAY), 0.0)
        self.assertEqual(priority_score(make("a", status=Status.COMPLETED), TODAY), 0.0)

    def test_urgency_monotonic_in_due_date(self):
        scores = [urgency_score(make(f"t{d}", due_offset=d), TODAY) for d in range(-2, 40)]
        for earlier, later in zip(scores, scores[1:]):
            self.assertGreaterEqual(earlier, later)

    def test_importance_raises_priority(self):
        low = priority_score(make("a", importance=1, due_offset=5), TODAY)
        high = priority_score(make("b", importance=5, due_offset=5), TODAY)
        self.assertGreater(high, low)


class TestRankingRandomOracle(unittest.TestCase):
    """Randomised cross-check: rank_tasks must match a brute-force sort."""

    def test_rank_matches_brute_force(self):
        rng = random.Random(20261209)
        for trial in range(60):
            tasks = []
            for i in range(rng.randint(1, 25)):
                offset = rng.choice([None, rng.randint(-10, 30)])
                tasks.append(make(
                    f"t{i}", importance=rng.randint(1, 5), due_offset=offset,
                    minutes=rng.choice([10, 20, 30, 60, 90]),
                    status=rng.choice([Status.PENDING, Status.PENDING, Status.COMPLETED]),
                ))
            ranked = rank_tasks(tasks, TODAY)
            # brute force: repeated max-extraction with the documented key
            remaining = [t for t in tasks if not t.is_completed]
            brute = []
            while remaining:
                best = min(remaining, key=lambda t: (
                    -priority_score(t, TODAY),
                    t.due_date.toordinal() if t.due_date else 10**9,
                    t.estimated_minutes, t.id))
                brute.append(best)
                remaining.remove(best)
            self.assertEqual([t.id for t in ranked], [t.id for t in brute],
                             f"trial {trial}")

    def test_rank_excludes_completed_and_is_sorted(self):
        rng = random.Random(7)
        tasks = [make(f"t{i}", importance=rng.randint(1, 5),
                      due_offset=rng.randint(-5, 20),
                      status=rng.choice([Status.PENDING, Status.COMPLETED]))
                 for i in range(40)]
        ranked = rank_tasks(tasks, TODAY)
        self.assertTrue(all(not t.is_completed for t in ranked))
        scores = [priority_score(t, TODAY) for t in ranked]
        self.assertEqual(scores, sorted(scores, reverse=True))


if __name__ == "__main__":
    unittest.main()
