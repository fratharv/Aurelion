"""Synthetic markets. Log returns, so prices stay positive."""
import numpy as np, pandas as pd

KINDS = ["random", "drift", "momentum", "reversion", "highvol", "shock", "planted"]

def generate(kind="random", rows=5000, seed=42, strength=0.10, sigma=0.01):
    if kind not in KINDS or not 500 <= rows <= 20000:
        raise ValueError("Unknown market, or rows outside 500 to 20,000")
    rng = np.random.default_rng(np.random.SeedSequence(seed).spawn(3)[0])
    r, logv, var = np.zeros(rows), np.zeros(rows), sigma**2
    phi = {"momentum": strength, "reversion": -strength}.get(kind, 0)
    for t in range(rows):
        last = r[t-1] if t else 0.0
        mean = phi * last + (0.0005 if kind == "drift" else 0)
        if kind == "planted" and t:
            mean = strength * last * np.sign(logv[t-1] - logv[max(0, t-20):t].mean())
        if kind == "highvol":  # GARCH(1,1) at twice the scale
            var = 0.08 * (2*sigma)**2 + 0.08 * last**2 + 0.84 * var
        r[t] = mean + np.sqrt(var) * rng.standard_normal()
        if kind == "shock" and rng.random() < 0.01:
            r[t] += rng.normal(0, 5*sigma)
        logv[t] = np.log(1e6) + 0.3 * abs(r[t]) / sigma + 0.4 * rng.standard_normal()
    close = 100 * np.exp(r.cumsum())
    open_ = np.r_[100, close[:-1]] * np.exp(rng.normal(0, sigma/4, rows))
    wick = np.abs(rng.normal(0, sigma/2, (2, rows)))
    dates = np.busday_offset("2000-01-03", np.arange(rows))
    return pd.DataFrame({"date": dates.astype(str), "open": open_,
        "high": np.maximum(open_, close) * np.exp(wick[0]),
        "low": np.minimum(open_, close) * np.exp(-wick[1]),
        "close": close, "volume": np.exp(logv)})
