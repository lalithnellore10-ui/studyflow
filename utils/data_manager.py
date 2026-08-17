"""
data_manager.py
----------------
Handles all local data persistence for StudyFlow.

Two flat CSV files act as the "database":
  - data/study_sessions.csv
  - data/tasks.csv

No SQL, no external services - just pandas reading and writing CSV files.
"""

import os
from datetime import datetime, timedelta

import pandas as pd

# ---------------------------------------------------------------------------
# Paths & schema
# ---------------------------------------------------------------------------

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
SESSIONS_FILE = os.path.join(DATA_DIR, "study_sessions.csv")
TASKS_FILE = os.path.join(DATA_DIR, "tasks.csv")

SESSION_COLUMNS = [
    "date",
    "subject",
    "duration_minutes",
    "study_type",
    "time_of_day",
    "focus_rating",
]

TASK_COLUMNS = [
    "id",
    "subject",
    "task",
    "priority",
    "due_date",
    "completed",
]

STUDY_TYPES = ["Learning", "Revision", "Practice", "Assignment"]
TIME_OF_DAY_OPTIONS = ["Morning", "Afternoon", "Evening", "Night"]
PRIORITY_OPTIONS = ["Low", "Medium", "High"]


# ---------------------------------------------------------------------------
# Setup / seed data
# ---------------------------------------------------------------------------

def _seed_sessions() -> pd.DataFrame:
    """Generate a small, realistic sample history so the dashboard looks
    populated the first time the app is run."""
    subjects = ["Python", "Mathematics", "Physics", "English", "History"]
    types = STUDY_TYPES
    times = TIME_OF_DAY_OPTIONS

    rows = []
    today = datetime.now().date()
    rng_seed = 42
    import random

    random.seed(rng_seed)
    for days_ago in range(13, -1, -1):
        day = today - timedelta(days=days_ago)
        # not every day has a session, to look realistic
        sessions_today = random.choice([0, 1, 1, 2])
        for _ in range(sessions_today):
            rows.append(
                {
                    "date": day.isoformat(),
                    "subject": random.choice(subjects),
                    "duration_minutes": random.choice([25, 30, 45, 50, 60, 75, 90]),
                    "study_type": random.choice(types),
                    "time_of_day": random.choice(times),
                    "focus_rating": random.choice([2, 3, 3, 4, 4, 5]),
                }
            )
    if not rows:
        rows.append(
            {
                "date": today.isoformat(),
                "subject": "Python",
                "duration_minutes": 45,
                "study_type": "Learning",
                "time_of_day": "Morning",
                "focus_rating": 4,
            }
        )
    return pd.DataFrame(rows, columns=SESSION_COLUMNS)


def _seed_tasks() -> pd.DataFrame:
    today = datetime.now().date()
    rows = [
        {
            "id": 1,
            "subject": "Python",
            "task": "Finish pandas groupby exercises",
            "priority": "High",
            "due_date": (today + timedelta(days=1)).isoformat(),
            "completed": False,
        },
        {
            "id": 2,
            "subject": "Mathematics",
            "task": "Revise integration by parts",
            "priority": "Medium",
            "due_date": (today + timedelta(days=3)).isoformat(),
            "completed": False,
        },
        {
            "id": 3,
            "subject": "Physics",
            "task": "Read Chapter 4 - Thermodynamics",
            "priority": "Low",
            "due_date": (today + timedelta(days=5)).isoformat(),
            "completed": False,
        },
        {
            "id": 4,
            "subject": "English",
            "task": "Draft essay outline",
            "priority": "Medium",
            "due_date": (today - timedelta(days=1)).isoformat(),
            "completed": True,
        },
    ]
    return pd.DataFrame(rows, columns=TASK_COLUMNS)


