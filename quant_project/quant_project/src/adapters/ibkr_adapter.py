# src/adapters/ibkr_adapter.py
from typing import Callable, Dict, Any, List
from datetime import datetime
from decimal import Decimal

# Skeleton IB adapter. Use ib_insync for real integration.
class IBKRAdapter:
    def __init__(self, tick_callback: Callable[[Dict], None], host="127.0.0.1", port=7497, clientId=1):
        self.tick_callback = tick_callback
        self.host = host
        self.port = port
        self.clientId = clientId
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
