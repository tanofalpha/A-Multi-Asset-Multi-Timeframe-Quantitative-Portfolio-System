# src/adapters/binance_adapter.py
from decimal import Decimal
from datetime import datetime, timezone
from typing import Callable, Dict, Any, List
import time

# This is a skeleton adapter. Replace websocket parts with python-binance or your Nautilus hook.

class BinanceAdapter:
    def __init__(self, tick_callback: Callable[[Dict], None], api_key: str = None, api_secret: str = None):
        self.tick_callback = tick_callback
        self.api_key = api_key
        self.api_secret = api_secret
        self._seq = 0
        self._running = False

    def connect(self):
        # implement real websocket connect in production
        self._running = True

    def subscribe(self, symbols: List[str]):
        # In demo mode we won't actually subscribe to exchange
        self._symbols = symbols

    def simulate_tick(self, symbol: str, price: float, size: float, ts=None):
        # For local testing: call this to generate ticks deterministically
        if ts is None:
            ts = datetime.utcnow().replace(tzinfo=timezone.utc)
        self._seq += 1
        tick = {
            "symbol": symbol,
            "price": str(price),
            "size": str(size),
            "exchange_ts": ts.isoformat(),
            "exchange_seq": int(self._seq)
        }
        self.tick_callback(tick)

    def close(self):
        self._running = False
