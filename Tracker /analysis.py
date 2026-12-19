"""Pandas productivity analysis and the console report."""
from datetime import date

from .config import CATEGORIES, PRIORITIES
from .errors import TaskError


def _pd():
    try:
        import pandas as pd
        return pd
    except ImportError:
        raise TaskError("Pandas is not installed. Run: pip install pandas matplotlib")


def analyze(tasks, today=None):
    """Return metrics, group tables, a 30-day trend series and insights."""
    if not tasks:
        raise TaskError("No tasks to analyze. Add tasks or load sample data first.")
    pd = _pd()
    today = pd.Timestamp(today or date.today())
    df = pd.DataFrame(tasks)
    for col in ("created_date", "due_date", "completed_date"):
        df[col] = pd.to_datetime(df[col])

    done = df[df["status"] == "Completed"]
    open_ = df[df["status"] != "Completed"]
    total = len(df)

    metrics = {
        "Total": total,
        "Completed": len(done),
        "In Progress": int((df["status"] == "In Progress").sum()),
        "Pending": int((df["status"] == "Pending").sum()),
        "Completion Rate": round(len(done) / total * 100, 1),
        "Overdue": int((open_["due_date"] < today).sum()),
        "On Time Rate": round((done["completed_date"] <= done["due_date"]).mean() * 100, 1)
        if len(done) else 0.0,
        "Avg Days To Complete": round((done["completed_date"] - done["created_date"]).dt.days.mean(), 1)
        if len(done) else 0.0,
        "Hours Completed": round(float(done["est_hours"].sum()), 1),
    }

    def breakdown(column, order):
        g = df.groupby(column).agg(Total=("id", "count"),
                                   Completed=("status", lambda s: (s == "Completed").sum()))
        g = g.reindex(order).dropna().astype(int)
        g["Completion Rate"] = (g["Completed"] / g["Total"] * 100).round(1)
        return g

    by_category = breakdown("category", CATEGORIES)
    by_priority = breakdown("priority", PRIORITIES)

    days = pd.date_range(end=today.normalize(), periods=30)
    per_day = done.groupby("completed_date").size().reindex(days, fill_value=0)
    trend = pd.DataFrame({"Completed": per_day, "7-day avg": per_day.rolling(7, min_periods=1).mean()})

    insights = []
    if len(by_category):
        best = by_category["Completion Rate"].idxmax()
        worst = by_category["Completion Rate"].idxmin()
        insights.append(f"Best category: {best} ({by_category.loc[best, 'Completion Rate']}% done).")
        insights.append(f"Needs attention: {worst} ({by_category.loc[worst, 'Completion Rate']}% done).")
    if len(done):
        weekday = done["completed_date"].dt.day_name().value_counts().idxmax()
        insights.append(f"Most productive weekday: {weekday}.")
    if metrics["Overdue"]:
        insights.append(f"{metrics['Overdue']} task(s) are overdue - reschedule or finish them.")

    return {"metrics": metrics, "by_category": by_category, "by_priority": by_priority,
            "trend": trend, "insights": insights}


def print_report(result):
    print("\n===== PRODUCTIVITY SUMMARY =====")
    for key, value in result["metrics"].items():
        print(f"{key:<22}: {value}")
    print("\nBy category:")
    print(result["by_category"].to_string())
    print("\nBy priority:")
    print(result["by_priority"].to_string())
    print("\nInsights:")
    for line in result["insights"]:
        print(f"- {line}")
