import numpy as np
import pytest

import pipeline
import simulator


def test_costs_and_returns():
    stats, equity, _ = simulator.metrics(np.array([1.0, -1.0]), np.array([0.1, 0.1]), 0.01)
    assert equity.tolist() == pytest.approx([1.09, 1.09 * 0.88])
    assert stats["turnover"] == 1.5


def test_simulates_inventor_candidate(tmp_path):
    run = pipeline.run(tmp_path)
    table = next(t for t in run["tables"] if t["id"] == "inventor")
    name = table["rows"][0][table["columns"].index("Candidate")]
    a = simulator.simulate(run, name)
    assert a == simulator.simulate(run, name)
    assert len(a["results"]) == 5
