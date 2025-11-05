# src/alphas/alpha3_mtf.py
from collections import deque
import numpy as np

class Alpha3MTF:
    def __init__(self, logger, name="alpha_3_mtf", short_w=5, long_w=50):
        self.name = name
        self.logger = logger
        self.short_w = short_w
        self.long_w = long_w
        self.short_buf = deque(maxlen=short_w)
        self.long_buf = deque(maxlen=long_w)

    def on_bar(self, symbol, close, timestamp):
        self.short_buf.append(float(close))
        self.long_buf.append(float(close))
        if len(self.long_buf) < self.long_w:
            return 0.0
        short_ma = sum(self.short_buf) / len(self.short_buf)
        long_ma = sum(self.long_buf) / len(self.long_buf)
        sig = 1.0 if short_ma > long_ma else -1.0 if short_ma < long_ma else 0.0
        self.logger.write("signals", {"alpha": self.name, "symbol": symbol, "signal": float(sig), "timestamp": timestamp})
        return sig