def ensure_data_files() -> None:
    """Create the data directory and CSV files (with sample data) if they
    don't already exist. Safe to call on every app start."""
    os.makedirs(DATA_DIR, exist_ok=True)

    if not os.path.exists(SESSIONS_FILE) or os.path.getsize(SESSIONS_FILE) == 0:
        _seed_sessions().to_csv(SESSIONS_FILE, index=False)

    if not os.path.exists(TASKS_FILE) or os.path.getsize(TASKS_FILE) == 0:
        _seed_tasks().to_csv(TASKS_FILE, index=False)


# ---------------------------------------------------------------------------
# Load
# ---------------------------------------------------------------------------

def load_sessions() -> pd.DataFrame:
    ensure_data_files()
    df = pd.read_csv(SESSIONS_FILE)
    if df.empty:
        return pd.DataFrame(columns=SESSION_COLUMNS)
    df["date"] = pd.to_datetime(df["date"]).dt.date
    df["duration_minutes"] = pd.to_numeric(df["duration_minutes"], errors="coerce").fillna(0)
    df["focus_rating"] = pd.to_numeric(df["focus_rating"], errors="coerce").fillna(0)
    return df


def load_tasks() -> pd.DataFrame:
    ensure_data_files()
    df = pd.read_csv(TASKS_FILE)
    if df.empty:
        return pd.DataFrame(columns=TASK_COLUMNS)
    df["due_date"] = pd.to_datetime(df["due_date"]).dt.date
    df["completed"] = df["completed"].astype(bool)
    df["id"] = pd.to_numeric(df["id"], errors="coerce").astype(int)
    return df


# ---------------------------------------------------------------------------
# Save (raw overwrite helpers)
# ---------------------------------------------------------------------------

def save_sessions(df: pd.DataFrame) -> None:
    ensure_data_files()
    df.to_csv(SESSIONS_FILE, index=False)


def save_tasks(df: pd.DataFrame) -> None:
    ensure_data_files()
    df.to_csv(TASKS_FILE, index=False)


# ---------------------------------------------------------------------------
# Study sessions - CRUD
# ---------------------------------------------------------------------------

def add_session(date, subject, duration_minutes, study_type, time_of_day, focus_rating) -> None:
    df = load_sessions()
    new_row = {
        "date": pd.to_datetime(date).date().isoformat(),
        "subject": subject.strip(),
        "duration_minutes": int(duration_minutes),
        "study_type": study_type,
        "time_of_day": time_of_day,
        "focus_rating": int(focus_rating),
    }
    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    save_sessions(df)


# ---------------------------------------------------------------------------
# Tasks - CRUD
# ---------------------------------------------------------------------------

def _next_task_id(df: pd.DataFrame) -> int:
    if df.empty:
        return 1
    return int(df["id"].max()) + 1


def add_task(subject, task, priority, due_date) -> None:
    df = load_tasks()
    new_row = {
        "id": _next_task_id(df),
        "subject": subject.strip(),
        "task": task.strip(),
        "priority": priority,
        "due_date": pd.to_datetime(due_date).date().isoformat(),
        "completed": False,
    }
    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    save_tasks(df)


def delete_task(task_id: int) -> None:
    df = load_tasks()
    df = df[df["id"] != task_id]
    save_tasks(df)


def set_task_completed(task_id: int, completed: bool) -> None:
    df = load_tasks()
    df.loc[df["id"] == task_id, "completed"] = completed
    save_tasks(df)


# ---------------------------------------------------------------------------
# Data management
# ---------------------------------------------------------------------------

def reset_sessions() -> None:
    pd.DataFrame(columns=SESSION_COLUMNS).to_csv(SESSIONS_FILE, index=False)


def reset_tasks() -> None:
    pd.DataFrame(columns=TASK_COLUMNS).to_csv(TASKS_FILE, index=False)


def reset_all() -> None:
    reset_sessions()
    reset_tasks()


def sessions_csv_bytes() -> bytes:
    return load_sessions().to_csv(index=False).encode("utf-8")


def tasks_csv_bytes() -> bytes:
    return load_tasks().to_csv(index=False).encode("utf-8")
