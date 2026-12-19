"""Reproducible demo data (fixed random seed) for the analysis module."""
import random
from datetime import date, timedelta

from .config import CATEGORIES, DATE_FMT, PRIORITIES

TITLES = ["Gym session", "Practice coding", "Doctor appointment", "Clean workspace",
          "Pay bills", "Plan budget", "Review notes", "Submit report",
          "Read chapter", "Team meeting prep", "Update resume"]


def generate_sample_data(today=None, count=40, seed=42):
    """Create `count` tasks spread over the 30 days up to `today`."""
    today = today or date.today()
    rng = random.Random(seed)
    tasks = []
    for i in range(1, count + 1):
        created = today - timedelta(days=rng.randint(0, 29))
        due = created + timedelta(days=rng.randint(1, 7))
        status = rng.choices(["Pending", "In Progress", "Completed"], weights=[3, 2, 4])[0]
        completed = None
        if status == "Completed":
            completed = min(created + timedelta(days=rng.randint(0, 5)), today)
        tasks.append({
            "id": i,
            "title": f"{rng.choice(TITLES)} #{i}",
            "category": rng.choice(CATEGORIES),
            "priority": rng.choice(PRIORITIES),
            "status": status,
            "created_date": created.strftime(DATE_FMT),
            "due_date": due.strftime(DATE_FMT),
            "completed_date": completed.strftime(DATE_FMT) if completed else None,
            "est_hours": round(rng.uniform(0.5, 4.0), 1),
        })
    return tasks
