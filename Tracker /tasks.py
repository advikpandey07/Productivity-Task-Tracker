"""Task operations: add, update, delete, search and display."""
from datetime import date

from .config import CATEGORIES, DATE_FMT, PRIORITIES, STATUSES
from .errors import TaskError
from .validation import (parse_date, validate_choice, validate_due_date,
                         validate_hours, validate_id, validate_title)

UPDATABLE = ("title", "category", "priority", "status", "due_date", "est_hours")


def next_id(tasks):
    return max((t["id"] for t in tasks), default=0) + 1


def find_task(tasks, task_id):
    task_id = validate_id(task_id)
    for t in tasks:
        if t["id"] == task_id:
            return t
    raise TaskError(f"No task found with ID {task_id}.")


def add_task(tasks, title, category, priority, due_date, est_hours, today=None):
    today = today or date.today()
    task = {
        "id": next_id(tasks),
        "title": validate_title(title),
        "category": validate_choice(category, CATEGORIES, "category"),
        "priority": validate_choice(priority, PRIORITIES, "priority"),
        "status": "Pending",
        "created_date": today.strftime(DATE_FMT),
        "due_date": validate_due_date(due_date, today).strftime(DATE_FMT),
        "completed_date": None,
        "est_hours": validate_hours(est_hours),
    }
    tasks.append(task)
    return task


def update_task(tasks, task_id, today=None, **changes):
    """All-or-nothing: validate every change on a copy, then apply."""
    today = today or date.today()
    task = find_task(tasks, task_id)
    updated = dict(task)
    for field, value in changes.items():
        if field not in UPDATABLE:
            raise TaskError(f"Cannot update unknown field '{field}'.")
        if field == "title":
            updated[field] = validate_title(value)
        elif field == "category":
            updated[field] = validate_choice(value, CATEGORIES, "category")
        elif field == "priority":
            updated[field] = validate_choice(value, PRIORITIES, "priority")
        elif field == "status":
            updated[field] = validate_choice(value, STATUSES, "status")
        elif field == "due_date":
            updated[field] = parse_date(value).strftime(DATE_FMT)
        elif field == "est_hours":
            updated[field] = validate_hours(value)
    if updated["status"] == "Completed" and task["status"] != "Completed":
        updated["completed_date"] = today.strftime(DATE_FMT)
    elif updated["status"] != "Completed":
        updated["completed_date"] = None
    task.update(updated)
    return task


def delete_task(tasks, task_id):
    task = find_task(tasks, task_id)
    tasks.remove(task)
    return task


def search_tasks(tasks, keyword="", category="", status="", priority=""):
    """Combine filters; blank filters are ignored."""
    keyword = (keyword or "").strip().lower()
    category = validate_choice(category, CATEGORIES, "category") if str(category).strip() else ""
    status = validate_choice(status, STATUSES, "status") if str(status).strip() else ""
    priority = validate_choice(priority, PRIORITIES, "priority") if str(priority).strip() else ""
    return [
        t for t in tasks
        if (not keyword or keyword in t["title"].lower())
        and (not category or t["category"] == category)
        and (not status or t["status"] == status)
        and (not priority or t["priority"] == priority)
    ]


def display_tasks(tasks):
    print(f"{'ID':<4}{'Title':<32}{'Category':<10}{'Priority':<9}{'Status':<12}Due")
    print("-" * 78)
    for t in tasks:
        print(f"{t['id']:<4}{t['title'][:30]:<32}{t['category']:<10}"
              f"{t['priority']:<9}{t['status']:<12}{t['due_date']}")
    print(f"({len(tasks)} task(s))")
