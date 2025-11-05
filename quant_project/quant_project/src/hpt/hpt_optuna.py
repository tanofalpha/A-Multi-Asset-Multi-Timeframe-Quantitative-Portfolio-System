# src/hpt/hpt_optuna.py
import optuna, argparse
from src.backtest.backtest_engine import BacktestEngine
from src.core.event_logger import EventLogger

def objective(trial):
    # trivial example: pick a parameter and return dummy score
    x = trial.suggest_float("x", 0.1, 3.0)
    return -((x-1.5)**2) + 1.0

def main():
    study = optuna.create_study(direction="maximize")
    study.optimize(objective, n_trials=20)
    print("Best params:", study.best_params)

if __name__ == "__main__":
    main()
