import unittest
from datetime import date, timedelta

from task_priority_manager import Status, Task, generate_daily_plan, quadrant_focus

TODAY = date(2026, 12, 9)


def make(tid, importance=3, due_offset=None, minutes=30, deps=None, status=Status.PENDING):
    due = TODAY + timedelta(days=due_offset) if due_offset is not None else None
    return Task(id=tid, title=f"任务{tid}", importance=importance, due_date=due,
                estimated_minutes=minutes, dependencies=deps or [], status=status)


class TestPlanner(unittest.TestCase):
    def test_respects_budget(self):
        tasks = [make(f"t{i}", minutes=60) for i in range(5)]
        plan = generate_daily_plan(tasks, TODAY, 120)
        self.assertLessEqual(plan.scheduled_minutes, 120)
        self.assertEqual(len(plan.scheduled), 2)
        self.assertEqual(len(plan.deferred), 3)

    def test_higher_priority_scheduled_first(self):
        urgent = make("urgent", importance=5, due_offset=0, minutes=30)
        later = make("later", importance=1, due_offset=30, minutes=30)
        plan = generate_daily_plan([later, urgent], TODAY, 30)
        self.assertEqual([t.id for t in plan.scheduled], ["urgent"])

    def test_blocked_never_scheduled(self):
        a = make("a", minutes=30)
        b = make("b", importance=5, due_offset=0, minutes=30, deps=["a"])
        plan = generate_daily_plan([a, b], TODAY, 300)
        self.assertEqual([t.id for t in plan.scheduled], ["a"])
        self.assertEqual([t.id for t, _ in plan.blocked], ["b"])

    def test_small_task_fills_gap(self):
        big = make("big", importance=5, due_offset=0, minutes=100)
        small = make("small", importance=1, due_offset=20, minutes=20)
        plan = generate_daily_plan([big, small], TODAY, 50)
        self.assertEqual([t.id for t in plan.scheduled], ["small"])
        self.assertEqual([t.id for t in plan.deferred], ["big"])

    def test_zero_budget_and_negative(self):
        plan = generate_daily_plan([make("a")], TODAY, 0)
        self.assertEqual(plan.scheduled, [])
        self.assertEqual(plan.utilization, 0.0)
        with self.assertRaises(ValueError):
            generate_daily_plan([make("a")], TODAY, -10)

    def test_completed_excluded(self):
        done = make("done", status=Status.COMPLETED)
        plan = generate_daily_plan([done, make("open")], TODAY, 300)
        self.assertEqual([t.id for t in plan.scheduled], ["open"])

    def test_render_and_focus(self):
        plan = generate_daily_plan([make("a", importance=5, due_offset=0)], TODAY, 120)
        text = plan.render()
        self.assertIn("每日计划 2026-12-09", text)
        self.assertIn("任务a", text)
        focus = quadrant_focus(plan)
        self.assertEqual(sum(focus.values()), plan.scheduled_minutes)


if __name__ == "__main__":
    unittest.main()
