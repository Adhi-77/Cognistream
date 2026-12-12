
import os
from collections import defaultdict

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

query = """
SELECT
    developer_id,
    event_timestamp,
    source,
    event_type
FROM developer_events
ORDER BY developer_id, event_timestamp, event_id
"""

try:
    result = client.query(query)

    previous_platform = {}
    transition_counts = defaultdict(int)
    transition_details = defaultdict(list)

    print("\n========== COGNISTREAM ==========")
    print("     CROSS-PLATFORM TRANSITIONS")
    print("=================================\n")

    for developer, timestamp, source, event_type in result.result_rows:

        previous = previous_platform.get(developer)

        if previous is not None and previous != source:
            transition_counts[developer] += 1
            transition_details[developer].append(
                (previous, source, timestamp)
            )

        previous_platform[developer] = source

    for developer in sorted(previous_platform):
        print(f"Developer: {developer}")
        print(
            f"Platform transitions: "
            f"{transition_counts[developer]}"
        )

        if transition_details[developer]:
            print("Transitions:")

            for old_platform, new_platform, timestamp in (
                transition_details[developer]
            ):
                print(
                    f"  {old_platform} -> {new_platform} "
                    f"at {timestamp} UTC"
                )
        else:
            print("No platform transitions recorded.")

        print("---------------------------------")

finally:
    client.close()
