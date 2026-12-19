"""Input validation helpers. Every validator raises TaskError on bad input."""
from datetime import date, datetime

from .config import DATE_FMT, MAX_HOURS, MAX_TITLE
from .errors import TaskError


def parse_date(text):
    try:
        return datetime.strptime(str(text).strip(), DATE_FMT).date()
    except ValueError:
        raise TaskError(f"Invalid date '{text}'. Use YYYY-MM-DD.")


def validate_title(title):
    title = str(title).strip()
    if not title:
        raise TaskError("Title cannot be empty.")
    if len(title) > MAX_TITLE:
        raise TaskError(f"Title too long (max {MAX_TITLE} characters).")
    return title


def validate_choice(value, options, label):
    for opt in options:
        if str(value).strip().lower() == opt.lower():
            return opt
    raise TaskError(f"Invalid {label} '{value}'. Choose from: {', '.join(options)}")


def validate_hours(value):
    try:
        hours = float(value)
    except (TypeError, ValueError):
        raise TaskError(f"Estimated hours must be a number, got '{value}'.")
    if not (0 < hours <= MAX_HOURS):  # also rejects NaN
        raise TaskError(f"Estimated hours must be greater than 0 and at most {MAX_HOURS}.")
    return hours


def validate_due_date(text, today=None):
    """Parse a due date; it may be today but not in the past."""
    due = parse_date(text)
    if due < (today or date.today()):
        raise TaskError("Due date cannot be in the past.")
    return due


def validate_id(value):
    try:
        return int(str(value).strip())
    except ValueError:
        raise TaskError("Task ID must be a whole number.")
