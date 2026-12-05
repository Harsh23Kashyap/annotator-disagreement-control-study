# scripts

- run_cohort.py: runs src/exp1.py once per dataset with a receipt per run. `--stage dev` is for development seeds; `--stage extension` runs the sealed 18-dataset cohort once and refuses if the seal changed or results/extension/ exists.
- analyze.py: reads a run folder and writes analysis.json (primary endpoint, mechanism check, paper ordering, secondary measures).

Both are sealed in results/freeze.json and import receipt and seal helpers from the research toolkit at ../../toolkit, which is not part of the public release.
