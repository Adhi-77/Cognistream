
import json
from pathlib import Path

import polars as pl

from processing.clean_events import load_events, clean_events


def sample_event(event_id="evt_001", timestamp="2026-12-10T10:00:00Z"):
    return {
        "event_id": event_id,
        "source": "github",
        "event_type": "commit",
        "developer_id": "dev_001",
        "timestamp": timestamp,
    }


def test_clean_events_keeps_valid_event():
    result = clean_events([sample_event()])

    assert result.height == 1
    assert result["event_id"][0] == "evt_001"


def test_clean_events_returns_empty_dataframe_for_empty_input():
    result = clean_events([])

    assert result.height == 0
    assert "event_id" in result.columns


def test_clean_events_removes_missing_required_fields():
    event = sample_event()
    event["developer_id"] = None

    result = clean_events([event])

    assert result.height == 0


def test_clean_events_removes_invalid_timestamp():
    event = sample_event(timestamp="not-a-valid-timestamp")

    result = clean_events([event])

    assert result.height == 0


def test_clean_events_removes_duplicate_event_ids():
    first = sample_event(timestamp="2026-12-10T10:00:00Z")
    duplicate = sample_event(timestamp="2026-12-10T11:00:00Z")

    result = clean_events([first, duplicate])

    assert result.height == 1
    assert result["timestamp"][0].hour == 10


def test_clean_events_sorts_chronologically():
    later = sample_event("evt_002", "2026-12-10T12:00:00Z")
    earlier = sample_event("evt_001", "2026-12-10T09:00:00Z")

    result = clean_events([later, earlier])

    assert result["event_id"].to_list() == ["evt_001", "evt_002"]


def test_load_events_reads_json_files(tmp_path: Path):
    events = [sample_event()]

    file_path = tmp_path / "github_events.json"
    file_path.write_text(json.dumps(events), encoding="utf-8")

    result = load_events(tmp_path)

    assert len(result) == 1
    assert result[0]["event_id"] == "evt_001"


def test_load_events_skips_invalid_json_structure(tmp_path: Path):
    file_path = tmp_path / "github_events.json"
    file_path.write_text(json.dumps({"event": "not a list"}), encoding="utf-8")

    result = load_events(tmp_path)

    assert result == []
