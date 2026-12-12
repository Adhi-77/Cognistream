
import os
import clickhouse_connect
from dotenv import load_dotenv

# Load credentials from the project's .env file
load_dotenv()

# Connect to ClickHouse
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
    count() AS total_events,
    uniqExact(source) AS platforms_used,
    min(event_timestamp) AS first_event_utc,
    max(event_timestamp) AS last_event_utc
FROM developer_events
GROUP BY developer_id
ORDER BY developer_id
"""

try:
    result = client.query(query)

    print("\n========== COGNISTREAM ==========")
    print("       DEVELOPER ACTIVITY SUMMARY")
    print("=================================\n")

    for row in result.result_rows:
        developer, events, platforms, first_event, last_event = row

        print(f"Developer: {developer}")
        print(f"Total events: {events}")
        print(f"Platforms used: {platforms}")
        print(f"First event (UTC): {first_event}")
        print(f"Last event (UTC):  {last_event}")
        print("---------------------------------")

finally:
    client.close()
