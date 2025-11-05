# src/data/bar_aggregator.py
from decimal import Decimal
from datetime import datetime, timezone, timedelta
from typing import Callable, Dict, Any

def floor_ts_to_period(ts: datetime, period_seconds: int) -> datetime:
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=timezone.utc)
    epoch = int(ts.timestamp())
    floored = epoch - (epoch % period_seconds)
    return datetime.fromtimestamp(floored, tz=timezone.utc)

class BarAggregator:
    """
    Build deterministic OHLCV bars from tick events.
    Emits bar events by calling emit_callback(event_dict).
    """
    def __init__(self, symbol: str, emit_callback: Callable[[Dict], None], timeframes: list = [60, 3600]):
        self.symbol = symbol
        self.emit = emit_callback
        self.timeframes = sorted(list(timeframes))
        # buffers: {period_seconds: {period_start_iso: bar_dict}}
        self._buffers = {p: {} for p in self.timeframes}

    def on_tick(self, tick: Dict[str, Any]):
        # tick payload expected: {'symbol','price','size','exchange_ts'}
        ts = datetime.fromisoformat(tick['exchange_ts'].replace("Z","+00:00"))
        price = Decimal(str(tick['price']))
        size = Decimal(str(tick.get('size', 0)))
        for period in self.timeframes:
            period_start = floor_ts_to_period(ts, period)
            key = period_start.isoformat()
            buf = self._buffers[period].get(key)
            if buf is None:
                buf = {
                    "symbol": self.symbol,
                    "start": period_start.isoformat(),
                    "end": (period_start + timedelta(seconds=period)).isoformat(),
                    "open": price,
                    "high": price,
                    "low": price,
                    "close": price,
                    "volume": size
                }
                self._buffers[period][key] = buf
            else:
                if price > buf["high"]:
                    buf["high"] = price
                if price < buf["low"]:
                    buf["low"] = price
                buf["close"] = price
                buf["volume"] += size
            # emit bars that are closed (tick timestamp >= end)
            if ts >= (period_start + timedelta(seconds=period)):
                # emit and delete buffer
                bar = self._buffers[period].pop(key)
                self.emit({
                    "type": "bar",
                    "symbol": bar["symbol"],
                    "timeframe": f"{period}s",
                    "start": bar["start"],
                    "end": bar["end"],
                    "open": str(bar["open"]),
                    "high": str(bar["high"]),
                    "low": str(bar["low"]),
                    "close": str(bar["close"]),
                    "volume": str(bar["volume"])
                })
