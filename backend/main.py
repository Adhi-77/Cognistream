
import os
from collections import defaultdict
from datetime import timedelta

import clickhouse_connect
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

app = FastAPI(title="CogniStream Analytics API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_client():
    return clickhouse_connect.get_client(
        host=os.getenv("CLICKHOUSE_HOST", "localhost"),
        port=int(os.getenv("CLICKHOUSE_HTTP_PORT", "8123")),
        username=os.getenv("CLICKHOUSE_USER"),
        password=os.getenv("CLICKHOUSE_PASSWORD"),
        database=os.getenv("CLICKHOUSE_DB", "cognistream"),
    )


@app.get("/api/health")
def health():
    return {"status": "healthy", "service": "CogniStream API"}


@app.get("/api/dashboard")
def dashboard():
    client = get_client()

    try:
        # Developer summary
        summary_query = """
        SELECT
            developer_id,
            count() AS total_events,
            uniqExact(source) AS platforms_used
        FROM developer_events
        GROUP BY developer_id
        ORDER BY developer_id
        """

        summary_rows = client.query(summary_query).result_rows

        developers = [
            {
                "developer": row[0],
                "total_events": row[1],
                "platforms_used": row[2],
            }
            for row in summary_rows
        ]

        # Platform totals
        source_query = """
        SELECT source, count() AS total
        FROM developer_events
        GROUP BY source
        ORDER BY source
        """

        source_rows = client.query(source_query).result_rows

        platform_activity = [
            {"platform": row[0], "events": row[1]}
            for row in source_rows
        ]

        # Hourly activity
        hourly_query = """
        SELECT
            formatDateTime(
                toStartOfHour(event_timestamp), '%H:00'
            ) AS activity_hour,
            count() AS total_events
        FROM developer_events
        GROUP BY toStartOfHour(event_timestamp)
        ORDER BY toStartOfHour(event_timestamp)
        """

        hourly_rows = client.query(hourly_query).result_rows

        hourly_activity = [
            {"hour": row[0], "events": row[1]}
            for row in hourly_rows
        ]

        # Context-switching indicators
        events_query = """
        SELECT developer_id, event_timestamp, source
        FROM developer_events
        ORDER BY developer_id, event_timestamp, event_id
        """

        event_rows = client.query(events_query).result_rows

        grouped_events = defaultdict(list)

        for developer, timestamp, source in event_rows:
            grouped_events[developer].append((timestamp, source))

        context_metrics = []

        for developer, events in sorted(grouped_events.items()):
            transitions = 0
            rapid_transitions = 0

            for i in range(1, len(events)):
                previous_time, previous_source = events[i - 1]
                current_time, current_source = events[i]

                if previous_source != current_source:
                    transitions += 1

                    if current_time - previous_time <= timedelta(minutes=15):
                        rapid_transitions += 1

            elapsed_hours = (
                events[-1][0] - events[0][0]
            ).total_seconds() / 3600

            rate = transitions / elapsed_hours if elapsed_hours > 0 else 0

            context_metrics.append({
                "developer": developer,
                "total_events": len(events),
                "transitions": transitions,
                "rapid_transitions": rapid_transitions,
                "observed_hours": round(elapsed_hours, 2),
                "transition_rate": round(rate, 2),
            })

        return {
            "developers": developers,
            "platform_activity": platform_activity,
            "hourly_activity": hourly_activity,
            "context_metrics": context_metrics,
        }

    finally:
        client.close()
