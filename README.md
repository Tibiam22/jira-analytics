# Jira Analytics

An end-to-end pipeline that turns 40 generated support tickets into an organization-level backlog report. Every record is fictional. The project requires no Jira account or customer data.

| Stage | What it does |
| --- | --- |
| Python + PostgreSQL | Generates Jira-shaped JSON and refreshes a PostgreSQL JSONB source table in a single transaction. |
| dbt | Builds typed staging and reporting tables in PostgreSQL and tests keys, required fields, and accepted values. |
| Apache Airflow | Schedules the load and dbt build daily, retries failed tasks, and limits the pipeline to one active run. |

## Run locally

Use Python 3.11 and a dedicated, empty PostgreSQL database. Set the host, database, role and password for that database. The role must be able to create schemas and tables. The pipeline refreshes `raw.issues` on every run.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

export PGHOST=127.0.0.1 PGPORT=5432
export PGDATABASE=jira_analytics PGUSER=jira_demo
# Set PGPASSWORD for your PostgreSQL role before running the DAG.

export AIRFLOW_HOME="$PWD/.airflow"
export AIRFLOW__CORE__DAGS_FOLDER="$PWD/dags"
export AIRFLOW__CORE__LOAD_EXAMPLES=False
airflow db migrate
airflow dags test jira_synthetic_analytics 2025-01-02
```

Airflow uses its local metadata database for this test. Source data and all dbt models live in PostgreSQL.

```sql
select *
from analytics.organization_ticket_health
order by organization;
```

The result contains four fictional organizations with 10 tickets each. The report counts all tickets, unresolved tickets, and high-priority unresolved tickets.
