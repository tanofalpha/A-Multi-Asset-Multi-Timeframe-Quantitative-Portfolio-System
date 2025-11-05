# src/runner.py
import argparse, yaml, os, time, json
from datetime import datetime, timezone
from core.event_logger import EventLogger
from adapters.binance_adapter import BinanceAdapter
from adapters.ibkr_adapter import IBKRAdapter
from adapters.zerodha_adapter import ZerodhaAdapter
from data.bar_aggregator import BarAggregator
from core.replay_runner import iter_jsonl_gz
from core.event_bus import EventBus
from core_logic.alpha_integrator import AlphaIntegrator
from core_logic.portfolio_manager import PortfolioManager
from alphas.alpha1_pairs import Alpha1Pairs
from alphas.alpha2_breakout import Alpha2Breakout
from alphas.alpha3_mtf import Alpha3MTF
from alphas.alpha4_multiasset import Alpha4MultiAsset
from alphas.alpha5_orderbook import Alpha5Orderbook

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/sandbox.yaml")
    args = parser.parse_args()
    cfg = yaml.safe_load(open(args.config))

    run_id = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    run_dir = f"runs/{run_id}"
    os.makedirs(run_dir, exist_ok=True)

    # seed
    seed = 42

    # logger
    logger = EventLogger(run_dir)

    # adapters (skeletons)
    binance = BinanceAdapter(lambda tick: logger.write("ticks", tick), api_key=cfg["brokers"]["binance"]["api_key"])
    ibkr = IBKRAdapter(lambda tick: logger.write("ticks", tick))
    zerodha = ZerodhaAdapter(lambda tick: logger.write("ticks", tick))

    # connect and subscribe (in skeleton we don't open sockets)
    symbols = cfg.get("symbols", ["BTCUSDT"])
    # simulate: we will feed synthetic ticks for demo
    # bar aggregator and alphas
    integrator = AlphaIntegrator([])
    # instantiate alphas
    a1 = Alpha1Pairs(logger)
    a2 = Alpha2Breakout(logger)
    a3 = Alpha3MTF(logger)
    a4 = Alpha4MultiAsset(logger)
    a5 = Alpha5Orderbook(logger)
    alphas = [a1, a2, a3, a4, a5]
    integrator = AlphaIntegrator(alphas)
    portfolio = PortfolioManager(logger, capital=100000.0)

    # create aggregators per symbol
    aggs = {sym: BarAggregator(sym, lambda e: logger.write("bars", {"type":"bar", **e})) for sym in symbols}

    # Simulate deterministic ticks for demo: 200 ticks per symbol
    for i in range(1, 201):
        ts = datetime.utcnow().replace(tzinfo=timezone.utc).isoformat()
        for sym in symbols:
            price = 100.0 + i * 0.1 + (hash(sym) % 10) * 0.01
            tick = {"symbol": sym, "price": str(price), "size": "0.01", "exchange_ts": ts}
            # log raw
            logger.write("raw", tick)
            # normalized tick: write ticks stream
            tick_evt = logger.write("ticks", {"type":"tick", **tick})
            # pass to aggregator
            aggs[sym].on_tick({"symbol": sym, "price": str(price), "size": "0.01", "exchange_ts": ts})
        time.sleep(0.01)

    # After simulation finish, close logger
    # save manifest
    manifest = {"run_id": run_id, "git_commit": "", "seed": seed, "symbols": symbols}
    with open(os.path.join(run_dir, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)

    logger.close()
    print(f"Sandbox run complete. Logs saved in {run_dir}")

if __name__ == "__main__":
    main()
