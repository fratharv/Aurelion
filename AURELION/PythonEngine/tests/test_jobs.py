import sqlite3, threading, time

from jobs import Jobs
from storage import Storage

def test_migration_keeps_old_runs(tmp_path):
    path = tmp_path / "a.db"
    with sqlite3.connect(path) as db:
        db.executescript("""CREATE TABLE experiments(id,created_at,environment,seed,status);
        CREATE TABLE candidates(id,experiment_id,expression,fitness,sharpe,verdict);
        INSERT INTO experiments VALUES('e','2026','x',1,'completed');
        INSERT INTO candidates VALUES('c','e','a',1,1,NULL);""")
    totals = Storage(path).summary()["totals"]
    assert (totals["experiments"], totals["candidates"]) == (1, 1)
    assert (tmp_path / "a.db.v1.bak").exists()

def test_cancel_leaves_no_results(tmp_path):
    storage, started, release = Storage(tmp_path / "a.db"), threading.Event(), threading.Event()
    def compute(settings):
        started.set(); release.wait(5)
        return {"folder": str(tmp_path / "out")}
    jobs = Jobs(storage, compute, tmp_path / "latest.json")
    run = jobs.submit({"data_seed": 1})
    assert started.wait(5) and jobs.control(run, "cancel")
    release.set(); time.sleep(0.3)
    assert storage.get_run(run)["state"] == "cancelled"
    assert storage.summary()["totals"]["candidates"] == 0
    assert not (tmp_path / "latest.json").exists()
