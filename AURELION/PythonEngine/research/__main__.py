import argparse, json, time
from pathlib import Path
from . import market, search

a = argparse.ArgumentParser(prog="python -m research")
a.add_argument("market", choices=market.KINDS)
for name, default in [("rows", 5000), ("seed", 42), ("search-seed", 42), ("candidates", 2000)]:
    a.add_argument("--" + name, type=int, default=default)
a.add_argument("--strength", type=float, default=0.10)
o = a.parse_args()
out = Path("research_runs"); out.mkdir(exist_ok=True)
start = time.time()
trees, rejected = search.generate(o.candidates, o.search_seed)
result = search.score(market.generate(o.market, o.rows, o.seed, o.strength), trees, out / "ledger.db")
print(f"{'T':>7}{'p':>7}{'corr':>8}{'blocks':>7}{'size':>5}  expression")
for r in result["candidates"][:10]:
    print(f"{r['T']:7.2f}{r['p']:7.3f}{r['correlation']:8.3f}{r['blocks']:5}/5{r['size']:5}  {r['expression']}")
found = sum(r["p"] <= 0.05 for r in result["candidates"])
print(f"\n{found} beat chance. Runs on this data: {result['runs_on_dataset']}, "
      f"tried: {result['candidates_tried']}. {time.time()-start:.1f} s")
path = out / f"{o.market}_{int(start)}.json"
path.write_text(json.dumps({"settings": vars(o), "rejected": rejected, **result}))
print("Saved", path)
