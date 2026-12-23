# Jira Analytics

A reproducible **ELT pipeline** that transforms 40 synthetic Jira-style support tickets into an organization-level backlog report. It demonstrates how to load semi-structured data, model it with SQL, validate data quality, and orchestrate the workflow.

**[View the worked example and expected report →](docs/example-report.md)**

The data is generated locally. No Jira account, API token, customer data, or cloud services are required.

## Architecture

```mermaid
flowchart LR
    A["Python: 40 synthetic issues"] --> B["PostgreSQL: raw.issues (JSONB)"]
    B --> C["dbt: analytics.stg_issues"]
    C --> D["dbt: analytics.organization_ticket_health"]
    E["Airflow: daily DAG"] -. orchestrates .-> A
    E -. runs dbt build .-> C
```

| Stage | Implementation |
| --- | --- |
| Load | [Python + PostgreSQL](pipeline.py): generates Jira-shaped JSON and refreshes the raw table in one transaction. |
| Transform | [dbt staging SQL](dbt/models/stg_issues.sql): extracts typed fields and normalizes status and priority. |
| Report | [dbt reporting model](dbt/models/organization_ticket_health.sql): aggregates backlog by organization. |
| Validate | [dbt schema tests](dbt/models/schema.yml): unique issue keys and organizations, required fields, and accepted status/priority values. |
| Orchestrate | [Airflow DAG](dags/jira_portfolio.py): runs the loader before `dbt build`, schedules daily, permits one active run, and retries failed tasks once. |

## Run locally

### 1. Prerequisites

- Git and Python 3.11.
- A running PostgreSQL server and the `psql` command-line client.
- Bash on Linux, macOS, or Windows Subsystem for Linux (WSL).

Use a dedicated, empty PostgreSQL database. Each load truncates and refreshes `raw.issues` in that database; never point these commands at a shared or production database.

### 2. Clone and install

```bash
git clone https://github.com/Tibiam22/jira-analytics.git
cd jira-analytics
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Run the remaining shell commands from the repository root with this virtual environment active.

### 3. Prepare PostgreSQL

Connect to your local PostgreSQL instance as an admin (for example, `psql -U postgres -d postgres`, or `sudo -u postgres psql` on Linux installations using peer authentication). Run the following once in the psql session:

```sql
CREATE ROLE jira_demo LOGIN;
\password jira_demo
CREATE DATABASE jira_analytics OWNER jira_demo;
\q
```

Choose a local password when prompted. The database owner can create the raw and analytics schemas and tables. If you already have a dedicated database and role, substitute those values in the next step instead.

### 4. Configure the environment

```bash
export PGHOST=127.0.0.1
export PGPORT=5432
export PGDATABASE=jira_analytics
export PGUSER=jira_demo
read -rs -p "PostgreSQL password: " PGPASSWORD
echo
export PGPASSWORD

# Confirm connectivity before running the pipeline.
psql -c "select current_database(), current_user;"
```

The credentials are read from environment variables by Python and dbt; do not commit a password. If your PostgreSQL instance uses a different host or port, adjust the variables.

### 5. Run the orchestrated pipeline

```bash
export AIRFLOW_HOME="$PWD/.airflow"
export AIRFLOW__CORE__DAGS_FOLDER="$PWD/dags"
export AIRFLOW__CORE__LOAD_EXAMPLES=False

airflow db migrate
airflow dags test jira_synthetic_analytics 2025-01-02
```

This executes one local test of the DAG without starting a scheduler or web UI. In a fresh default Airflow configuration the metadata database is local SQLite; the source data and dbt models are in PostgreSQL. The DAG loads synthetic issues, then runs `dbt build` to create and test the two models.

If you want to debug the stages individually, run these with the same database environment:

```bash
python pipeline.py
dbt build --project-dir dbt --profiles-dir dbt
```

### 6. Inspect the report

```bash
psql -c "SELECT * FROM analytics.organization_ticket_health ORDER BY organization;"
```

Expected: four organizations with 10 tickets each (40 total), including 27 unresolved tickets and five high-priority unresolved tickets. See the [complete example report](docs/example-report.md) for the per-organization output, metric definitions, and verification queries.

When finished, you can clear the password from your shell with `unset PGPASSWORD`.

## Project layout

```text
jira-analytics/
├── pipeline.py                           # Synthetic data generation and loading
├── dags/jira_portfolio.py                 # Airflow orchestration
├── dbt/
│   ├── dbt_project.yml                   # dbt configuration
│   ├── profiles.yml                      # Environment-based PostgreSQL connection
│   └── models/                           # Staging, report, and data tests
├── docs/example-report.md                # Worked synthetic example
└── requirements.txt                      # Pinned Python dependencies
```

## Scope

This is a self-contained data engineering portfolio example, not an integration with a live Jira instance. It uses a deterministic full refresh, not incremental ingestion, and does not implement production monitoring or a dashboard. The output makes the core data flow and SQL transformations easy to inspect and reproduce.
