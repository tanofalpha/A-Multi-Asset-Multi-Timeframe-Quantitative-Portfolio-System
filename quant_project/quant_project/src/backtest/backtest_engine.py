# src/backtest/backtest_engine.py
import gzip, json, os
from decimal import Decimal
import pandas as pd
from typing import List, Dict, Any
from core.event_bus import EventBus
from core.event_logger import EventLogger
from core.replay_runner import iter_jsonl_gz

class SimpleFillModel:
    # deterministic simplistic fill model (market orders fill at next bar open)
    def fill_market(self, qty, next_price):
        return {"filled_qty": qty, "avg_price": next_price, "fees": 0.0}

class BacktestEngine:
    def __init__(self, run_dir: str, alphas: List, integrator, portfolio, seed: int = 42):
        os.makedirs(run_dir, exist_ok=True)
        self.run_dir = run_dir
        self.alphas = alphas
        self.integrator = integrator
        self.portfolio = portfolio
        self.logger = EventLogger(run_dir)
        self.fill_model = SimpleFillModel()
        self.seed = seed
        self.equity = []

    def run_from_raw(self, raw_market_path: str):
        # read normalized ticks or raw market (we expect normalized ticks here)
        # For simplicity, we read bars.jsonl.gz if present, else normalized ticks and build 1-step bars
        bars_path = raw_market_path.replace("raw_market.jsonl.gz", "bars.jsonl.gz")
        # if bars exist, use them
        if os.path.exists(bars_path):
            source = bars_path
        else:
            source = raw_market_path.replace("raw_market.jsonl.gz", "normalized_ticks.jsonl.gz")
        for evt in iter_jsonl_gz(source):
            payload = evt.get("payload", {})
            if payload.get("type") == "bar" or payload.get("type") is None:
                # unify
                symbol = payload.get("symbol")
                close = float(payload.get("close") or payload.get("price") or 0.0)
                timestamp = payload.get("end") or payload.get("exchange_ts") or evt.get("timestamp")
                # run each alpha that cares (we call all alphas with relevant args; real code will route)
                # Example alpha calls (basic)
                # collect signals
                for a in self.alphas:
                    # crude dispatch based on alpha type (in real system use registration)
                    if hasattr(a, "on_bar"):
                        try:
                            sig = 0.0
                            # many alphas expect different args; we try basic signatures
                            sig = a.on_bar(symbol, close, timestamp)  # many alphas accept (symbol, close, timestamp)
                        except TypeError:
                            # older alphas may have different signature; try others
                            try:
                                sig = a.on_bar(symbol, close, close, close, timestamp)
                            except Exception:
                                sig = 0.0
                        self.integrator.register_signal(a.name, symbol, sig)
                # aggregate
                agg = self.integrator.aggregate(symbol)
                # determine target
                target_qty = self.portfolio.target_from_signal(symbol, agg, close)
                # compute delta vs current
                cur_qty = float(self.portfolio.positions.get(symbol, 0.0))
                delta = target_qty - cur_qty
                if abs(delta) > 0:
                    # fill deterministically at close price
                    fill = self.fill_model.fill_market(delta, close)
                    self.portfolio.apply_fill(symbol, fill["filled_qty"], fill["avg_price"])
                    # log order & fill
                    self.logger.write("orders", {"alpha": "integrator", "symbol": symbol, "qty": delta, "price": close})
                    self.logger.write("fills", {"symbol": symbol, "qty": fill["filled_qty"], "price": fill["avg_price"]})
                # record equity snapshot (nav = cash + positions * price)
                nav = float(self.portfolio.cash)
                for s,q in self.portfolio.positions.items():
                    nav += float(q) * close
                self.equity.append({"timestamp": timestamp, "nav": nav})
        # save equity
        df = pd.DataFrame(self.equity)
        df.to_csv(os.path.join(self.run_dir, "equity.csv"), index=False)
        # dump trade log (fills)
        # For simplicity, fills are already logged as fills.jsonl.gz
        self.logger.close()
        return df
