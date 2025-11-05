# src/alphas/alpha1_pairs.py
from collections import deque
from decimal import Decimal
import numpy as np

class Alpha1Pairs:
    def __init__(self, logger, name="alpha_1_pairs", window=60):
        self.name = name
        self.logger = logger
        self.window = window
        self.buffer_a = deque(maxlen=window)
        self.buffer_b = deque(maxlen=window)

    def on_bar(self, symbol_a, symbol_b, price_a, price_b, timestamp):
        # simple spread z-score
        self.buffer_a.append(float(price_a))
        self.buffer_b.append(float(price_b))
        if len(self.buffer_a) < 10:
            return 0.0
        spread = np.array(self.buffer_a) - np.array(self.buffer_b)
        mu = spread.mean()
        sigma = spread.std() if spread.std() > 1e-9 else 1.0
        z = (spread[-1] - mu) / sigma
        signal = float(-z / 3.0)  # normalized
        signal = max(-1.0, min(1.0, signal))
        self.logger.write("signals", {"alpha": self.name, "symbol": f"{symbol_a}/{symbol_b}", "signal": signal, "timestamp": timestamp})
        return signal
