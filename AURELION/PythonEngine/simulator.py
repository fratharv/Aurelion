"""SIMULATOR: replay a frozen INVENTOR candidate on a fresh synthetic market."""
import numpy as np
import pandas as pd

from inventor import expression_evaluator as evaluator, features
from research import market


def metrics(position, returns, cost):
    trades = np.abs(np.diff(position, prepend=0.0))
    pnl = np.maximum(position * returns - cost * trades, -0.99)
    equity = np.cumprod(1 + pnl)
    drawdown = equity / np.maximum.accumulate(np.maximum(equity, 1.0)) - 1
    std = pnl.std(ddof=1)
    down = np.sqrt(np.mean(np.minimum(pnl, 0) ** 2))
    loss = -pnl[pnl < 0].sum()
    active = pnl[position != 0]
    num = lambda x: None if x is None else float(x)
    return {
        "total_return": num(equity[-1] - 1),
        "annualized_return": num(equity[-1] ** (252 / len(pnl)) - 1),
        "sharpe": num(pnl.mean() / std * np.sqrt(252) if std > 0 else 0),
        "sortino": num(pnl.mean() / down * np.sqrt(252) if down > 0 else None),
        "max_drawdown": num(drawdown.min()),
        "volatility": num(std * np.sqrt(252)),
        "turnover": num(trades.mean()),
        "win_rate": num((active > 0).mean() if len(active) else None),
        "profit_factor": num(pnl[pnl > 0].sum() / loss if loss > 0 else None),
    }, equity, drawdown


def _usable(frame):
    frame = frame.copy()
    frame["Target"] = frame["Daily_Return"].shift(-1)  # earned after the decision
    frame = frame.replace([np.inf, -np.inf], np.nan)
    return frame.dropna(subset=evaluator.AVAILABLE_FEATURES + ["Target"]).reset_index(drop=True)


def simulate(run, candidate, kind="random", rows=1000, seed=7, cost=0.001):
    tables = {t["id"]: t for t in run["tables"]}
    frame = lambda key: pd.DataFrame(tables[key]["rows"], columns=tables[key]["columns"])
    found = frame("inventor").query("Candidate == @candidate")
    if found.empty:
        raise ValueError("Candidate is not in the latest INVENTOR run.")
    row = found.iloc[0]
    if pd.isna(row["Coefficient"]) or pd.isna(row["Intercept"]):
        raise ValueError("This candidate has no fitted model.")

    # Scaling, coefficient and intercept stay as learned on the original training rows.
    original = _usable(frame("features"))
    train = original.iloc[:int(len(original) * 0.70)]
    raw = market.generate(kind, rows, seed).rename(columns=str.title)
    fresh = _usable(features.generate_features(raw))
    scaled = evaluator.standardize_features(
        pd.concat([train, fresh], ignore_index=True), len(train))
    values = evaluator.evaluate_expression(row["Expression"], scaled)[len(train):]
    returns = fresh["Target"].to_numpy(float)

    positions = {
        "Candidate": np.sign(float(row["Coefficient"]) * values + float(row["Intercept"])),
        "Buy and hold": np.ones(len(fresh)),
        "Random": np.random.default_rng(seed + 1).choice([-1.0, 1.0], len(fresh)),
        "Momentum": np.sign(fresh["Momentum_5"].to_numpy(float)),
        "Mean reversion": -np.sign((fresh["Close"] - fresh["MA_10"]).to_numpy(float)),
    }
    results = []
    for name, position in positions.items():
        stats, equity, drawdown = metrics(position, returns, cost)
        results.append({"name": name, **stats})
        if name == "Candidate":
            curve, falls = equity.tolist(), drawdown.tolist()
    return {"expression": row["Expression"], "results": results,
            "equity": curve, "drawdown": falls}
