[README.md](https://github.com/user-attachments/files/36580780/README.md)
# Productivity & Task Tracker

A menu-driven Python console app that stores tasks in JSON, validates every input, and uses **Pandas** and **Matplotlib** to turn your task history into productivity metrics, charts and plain-language insights.

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-analysis-150458?logo=pandas&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-charts-11557c)
![Tests](https://img.shields.io/badge/unit%20tests-23%20passing-2ea44f)

> BCA (AI/DS) Section-E capstone project by **Advik Pandey** - phases: Design, Implementation, Analysis, Testing, Report.

## Features

- **Task management:** add, view, search, update, mark complete and delete tasks (9 menu actions).
- **Nine fields per task** with categories (Study, Work, Personal, Health, Finance), priorities (High, Medium, Low) and a status workflow (Pending, In Progress, Completed).
- **Safe JSON storage:** atomic writes through a temporary file; a corrupted `tasks.json` is backed up to `tasks.json.corrupt` and the app starts fresh.
- **Input validation:** bad input raises a custom `TaskError` and is shown as a readable `[Error]` message instead of crashing. Updates are all-or-nothing.
- **Pandas analysis:** completion rate, overdue count, on-time rate, average days to complete, hours completed, category and priority breakdowns, 30-day trend.
- **Three labelled charts** saved as PNG files, plus automatic insights.
- **23 unit tests** (valid, invalid, boundary, file and analysis cases).

## Project structure

![Project structure](docs/images/project_structure.png)

```
productivity-task-tracker/
├── main.py                 # entry point (menu app, or `test`)
├── requirements.txt
├── README.md
├── .gitignore
├── tracker/
│   ├── config.py           # constants
│   ├── errors.py           # TaskError
│   ├── validation.py       # input validators
│   ├── storage.py          # JSON load/save
│   ├── tasks.py            # add / update / delete / search / display
│   ├── sample_data.py      # 40 reproducible demo tasks
│   ├── analysis.py         # Pandas metrics + console report
│   ├── charts.py           # Matplotlib charts
│   └── cli.py              # menu loop
├── tests/test_tracker.py   # 23 unit tests
├── scripts/generate_assets.py
└── docs/images/            # screenshots, charts, diagrams
```

## Workflow

Every action follows the same path: **input, validation, operation, save**. Invalid input never reaches storage.

![Workflow](docs/images/workflow.png)

## Getting started

```bash
git clone https://github.com/<your-username>/productivity-task-tracker.git
cd productivity-task-tracker
pip install -r requirements.txt

python main.py          # start the menu application
python main.py test     # run the 23 unit tests
```

**First-time demo:** choose `8` (load sample data), then `7` (analysis and charts). Charts are written to `charts/` and tasks to `tasks.json`.

### Menu

| Option | Action | Output |
|---|---|---|
| 1 | Add task | `Added task #N.` |
| 2 | View all tasks | Aligned table + count |
| 3 | Search tasks | Filter by keyword, category, status, priority |
| 4 | Update task | `Task updated.` (all-or-nothing) |
| 5 | Mark complete | Stamps `completed_date` automatically |
| 6 | Delete task | `Deleted: <title>` |
| 7 | Analysis & charts | Metrics, insights, 3 PNG charts |
| 8 | Load sample data | 40 demo tasks |
| 9 | Exit | `Goodbye!` |

## Screenshots

| | |
|---|---|
| ![Add task](docs/images/screenshot_01_add_task.png) | ![Sample data and search](docs/images/screenshot_02_sample_and_search.png) |
| *Add a task, with validation retries* | *Load sample data and search* |
| ![Complete and delete](docs/images/screenshot_03_complete_and_delete.png) | ![Analysis report](docs/images/screenshot_04_analysis_report.png) |
| *Complete, delete and error handling* | *Productivity report* |

![Unit tests](docs/images/screenshot_05_unit_tests.png)

## Charts

![Completion trend](docs/images/completion_trend.png)
![Tasks by category](docs/images/tasks_by_category.png)
![Completion rate by priority](docs/images/priority_completion_rate.png)

> The sample data is randomly generated (fixed seed, dates relative to the day you run it), so figures illustrate the pipeline. With your own tasks the same code reports your real habits.

## Data model

| Field | Type | Rule |
|---|---|---|
| `id` | int | Auto: highest existing ID + 1 |
| `title` | text | Required, 1-100 characters |
| `category` | text | Study, Work, Personal, Health, Finance (case-insensitive) |
| `priority` | text | High, Medium, Low (case-insensitive) |
| `status` | text | Pending, In Progress, Completed (new tasks start Pending) |
| `created_date` | date | Set automatically (`YYYY-MM-DD`) |
| `due_date` | date | Valid date, not in the past at creation (today allowed) |
| `completed_date` | date / null | Set when Completed, cleared if reopened |
| `est_hours` | float | Greater than 0 and at most 24 |

**Why JSON?** Readable and portable, handles missing values (`null`), loads straight into a Pandas DataFrame, and supports safe atomic saving.

## Testing and error handling

`python main.py test` runs 23 tests covering valid input, invalid input (empty title, bad category, impossible date, past due date, non-numeric hours or ID), boundary values (100/101-character titles, 0.1/24/24.5 hours, due today), corrupted and missing files, and empty or sample-data analysis.

| Problem | Handling |
|---|---|
| Invalid input | `TaskError` with a specific message; the menu continues |
| Invalid menu choice | `[Error] Please enter a number from 1 to 9.` |
| Corrupted `tasks.json` | Backed up to `.corrupt`, starts empty |
| File read/write failure | Converted to a clear `TaskError` |
| Analysis with no tasks | Friendly message |
| Missing pandas/matplotlib | Message telling you to `pip install` them |
| Ctrl+C / end of input | Clean exit |
| Anything unexpected | Error type and message, no traceback; menu keeps running |

## Limitations and future work

- Single user, console, local file (no login or cloud sync); SQLite and a GUI or web front end would suit more users.
- Possible extensions: recurring tasks, due-date reminders, PDF report export, weekly e-mail summaries.

## Regenerating the images

```bash
python scripts/generate_assets.py
```

Screenshots are produced by running the real menu code with scripted answers, so they always match the program's behaviour.

## Author

**Advik Pandey** - BCA (AI/DS), Section-E.
