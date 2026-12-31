"""Runs the INVENTOR modules for the app and returns their tables."""
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error

from inventor import (candidate_ranker, complexity, data, expression_evaluator as evaluator,
                      expression_generator as generator, expressions, features, inventor_export)

def _table(key, title, frame):
    clean = frame.replace([np.inf, -np.inf], np.nan).astype(object)
    clean = clean.where(pd.notna(clean), None)
    return {"id": key, "title": title, "columns": list(frame.columns),
            "rows": json.loads(json.dumps(clean.values.tolist(), default=str))}


def run(folder: Path, days=100, data_seed=42, candidate_seed=42, search="standard"):
    run_id = uuid.uuid4().hex[:10]
    out = folder / run_id
    out.mkdir(parents=True)

    def save(frame, name):
        frame.to_csv(out / f"{name}.csv", index=False)
        return pd.read_csv(out / f"{name}.csv")   # same round trip as your scripts

    market = save(data.generate_synthetic_data(days, data_seed), "market_data")
    featured = save(features.generate_features(market.copy()), "feature_data")
    equations = expressions.evaluate_candidates(
        expressions.prepare_data(featured), expressions.generate_candidates()).sort_values("MSE")
    save(equations, "expression_results")
    results, frame, scaled, train_end, validation_end = evaluator.evaluate_candidates(
        featured, None if search == "full" else 30, candidate_seed)

    results = save(results, "symbolic_results")
    scores = pd.DataFrame([complexity.calculate_complexity(e) for e in results["Expression"]])
    scored = save(pd.concat([results, scores], axis=1), "symbolic_results_with_complexity")

    valid = scored[scored["Status"] == "VALID"]
    if valid.empty:
        raise ValueError("No valid expressions for these settings.")
    ranked = candidate_ranker.find_pareto_candidates(scored).sort_values(
        ["Pareto_Optimal", "Validation_MSE"], ascending=[False, True])
    ranked = save(ranked, "pareto_candidates")

    final = ranked.copy()
    final["Features"] = final["Expression"].apply(inventor_export.extract_features)
    final["Operators"] = final["Expression"].apply(lambda e: inventor_export.extract_operators(e) or "None")
    final["Selection_Status"] = np.where(final["Pareto_Optimal"], "PARETO_OPTIMAL", "DOMINATED")
    final = final[["Candidate", "Expression", "Features", "Operators", "Coefficient", "Intercept",
                   "Validation_MSE", "Complexity_Score", "Selection_Status", "Status"]]
    save(final, "inventor_candidates")

    # Holdout test of the best validation candidate, compared with predicting the average.
    best = valid.loc[valid["Validation_MSE"].idxmin()]
    values = evaluator.evaluate_expression(best["Expression"], scaled).reshape(-1, 1)
    target = frame["Target"].to_numpy()
    model = LinearRegression().fit(values[:validation_end], target[:validation_end])
    test = target[validation_end:]
    test_mse = mean_squared_error(test, model.predict(values[validation_end:]))
    baseline = mean_squared_error(test, np.full(len(test), target[:validation_end].mean()))

    return {
        "run_id": run_id,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "days": days, "data_seed": data_seed, "candidate_seed": candidate_seed,
        "folder": str(out),
        "best_expression": best["Expression"],
        "validation_mse": float(best["Validation_MSE"]),
        "test_mse": float(test_mse), "baseline_mse": float(baseline),
        "total": len(results), "valid": len(valid),
        "tables": [
            _table("inventor", "Final candidates", final),
            _table("pareto", "Pareto ranking", ranked),
            _table("complexity", "Complexity analysis", scored),
            _table("symbolic", "Symbolic evaluation", results),
            _table("equations", "Linear equations", equations),
            _table("features", "Market features", featured),
            _table("market", "Market data", market),
        ],
    }
