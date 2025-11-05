import gzip
import json
import os
from datetime import datetime
from decimal import Decimal
from typing import Dict, Any, Iterator, Tuple, List


def _decimal_hook(obj):
    """Converts stringified decimals back to Decimal objects when loading."""
    for k, v in obj.items():
        if isinstance(v, str):
            try:
                obj[k] = Decimal(v)
            except Exception:
                pass
    return obj


def iter_jsonl_gz(filepath: str) -> Iterator[Dict[str, Any]]:
    """
    Iterate through a gzip-compressed JSONL (.jsonl.gz) file.
    Each line is one JSON object (event).
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")
    with gzip.open(filepath, "rt", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            yield json.loads(line, object_hook=_decimal_hook)


def load_events(run_dir: str) -> List[Tuple[datetime, Dict[str, Any]]]:
    """
    Load and merge all event files from a given run directory.
    Returns a sorted list of (timestamp, event_dict).
    """
    event_files = [
        "raw_market.jsonl.gz",
        "normalized_ticks.jsonl.gz",
        "bars.jsonl.gz",
        "signals.jsonl.gz",
        "orders.jsonl.gz",
        "fills.jsonl.gz",
        "portfolio_snapshots.jsonl.gz"
    ]
    
    all_events = []
    for filename in event_files:
        filepath = os.path.join(run_dir, filename)
        if os.path.exists(filepath):
            for record in iter_jsonl_gz(filepath):
                try:
                    ts = datetime.fromisoformat(record["timestamp"])
                    all_events.append((ts, record))
                except Exception:
                    continue

    # Sort chronologically by timestamp
    all_events.sort(key=lambda x: x[0])
    return all_events


def replay_events(run_dir: str, callback):
    """
    Replays all logged events from a given run directory.
    The callback is called sequentially for each event.
    """
    events = load_events(run_dir)
    print(f"[ReplayRunner] Replaying {len(events)} events from {run_dir}")

    for ts, event in events:
        callback(event)


# Example callback for testing
if __name__ == "__main__":
    def print_callback(event):
        print(f"[{event['timestamp']}] {event['payload']}")

    # Example usage (adjust path to your real run_dir)
    run_directory = "runs/20251104_sandbox_run"
    replay_events(run_directory, print_callback)
