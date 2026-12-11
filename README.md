# Jira Analytics Portfolio

An end-to-end data engineering project that turns fictional support tickets into an organization-level backlog report. The pipeline generates all 40 tickets locally from code. It requires no Jira account, credentials, or external data.

| Stage | What it does |
| --- | --- |
| Python + DuckDB | Generates Jira-shaped JSON and atomically replaces the raw table. Re-running the loader produces the same 40 records. |
| dbt | Normalizes issue fields, builds an organization backlog mart, and tests uniqueness, required fields, and accepted values. |
| Apache Airflow | Schedules the load and dbt build, retries failed tasks, and limits the pipeline to one active run. |

## Run locally

From the repository root with Python 3.11 in a Bash shell:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export AIRFLOW_HOME="$PWD/.airflow"
export AIRFLOW__CORE__DAGS_FOLDER="$PWD/dags"
export AIRFLOW__CORE__LOAD_EXAMPLES=False
export JIRA_DEMO_DB="$PWD/.build/jira.duckdb"
airflow db migrate
airflow dags test jira_synthetic_analytics 2025-01-02
```

Query the resulting report:

```bash
python - <<'PY'
import os
import duckdb

with duckdb.connect(os.environ["JIRA_DEMO_DB"], read_only=True) as db:
    db.sql("select * from organization_ticket_health order by organization").show()
PY
```

The result contains four fictional organizations with 10 tickets each. The mart counts all created tickets, unresolved tickets, and high-priority unresolved tickets. Each run rebuilds a small deterministic snapshot so recruiters can reproduce the example.
