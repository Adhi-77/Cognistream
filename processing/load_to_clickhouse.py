
import os
from datetime import datetime, timezone

import polars as pl
import clickhouse_connect
from dotenv import load_dotenv

load_dotenv()

# Connect to ClickHouse
client = clickhouse_connect.get_client(
    host=os.getenv("CLICKHOUSE_HOST", "localhost"),
    port=int(os.getenv("CLICKHOUSE_HTTP_PORT", "8123")),
    username=os.getenv("CLICKHOUSE_USER"),
    password=os.getenv("CLICKHOUSE_PASSWORD"),
    database=os.getenv("CLICKHOUSE_DB", "cognistream"),
)

CSV_PATH = "data/processed/cleaned_events.csv"

def parse_timestamp(value):
    if value is None:
        return None

    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))

    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)

    return dt.astimezone(timezone.utc)


try:
    df = pl.read_csv(CSV_PATH)

    columns = [
        "event_id",
        "source",
        "event_type",
        "developer_id",
        "event_timestamp",
        "repository",
        "channel",
        "project",
        "issue_key",
    ]

    rows = []

    # Ignore duplicate event IDs within the CSV itself.
    df = df.unique(subset=["event_id"], keep="first")

    for row in df.iter_rows(named=True):
        rows.append((
            row["event_id"],
            row["source"],
            row["event_type"],
            row["developer_id"],
            parse_timestamp(row["timestamp"]),
            row["repository"],
            row["channel"],
            row["project"],
            row["issue_key"],
        ))

    if not rows:
        print("No events found to load.")

    else:
        # Find event IDs already stored in ClickHouse.
        event_ids = [row[0] for row in rows]

        result = client.query(
            """
            SELECT event_id
            FROM developer_events
            WHERE event_id IN {event_ids:Array(String)}
            """,
            parameters={"event_ids": event_ids},
        )

        existing_ids = {record[0] for record in result.result_rows}

        # Only insert events that are not already stored.
        new_rows = [
            row for row in rows
            if row[0] not in existing_ids
        ]

        if new_rows:
            client.insert(
                "developer_events",
                new_rows,
                column_names=columns,
            )

        print(f"Events in CSV: {len(rows)}")
        print(f"Already in ClickHouse: {len(existing_ids)}")
        print(f"New events inserted: {len(new_rows)}")

finally:
    client.close()
