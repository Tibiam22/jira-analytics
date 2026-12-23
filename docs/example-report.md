# Worked example: organization ticket health

[Back to the setup walkthrough](../README.md#run-locally)

This example uses only the deterministic fictional records produced by [pipeline.py](../pipeline.py). It shows the expected result of the pipeline, with no external data or credentials.

## From raw issue to analytics row

For example, the generator produces a record for `DEMO-005`:

```json
{
  "key": "DEMO-005",
  "fields": {
    "status": {"name": "Resolved"},
    "priority": {"name": "High"},
    "organization": "Demo Org 1",
    "created": "2025-01-05T12:00:00Z"
  }
}
```

The [staging model](../dbt/models/stg_issues.sql) extracts one row per issue. `DEMO-005` is resolved, so it contributes to total ticket count but not to unresolved or high-priority backlog.

| issue_key | organization | status | priority | created_date |
| --- | --- | --- | --- | --- |
| DEMO-005 | Demo Org 1 | resolved | high | 2025-01-05 |

## Expected final report

```sql
SELECT organization,
       tickets_created,
       unresolved_tickets,
       high_priority_backlog
FROM analytics.organization_ticket_health
ORDER BY organization;
```

| organization | tickets_created | unresolved_tickets | high_priority_backlog |
| --- | ---: | ---: | ---: |
| Demo Org 1 | 10 | 7 | 1 |
| Demo Org 2 | 10 | 6 | 2 |
| Demo Org 3 | 10 | 7 | 1 |
| Demo Org 4 | 10 | 7 | 1 |

Across all organizations: **40 tickets, 27 unresolved, 5 high-priority unresolved.**

The metrics in the [report model](../dbt/models/organization_ticket_health.sql) are:

- **tickets_created:** all issues, regardless of status.
- **unresolved_tickets:** issues whose normalized status is not `resolved`.
- **high_priority_backlog:** unresolved issues whose normalized priority is `high` (a subset of unresolved tickets).

For a demonstration, Demo Org 2 has the highest high-priority backlog despite having fewer unresolved tickets than the other fictional organizations. This illustrates why total volume and priority backlog answer different questions; it is not a finding about real customers.

## Reproduce and validate

Use the [local Airflow walkthrough](../README.md#run-locally) to build the models and run their schema tests. Then compare the output of the query above with the table.

These additional SQL checks should return `40`, `40`, and `4` respectively:

```sql
SELECT count(*) FROM raw.issues;
SELECT count(*) FROM analytics.stg_issues;
SELECT count(*) FROM analytics.organization_ticket_health;
```

And the three aggregate totals should be `40`, `27`, and `5`:

```sql
SELECT sum(tickets_created),
       sum(unresolved_tickets),
       sum(high_priority_backlog)
FROM analytics.organization_ticket_health;
```

## Verification

The example counts were checked by executing the repository's synthetic Python generator with a mock database connection, normalizing its generated records, and running the reporting SQL against an in-memory SQLite staging table. This verifies the fixture and aggregation logic; the PostgreSQL, dbt, and Airflow integration itself still requires a local end-to-end run.
