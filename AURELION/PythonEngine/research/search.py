"""Target-free generation, the sign-flip chance test and the trial ledger."""
import hashlib, itertools, sqlite3
from contextlib import closing
import numpy as np
from . import expr, market

WARMUP = 120

def _canon(t):
    op, *a = t
    a = [_canon(c) if isinstance(c, list) else c for c in a]
    return [op, *(sorted(a, key=str) if op in ("add", "mul") else a)]

def generate(count=2000, seed=42):
    """Never sees the market being searched: duplicates are judged on a fixed probe."""
    probe = expr.features(market.generate("random", 600, 0))
    rng = np.random.default_rng(np.random.SeedSequence(seed).spawn(3)[1])
    names, memo = list(probe), {}
    families = {}
    for n in names:
        families.setdefault(n.split("_")[0], []).append(n)
    pick = lambda x: x[rng.integers(len(x))]
    unary = [(op,) for op in expr.UNARY] + [(op, w) for op, ws in expr.ROLLING.items() for w in ws]

    def grow(n, d):
        if n == 1: return ["f", pick(families[pick(list(families))])]
        room = 2**(d-1) - 1
        if n == 2 or (n-1 <= room and rng.random() < 0.4):
            return [*pick(unary), grow(n-1, d-1)]
        left = int(rng.integers(max(1, n-1-room), min(room, n-2) + 1))
        return [pick(list(expr.BINARY)), grow(left, d-1), grow(n-1-left, d-1)]

    leaves = [["f", n] for n in names]
    first = leaves + [[*u, x] for u in unary for x in leaves] + \
        [["mul", a, b] for a, b in itertools.combinations_with_replacement(leaves, 2)]
    trees, rejected = [], {"duplicate": 0, "constant or non-finite": 0}
    seen, vectors = set(), np.empty((count, 600 - WARMUP))
    stream = itertools.chain(first, (grow(3 + i % 13, 4) for i in itertools.count()))
    for tree in stream:
        if len(trees) == count: break
        tree = _canon(tree)
        v = expr.evaluate(tree, probe, memo)[WARMUP:]
        if not np.isfinite(v).all() or v.std() < 1e-9:
            rejected["constant or non-finite"] += 1
            continue
        v = (v - v.mean()) / np.linalg.norm(v - v.mean())
        if str(tree) in seen or (trees and np.abs(vectors[:len(trees)] @ v).max() > 0.999):
            rejected["duplicate"] += 1
            continue
        vectors[len(trees)] = v
        seen.add(str(tree))
        trees.append(tree)
    return trees, rejected

def score(data, trees, ledger=None, draws=999):
    dev = data.iloc[:int(len(data) * 0.75)]  # the gap and sealed rows are never read
    f, memo = expr.features(dev), {}
    y = np.log(dev["close"]).diff().shift(-1).to_numpy()[WARMUP:-1]
    y = y - y.mean()
    z = np.array([expr.evaluate(t, f, memo)[WARMUP:-1] for t in trees])
    z = np.nan_to_num(z, posinf=0, neginf=0)
    z -= z.mean(1, keepdims=True)
    z /= np.where(z.std(1, keepdims=True) > 1e-12, z.std(1, keepdims=True), 1)
    u = z * y
    norm = np.sqrt((u*u).sum(1, keepdims=True))
    u_n = u / np.where(norm > 0, norm, 1)
    T = u_n.sum(1)
    digest = hashlib.sha256(dev[["date", "close", "volume"]].to_csv(index=False).encode()).hexdigest()
    rng = np.random.default_rng(int(digest[:16], 16))  # same data, same signs
    signs = rng.integers(0, 2, (draws, len(y))) * 2.0 - 1
    maxima = np.abs(signs @ u_n.T).max(1)
    runs, tried = 1, len(trees)
    if ledger:
        with closing(sqlite3.connect(ledger)) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS ledger(hash TEXT PRIMARY KEY, maxima BLOB, runs INT, tried INT)")
            old = db.execute("SELECT maxima, runs, tried FROM ledger WHERE hash=?", (digest,)).fetchone()
            if old:
                maxima = np.maximum(maxima, np.frombuffer(old[0]))
                runs, tried = runs + old[1], tried + old[2]
            db.execute("INSERT OR REPLACE INTO ledger VALUES (?,?,?,?)", (digest, maxima.tobytes(), runs, tried))
    p = (1 + (maxima[:, None] >= np.abs(T)).sum(0)) / (draws + 1)
    blocks = np.array_split(np.arange(len(y)), 5)
    agree = sum((np.sign(u[:, b].sum(1)) == np.sign(T)).astype(int) for b in blocks)
    rows = [{"expression": expr.text(t), "tree": t, "T": float(T[i]), "p": float(p[i]),
             "correlation": float(z[i] @ y / (len(y) * y.std())), "blocks": int(agree[i]),
             "size": expr.size(t)} for i, t in enumerate(trees)]
    best = -1.0
    for row in sorted(rows, key=lambda r: (r["size"], -abs(r["T"]))):
        row["pareto"] = abs(row["T"]) > best
        best = max(best, abs(row["T"]))
    rows.sort(key=lambda r: -abs(r["T"]))
    return {"dataset": digest, "runs_on_dataset": runs, "candidates_tried": tried, "candidates": rows}
