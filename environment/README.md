# Environment setup on a fresh machine

Needs uv (0.11 or later) and network access for the first install. No GPU, no Docker, no credentials.

1. Clone the authors' code at the pinned commit into the package's private folder:

   ```
   git clone https://github.com/jonathanivey/NUTMEG private/code/NUTMEG
   git -C private/code/NUTMEG checkout 42613c037ade637c822f91d9ffea4b60bac9af6d
   ```

   Check the four files listed in FEASIBILITY.md against their sha256 values (`shasum -a 256 <file>`).

2. Build the Python environment from the lockfile:

   ```
   cd environment
   UV_PROJECT_ENVIRONMENT=$PWD/.venv uv sync --python 3.13 --frozen
   ```

3. Run the tests from the package root:

   ```
   environment/.venv/bin/python -m pytest tests -q
   ```

4. Development slice (before the seal) and the sealed run, each from the package root through the toolkit's heavy-job lock:

   ```
   environment/.venv/bin/python scripts/run_cohort.py --stage dev --cells 0:0,0:0.5 --seeds 9001 --restarts 10 --restart-check --out results/dev/<new-name>
   environment/.venv/bin/python scripts/run_cohort.py --stage extension
   environment/.venv/bin/python scripts/analyze.py results/extension
   ```

The extension runner refuses to start if results/freeze.json is missing or any sealed file changed, and refuses to write into an existing results/extension/.
