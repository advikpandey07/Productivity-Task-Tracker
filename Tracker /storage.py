"""JSON file storage: atomic writes and corrupted-file backup."""
import json
import os
import tempfile

from .config import DATA_FILE
from .errors import TaskError


def load_tasks(path=DATA_FILE):
    """Return the task list. Missing file -> []; corrupted file -> backed up, []."""
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            raise ValueError("top-level JSON value is not a list")
        return data
    except (json.JSONDecodeError, ValueError):
        backup = path + ".corrupt"
        try:
            os.replace(path, backup)
        except OSError as exc:
            raise TaskError(f"Could not back up damaged file: {exc}")
        print(f"[Warning] {path} was corrupted. Backed up to {backup}. Starting fresh.")
        return []
    except OSError as exc:
        raise TaskError(f"Could not read {path}: {exc}")


def save_tasks(tasks, path=DATA_FILE):
    """Write to a temp file, then swap it in so a crash never leaves a half file."""
    folder = os.path.dirname(os.path.abspath(path))
    tmp_path = None
    try:
        fd, tmp_path = tempfile.mkstemp(dir=folder, suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(tasks, f, indent=2)
        os.replace(tmp_path, path)
    except OSError as exc:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)
        raise TaskError(f"Could not save {path}: {exc}")
