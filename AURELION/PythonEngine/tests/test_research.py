import numpy as np, pytest
from research import expr, market, search

def test_no_look_ahead():
    m = market.generate("planted", 600, 1)
    full, part = expr.features(m), expr.features(m.iloc[:400])
    np.testing.assert_allclose(full.iloc[:400], part)
    for op, windows in expr.ROLLING.items():
        t = [op, windows[-1], ["f", "ret"]]
        np.testing.assert_allclose(expr.evaluate(t, full, {})[:400], expr.evaluate(t, part, {}))

def test_invalid_trees_are_rejected():
    for tree in [["abs", ["f", "ret"], 1], ["f", "close"], ["delay", -1, ["f", "ret"]]]:
        with pytest.raises(ValueError):
            expr.validate(tree, ["ret"])

def test_repeatable_and_planted_signal_found():
    trees, _ = search.generate(1000, 1)
    assert trees == search.generate(1000, 1)[0]
    # one fixed seed, a smoke test only: detection was 16 of 20 seeds, not all
    result = search.score(market.generate("planted", 5000, 42), trees)
    assert result["candidates"][0]["p"] <= 0.05
