# validate

- validate_extension.py: checks the sealed run from the raw dataset records, receipts and seal with rules taken from PROTOCOL.md, and imports no producer code. `--dry-run` prints the result without writing. The saved result is results/extension-validation.json.
- rerun_clean.py: reruns the registered cohort into results/rerun-clean/ with bytecode off. Needs the research toolkit at ../../toolkit.
- compare_rerun.py: compares results/rerun-clean with results/extension field by field and writes results/rerun.json; exits 1 on any difference.

The rerun and compare steps overwrite results/rerun-clean/ and results/rerun.json, so run them in a separate copy.
