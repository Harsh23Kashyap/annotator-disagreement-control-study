# Feasibility

Checked 2026-12-02 on an Apple M4 Pro laptop (14 cores, macOS 26.7.3).

## Tools

| Tool | Version | Source |
|---|---|---|
| uv | 0.11.31 | Homebrew |
| CPython | 3.13.14 | uv-managed interpreter |
| numpy | 2.3.5 | PyPI wheel |
| pandas | 2.3.3 | PyPI wheel |
| scipy | 1.16.3 | PyPI wheel |
| scikit-learn | 1.7.2 | PyPI wheel (used by the upstream generator's shuffle) |
| attrs | 26.1.0 | PyPI wheel |
| tqdm | 4.67.1 | PyPI wheel |
| pytest | 9.2.0 | PyPI wheel |

pandas is held at 2.3.3 rather than 3.x because the upstream generator calls the private DataFrame._append and the upstream code was written against pandas 2.

## Install commands used

```
cd environment
uv lock --python 3.13
UV_PROJECT_ENVIRONMENT=$PWD/.venv uv sync --python 3.13 --frozen
```

Lockfile: environment/uv.lock (19 packages, sha256 93445e27549c208dbe45081791a79da4d751ba59cdcc1dcc1152ab800524734f), from environment/pyproject.toml (sha256 3316ef8bae66b474095987666e3feedb8c4eb93ab89a6a7093eb8e4bccb75f45).

## Pinned inputs

Repository https://github.com/jonathanivey/NUTMEG at commit 42613c037ade637c822f91d9ffea4b60bac9af6d, shallow clone in private/code/NUTMEG (MIT, copyright 2025 Jonathan Ivey). Files used, unmodified:

| File | sha256 |
|---|---|
| synthetic_data_generator.py | de998e9eafac931ff37f0b0e4c9afbf98ef31e9493b490e95aa6362c9a1e8f8f |
| NUTMEG/nutmeg.py | 2c54718da168d5e995363abb88463904aa53e10e1cf42855936d0ce67461a7bc |
| NUTMEG/mace.py | 75ad30e2c2504adda64be2ac22fda80bf9d463c56221957aca14faf7cba9f317 |
| NUTMEG/base.py | 992e4bc22b58107d319ca8a273c87ee46895c56d0bd6b45e59acb0039e6d5588 |
| LICENSE | 29d7e8aa6421dba3dd43985c3cd8ea8ac663d930394c6ea0bb84110e38adb8e0 |
| results/figure_data/exp1_comparison.csv | 36f474cf9f56aa21e676684accdbda728743268e16a1b552160bbbc37b867cf8 |

NUTMEG/mace.py carries a Crowd-Kit usage example in its docstring, so it looks adapted from Crowd-Kit, which is Apache License 2.0 (LICENSE file at https://raw.githubusercontent.com/Toloka/crowd-kit/main/LICENSE, read 2026-12-02). The file is used in place under private/ and is not copied into public files.

No dataset is downloaded: every dataset is generated locally from a seed. Nothing goes into the shared cache.

## Preflight

- Timing, one dataset (spam 0.25, divisiveness 0.5, development seed 9000, 1 restart, 1000 iterations), run through prt heavy: generation 5.3 s, MACE 5.8 s, NUTMEG 8.9 s, MACE per subpopulation 11.2 s, about 31 s of CPU per dataset (actual local execution, results/dev/timing/). The wall time was 1 min 43 s because the job waited for the shared heavy-job lock.
- Projection for the authors' 10 restarts: about 10 times the fit times, about 4.5 CPU minutes per dataset (estimate, not timed at this stage; the development baseline times it).
- The cy-nutmeg Cython build is not used: no license in its PyPI metadata and a wheel for CPython 3.13 on macOS 15 arm64 only.
- Disk: the environment is the only sizeable addition; the package stays far below 3 GB.
