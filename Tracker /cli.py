"""Menu-driven console interface."""
from .analysis import analyze, print_report
from .charts import make_charts
from .config import CATEGORIES, CHART_DIR, DATA_FILE, PRIORITIES
from .errors import TaskError
from .sample_data import generate_sample_data
from .storage import load_tasks, save_tasks
from .tasks import (add_task, delete_task, display_tasks, search_tasks, update_task,
                    validate_choice, validate_due_date, validate_hours, validate_title)

MENU = """
===== TASK & PRODUCTIVITY TRACKER =====
1. Add task        5. Mark task complete
2. View all tasks  6. Delete task
3. Search tasks    7. Analysis & charts
4. Update task     8. Load sample data
9. Exit"""


def ask(prompt, validator=None):
    """Repeat one question until the answer passes validation."""
    while True:
        answer = input(prompt)
        if validator is None:
            return answer
        try:
            return validator(answer)
        except TaskError as exc:
            print(f"[Error] {exc}")


def _add(tasks, path):
    title = ask("Title: ", validate_title)
    category = ask(f"Category {CATEGORIES}: ", lambda v: validate_choice(v, CATEGORIES, "category"))
    priority = ask(f"Priority {PRIORITIES}: ", lambda v: validate_choice(v, PRIORITIES, "priority"))
    due = ask("Due date (YYYY-MM-DD): ", lambda v: (validate_due_date(v), v)[1])
    hours = ask("Estimated hours (e.g. 1.5): ", validate_hours)
    task = add_task(tasks, title, category, priority, due, hours)
    save_tasks(tasks, path)
    print(f"Added task #{task['id']}.")


def _update(tasks, path):
    task_id = input("Task ID to update: ")
    print("Leave a field blank to keep its current value.")
    changes = {}
    for field, label in (("title", "New title"), ("category", "New category"),
                         ("priority", "New priority"), ("status", "New status"),
                         ("due_date", "New due date"), ("est_hours", "New hours")):
        value = input(f"{label}: ").strip()
        if value:
            changes[field] = value
    update_task(tasks, task_id, **changes)
    save_tasks(tasks, path)
    print("Task updated.")


def _complete(tasks, path):
    update_task(tasks, input("Task ID to complete: "), status="Completed")
    save_tasks(tasks, path)
    print("Task marked complete.")


def _delete(tasks, path):
    task = delete_task(tasks, input("Task ID to delete: "))
    save_tasks(tasks, path)
    print(f"Deleted: {task['title']}")


def _search(tasks):
    results = search_tasks(
        tasks,
        keyword=input("Keyword (blank = any): "),
        category=input("Category (blank = any): "),
        status=input("Status (blank = any): "),
        priority=input("Priority (blank = any): "),
    )
    display_tasks(results)


def _analysis(tasks, chart_dir):
    result = analyze(tasks)
    print_report(result)
    paths = make_charts(result, chart_dir)
    print("\nCharts saved:")
    for p in paths:
        print(f"  {p}")


def main(data_file=DATA_FILE, chart_dir=CHART_DIR):
    tasks = load_tasks(data_file)
    while True:
        try:
            print(MENU)
            choice = input("Choose (1-9): ").strip()
            if choice == "1":
                _add(tasks, data_file)
            elif choice == "2":
                display_tasks(tasks)
            elif choice == "3":
                _search(tasks)
            elif choice == "4":
                _update(tasks, data_file)
            elif choice == "5":
                _complete(tasks, data_file)
            elif choice == "6":
                _delete(tasks, data_file)
            elif choice == "7":
                _analysis(tasks, chart_dir)
            elif choice == "8":
                tasks[:] = generate_sample_data()
                save_tasks(tasks, data_file)
                print(f"Loaded {len(tasks)} sample tasks.")
            elif choice == "9":
                print("Goodbye!")
                return
            else:
                raise TaskError("Please enter a number from 1 to 9.")
        except TaskError as exc:
            print(f"[Error] {exc}")
        except (KeyboardInterrupt, EOFError):
            print("\nInterrupted. Goodbye!")
            return
        except Exception as exc:  # last-resort handler: no traceback for the user
            print(f"[Unexpected error] {type(exc).__name__}: {exc}")
