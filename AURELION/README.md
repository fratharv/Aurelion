# AURELION, up to Stage 3

Requires macOS 26+, Xcode 26+, Python 3.10+.

1. `cd PythonEngine && bash run.sh` (installs NumPy, pandas, scikit-learn). Keep it open.
2. Open `AURELION.xcodeproj`, press Cmd+R.
3. INVENTOR > Generate. Then explore the tables and Market Lab.

`PythonEngine/inventor/` holds your INVENTOR code (lightly edited so the app can call it directly). `PythonEngine/pipeline.py` runs them for the app.
SIMULATOR: after generating, pick a candidate and a market, then press Simulate. Restart the engine after updating.
Tests: `cd PythonEngine && .venv/bin/python -m pytest -q`
CSV output of each run: `~/Library/Application Support/AURELION/runs/`
