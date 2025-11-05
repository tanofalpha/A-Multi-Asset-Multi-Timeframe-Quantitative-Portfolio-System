# src/adapters/zerodha_adapter.py
from typing import Callable, Dict, Any, List
from datetime import datetime

class ZerodhaAdapter:
    def __init__(self, tick_callback: Callable[[Dict], None], api_key=None, api_secret=None):
        self.tick_callback = tick_callback
        self.api_key = api_key
        self.api_secret = api_secret
        self._seq = 0

    def connect(self):
        pass

    def subscribe(self, symbols: List[str]):
        self._symbols = symbols

    def simulate_tick(self, symbol, price, size, ts=None):
        if ts is None:
            ts = datetime.utcnow().isoformat()
        self._seq += 1
        tick = {"symbol": symbol, "price": str(price), "size": str(size), "exchange_ts": ts, "exchange_seq": self._seq}
        self.tick_callback(tick)

    def close(self):
        pass
