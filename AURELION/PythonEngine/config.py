"""Engine configuration. Everything stays on this machine."""
import os
from pathlib import Path

VERSION = "0.3.0"
HOST = "127.0.0.1"
PORT = 8765

DEFAULT_ENVIRONMENT = {"name": "Synthetic daily market", "observations": 100, "seed": 42}

MODULES = [
    {"name": "INVENTOR", "role": "Discovers hypotheses", "stage": 2, "ready": True},
    {"name": "SIMULATOR", "role": "Evaluates in markets", "stage": 3, "ready": True},
    {"name": "EVOLVER", "role": "Evolves candidates", "stage": 4, "ready": False},
    {"name": "GUARDIAN", "role": "Challenges results", "stage": 5, "ready": False},
]


def database_path() -> Path:
    override = os.environ.get("AURELION_DB")
    if override:
        return Path(override)
    return Path.home() / "Library" / "Application Support" / "AURELION" / "aurelion.db"
