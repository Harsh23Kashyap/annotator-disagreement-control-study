# Exposure ledger

Every dataset, seed and output seen before the seal. The evaluation seed (1) is not used in any entry below.

| Date | What was seen | Seeds | Cells (spam, divisiveness) | Purpose | Where |
|---|---|---|---|---|---|
| 2026-12-02 | Released figure data: all 396 rows of exp1_comparison.csv | none (authors' unseeded draws) | all 66 | Reading and fidelity targets | private/code/NUTMEG/results/figure_data/exp1_comparison.csv |
| 2026-12-02 | Timing preflight: timings and all scores, 1 restart | 9000 | (0.25, 0.5) | Time one fit of each method | results/dev/timing/ |
| 2026-12-02 | Development-slice baseline: all scores, 10 restarts, plus a 1-restart refit of NUTMEG | 9001 | (0, 0), (0, 0.5), (0, 1), (0.25, 0), (0.25, 0.5), (0.25, 1) | Baseline fidelity and the discriminating-power check | results/dev/baseline/ |
| 2026-12-02 | Unit test: one generated dataset checked for shape and determinism, no model fits | 123 | (0.1, 0.5) | tests/test_pipeline.py | not stored |
| 2026-12-02 | Analysis of the development slice (primary difference, mechanism check, ordering) | 9001 | the six above | Discriminating-power check | results/dev/baseline/analysis.json |
| 2026-12-02 | Plumbing smoke tests of the runner, 2 iterations, scores not used | 9001 | (0.25, 0.5) | Check package-relative paths in receipts (first attempt kept privately, it still printed an absolute path) | results/dev/smoke-relative-paths-2/ |
