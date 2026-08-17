

from datetime import timedelta

import pandas as pd


# ---------------------------------------------------------------------------
# Dashboard metrics
# ---------------------------------------------------------------------------

def todays_study_minutes(df: pd.DataFrame, today) -> int:
    if df.empty:
        return 0
    return int(df.loc[df["date"] == today, "duration_minutes"].sum())


def week_study_minutes(df: pd.DataFrame, today) -> int:
    if df.empty:
        return 0
    start = today - timedelta(days=today.weekday())  # Monday of this week
    mask = (df["date"] >= start) & (df["date"] <= today)
    return int(df.loc[mask, "duration_minutes"].sum())


def tasks_completed_count(tasks_df: pd.DataFrame) -> int:
    if tasks_df.empty:
        return 0
    return int(tasks_df["completed"].sum())


def tasks_total_count(tasks_df: pd.DataFrame) -> int:
    return int(len(tasks_df))


def productivity_streak(df: pd.DataFrame, today) -> int:
    """Number of consecutive days (ending today or yesterday) with at least
    one study session."""
    if df.empty:
        return 0

    study_days = set(df["date"].unique())
    streak = 0
    cursor = today

    # If nothing logged today yet, the streak can still count from yesterday.
    if cursor not in study_days:
        cursor -= timedelta(days=1)

    while cursor in study_days:
        streak += 1
        cursor -= timedelta(days=1)

    return streak


def most_studied_subject(df: pd.DataFrame) -> str:
    if df.empty:
        return "—"
    totals = df.groupby("subject")["duration_minutes"].sum()
    return str(totals.idxmax())


def productivity_score(df: pd.DataFrame, tasks_df: pd.DataFrame, today) -> int:
    today_minutes = todays_study_minutes(df, today)
    time_score = min(today_minutes / 120, 1.0) * 40

    streak = productivity_streak(df, today)
    streak_score = min(streak / 10, 1.0) * 25

    start = today - timedelta(days=today.weekday())
    week_df = df[(df["date"] >= start) & (df["date"] <= today)]
    avg_focus = week_df["focus_rating"].mean() if not week_df.empty else 0
    focus_score = (avg_focus / 5) * 20 if avg_focus == avg_focus else 0  # NaN check

    total_tasks = tasks_total_count(tasks_df)
    completed = tasks_completed_count(tasks_df)
    completion_rate = (completed / total_tasks) if total_tasks else 0
    task_score = completion_rate * 15

    score = time_score + streak_score + focus_score + task_score
    return int(round(min(max(score, 0), 100)))


# ---------------------------------------------------------------------------
# Chart data
# ---------------------------------------------------------------------------

def study_time_by_subject(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["subject", "duration_minutes"])
    out = (
        df.groupby("subject", as_index=False)["duration_minutes"]
        .sum()
        .sort_values("duration_minutes", ascending=False)
    )
    return out


def study_time_last_n_days(df: pd.DataFrame, today, n: int = 7) -> pd.DataFrame:
    days = [today - timedelta(days=i) for i in range(n - 1, -1, -1)]
    frame = pd.DataFrame({"date": days})
    if df.empty:
        frame["duration_minutes"] = 0
        return frame
    daily = df.groupby("date", as_index=False)["duration_minutes"].sum()
    merged = frame.merge(daily, on="date", how="left")
    merged["duration_minutes"] = merged["duration_minutes"].fillna(0)
    return merged


def study_type_distribution(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["study_type", "duration_minutes"])
    return df.groupby("study_type", as_index=False)["duration_minutes"].sum()


def avg_focus_by_subject(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["subject", "focus_rating"])
    return (
        df.groupby("subject", as_index=False)["focus_rating"]
        .mean()
        .round(2)
        .sort_values("focus_rating", ascending=False)
    )


def avg_focus_by_time_of_day(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty or "time_of_day" not in df.columns:
        return pd.DataFrame(columns=["time_of_day", "focus_rating"])
    return (
        df.groupby("time_of_day", as_index=False)["focus_rating"]
        .mean()
        .round(2)
        .sort_values("focus_rating", ascending=False)
    )


# ---------------------------------------------------------------------------
# Rule-based insights (pure pandas, no AI)
# ---------------------------------------------------------------------------

def generate_insights(df: pd.DataFrame, tasks_df: pd.DataFrame, today) -> list:
    insights = []

    if df.empty:
        return ["Log a few study sessions to start seeing personalized insights."]

    # 1. Most effective time of day (by average focus rating)
    tod = avg_focus_by_time_of_day(df)
    if not tod.empty and len(tod) > 1:
        best_time = tod.iloc[0]
        insights.append(
            f"🕐 You focus best in the **{best_time['time_of_day']}** "
            f"(avg focus {best_time['focus_rating']:.1f}/5)."
        )
    elif not tod.empty:
        insights.append(
            f"🕐 Most of your logged sessions happen in the "
            f"**{tod.iloc[0]['time_of_day']}**."
        )

    # 2. Most studied subject
    subj_totals = study_time_by_subject(df)
    if not subj_totals.empty:
        top_subject = subj_totals.iloc[0]
        hours = top_subject["duration_minutes"] / 60
        insights.append(
            f"📚 **{top_subject['subject']}** is your most studied subject "
            f"({hours:.1f}h logged in total)."
        )

    # 3. Focus trend: this week vs last week
    this_week_start = today - timedelta(days=today.weekday())
    last_week_start = this_week_start - timedelta(days=7)
    last_week_end = this_week_start - timedelta(days=1)

    this_week_df = df[(df["date"] >= this_week_start) & (df["date"] <= today)]
    last_week_df = df[(df["date"] >= last_week_start) & (df["date"] <= last_week_end)]

    this_week_focus = this_week_df["focus_rating"].mean()
    last_week_focus = last_week_df["focus_rating"].mean()

    if pd.notna(this_week_focus) and pd.notna(last_week_focus) and last_week_focus > 0:
        if this_week_focus > last_week_focus:
            insights.append(
                f"📈 Your average focus score rose from {last_week_focus:.1f} "
                f"to {this_week_focus:.1f} this week."
            )
        elif this_week_focus < last_week_focus:
            insights.append(
                f"📉 Your average focus score dropped from {last_week_focus:.1f} "
                f"to {this_week_focus:.1f} this week."
            )
        else:
            insights.append("➡️ Your average focus score is steady week over week.")

    # 4. Study time trend: this week vs last week
    this_week_minutes = this_week_df["duration_minutes"].sum()
    last_week_minutes = last_week_df["duration_minutes"].sum()

    if last_week_minutes > 0 or this_week_minutes > 0:
        if this_week_minutes > last_week_minutes:
            diff = this_week_minutes - last_week_minutes
            insights.append(f"⬆️ You've studied {diff:.0f} more minutes than last week.")
        elif this_week_minutes < last_week_minutes:
            diff = last_week_minutes - this_week_minutes
            insights.append(f"⬇️ You studied {diff:.0f} fewer minutes than last week.")
        else:
            insights.append("➡️ Your study time matches last week exactly.")

    # 5. Overdue tasks
    if not tasks_df.empty:
        overdue = tasks_df[(~tasks_df["completed"]) & (tasks_df["due_date"] < today)]
        if len(overdue) > 0:
            insights.append(
                f"⚠️ You have **{len(overdue)}** overdue task(s) - consider "
                "tackling those first."
            )

    # 6. Streak encouragement
    streak = productivity_streak(df, today)
    if streak >= 3:
        insights.append(f"🔥 You're on a **{streak}-day** study streak. Keep it going!")

    return insights if insights else ["Keep logging sessions to unlock more insights."]
