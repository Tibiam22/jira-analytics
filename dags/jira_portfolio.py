"""Load synthetic Jira data and build tested analytics models."""
from datetime import datetime, timezone
import os
from pathlib import Path
import shlex

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

ROOT = Path(__file__).resolve().parents[1]
DATABASE = Path(os.environ.get("JIRA_DEMO_DB", ROOT / ".build" / "jira.duckdb")).resolve()
PROJECT = ROOT / "dbt"

with DAG(
    dag_id="jira_synthetic_analytics",
    schedule="@daily",
    start_date=datetime(2025, 1, 1, tzinfo=timezone.utc),
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 1},
    tags=["portfolio", "dbt"],
):
    load = BashOperator(
        task_id="load_synthetic_issues",
        bash_command=f"python {shlex.quote(str(ROOT / 'pipeline.py'))} "
        f"--database {shlex.quote(str(DATABASE))}",
    )
    build = BashOperator(
        task_id="build_and_test_models",
        bash_command="dbt build --project-dir "
        f"{shlex.quote(str(PROJECT))} --profiles-dir {shlex.quote(str(PROJECT))}",
        env={"JIRA_DEMO_DB": str(DATABASE)},
        append_env=True,
    )
    load >> build
