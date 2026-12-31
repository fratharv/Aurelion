"""Backward-only features and typed expression trees (nested lists)."""
import numpy as np, pandas as pd

def features(m):
    c, lv = m["close"], np.log(m["volume"])
    r = np.log(c).diff()
    sd = lambda x, w: x.rolling(w).std()
    f = {"ret": r / sd(r, 60)}
    for w in (1, 2, 5):
        f[f"lag_{w}"] = f["ret"].shift(w)
    for w in (1, 2, 5, 10, 20, 60):
        f[f"mom_{w}"] = r.rolling(w).sum() / (sd(r, 20) * np.sqrt(w))
    for w in (2, 5, 10, 20, 60):
        f[f"ma_{w}"] = (c / c.rolling(w).mean() - 1) / (sd(r, 60) * np.sqrt(w))
        f[f"vsur_{w}"] = (lv - lv.rolling(w).mean()) / sd(lv, 60)
    for w in (2, 5, 10, 20):
        f[f"volratio_{w}"] = sd(r, w) / sd(r, 60)
    for w in (5, 10, 20, 60):
        f[f"z_{w}"] = (r - r.rolling(w).mean()) / sd(r, w)
    return pd.DataFrame(f)

UNARY = {"neg": np.negative, "abs": np.abs, "tanh": np.tanh, "sign": np.sign}
BINARY = {"add": np.add, "sub": np.subtract, "mul": np.multiply,
          "sdiv": lambda a, b: a / np.sqrt(1 + b*b)}
ROLLING = {"delay": (1, 2, 5), "mean": (5, 10, 20), "std": (5, 10, 20), "rank": (5, 10, 20)}

def size(t):
    return 1 + sum(size(c) for c in t[1:] if isinstance(c, list))

def depth(t):
    return 1 + max((depth(c) for c in t[1:] if isinstance(c, list)), default=0)

def validate(t, names):
    def walk(n):
        op, *a = n
        if op == "f" and len(a) == 1 and a[0] in names: return
        if op in UNARY and len(a) == 1: return walk(a[0])
        if op in BINARY and len(a) == 2: walk(a[0]); return walk(a[1])
        if op in ROLLING and len(a) == 2 and a[0] in ROLLING[op]: return walk(a[1])
        raise ValueError(f"Invalid node: {op}")
    walk(t)
    if size(t) > 15 or depth(t) > 4:
        raise ValueError("Tree is too large")

def evaluate(t, f, memo):
    key = str(t)
    if key not in memo:
        op, *a = t
        if op == "f": v = f[a[0]].to_numpy()
        elif op in UNARY: v = UNARY[op](evaluate(a[0], f, memo))
        elif op in BINARY: v = BINARY[op](evaluate(a[0], f, memo), evaluate(a[1], f, memo))
        else:
            s = pd.Series(evaluate(a[1], f, memo))
            v = (s.shift(a[0]) if op == "delay" else getattr(s.rolling(a[0]), op)()).to_numpy()
        memo[key] = v
    return memo[key]

def text(t):
    op, *a = t
    if op == "f": return a[0]
    if op in ROLLING: return f"{op}{a[0]}({text(a[1])})"
    return f"{op}({', '.join(map(text, a))})"
