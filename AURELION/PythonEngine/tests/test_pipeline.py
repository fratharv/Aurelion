import shutil
import subprocess
import sys
import time
from pathlib import Path

import pandas as pd
from fastapi.testclient import TestClient

import pipeline
from inventor import candidate_ranker
from main import create_app

ENGINE = Path(__file__).resolve().parent.parent


def test_matches_your_original_scripts(tmp_path):
    shutil.copytree(ENGINE / "inventor", tmp_path / "inventor")
    subprocess.run([sys.executable, "-m", "inventor.main"], cwd=tmp_path, check=True, capture_output=True)
    run = pipeline.run(tmp_path / "app")
    for name in ["market_data", "feature_data", "symbolic_results", "inventor_candidates"]:
        pd.testing.assert_frame_equal(pd.read_csv(tmp_path / "outputs" / f"{name}.csv"),
                                      pd.read_csv(Path(run["folder"]) / f"{name}.csv"))


def test_invalid_rows_are_never_pareto_optimal():
    frame = pd.DataFrame({"Validation_MSE": [1.0, None], "Complexity_Score": [5, None]})
    assert list(candidate_ranker.find_pareto_candidates(frame)["Pareto_Optimal"]) == [True, False]


def test_full_search_through_api(tmp_path):
    client = TestClient(create_app(tmp_path / "a.db"), base_url="http://127.0.0.1")
    client.headers["x-aurelion-token"] = (tmp_path / "token").read_text()
    job = client.post("/runs", json={"search": "full"}).json()["id"]
    for _ in range(600):
        if client.get(f"/runs/{job}").json()["state"] in ("completed", "failed"):
            break
        time.sleep(0.1)
    run = client.get("/inventor/latest").json()["run"]
    assert run["total"] == 198 and len(run["tables"]) == 7
    assert client.get("/inventor/latest").json()["run"]["run_id"] == run["run_id"]
    assert client.get("/overview").json()["totals"]["candidates"] == run["total"]
