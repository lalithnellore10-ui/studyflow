"""
StudyFlow - Student Productivity Dashboard
===========================================
A single-file Streamlit front-end that ties together the data layer
(utils/data_manager.py) and the analytics layer (utils/analytics.py).

Run with:
    streamlit run app.py
"""

from datetime import datetime

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils import analytics as an
from utils import data_manager as dm

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="StudyFlow | Student Productivity Dashboard",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded",
)

TODAY = datetime.now().date()

ACCENT = "#6C5CE7"
ACCENT_SOFT = "#A29BFE"
BG = "#0E1117"
CARD_BG = "#161A23"
CARD_BORDER = "#252A37"
TEXT_MUTED = "#9AA4B2"
GOOD = "#00D9A0"
WARN = "#FFB020"
BAD = "#FF6B6B"

PLOTLY_TEMPLATE = "plotly_dark"

# ---------------------------------------------------------------------------
# Global CSS
# ---------------------------------------------------------------------------

st.markdown(
    f"""
    <style>
        html, body, [class*="css"] {{
            font-family: 'Inter', 'Segoe UI', sans-serif;
        }}

        .block-container {{
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1200px;
        }}

        section[data-testid="stSidebar"] {{
            background-color: #10131B;
            border-right: 1px solid {CARD_BORDER};
        }}

        .sf-brand {{
            display: flex;
            align-items: center;
            gap: 0.5rem;
            padding: 0.5rem 0 1.2rem 0;
            border-bottom: 1px solid {CARD_BORDER};
            margin-bottom: 1.2rem;
        }}
        .sf-brand-title {{
            font-size: 1.35rem;
            font-weight: 700;
            color: white;
            margin: 0;
        }}
        .sf-brand-sub {{
            font-size: 0.75rem;
            color: {TEXT_MUTED};
            margin-top: -4px;
        }}

        .sf-card {{
            background: linear-gradient(180deg, {CARD_BG} 0%, #12151D 100%);
            border: 1px solid {CARD_BORDER};
            border-radius: 14px;
            padding: 1.1rem 1.3rem;
            height: 100%;
        }}
        .sf-card-label {{
            font-size: 0.8rem;
            color: {TEXT_MUTED};
            text-transform: uppercase;
            letter-spacing: 0.04em;
            margin-bottom: 0.35rem;
        }}
        .sf-card-value {{
            font-size: 1.9rem;
            font-weight: 700;
            color: #FFFFFF;
            line-height: 1.1;
        }}
        .sf-card-delta {{
            font-size: 0.8rem;
            margin-top: 0.35rem;
            color: {TEXT_MUTED};
        }}
        .sf-card-icon {{
            font-size: 1.3rem;
            opacity: 0.85;
        }}

        .sf-section-title {{
            font-size: 1.1rem;
            font-weight: 700;
            color: white;
            margin: 1.6rem 0 0.6rem 0;
        }}

        .sf-insight {{
            background: {CARD_BG};
            border: 1px solid {CARD_BORDER};
            border-left: 3px solid {ACCENT};
            border-radius: 10px;
            padding: 0.8rem 1rem;
            margin-bottom: 0.6rem;
            color: #E7E9EE;
            font-size: 0.95rem;
        }}

        .sf-badge {{
            display: inline-block;
            padding: 0.15rem 0.55rem;
            border-radius: 999px;
            font-size: 0.72rem;
            font-weight: 600;
        }}
        .sf-badge-high {{ background: rgba(255,107,107,0.15); color: {BAD}; }}
        .sf-badge-medium {{ background: rgba(255,176,32,0.15); color: {WARN}; }}
        .sf-badge-low {{ background: rgba(0,217,160,0.15); color: {GOOD}; }}

        div[data-testid="stMetricValue"] {{
            color: white;
        }}

        hr {{
            border-color: {CARD_BORDER};
        }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------


def metric_card(label: str, value: str, icon: str = "", delta: str = "", col=None):
    target = col if col is not None else st
    target.markdown(
        f"""
        <div class="sf-card">
            <div class="sf-card-label">{icon}&nbsp; {label}</div>
            <div class="sf-card-value">{value}</div>
            <div class="sf-card-delta">{delta}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def priority_badge(priority: str) -> str:
    cls = {"High": "sf-badge-high", "Medium": "sf-badge-medium", "Low": "sf-badge-low"}.get(
        priority, "sf-badge-low"
    )
    return f'<span class="sf-badge {cls}">{priority}</span>'


def style_fig(fig: go.Figure) -> go.Figure:
    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#E7E9EE"),
        margin=dict(l=10, r=10, t=40, b=10),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
    fig.update_xaxes(gridcolor=CARD_BORDER)
    fig.update_yaxes(gridcolor=CARD_BORDER)
    return fig


def minutes_to_hm(minutes: float) -> str:
    minutes = int(minutes)
    h, m = divmod(minutes, 60)
    if h and m:
        return f"{h}h {m}m"
    if h:
        return f"{h}h"
    return f"{m}m"


# ---------------------------------------------------------------------------
# Sidebar navigation
# ---------------------------------------------------------------------------

with st.sidebar:
    st.markdown(
        """
        <div class="sf-brand">
            <div style="font-size:1.6rem;">📘</div>
            <div>
                <p class="sf-brand-title">StudyFlow</p>
                <p class="sf-brand-sub">Student Productivity Dashboard</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    page = st.radio(
        "Navigate",
        [
            "🏠 Dashboard",
            "⏱️ Study Tracker",
            "📊 Analytics",
            "✅ Tasks",
            "💡 Insights",
            "⚙️ Data Management",
        ],
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.caption(f"Today: {TODAY.strftime('%A, %d %B %Y')}")

sessions_df = dm.load_sessions()
tasks_df = dm.load_tasks()

# ---------------------------------------------------------------------------
# DASHBOARD
# ---------------------------------------------------------------------------

if page == "🏠 Dashboard":
    st.title("🏠 Dashboard")
    st.caption("Your study activity at a glance.")

    today_minutes = an.todays_study_minutes(sessions_df, TODAY)
    week_minutes = an.week_study_minutes(sessions_df, TODAY)
    completed = an.tasks_completed_count(tasks_df)
    total_tasks = an.tasks_total_count(tasks_df)
    streak = an.productivity_streak(sessions_df, TODAY)
    top_subject = an.most_studied_subject(sessions_df)
    score = an.productivity_score(sessions_df, tasks_df, TODAY)

    c1, c2, c3 = st.columns(3)
    metric_card("Today's Study Time", minutes_to_hm(today_minutes), "⏱️", col=c1)
    metric_card("This Week", minutes_to_hm(week_minutes), "📅", col=c2)
    metric_card("Tasks Completed", f"{completed}/{total_tasks}", "✅", col=c3)

    st.write("")
    c4, c5, c6 = st.columns(3)
    metric_card("Productivity Streak", f"{streak} day{'s' if streak != 1 else ''}", "🔥", col=c4)
    metric_card("Most Studied Subject", top_subject, "📚", col=c5)
    metric_card("Productivity Score", f"{score}/100", "🎯", col=c6)

    st.markdown('<div class="sf-section-title">Last 7 Days</div>', unsafe_allow_html=True)
    last7 = an.study_time_last_n_days(sessions_df, TODAY, 7)
    fig = px.bar(
        last7,
        x="date",
        y="duration_minutes",
        labels={"date": "", "duration_minutes": "Minutes"},
    )
    fig.update_traces(marker_color=ACCENT, marker_line_width=0)
    st.plotly_chart(style_fig(fig), use_container_width=True)

    st.markdown('<div class="sf-section-title">Quick Insights</div>', unsafe_allow_html=True)
    for insight in an.generate_insights(sessions_df, tasks_df, TODAY)[:3]:
        st.markdown(f'<div class="sf-insight">{insight}</div>', unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# STUDY TRACKER
# ---------------------------------------------------------------------------

elif page == "⏱️ Study Tracker":
    st.title("⏱️ Study Session Tracker")
    st.caption("Log a study session to keep your dashboard up to date.")

    with st.form("add_session_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            date = st.date_input("Date", value=TODAY, max_value=TODAY)
            subject = st.text_input("Subject", placeholder="e.g. Python, Mathematics")
            duration = st.number_input("Duration (minutes)", min_value=1, max_value=600, value=30, step=5)
        with col2:
            study_type = st.selectbox("Study Type", dm.STUDY_TYPES)
            time_of_day = st.selectbox("Time of Day", dm.TIME_OF_DAY_OPTIONS)
            focus_rating = st.slider("Focus Rating", min_value=1, max_value=5, value=3)

        submitted = st.form_submit_button("➕ Add Session", use_container_width=True)
        if submitted:
            if not subject.strip():
                st.error("Please enter a subject.")
            else:
                dm.add_session(date, subject, duration, study_type, time_of_day, focus_rating)
                st.success(f"Logged {duration} minutes of {subject}.")
                st.rerun()

    st.markdown('<div class="sf-section-title">Recent Sessions</div>', unsafe_allow_html=True)
    if sessions_df.empty:
        st.info("No study sessions logged yet.")
    else:
        display_df = sessions_df.sort_values("date", ascending=False).head(20).copy()
        display_df.columns = ["Date", "Subject", "Minutes", "Type", "Time of Day", "Focus (1-5)"]
        st.dataframe(display_df, use_container_width=True, hide_index=True)

# ---------------------------------------------------------------------------
# ANALYTICS
# ---------------------------------------------------------------------------

elif page == "📊 Analytics":
    st.title("📊 Analytics")
    st.caption("Explore your study patterns.")

    if sessions_df.empty:
        st.info("Log some study sessions first to see analytics.")
    else:
        # Filters
        f1, f2 = st.columns([2, 1])
        with f1:
            min_date, max_date = sessions_df["date"].min(), sessions_df["date"].max()
            date_range = st.date_input(
                "Date range",
                value=(min_date, max_date),
                min_value=min_date,
                max_value=max_date,
            )
        with f2:
            subject_options = ["All subjects"] + sorted(sessions_df["subject"].unique().tolist())
            subject_filter = st.selectbox("Subject", subject_options)

        filtered = sessions_df.copy()
        if isinstance(date_range, tuple) and len(date_range) == 2:
            start, end = date_range
            filtered = filtered[(filtered["date"] >= start) & (filtered["date"] <= end)]
        if subject_filter != "All subjects":
            filtered = filtered[filtered["subject"] == subject_filter]

        if filtered.empty:
            st.warning("No sessions match the selected filters.")
        else:
            col1, col2 = st.columns(2)

            with col1:
                st.markdown("**Study Time by Subject**")
                by_subject = an.study_time_by_subject(filtered)
                fig = px.pie(
                    by_subject,
                    names="subject",
                    values="duration_minutes",
                    hole=0.55,
                    color_discrete_sequence=px.colors.sequential.Purp,
                )
                st.plotly_chart(style_fig(fig), use_container_width=True)

            with col2:
                st.markdown("**Study Type Distribution**")
                by_type = an.study_type_distribution(filtered)
                fig = px.bar(
                    by_type,
                    x="study_type",
                    y="duration_minutes",
                    labels={"study_type": "", "duration_minutes": "Minutes"},
                    color_discrete_sequence=[ACCENT_SOFT],
                )
                st.plotly_chart(style_fig(fig), use_container_width=True)

            st.markdown("**Study Time - Last 7 Days**")
            last7 = an.study_time_last_n_days(filtered, TODAY, 7)
            fig = px.line(
                last7,
                x="date",
                y="duration_minutes",
                markers=True,
                labels={"date": "", "duration_minutes": "Minutes"},
            )
            fig.update_traces(line_color=ACCENT, marker=dict(size=8, color=ACCENT))
            st.plotly_chart(style_fig(fig), use_container_width=True)

            st.markdown("**Average Focus Rating by Subject**")
            focus_by_subject = an.avg_focus_by_subject(filtered)
            fig = px.bar(
                focus_by_subject,
                x="subject",
                y="focus_rating",
                range_y=[0, 5],
                labels={"subject": "", "focus_rating": "Avg Focus"},
                color_discrete_sequence=[GOOD],
            )
            st.plotly_chart(style_fig(fig), use_container_width=True)

# ---------------------------------------------------------------------------
# TASKS
# ---------------------------------------------------------------------------

elif page == "✅ Tasks":
    st.title("✅ Task Manager")
    st.caption("Plan and track your study to-dos.")

    with st.form("add_task_form", clear_on_submit=True):
        col1, col2, col3 = st.columns(3)
        with col1:
            subject = st.text_input("Subject", placeholder="e.g. Physics")
        with col2:
            priority = st.selectbox("Priority", dm.PRIORITY_OPTIONS, index=1)
        with col3:
            due_date = st.date_input("Due date", value=TODAY)

        task_text = st.text_input("Task", placeholder="e.g. Finish chapter 3 exercises")
        submitted = st.form_submit_button("➕ Add Task", use_container_width=True)

        if submitted:
            if not subject.strip() or not task_text.strip():
                st.error("Please fill in both subject and task.")
            else:
                dm.add_task(subject, task_text, priority, due_date)
                st.success("Task added.")
                st.rerun()

    st.markdown('<div class="sf-section-title">Your Tasks</div>', unsafe_allow_html=True)

    if tasks_df.empty:
        st.info("No tasks yet. Add one above.")
    else:
        show_completed = st.checkbox("Show completed tasks", value=True)
        view_df = tasks_df if show_completed else tasks_df[~tasks_df["completed"]]
        view_df = view_df.sort_values(["completed", "due_date"])

        for _, row in view_df.iterrows():
            c1, c2, c3, c4, c5 = st.columns([0.06, 0.42, 0.14, 0.18, 0.1])
            with c1:
                new_val = st.checkbox(
                    "", value=bool(row["completed"]), key=f"task_{row['id']}"
                )
                if new_val != bool(row["completed"]):
                    dm.set_task_completed(int(row["id"]), new_val)
                    st.rerun()
            with c2:
                label = row["task"]
                if row["completed"]:
                    label = f"~~{label}~~"
                st.markdown(f"**{label}**  \n<span style='color:{TEXT_MUTED};font-size:0.85rem'>{row['subject']}</span>", unsafe_allow_html=True)
            with c3:
                st.markdown(priority_badge(row["priority"]), unsafe_allow_html=True)
            with c4:
                overdue = (not row["completed"]) and row["due_date"] < TODAY
                due_label = f"Due {row['due_date'].strftime('%d %b')}"
                if overdue:
                    st.markdown(f"<span style='color:{BAD}'>⚠️ {due_label} (overdue)</span>", unsafe_allow_html=True)
                else:
                    st.markdown(f"<span style='color:{TEXT_MUTED}'>{due_label}</span>", unsafe_allow_html=True)
            with c5:
                if st.button("🗑️", key=f"del_{row['id']}"):
                    dm.delete_task(int(row["id"]))
                    st.rerun()
            st.markdown("<hr style='margin:0.3rem 0;'>", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# INSIGHTS
# ---------------------------------------------------------------------------

elif page == "💡 Insights":
    st.title("💡 Productivity Insights")
    st.caption("Simple, rule-based observations calculated from your own data.")

    insights = an.generate_insights(sessions_df, tasks_df, TODAY)
    for insight in insights:
        st.markdown(f'<div class="sf-insight">{insight}</div>', unsafe_allow_html=True)

    st.markdown('<div class="sf-section-title">How these are calculated</div>', unsafe_allow_html=True)
    st.caption(
        "Insights are generated purely with pandas aggregations (group-bys, "
        "means, and week-over-week comparisons) on your logged sessions and "
        "tasks - there is no AI model or external API involved."
    )

# ---------------------------------------------------------------------------
# DATA MANAGEMENT
# ---------------------------------------------------------------------------

elif page == "⚙️ Data Management":
    st.title("⚙️ Data Management")
    st.caption("Export your data or reset it back to a clean slate.")

    st.markdown('<div class="sf-section-title">Export</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        st.download_button(
            "⬇️ Export Study Sessions (CSV)",
            data=dm.sessions_csv_bytes(),
            file_name="study_sessions.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with c2:
        st.download_button(
            "⬇️ Export Tasks (CSV)",
            data=dm.tasks_csv_bytes(),
            file_name="tasks.csv",
            mime="text/csv",
            use_container_width=True,
        )

    st.markdown('<div class="sf-section-title">Reset Data</div>', unsafe_allow_html=True)
    st.warning("This permanently deletes local data. Export first if you want to keep a copy.")

    reset_target = st.radio(
        "What do you want to reset?",
        ["Study sessions only", "Tasks only", "Everything"],
        horizontal=True,
    )
    confirm = st.checkbox("I understand this cannot be undone.")
    if st.button("🗑️ Reset", disabled=not confirm):
        if reset_target == "Study sessions only":
            dm.reset_sessions()
        elif reset_target == "Tasks only":
            dm.reset_tasks()
        else:
            dm.reset_all()
        st.success("Data has been reset.")
        st.rerun()
