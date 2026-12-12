
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator


default_args = {
    "owner": "cognistream",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=2),
}

with DAG(
    dag_id="cognistream_developer_events_pipeline",
    default_args=default_args,
    description="Ingest, clean and load developer activity events",
    start_date=datetime(2026, 12, 1),
    schedule=None,
    catchup=False,
    tags=["cognistream", "developer-analytics"],
) as dag:

    github_ingestion = BashOperator(
        task_id="github_ingestion",
        bash_command="python /opt/airflow/project/ingestion/github_mock.py",
    )

    slack_ingestion = BashOperator(
        task_id="slack_ingestion",
        bash_command="python /opt/airflow/project/ingestion/slack_mock.py",
    )

    vscode_ingestion = BashOperator(
        task_id="vscode_ingestion",
        bash_command="python /opt/airflow/project/ingestion/vscode_mock.py",
    )

    jira_ingestion = BashOperator(
        task_id="jira_ingestion",
        bash_command="python /opt/airflow/project/ingestion/jira_mock.py",
    )

    clean_events = BashOperator(
        task_id="clean_events",
        bash_command=(
            "cd /opt/airflow/project && "
            "python processing/clean_events.py"
        ),
    )

    load_clickhouse = BashOperator(
        task_id="load_clickhouse",
        bash_command=(
            "cd /opt/airflow/project && "
            "python processing/load_to_clickhouse.py"
        ),
    )

    [
        github_ingestion,
        slack_ingestion,
        vscode_ingestion,
        jira_ingestion,
    ] >> clean_events >> load_clickhouse
