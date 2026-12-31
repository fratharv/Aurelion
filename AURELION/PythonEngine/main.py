"""AURELION local research engine (HTTP API)."""
import json
import secrets
from pathlib import Path
from typing import Literal, Optional

import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

import config
import pipeline
import simulator
from jobs import Jobs
from storage import Storage


class RunRequest(BaseModel):
    days: int = Field(100, ge=40, le=5000)
    data_seed: int = Field(42, ge=0, le=2**32 - 1)
    candidate_seed: int = Field(42, ge=0, le=2**32 - 1)
    search: str = Field("standard", pattern="^(standard|full)$")


class SimulateRequest(BaseModel):
    candidate: str
    market: str = "random"
    rows: int = Field(1000, ge=500, le=20000)
    seed: int = Field(7, ge=0, le=2**32 - 2)
    cost: float = Field(0.001, ge=0, le=0.05)


def create_app(db_path: Optional[Path] = None) -> FastAPI:
    app = FastAPI(title="AURELION Engine", version=config.VERSION)
    db_file = db_path or config.database_path()
    storage = Storage(db_file)
    latest = db_file.parent / "latest_run.json"

    token_file = db_file.parent / "token"
    token = secrets.token_hex(32)
    token_file.touch(mode=0o600)
    token_file.chmod(0o600)
    token_file.write_text(token)
    jobs = Jobs(storage, lambda s: pipeline.run(
        db_file.parent / "runs", s["days"], s["data_seed"], s["candidate_seed"], s["search"]), latest)

    def last_run():
        return json.loads(latest.read_text()) if latest.exists() else None

    @app.get("/health")
    def health():
        return {"status": "ok", "version": config.VERSION}

    @app.get("/overview")
    def overview():
        run = last_run()
        environment = config.DEFAULT_ENVIRONMENT if run is None else {
            "name": "Synthetic daily market", "observations": run["days"], "seed": run["data_seed"]}
        return {
            "version": config.VERSION,
            "environment": environment,
            "modules": config.MODULES,
            **storage.summary(),
        }

    @app.middleware("http")
    async def guard(request: Request, call_next):
        if request.url.hostname not in ("127.0.0.1", "localhost"):
            return JSONResponse({"detail": "Host not allowed"}, 400)
        sent = request.headers.get("x-aurelion-token", "")
        if not secrets.compare_digest(sent.encode(), token.encode()):
            return JSONResponse({"detail": "Missing or wrong engine token"}, 401)
        return await call_next(request)

    @app.post("/runs")
    def start(r: RunRequest):
        return {"id": jobs.submit(r.model_dump())}

    @app.get("/runs/{run_id}")
    def state(run_id: str):
        run = storage.get_run(run_id)
        if not run:
            raise HTTPException(404, "Unknown run")
        return run

    @app.post("/runs/{run_id}/{action}")
    def control(run_id: str, action: Literal["pause", "resume", "cancel"]):
        if not jobs.control(run_id, action):
            raise HTTPException(409, "Run is not active")
        return storage.get_run(run_id)

    @app.get("/inventor/latest")
    def latest_run():
        return {"run": last_run()}

    @app.post("/simulate")
    def simulate(r: SimulateRequest):
        run = last_run()
        if run is None:
            raise HTTPException(409, "Run INVENTOR first.")
        try:
            return simulator.simulate(run, r.candidate, r.market, r.rows, r.seed, r.cost)
        except ValueError as error:
            raise HTTPException(422, str(error))

    return app


if __name__ == "__main__":
    uvicorn.run(create_app(), host=config.HOST, port=config.PORT)
