# tests

test_pipeline.py: 14 pytest tests of the runner, the analysis and exp1.py. Run from the package root with `environment/.venv/bin/python -m pytest tests -q` (about 11 s here). The tests load scripts/run_cohort.py and scripts/analyze.py, so they need the research toolkit at ../../toolkit. Sealed in results/freeze.json.
