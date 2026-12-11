"""Generate fictional Jira-shaped records and load them into PostgreSQL."""
import os

import psycopg
from psycopg.types.json import Jsonb


def load() -> None:
    statuses = ("Open", "In Progress", "Resolved")
    records = [
        {
            "key": f"DEMO-{index:03}",
            "fields": {
                "status": {"name": statuses[index % len(statuses)]},
                "priority": {"name": "High" if index % 5 == 0 else "Normal"},
                "organization": f"Demo Org {(index - 1) % 4 + 1}",
                "created": f"2025-01-{(index - 1) % 28 + 1:02}T12:00:00Z",
            },
        }
        for index in range(1, 41)
    ]
    with psycopg.connect() as connection, connection.cursor() as cursor:
        cursor.execute("create schema if not exists raw")
        cursor.execute("create table if not exists raw.issues (payload jsonb not null)")
        cursor.execute("truncate table raw.issues")
        cursor.executemany(
            "insert into raw.issues values (%s)",
            [(Jsonb(record),) for record in records],
        )


if __name__ == "__main__":
    if not os.environ.get("PGDATABASE"):
        raise SystemExit("Set PGDATABASE to the dedicated portfolio database.")
    load()
