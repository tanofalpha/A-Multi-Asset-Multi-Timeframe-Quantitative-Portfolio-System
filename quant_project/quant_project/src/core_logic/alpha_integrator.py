# src/core_logic/alpha_integrator.py
from typing import List, Dict
import numpy as np

class AlphaIntegrator:
    def __init__(self, alphas: List):
        self.alphas = {a.name: a for a in alphas}
        self.signal_store = {}  # symbol -> list of (alpha,signal)

    def register_signal(self, alpha_name, symbol, signal):
        self.signal_store.setdefault(symbol, {})[alpha_name] = signal

    def aggregate(self, symbol):
        sym_signals = self.signal_store.get(symbol, {})
        if not sym_signals:
            return 0.0
        vals = list(sym_signals.values())
        # simple average aggregation
        return float(np.mean(vals))

    def clear(self, symbol):
        if symbol in self.signal_store:
            del self.signal_store[symbol]
