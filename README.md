# CogniStream – Developer Flow-State & Cognitive Load Analytics

## 1. Project Overview

CogniStream is a developer activity analytics platform designed to analyze activity patterns across software development tools and provide insights into context switching and workflow interruptions.

The platform collects developer activity events from simulated GitHub, Slack, VS Code, and Jira sources, processes and standardizes the data, stores it in ClickHouse, and presents analytical insights through an interactive dashboard.

The project demonstrates how data engineering and analytics can be used to understand developer workflows beyond conventional metrics such as lines of code or tickets completed.

## 2. Problem Statement

Software developers frequently switch between development tools, communication platforms, and project management systems.

These interruptions can fragment workflows and make it difficult to understand how developers spend their working time.

CogniStream addresses this challenge by analyzing event activity and platform transitions to provide indicators of context switching and developer workflow patterns.

## 3. Project Objectives

- Collect developer activity events from multiple sources.
- Standardize and clean incoming event data.
- Remove invalid and duplicate records.
- Store processed events in ClickHouse.
- Automate ingestion and processing using Apache Airflow.
- Calculate developer activity and context-switching indicators.
- Build an interactive dashboard for visualizing analytics.
- Validate data-processing functionality using automated tests.

## 4. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.12 |
| Data Processing | Polars |
| OLAP Database | ClickHouse |
| Workflow Orchestration | Apache Airflow |
| Backend API | FastAPI |
| API Server | Uvicorn |
| Frontend | React |
| Build Tool | Vite |
| Data Visualization | Recharts |
| Icons | Lucide React |
| Containerization | Docker |
| Testing | Pytest |

## 5. System Architecture

The CogniStream pipeline follows this workflow:

1. **Data Ingestion:** Simulated GitHub, Slack, VS Code, and Jira events are generated as JSON files.
2. **Data Cleaning:** Python and Polars standardize fields, validate timestamps, remove incomplete records, and eliminate duplicate event IDs.
3. **Data Storage:** Cleaned events are loaded into ClickHouse.
4. **Workflow Orchestration:** Apache Airflow coordinates ingestion, cleaning, and database loading tasks.
5. **Analytics:** Python scripts calculate activity summaries, hourly activity, platform transitions, and context-switching indicators.
6. **Backend:** FastAPI provides dashboard data through REST API endpoints.
7. **Frontend:** React and Recharts display KPIs, charts, and developer activity information.

## 6. Project Structure

```text
Cognistream/
│
├── dags/
│   └── developer_events_dag.py
│
├── ingestion/
│   ├── github_mock.py
│   ├── slack_mock.py
│   ├── vscode_mock.py
│   └── jira_mock.py
│
├── processing/
│   ├── clean_events.py
│   └── load_to_clickhouse.py
│
├── analytics/
│   ├── activity_summary.py
│   ├── hourly_activity.py
│   ├── platform_transitions.py
│   └── context_switch_metrics.py
│
├── backend/
│   └── main.py
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   └── App.css
│   └── package.json
│
├── database/
│   └── init.sql
│
├── data/
│   ├── raw/
│   └── processed/
│
├── tests/
│   └── test_clean_events.py
│
├── docker-compose.yaml
├── Dockerfile.airflow
├── requirements.txt
├── .env.example
└── README.md
```

## 7. Analytics and Key Metrics

CogniStream provides the following analytical indicators:

- **Total Events:** Number of developer activity events processed.
- **Developer Activity:** Event counts grouped by developer.
- **Platform Activity:** Distribution of events across integrated platforms.
- **Hourly Activity:** Distribution of events by hour.
- **Platform Transitions:** Changes between consecutive activity sources.
- **Rapid Transitions:** Platform transitions occurring within a defined 15-minute interval.
- **Transition Rate:** Observed transitions relative to the time span of recorded activity.

## 8. Sample Project Results

The current simulated dataset produced the following results:

| Metric | Result |
|---|---:|
| Total Events | 12 |
| Developers | 2 |
| Platforms | 4 |
| Platform Transitions | 9 |
| Rapid Transitions (15-minute threshold) | 2 |

These results demonstrate the analytics pipeline using the current sample dataset. They should not be interpreted as general conclusions about developer productivity.

## 9. API Endpoints

The FastAPI backend provides:

| Endpoint | Description |
|---|---|
| `/api/health` | Checks backend availability |
| `/api/dashboard` | Returns dashboard analytics data |

Interactive API documentation is available through:

`http://localhost:8000/docs`

## 10. Installation and Setup

### Prerequisites

- Python 3.12
- Node.js and npm
- Docker Desktop
- Git

### Step 1: Clone the Repository

```bash
git clone https://github.com/Adhi-77/Cognistream.git
cd Cognistream
```

### Step 2: Create Python Environment

```powershell
py -3.12 -m venv .venv
```

Activate on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install Python Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a local `.env` file using `.env.example` as a reference.

Set the ClickHouse connection details for your local environment.

Do not commit `.env` or publish database passwords.

### Step 5: Start Docker Services

```bash
docker compose up -d --build
```

### Step 6: Start FastAPI Backend

From the project root:

```bash
python -m uvicorn backend.main:app --reload --port 8000
```

### Step 7: Start React Frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the frontend:

`http://localhost:5173`

### Step 8: Run Automated Tests

From the project root:

```bash
python -m pytest -v
```
## 11. Project Screenshots

## 11. Project Screenshots

### 1. Airflow Execution Summary

Displays successful executions of the CogniStream developer events pipeline.

![Airflow Execution](screenshots/airflow_execution.jpg)

### 2. Apache Airflow DAG Workflow

Shows the ingestion tasks, data cleaning, and ClickHouse loading workflow.

![Airflow DAG Graph](screenshots/dag_graph.jpg)

### 3. FastAPI Documentation

Displays the available API endpoints, including health and dashboard analytics.

![FastAPI Documentation](screenshots/api_documentation.jpg)

### 4. CogniStream Main Dashboard

Shows overall developer activity, total events, connected platforms, platform transitions, and hourly activity.

![CogniStream Dashboard](screenshots/main_dashboard1.jpg)

### 5. Developer Activity and Context-Switching Analytics

Displays developer-wise activity, platform coverage, transitions, and rapid context-switching indicators.

![Developer Analytics](screenshots/developer_analytics.jpg)