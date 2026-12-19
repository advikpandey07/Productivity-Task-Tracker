"""Regenerate every image in docs/images from the real program.

    python scripts/generate_assets.py

Terminal screenshots are produced by running the actual menu code with scripted
answers (the typed answers are echoed like a real terminal). Charts come from
the sample-data analysis. Diagrams are drawn with Matplotlib.
"""
import builtins
import contextlib
import io
import os
import shutil
import sys
import tempfile
import unittest
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
OUT = os.path.join(ROOT, "docs", "images")
os.makedirs(OUT, exist_ok=True)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from tracker import cli
from tracker.analysis import analyze
from tracker.charts import make_charts
from tracker.sample_data import generate_sample_data

BG, FG, DIM, GREEN = "#1e2a27", "#e8efe9", "#8fa39a", "#7fd6a0"


# --------------------------------------------------------------- terminal
def run_session(answers, data_file, chart_dir):
    """Run cli.main with scripted input; return the transcript like a terminal."""
    feed = iter(answers)
    buf = io.StringIO()

    def fake_input(prompt=""):
        try:
            ans = next(feed)
        except StopIteration:
            raise EOFError
        buf.write(f"{prompt}{ans}\n")
        return ans

    real = builtins.input
    builtins.input = fake_input
    try:
        with contextlib.redirect_stdout(buf):
            cli.main(data_file, chart_dir)
    finally:
        builtins.input = real
    return buf.getvalue()


