# src/replay.py
import argparse, os, json
from core.replay_runner import iter_jsonl_gz, load_events
from backtest.backtest_engine import BacktestEngine
from core_logic.alpha_integrator import AlphaIntegrator
from core_logic.portfolio_manager import PortfolioManager
from alphas.alpha1_pairs import Alpha1Pairs
from alphas.alpha2_breakout import Alpha2Breakout
from alphas.alpha3_mtf import Alpha3MTF
from alphas.alpha4_multiasset import Alpha4MultiAsset
from alphas.alpha5_orderbook import Alpha5Orderbook
from core.event_logger import EventLogger

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(r"E:\quantproj\quant_project\quant_project\configs\sandbox.yaml", required=True, help="run id to replay (folder runs/<run_id>)")
    args = parser.parse_args()
    run_dir = f"runs/{args.run_id}"
    if not os.path.exists(run_dir):
        raise RuntimeError("Run dir not found: " + run_dir)
    # prepare alphas & integrator & portfolio
    logger = EventLogger(run_dir + "_replay")
    a1 = Alpha1Pairs(logger)
    a2 = Alpha2Breakout(logger)
    a3 = Alpha3MTF(logger)
    a4 = Alpha4MultiAsset(logger)
    a5 = Alpha5Orderbook(logger)
    alphas = [a1, a2, a3, a4, a5]
    integrator = AlphaIntegrator(alphas)
    portfolio = PortfolioManager(logger, capital=100000.0)
    engine = BacktestEngine(run_dir + "_replay", alphas, integrator, portfolio)

    # use raw market or normalized ticks
    market_log = run_dir + "/normalized_ticks.jsonl.gz"
    if not os.path.exists(market_log):
        market_log = run_dir + "/raw_market.jsonl.gz"
    print("Replaying from", market_log)
    df = engine.run_from_raw(market_log)
    print("Replay complete. Equity saved to", os.path.join(run_dir + "_replay", "equity.csv"))

if __name__ == "__main__":
    main()
