import unittest
from datetime import date

from task_priority_manager import (
    Status, export_to_json, import_from_csv, import_from_json, import_tasks,
)

JSON_TEXT = """[
  {"id": "a", "title": "写周报", "importance": 4, "due_date": "2026-12-10",
   "estimated_minutes": 45, "dependencies": []},
  {"id": "b", "title": "发周报", "importance": 3, "due_date": "2026-12-10",
   "estimated_minutes": 10, "dependencies": ["a"], "status": "pending"}
]"""

CSV_TEXT = """id,title,importance,due_date,estimated_minutes,dependencies,status
a,写周报,4,2026-12-10,45,,pending
b,发周报,3,2026-12-10,10,a,pending
"""


class TestImporter(unittest.TestCase):
    def test_import_tasks(self):
        tasks = import_tasks([{"id": "a", "title": "写周报"}])
        self.assertEqual(tasks[0].importance, 3)
        self.assertEqual(tasks[0].estimated_minutes, 30)
        self.assertEqual(tasks[0].status, Status.PENDING)

    def test_import_json(self):
        tasks = import_from_json(JSON_TEXT)
        self.assertEqual(len(tasks), 2)
        self.assertEqual(tasks[0].due_date, date(2026, 12, 10))
        self.assertEqual(tasks[1].dependencies, ["a"])

    def test_import_json_wrapped_object(self):
        tasks = import_from_json('{"tasks": [{"id": "a", "title": "x"}]}')
        self.assertEqual(len(tasks), 1)

    def test_import_csv(self):
        tasks = import_from_csv(CSV_TEXT)
        self.assertEqual(len(tasks), 2)
        self.assertEqual(tasks[1].dependencies, ["a"])
        self.assertEqual(tasks[0].importance, 4)

    def test_duplicate_ids_rejected(self):
        with self.assertRaises(ValueError):
            import_tasks([{"id": "a", "title": "x"}, {"id": "a", "title": "y"}])

    def test_export_round_trip(self):
        original = import_from_json(JSON_TEXT)
        restored = import_from_json(export_to_json(original))
        self.assertEqual(
            [(t.id, t.title, t.importance, t.due_date, t.dependencies) for t in restored],
            [(t.id, t.title, t.importance, t.due_date, t.dependencies) for t in original],
        )


if __name__ == "__main__":
    unittest.main()
