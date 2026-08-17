# 📘 StudyFlow — Student Productivity Dashboard

StudyFlow is a personal productivity dashboard for students. Log study sessions, manage tasks, and get simple, rule-based insights into your study habits — all running locally with Streamlit, pandas, and Plotly, no database or AI model required.

## Overview

Everything a student needs to track their own study habits in one place:

- Log study sessions with subject, duration, type, time of day, and a focus rating
- See daily, weekly, and streak-based metrics at a glance
- Explore visual analytics with filters by date and subject
- Manage a simple task list with priorities and due dates
- Get automatically generated insights calculated with pandas — no AI, no external API
- Export your data to CSV or reset it whenever you like

All data is stored locally in two CSV files, so there's nothing to configure and nothing sent over the network.

## Features

### 🏠 Dashboard
- Today's study time
- This week's study time
- Tasks completed
- Current productivity streak
- Most studied subject
- A 0–100 productivity score
- Last 7 days chart + top 3 insights

### ⏱️ Study Session Tracker
- Log date, subject, duration (minutes), study type (Learning / Revision / Practice / Assignment), time of day, and focus rating (1–5)
- Stored in `data/study_sessions.csv`
- Recent sessions table

### 📊 Analytics
- Study time by subject (donut chart)
- Study time over the last 7 days (line chart)
- Study type distribution (bar chart)
- Average focus rating by subject (bar chart)
- Filters for date range and subject

### ✅ Task Manager
- Add tasks with subject, priority (Low / Medium / High), and due date
- Mark tasks complete/incomplete
- Delete tasks
- Overdue tasks are flagged
- Stored in `data/tasks.csv`

### 💡 Productivity Insights
Rule-based, pandas-only observations such as:
- "You focus best in the Morning."
- "Python is your most studied subject."
- "Your average focus score rose from 3.2 to 3.8 this week."
- "You studied 45 fewer minutes than last week."
- Overdue-task and study-streak callouts

No machine learning, no LLM calls — every insight is a group-by, mean, or week-over-week comparison.

### ⚙️ Data Management
- Export study sessions as CSV
- Export tasks as CSV
- Reset study sessions, tasks, or everything (with a confirmation checkbox)

## Tech Stack

| Layer          | Technology            |
|----------------|------------------------|
| UI / App       | [Streamlit](https://streamlit.io) |
| Data wrangling | [pandas](https://pandas.pydata.org) |
| Charts         | [Plotly Express](https://plotly.com/python/plotly-express/) |
| Storage        | Local CSV files (no SQL, no database) |
| Language       | Python 3.9+ |

## Project Structure

```
studyflow/
│
├── app.py                     # Streamlit app: pages, layout, styling
├── requirements.txt
├── README.md
│
├── data/
│   ├── study_sessions.csv     # Logged study sessions (auto-created)
│   └── tasks.csv              # Task list (auto-created)
│
└── utils/
    ├── data_manager.py        # CSV read/write + CRUD helpers
    └── analytics.py           # Metrics, chart data, rule-based insights
```

## How to Install

1. Clone or download this project.
2. (Recommended) create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## How to Run

```bash
streamlit run app.py
```

Streamlit will open the app in your browser (usually at `http://localhost:8501`). On first launch, StudyFlow seeds `data/` with a couple weeks of sample sessions and tasks so the dashboard and charts aren't empty — feel free to reset everything from **⚙️ Data Management** and start fresh with your own data.

## Example Screenshots

_Add screenshots here once you've run the app locally, e.g.:_

```
screenshots/
├── dashboard.png
├── study-tracker.png
├── analytics.png
├── tasks.png
└── insights.png
```

| Dashboard | Analytics |
|---|---|
| ![Dashboard](screenshots/dashboard.png) | ![Analytics](screenshots/analytics.png) |

## Future Improvements

- Multi-user support with per-user login
- Weekly/monthly PDF study reports
- Pomodoro-style built-in timer that logs sessions automatically
- Goal-setting (e.g. weekly minute targets per subject) with progress bars
- Calendar heatmap of study activity (GitHub-contributions style)
- Dark/light theme toggle
- Mobile-friendly layout tweaks

## License

This project is provided as-is for personal and portfolio use.
