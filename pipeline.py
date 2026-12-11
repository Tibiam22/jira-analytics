"""Generate fictional Jira-shaped records and load them into DuckDB."""
import argparse
import json
from pathlib import Path

import duckdb


def load(database: Path) -> None:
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
    database.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(database)) as connection:
        connection.execute("begin")
        connection.execute("create schema if not exists raw")
        connection.execute("create or replace table raw.issues (payload json not null)")
        connection.executemany(
            "insert into raw.issues values (?::json)",
            [(json.dumps(record),) for record in records],
        )
        connection.execute("commit")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    load(parser.parse_args().database)
