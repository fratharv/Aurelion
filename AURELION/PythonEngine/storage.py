"""SQLite research archive, schema 2."""
import hashlib, json, sqlite3
from contextlib import closing
from datetime import datetime, timezone
from importlib import metadata

import config

SCHEMA = """
CREATE TABLE datasets(hash TEXT PRIMARY KEY, generator TEXT, parameters TEXT, seed INTEGER, rows INTEGER, segments TEXT);
CREATE TABLE runs(id TEXT PRIMARY KEY, created_at TEXT, dataset TEXT, settings TEXT, seed INTEGER, versions TEXT,
  state TEXT, step TEXT, progress REAL, error TEXT, finished_at TEXT);
CREATE TABLE candidates(id TEXT PRIMARY KEY, run_id TEXT REFERENCES runs(id), expression TEXT, tree TEXT, hash TEXT,
  complexity REAL, fold_scores TEXT, statistic REAL, p_value REAL, fitness REAL, sharpe REAL, verdict TEXT);
CREATE TABLE null_maxima(run_id TEXT REFERENCES runs(id), draw INTEGER, value REAL);
CREATE TABLE events(run_id TEXT, at TEXT, kind TEXT, message TEXT);
"""

def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def versions():
    found = {"engine": config.VERSION}
    for name in ("numpy", "pandas", "scikit-learn", "fastapi"):
        try:
            found[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            pass
    return json.dumps(found)

class Storage:
    def __init__(self, path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as db:
            db.execute("PRAGMA journal_mode = WAL")
            if db.execute("PRAGMA user_version").fetchone()[0] < 2:
                self._migrate(db)
            with db:  # anything still active belongs to a crashed engine
                db.execute("UPDATE runs SET state='failed', error='Engine stopped during the run' "
                           "WHERE state IN ('queued','running','paused')")

    def _connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        return db

    def _migrate(self, db):
        old = db.execute("SELECT 1 FROM sqlite_master WHERE name='experiments'").fetchone()
        script = "BEGIN;"
        if old:
            with closing(sqlite3.connect(f"{self.path}.v1.bak")) as backup:
                db.backup(backup)
            script += "ALTER TABLE candidates RENAME TO old_candidates;"
        script += SCHEMA
        if old:
            script += """
            INSERT INTO runs(id,created_at,dataset,settings,seed,state) SELECT id,created_at,environment,'{}',seed,status FROM experiments;
            INSERT INTO candidates(id,run_id,expression,fitness,sharpe,verdict) SELECT * FROM old_candidates;
            DROP TABLE old_candidates; DROP TABLE experiments;"""
        db.executescript(script + "PRAGMA user_version = 2; COMMIT;")

    def execute(self, sql, args=()):
        with closing(self._connect()) as db, db:
            return [dict(r) for r in db.execute(sql, args)]

    def update(self, run_id, **fields):
        self.execute(f"UPDATE runs SET {','.join(k + '=?' for k in fields)} WHERE id=?", (*fields.values(), run_id))

    def get_run(self, run_id):
        rows = self.execute("SELECT id,state,step,progress,error FROM runs WHERE id=?", (run_id,))
        return rows[0] if rows else None

    def complete(self, run_id, result):
        """All results land in one transaction, or none do."""
        tables = {t["id"]: t for t in result["tables"]}
        market, final = tables["market"], tables["inventor"]
        digest = hashlib.sha256(json.dumps(market["rows"]).encode()).hexdigest()
        name, text = final["columns"].index("Candidate"), final["columns"].index("Expression")
        with closing(self._connect()) as db, db:
            db.execute("INSERT OR IGNORE INTO datasets VALUES (?,?,?,?,?,NULL)", (
                digest, "Synthetic daily market", json.dumps({"days": result["days"]}),
                result["data_seed"], len(market["rows"])))
            db.executemany("INSERT INTO candidates(id,run_id,expression) VALUES (?,?,?)",
                           [(f"{run_id}:{r[name]}", run_id, r[text]) for r in final["rows"]])
            db.execute("UPDATE runs SET dataset=?, state='completed', step='Done', progress=1, finished_at=? WHERE id=?",
                       (digest, now(), run_id))

    def summary(self):
        recent = self.execute(
            "SELECT id, created_at, 'Synthetic daily market' AS environment, seed, state AS status "
            "FROM runs ORDER BY created_at DESC LIMIT 5")
        best = self.execute("SELECT id,expression,fitness,sharpe FROM candidates "
                            "WHERE verdict='PASS' ORDER BY fitness DESC LIMIT 1")
        count = lambda sql: self.execute(f"SELECT COUNT(*) AS n FROM {sql}")[0]["n"]
        return {"totals": {"experiments": count("runs WHERE state='completed'"),
                           "candidates": count("candidates"),
                           "validated": count("candidates WHERE verdict='PASS'")},
                "latest_experiment": recent[0] if recent else None,
                "best_candidate": best[0] if best else None, "recent": recent}
