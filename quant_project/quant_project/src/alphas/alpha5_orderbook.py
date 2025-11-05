# src/alphas/alpha5_orderbook.py
class Alpha5Orderbook:
    def __init__(self, logger, name="alpha_5_orderbook", imbalance_threshold=0.2):
        self.name = name
        self.logger = logger
        self.imbalance_threshold = imbalance_threshold

    def on_l2(self, symbol, bid_sizes, ask_sizes, timestamp):
        # bid_sizes/ask_sizes: lists of top-N sizes
        bid = sum(bid_sizes)
        ask = sum(ask_sizes)
        if (bid + ask) == 0:
            return 0.0
        imbalance = (bid - ask) / (bid + ask)
        if imbalance > self.imbalance_threshold:
            sig = 1.0
        elif imbalance < -self.imbalance_threshold:
            sig = -1.0
        else:
            sig = 0.0
        self.logger.write("signals", {"alpha": self.name, "symbol": symbol, "signal": sig, "timestamp": timestamp})
        return sig