def terminal_png(text, name, title):
    lines = ["$ " + title] + text.strip("\n").split("\n")
    h = 0.22 * len(lines) + 0.9
    fig = plt.figure(figsize=(9.2, h), facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off"); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    for i, c in enumerate(("#ff5f56", "#ffbd2e", "#27c93f")):
        ax.scatter([0.03 + i * 0.03 * (9.2 / 9.2)], [1 - 0.28 / h], s=70, color=c, transform=ax.transAxes)
    y0 = 1 - 0.75 / h
    for i, line in enumerate(lines):
        color = GREEN if i == 0 else FG
        if line.startswith(("[Error]", "[Warning]")):
            color = "#ff9d8a"
        ax.text(0.03, y0 - i * 0.22 / h, line, family="DejaVu Sans Mono", fontsize=8.6,
                color=color, va="top", transform=ax.transAxes)
    fig.savefig(os.path.join(OUT, name), dpi=150, facecolor=BG)
    plt.close(fig)


def make_screenshots(work):
    data, charts = os.path.join(work, "tasks.json"), os.path.join(work, "charts")
    due = (date.today() + timedelta(days=7)).strftime("%Y-%m-%d")

    t = run_session(["1", "Finish python project", "games", "study", "High", "31-12-2026",
                     due, "2", "2", "9"], data, charts)
    terminal_png(t, "screenshot_01_add_task.png", "python main.py   # add a task (with validation retries)")

    t = run_session(["8", "3", "report", "", "", "", "9"], data, charts)
    terminal_png(t, "screenshot_02_sample_and_search.png", "python main.py   # load sample data, then search")

    small = os.path.join(work, "small.json")
    from tracker.storage import save_tasks
    from tracker.tasks import add_task
    seed = []
    add_task(seed, "Revise probability notes", "study", "medium", due, 1.5)
    add_task(seed, "Gym session", "health", "low", due, 1)
    save_tasks(seed, small)
    t = run_session(["5", "1", "6", "2", "2", "6", "abc", "9"], small, charts)
    terminal_png(t, "screenshot_03_complete_and_delete.png", "python main.py   # complete, delete, error handling")

    t = run_session(["7", "9"], data, charts)
    t = t[t.index("===== PRODUCTIVITY"):t.index("Charts saved")]
    terminal_png(t, "screenshot_04_analysis_report.png", "python main.py   # option 7: analysis report")

    buf = io.StringIO()
    suite = unittest.defaultTestLoader.discover(os.path.join(ROOT, "tests"), top_level_dir=ROOT)
    with contextlib.redirect_stderr(buf):
        unittest.TextTestRunner(stream=buf, verbosity=2).run(suite)
    lines = [l for l in buf.getvalue().splitlines() if "[Warning]" not in l]
    terminal_png("\n".join(lines).replace("(tests.test_tracker.TestTracker.", "(").replace("(test_tracker.TestTracker.", "("),
                 "screenshot_05_unit_tests.png", "python main.py test")

    # charts from sample data
    result = analyze(generate_sample_data(), date.today())
    for p in make_charts(result, charts):
        shutil.copy(p, os.path.join(OUT, os.path.basename(p)))


# --------------------------------------------------------------- diagrams
def box(ax, x, y, w, h, text, fc, ec="#1f4d3a", fs=9, color="#10281d", weight="normal"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=fc, ec=ec, lw=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            color=color, weight=weight, linespacing=1.35)


def workflow_png():
    fig, ax = plt.subplots(figsize=(11, 5.2))
    ax.set_xlim(0, 11); ax.set_ylim(0, 5.2); ax.axis("off")
    ax.text(0.2, 4.9, "System design and task flow", fontsize=14, weight="bold", color="#10281d")
    ax.text(0.2, 4.55, "input \u2192 validation \u2192 operation \u2192 save \u2192 analysis \u2192 charts \u2192 report",
            fontsize=9.5, color="#555")
    stages = [("1. User menu", "cli.py\nmain() \u00b7 9 options"),
              ("2. Validation", "validation.py\nraises TaskError"),
              ("3. Task operations", "tasks.py\nadd \u00b7 update \u00b7 delete\nsearch \u00b7 display"),
              ("4. JSON storage", "storage.py\ntasks.json\natomic write")]
    stages2 = [("5. Pandas analysis", "analysis.py\nmetrics \u00b7 groupby\nrolling trend"),
               ("6. Charts", "charts.py\n3 labelled PNGs\n\u2192 charts/"),
               ("7. Console report", "analysis.py\nprint_report()\ninsights")]
    w, h = 2.25, 1.35
    for i, (t, s) in enumerate(stages):
        x = 0.3 + i * 2.65
        box(ax, x, 2.45, w, h, f"{t}\n{s}", "#e3f1e8")
        if i < 3:
            ax.annotate("", (x + 2.65 - 0.03, 3.12), (x + w + 0.03, 3.12),
                        arrowprops=dict(arrowstyle="-|>", color="#1f4d3a", lw=1.5))
    for i, (t, s) in enumerate(stages2):
        x = 1.6 + i * 2.65
        box(ax, x, 0.55, w, h, f"{t}\n{s}", "#fdebd9", ec="#9a5a1a")
        if i < 2:
            ax.annotate("", (x + 2.65 - 0.03, 1.22), (x + w + 0.03, 1.22),
                        arrowprops=dict(arrowstyle="-|>", color="#9a5a1a", lw=1.5))
    ax.plot([9.375, 9.375, 2.725], [2.45, 2.15, 2.15], color="#555", lw=1.2)
    ax.annotate("", (2.725, 1.92), (2.725, 2.15), arrowprops=dict(arrowstyle="-|>", color="#555", lw=1.2))
    ax.text(6.0, 2.2, "tasks loaded into a DataFrame", fontsize=8, color="#555", ha="center")
    fig.savefig(os.path.join(OUT, "workflow.png"), dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)


TREE = [
    ("productivity-task-tracker/", 0, "root"),
    ("\u251c\u2500\u2500 main.py", 0, "Entry point: menu app, or `test` to run the unit tests"),
    ("\u251c\u2500\u2500 requirements.txt", 0, "pandas, matplotlib"),
    ("\u251c\u2500\u2500 README.md", 0, "Project documentation"),
    ("\u251c\u2500\u2500 .gitignore", 0, "Ignores tasks.json, charts/, caches, venvs"),
    ("\u251c\u2500\u2500 tracker/", 0, "Application package"),
    ("\u2502   \u251c\u2500\u2500 config.py", 0, "Constants: categories, priorities, limits"),
    ("\u2502   \u251c\u2500\u2500 errors.py", 0, "TaskError exception"),
    ("\u2502   \u251c\u2500\u2500 validation.py", 0, "Input validators"),
    ("\u2502   \u251c\u2500\u2500 storage.py", 0, "JSON load/save, atomic writes, backup"),
    ("\u2502   \u251c\u2500\u2500 tasks.py", 0, "Add, update, delete, search, display"),
    ("\u2502   \u251c\u2500\u2500 sample_data.py", 0, "40 reproducible demo tasks"),
    ("\u2502   \u251c\u2500\u2500 analysis.py", 0, "Pandas metrics and console report"),
    ("\u2502   \u251c\u2500\u2500 charts.py", 0, "Matplotlib charts (3 PNGs)"),
    ("\u2502   \u2514\u2500\u2500 cli.py", 0, "Menu loop and prompts"),
    ("\u251c\u2500\u2500 tests/", 0, "23 unit tests"),
    ("\u2502   \u2514\u2500\u2500 test_tracker.py", 0, ""),
    ("\u251c\u2500\u2500 scripts/", 0, ""),
    ("\u2502   \u2514\u2500\u2500 generate_assets.py", 0, "Rebuilds screenshots, charts, diagrams"),
    ("\u2514\u2500\u2500 docs/images/", 0, "Screenshots, charts, structure, workflow"),
]


def structure_png():
    h = 0.34 * len(TREE) + 0.9
    fig = plt.figure(figsize=(9.5, h), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off"); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.text(0.04, 1 - 0.45 / h, "Project structure", fontsize=14, weight="bold", color="#10281d", va="center")
    for i, (name, _, note) in enumerate(TREE):
        y = 1 - (0.95 + i * 0.34) / h
        folder = name.rstrip().endswith("/")
        ax.text(0.04, y, name, family="DejaVu Sans Mono", fontsize=10.5, va="center",
                color="#1f4d3a" if folder else "#222", weight="bold" if folder else "normal")
        if note and i:
            ax.text(0.52, y, note, fontsize=9, va="center", color="#666")
    fig.savefig(os.path.join(OUT, "project_structure.png"), dpi=150, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as work:
        make_screenshots(work)
    workflow_png()
    structure_png()
    print("Images written to", OUT)
