# save as samplee.py (or run in a new file)
import os
import json
import gzip
import itertools
from datetime import datetime

# ========= CONFIG =========
RUN_DIR = r"E:\quantproj\quant_project\quant_project\src\runs\20251105T070633Z"  # <-- EDIT IF NEEDED

# Per-instrument trading rules (examples; adjust to your venue)
INSTR_RULES = {
    # Equities (whole shares)
    "AAPL":        {"lot": 1.0, "qty_step": 1.0, "min_notional": 1.0},
    "RELIANCE.NS": {"lot": 1.0, "qty_step": 1.0, "min_notional": 100.0},
    # Crypto (fractional allowed)
    "BTCUSDT":     {"lot": 0.0001, "qty_step": 0.0001, "min_notional": 10.0},
}

FILES = {
    "signals": os.path.join(RUN_DIR, "signals.jsonl.gz"),
    "orders": os.path.join(RUN_DIR, "orders.jsonl.gz"),
    "fills": os.path.join(RUN_DIR, "fills.jsonl.gz"),
    "bars": os.path.join(RUN_DIR, "bars.jsonl.gz"),
    "raw_market": os.path.join(RUN_DIR, "raw_market.jsonl.gz"),
    "portfolio": os.path.join(RUN_DIR, "portfolio_snapshots.jsonl.gz"),
    "manifest": os.path.join(RUN_DIR, "manifest.json"),
    "rejections": os.path.join(RUN_DIR, "order_rejections.jsonl.gz"),
}

# ========= UTILS =========
def count_gzip_lines(path: str) -> int:
    if not os.path.exists(path):
        return -1
    try:
        with gzip.open(path, "rt", encoding="utf-8", errors="ignore") as f:
            return sum(1 for _ in f)
    except Exception as e:
        print(f"⚠️  Could not read {path}: {e}")
        return -2

def preview_gzip_lines(path: str, n: int = 5):
    if not os.path.exists(path):
        print(f"❌ {os.path.basename(path)} not found")
        return
    print(f"\n📄 Preview of first {n} lines in {os.path.basename(path)}:")
    try:
        with gzip.open(path, "rt", encoding="utf-8", errors="ignore") as f:
            for i, line in zip(range(n), f):
                print(f"{i}: {line.strip()[:180]}")
    except Exception as e:
        print(f"⚠️  Preview failed: {e}")

def write_jsonl_gz(path: str, obj: dict):
    # Append mode to avoid overwriting
    with gzip.open(path, "at", encoding="utf-8") as f:
        f.write(json.dumps(obj) + "\n")

def normalize_qty(symbol: str, desired_qty: float, price: float):
    """
    Snap to exchange step, enforce lot size and min notional.
    Returns (normalized_qty, error_reason_or_None)
    """
    rule = INSTR_RULES.get(symbol, {"lot": 1.0, "qty_step": 1.0, "min_notional": 1.0})
    step = rule["qty_step"]
    # Snap towards zero
    snapped = int(desired_qty / step) * step
    if snapped == 0:
        return 0.0, "zero_after_step_snap"
    if abs(snapped) < rule["lot"]:
        return 0.0, "below_lot_size"
    if abs(snapped * price) < rule["min_notional"]:
        return 0.0, "below_min_notional"
    return snapped, None

def log_reject(reason: str, signal: dict, extra: dict | None = None):
    rec = {
        "ts": datetime.utcnow().isoformat() + "Z",
        "reason": reason,
        "signal": signal,
    }
    if extra:
        rec["extra"] = extra
    write_jsonl_gz(FILES["rejections"], rec)

# ========= PIPELINE =========
def diagnostics():
    print("\n===== DIAGNOSTICS =====")
    for key in ("signals", "orders", "fills", "bars", "raw_market", "portfolio"):
        path = FILES[key]
        n = count_gzip_lines(path)
        if n == -1:
            print(f"❌ {key}.jsonl.gz: file not found")
        elif n == -2:
            print(f"⚠️  {key}.jsonl.gz: read error")
        else:
            print(f"✅ {key}.jsonl.gz: {n} lines")

    if os.path.exists(FILES["manifest"]):
        try:
            with open(FILES["manifest"], "r", encoding="utf-8") as mf:
                manifest = json.load(mf)
            print("\nmanifest.json keys:", list(manifest.keys()))
        except Exception as e:
            print(f"⚠️  Could not read manifest.json: {e}")
    else:
        print("\nℹ️  manifest.json not found")

def process_signals_to_orders(max_orders: int | None = None):
    """
    Read signals.jsonl.gz and convert to orders.jsonl.gz.
    This assumes each signal line looks like:
      {"payload":{"symbol":"AAPL","price":"100.2","size":"0.01", ...}, ...}
    Adjust extraction as per your actual schema.
    """
    sig_path = FILES["signals"]
    if not os.path.exists(sig_path):
        print("❌ signals.jsonl.gz not found. Nothing to do.")
        return 0

    written = 0
    total = 0
    with gzip.open(sig_path, "rt", encoding="utf-8", errors="ignore") as f_in:
        for line in f_in:
            total += 1
            try:
                s = json.loads(line)
            except json.JSONDecodeError as e:
                log_reject("json_decode_error", {"raw": line[:160]}, {"error": str(e)})
                continue

            # ---- extract your fields ----
            payload = s.get("payload", {})
            symbol = str(payload.get("symbol") or payload.get("sym") or "").strip()
            price_raw = payload.get("price")
            size_raw = payload.get("size")

            # Basic validation
            if not symbol:
                log_reject("missing_symbol", s)
                continue

            try:
                price = float(price_raw)
            except (TypeError, ValueError):
                log_reject("bad_price", s, {"price_raw": price_raw})
                continue

            # desired qty from signal "size" if present; else default to 1 unit
            try:
                desired_qty = float(size_raw) if size_raw is not None else 1.0
            except (TypeError, ValueError):
                desired_qty = 1.0  # fallback

            # Normalize against instrument rules
            qty, err = normalize_qty(symbol, desired_qty, price)
            if err:
                log_reject(err, s, {"desired_qty": desired_qty, "price": price})
                continue

            # Build order (customize as needed)
            order = {
                "ts": s.get("timestamp"),
                "symbol": symbol,
                "side": "BUY" if qty > 0 else "SELL",
                "qty": qty,
                "price": price,
                "type": "MKT",           # or "LMT"
                "source_event": s.get("event_id"),
                "seq": s.get("seq"),
            }

            write_jsonl_gz(FILES["orders"], order)
            written += 1
            if (max_orders is not None) and (written >= max_orders):
                break

    print(f"\nProcessed {total} signals → wrote {written} orders")
    return written

def preview_orders(n=5):
    preview_gzip_lines(FILES["orders"], n=n)

# ========= MAIN =========
if __name__ == "__main__":
    # 1) Show current state
    diagnostics()

    # 2) Quick peek at signals (helps confirm schema)
    preview_gzip_lines(FILES["signals"], n=5)

    # 3) Convert signals → orders (set max_orders=None to process all)
    wrote = process_signals_to_orders(max_orders=None)

    # 4) Final counts and preview of orders
    diagnostics()
    preview_orders(n=5)

    print("\nDone.")
