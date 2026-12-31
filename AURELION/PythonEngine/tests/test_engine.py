import sqlite3

from fastapi.testclient import TestClient

from main import create_app


def open_client(path):
    client = TestClient(create_app(path), base_url="http://127.0.0.1")
    client.headers["x-aurelion-token"] = (path.parent / "token").read_text()
    return client


def test_empty_archive_reports_zeros(tmp_path):
    client = open_client(tmp_path / "a.db")
    assert client.get("/health").json()["status"] == "ok"
    body = client.get("/overview").json()
    assert body["totals"] == {"experiments": 0, "candidates": 0, "validated": 0}
    assert body["latest_experiment"] is None
    assert body["best_candidate"] is None


def test_only_passed_candidates_can_be_best_and_data_persists(tmp_path):
    path = tmp_path / "a.db"
    create_app(path)
    with sqlite3.connect(path) as db:  # test fixtures only, never in the real archive
        db.execute("INSERT INTO runs(id,created_at,seed,state) VALUES ('e1','2026-01-01',1,'completed')")
        db.execute("INSERT INTO candidates(id,run_id,expression,fitness,sharpe,verdict) VALUES ('c1','e1','a',9.0,3.0,'REJECTED')")
        db.execute("INSERT INTO candidates(id,run_id,expression,fitness,sharpe,verdict) VALUES ('c2','e1','b',1.0,0.5,'PASS')")
    body = open_client(path).get("/overview").json()
    assert body["totals"] == {"experiments": 1, "candidates": 2, "validated": 1}
    assert body["best_candidate"]["id"] == "c2"
