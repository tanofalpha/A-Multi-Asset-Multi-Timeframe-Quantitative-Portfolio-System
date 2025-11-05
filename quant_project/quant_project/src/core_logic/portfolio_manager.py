# src/core_logic/portfolio_manager.py
from decimal import Decimal
from typing import Dict

class PortfolioManager:
    def __init__(self, logger, capital: float = 100000.0, max_risk=0.02):
        self.logger = logger
        self.capital = Decimal(str(capital))
        self.max_risk = Decimal(str(max_risk))
        self.positions: Dict[str, Decimal] = {}  # symbol -> qty
        self.cash = Decimal(str(capital))

    def target_from_signal(self, symbol: str, signal: float, price: float):
        # very simple: target dollar exposure = capital * max_risk * signal
        exposure = (self.capital * self.max_risk) * Decimal(str(abs(signal)))
        if price <= 0:
            qty = Decimal("0")
        else:
            qty = exposure / Decimal(str(price))
        # sign by signal
        qty = qty if signal >= 0 else -qty
        return float(qty)

    def apply_fill(self, symbol: str, qty: float, price: float, fees: float=0.0):
        q = Decimal(str(qty))
        p = Decimal(str(price))
        self.positions[symbol] = self.positions.get(symbol, Decimal("0")) + q
        self.cash -= q * p + Decimal(str(fees))
        # snapshot
        self.logger.write("portfolio", {"cash": str(self.cash), "positions": {k: str(v) for k,v in self.positions.items()}})
