# src/core/event_logger.py
import gzip, json, os, uuid
from datetime import datetime
from decimal import Decimal
from typing import Dict, Any
import threading

def _decimal_default(obj):
    if isinstance(obj, Decimal):
        return str(obj)
    raise TypeError

class EventLogger:
    """
    Append-only logger writing newline-delimited JSON to gzipped files.
    Maintains internal monotonic seq counter (or you can pass seq).
    """
    def __init__(self, run_dir: str):
        os.makedirs(run_dir, exist_ok=True)
        self.run_dir = run_dir
        self.files = {
            "raw": gzip.open(os.path.join(run_dir, "raw_market.jsonl.gz"), "wt"),
            "ticks": gzip.open(os.path.join(run_dir, "normalized_ticks.jsonl.gz"), "wt"),
            "bars": gzip.open(os.path.join(run_dir, "bars.jsonl.gz"), "wt"),
            "signals": gzip.open(os.path.join(run_dir, "signals.jsonl.gz"), "wt"),
            "orders": gzip.open(os.path.join(run_dir, "orders.jsonl.gz"), "wt"),
            "fills": gzip.open(os.path.join(run_dir, "fills.jsonl.gz"), "wt"),
            "portfolio": gzip.open(os.path.join(run_dir, "portfolio_snapshots.jsonl.gz"), "wt"),
        }
        self._lock = threading.Lock()
        self._last_seq = 0

    def write(self, stream: str, event: Dict[str, Any], use_seq: bool = True):
        """
        event is a dict payload; we add seq, event_id, timestamp.
        stream: one of keys in self.files
        """
        with self._lock:
            if use_seq:
                self._last_seq += 1
                event_out = {
                    "event_id": str(uuid.uuid4()),
                    "seq": self._last_seq,
                    "timestamp": datetime.utcnow().isoformat(),
                    "payload": event
                }
            else:
                event_out = {
                    "event_id": str(uuid.uuid4()),
                    "timestamp": datetime.utcnow().isoformat(),
                    "payload": event
                }
            self.files[stream].write(json.dumps(event_out, default=_decimal_default) + "\n")
            self.files[stream].flush()
            return event_out

    def close(self):
        for f in self.files.values():
            try:
                f.close()
            except Exception:
                pass

