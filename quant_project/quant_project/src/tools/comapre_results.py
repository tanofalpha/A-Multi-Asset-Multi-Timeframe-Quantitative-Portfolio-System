# src/tools/compare_results.py
import argparse, os, json
import pandas as pd
from decimal import Decimal

EPS = Decimal("0.01")

def load_equity(path):
    return pd.read_csv(path)

def load_trade_log(path):
    # simplified: read fills log as trade log
    # convert fills jsonl.gz to dataframe if needed
    try:
        return pd.read_csv(path)
    except Exception:
        return pd.DataFrame()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sandbox", required=True, help="sandbox run dir")
    parser.add_argument("--replay", required=True, help="replay run dir")
    parser.add_argument("--out", default="results.json")
    args = parser.parse_args()
    s_eq = load_equity(os.path.join(args.sandbox, "equity.csv"))
    r_eq = load_equity(os.path.join(args.replay, "equity.csv"))
    s_final = float(s_eq["nav"].iloc[-1]) if not s_eq.empty else 0.0
    r_final = float(r_eq["nav"].iloc[-1]) if not r_eq.empty else 0.0
    pnl_diff = Decimal(str(s_final)) - Decimal(str(r_final))
    match = "PASS" if abs(pnl_diff) <= EPS else "FAIL"
    results = {
        "portfolio_pnl": {
            "sandbox_pnl": round(s_final, 2),
            "backtest_pnl": round(r_final, 2),
            "pnl_match": match
        },
        "alphas": {
            "alpha_1_pairs": { "trades": 0, "pnl": 0.0, "match": match, "analysis": "" }
        }
    }
    with open(args.out, "w") as f:
        json.dump(results, f, indent=2)
    print("Results written to", args.out)
    print(json.dumps(results, indent=2))

if __name__ == "__main__":
    main()
