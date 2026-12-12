
import os
from collections import defaultdict
from datetime import timedelta

import clickhouse_connect
from dotenv import load_dotenv

load_dotenv()

client = clickhouse_connect.get_client(
    host=os.getenv("CLICKHOUSE_HOST", "localhost"),
    port=int(os.getenv("CLICKHOUSE_HTTP_PORT", "8123")),
    username=os.getenv("CLICKHOUSE_USER"),
    password=os.getenv("CLICKHOUSE_PASSWORD"),
    database=os.getenv("CLICKHOUSE_DB", "cognistream"),
)

RAPID_TRANSITION_MINUTES = 15

query = """
SELECT
    developer_id,
    event_timestamp,
    source
FROM developer_events
ORDER BY developer_id, event_timestamp, event_id
"""

try:
    result = client.query(query)

    developer_events = defaultdict(list)

    for developer, timestamp, source in result.result_rows:
        developer_events[developer].append((timestamp, source))

    print("\n========== COGNISTREAM ==========")
    print("      CONTEXT-SWITCHING METRICS")
    print("=================================\n")

    for developer, events in sorted(developer_events.items()):

        total_events = len(events)
        transitions = 0
        rapid_transitions = 0

        for i in range(1, total_events):
            previous_time, previous_source = events[i - 1]
            current_time, current_source = events[i]

            if previous_source != current_source:
                transitions += 1

                time_gap = current_time - previous_time

                if time_gap <= timedelta(
                    minutes=RAPID_TRANSITION_MINUTES
                ):
                    rapid_transitions += 1

        first_time = events[0][0]
        last_time = events[-1][0]

        elapsed_hours = (
            last_time - first_time
        ).total_seconds() / 3600

        transition_rate = (
            transitions / elapsed_hours
            if elapsed_hours > 0
            else 0
        )

        print(f"Developer: {developer}")
        print(f"Total events: {total_events}")
        print(f"Platform transitions: {transitions}")
        print(f"Rapid transitions (15 min): {rapid_transitions}")
        print(f"Observed activity span: {elapsed_hours:.2f} hours")
        print(f"Transitions per observed hour: {transition_rate:.2f}")
        print("---------------------------------")

finally:
    client.close()
