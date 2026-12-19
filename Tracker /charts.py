"""Three labelled Matplotlib charts saved as PNG files."""
import os

from .config import CHART_DIR
from .errors import TaskError

BLUE, ORANGE = "#257de0", "#f47230"
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"


def _plt():
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        return plt
    except ImportError:
        raise TaskError("Matplotlib is not installed. Run: pip install pandas matplotlib")


def _style(ax, title, xlabel, ylabel):
    ax.set_title(title, loc="left", fontsize=13, color=INK, fontweight="bold")
    ax.set_xlabel(xlabel, color=MUTED)
    ax.set_ylabel(ylabel, color=MUTED)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=MUTED)


def make_charts(result, out_dir=CHART_DIR):
    """Save completion_trend.png, tasks_by_category.png, priority_completion_rate.png."""
    plt = _plt()
    os.makedirs(out_dir, exist_ok=True)
    paths = []

    # 1. Completion trend
    trend = result["trend"]
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.bar(trend.index, trend["Completed"], width=0.7, color=BLUE, alpha=0.35, label="Completed per day")
    ax.plot(trend.index, trend["7-day avg"], color=BLUE, linewidth=2, label="7-day rolling average")
    _style(ax, "Task Completion Trend (Last 30 Days)", "Date", "Tasks completed")
    ax.legend(frameon=False)
    fig.autofmt_xdate()
    paths.append(os.path.join(out_dir, "completion_trend.png"))
    fig.tight_layout(); fig.savefig(paths[-1], dpi=150); plt.close(fig)

    # 2. Total vs completed by category
    cat = result["by_category"]
    fig, ax = plt.subplots(figsize=(9, 4.5))
    x = range(len(cat))
    ax.bar([i - 0.2 for i in x], cat["Total"], width=0.38, color=BLUE, label="Total")
    ax.bar([i + 0.2 for i in x], cat["Completed"], width=0.38, color=ORANGE, label="Completed")
    ax.set_xticks(list(x)); ax.set_xticklabels(cat.index)
    _style(ax, "Tasks by Category (Total vs. Completed)", "Category", "Number of tasks")
    ax.legend(frameon=False)
    paths.append(os.path.join(out_dir, "tasks_by_category.png"))
    fig.tight_layout(); fig.savefig(paths[-1], dpi=150); plt.close(fig)

    # 3. Completion rate by priority
    pri = result["by_priority"]
    fig, ax = plt.subplots(figsize=(9, 4.5))
    bars = ax.bar(pri.index, pri["Completion Rate"], width=0.5, color=BLUE)
    for b, v in zip(bars, pri["Completion Rate"]):
        ax.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v}%", ha="center", color=INK)
    ax.set_ylim(0, 100)
    _style(ax, "Completion Rate by Priority (%)", "Priority", "Completion rate (%)")
    paths.append(os.path.join(out_dir, "priority_completion_rate.png"))
    fig.tight_layout(); fig.savefig(paths[-1], dpi=150); plt.close(fig)
    return paths
