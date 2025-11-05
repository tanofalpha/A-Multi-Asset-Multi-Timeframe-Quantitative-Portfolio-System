# src/alphas/alpha2_breakout.py
from collections import deque
import numpy as np

class Alpha2Breakout:
    def __init__(self, logger, name="alpha_2_breakout", lookback=20, k=1.0):
        self.name = name
        self.logger = logger
        self.lookback = lookback
        self.k = k
        self.highs = deque(maxlen=lookback)
        self.lows = deque(maxlen=lookback)

    def on_bar(self, symbol, high, low, close, timestamp):
        self.highs.append(float(high))
        self.lows.append(float(low))
        if len(self.highs) < self.lookback:
            return 0.0
        H = max(self.highs)
        L = min(self.lows)
        if float(close) > H + self.k:
            sig = 1.0
        elif float(close) < L - self.k:
            sig = -1.0
        else:
            sig = 0.0
        self.logger.write("signals", {"alpha": self.name, "symbol": symbol, "signal": float(sig), "timestamp": timestamp})
        return sig
