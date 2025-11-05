# src/alphas/alpha4_multiasset.py
import numpy as np

class Alpha4MultiAsset:
    def __init__(self, logger, name="alpha_4_multiasset"):
        self.name = name
        self.logger = logger
        self.prices = {}

    def on_bar(self, symbol, close, timestamp):
        # naive cross-sectional zscore momentum (uses simple diff on price)
        ps = self.prices
        ps[symbol] = float(close)
        if len(ps) < 3:
            sig = 0.0
        else:
            arr = np.array(list(ps.values()))
            z = (ps[symbol] - arr.mean()) / (arr.std() if arr.std() > 0 else 1)
            sig = float(np.tanh(z))
        self.logger.write("signals", {"alpha": self.name, "symbol": symbol, "signal": sig, "timestamp": timestamp})
        return sig
