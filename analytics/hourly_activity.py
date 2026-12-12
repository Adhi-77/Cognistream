
import os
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
    toStartOfHour(event_timestamp) AS activity_hour_utc,
    count() AS total_events,
    uniqExact(source) AS platforms_used
FROM developer_events
GROUP BY
    developer_id,
    activity_hour_utc
ORDER BY
    activity_hour_utc,
    developer_id
"""

try:
    result = client.query(query)

    print("\n========== COGNISTREAM ==========")
    print("       HOURLY ACTIVITY ANALYSIS")
    print("=================================\n")

    for row in result.result_rows:
        developer, hour, events, platforms = row

        print(f"Developer: {developer}")
        print(f"Hour (UTC): {hour}")
        print(f"Total events: {events}")
        print(f"Platforms used: {platforms}")
        print("---------------------------------")

finally:
    client.close()
