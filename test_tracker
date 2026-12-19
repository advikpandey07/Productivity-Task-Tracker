"""23 unit tests: valid, invalid, boundary, file and analysis cases."""
import os
import tempfile
import unittest
from datetime import date

from tracker.analysis import analyze
from tracker.errors import TaskError
from tracker.sample_data import generate_sample_data
from tracker.storage import load_tasks, save_tasks
from tracker.tasks import (add_task, delete_task, search_tasks, update_task)

TODAY = date(2026, 11, 23)


def make(tasks, **kw):
    args = dict(title="Read chapter", category="Study", priority="High",
                due_date="2026-11-30", est_hours=2, today=TODAY)
    args.update(kw)
    return add_task(tasks, **args)


class TestTracker(unittest.TestCase):
    def setUp(self):
        self.tasks = []

    # ---- valid ----
    def test_add_valid(self):
        t = make(self.tasks)
        self.assertEqual((t["id"], t["status"]), (1, "Pending"))

    def test_case_insensitive_choice(self):
        t = make(self.tasks, category="work", priority="LOW")
        self.assertEqual((t["category"], t["priority"]), ("Work", "Low"))

    def test_complete_sets_date(self):
        make(self.tasks)
        t = update_task(self.tasks, 1, today=TODAY, status="Completed")
        self.assertEqual(t["completed_date"], "2026-11-23")

    def test_search(self):
        make(self.tasks, title="Read book")
        make(self.tasks, title="Run", category="Health")
        self.assertEqual(len(search_tasks(self.tasks, keyword="read")), 1)
        self.assertEqual(len(search_tasks(self.tasks, category="health")), 1)

    def test_delete(self):
        make(self.tasks)
        delete_task(self.tasks, 1)
        self.assertEqual(self.tasks, [])

    def test_save_load_roundtrip(self):
        make(self.tasks)
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "t.json")
            save_tasks(self.tasks, p)
            self.assertEqual(load_tasks(p), self.tasks)

    # ---- invalid ----
    def test_empty_title(self):
        with self.assertRaises(TaskError):
            make(self.tasks, title="   ")

    def test_bad_category(self):
        with self.assertRaises(TaskError):
            make(self.tasks, category="Games")

    def test_bad_date_format(self):
        with self.assertRaises(TaskError):
            make(self.tasks, due_date="30-11-2026")

    def test_impossible_date(self):
        with self.assertRaises(TaskError):
            make(self.tasks, due_date="2026-02-30")

    def test_past_due_date(self):
        with self.assertRaises(TaskError):
            make(self.tasks, due_date="2026-11-22")

    def test_non_numeric_hours(self):
        with self.assertRaises(TaskError):
            make(self.tasks, est_hours="abc")

    def test_delete_missing(self):
        with self.assertRaises(TaskError):
            delete_task(self.tasks, 99)

    def test_non_numeric_id(self):
        with self.assertRaises(TaskError):
            delete_task(self.tasks, "abc")

    def test_update_unknown_field(self):
        make(self.tasks)
        with self.assertRaises(TaskError):
            update_task(self.tasks, 1, color="red")

    def test_failed_update_changes_nothing(self):
        make(self.tasks)
        with self.assertRaises(TaskError):
            update_task(self.tasks, 1, title="New title", priority="Urgent")
        self.assertEqual(self.tasks[0]["title"], "Read chapter")

    # ---- boundary ----
    def test_title_length_boundary(self):
        make(self.tasks, title="x" * 100)
        with self.assertRaises(TaskError):
            make(self.tasks, title="x" * 101)

    def test_hours_boundary(self):
        make(self.tasks, est_hours=0.1)
        make(self.tasks, est_hours=24)
        for bad in (0, -1, 24.5):
            with self.assertRaises(TaskError):
                make(self.tasks, est_hours=bad)

    def test_due_today_allowed(self):
        t = make(self.tasks, due_date="2026-11-23")
        self.assertEqual(t["due_date"], "2026-11-23")

    # ---- file ----
    def test_corrupted_file(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "t.json")
            with open(p, "w") as f:
                f.write("{not json")
            self.assertEqual(load_tasks(p), [])
            self.assertTrue(os.path.exists(p + ".corrupt"))

    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(load_tasks(os.path.join(d, "nope.json")), [])

    # ---- analysis ----
    def test_analyze_empty(self):
        with self.assertRaises(TaskError):
            analyze([])

    def test_analyze_sample(self):
        r = analyze(generate_sample_data(TODAY), TODAY)
        self.assertEqual(r["metrics"]["Total"], 40)
        self.assertTrue(0 <= r["metrics"]["Completion Rate"] <= 100)


if __name__ == "__main__":
    unittest.main()
