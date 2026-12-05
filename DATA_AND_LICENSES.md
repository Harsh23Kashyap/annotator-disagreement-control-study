# Data and licenses

## Data

- No dataset is downloaded. Every Experiment 1 dataset is generated locally from a seed by synthetic_data_generator.py from the authors' repository (MIT): 18 datasets with seed 1 for the sealed run, seeds 9000 and 9001 for development.
- results/: the dataset records, receipts, analyses, validation and rerun records written by this study. MIT, as LICENSE.
- website/public/data.json and website/dist/: generated from claims.json and the dataset records. MIT.
- qa/: QA reports, screenshots and accessibility results of this study's site. MIT.

## This study's code and text

src/, scripts/, tests/, validate/, website/ and the Markdown files: MIT (LICENSE).

## Third-party material

| Item | License | How it is used |
|---|---|---|
| NUTMEG paper, arXiv 2507.18890v1 | CC BY 4.0 | Summarized in our own words; no text or figure copied |
| github.com/jonathanivey/NUTMEG at 42613c0 | MIT, copyright 2025 Jonathan Ivey | Cloned at the pinned commit and run unmodified; not redistributed |
| NUTMEG/mace.py in that repository | Looks adapted from Crowd-Kit (Apache License 2.0), per FEASIBILITY.md | Used in place in the clone; not redistributed |
| numpy 2.3.5, pandas 2.3.3, scipy 1.16.3, scikit-learn 1.7.2 | BSD (package metadata) | Installed from environment/uv.lock |
| attrs 26.1.0, pytest 9.2.0 | MIT (package metadata) | Installed from environment/uv.lock |
| tqdm 4.67.1 | MPL-2.0 AND MIT (package metadata) | Installed from environment/uv.lock |
| Vite, TypeScript | MIT, Apache-2.0 | Build time; the built JavaScript includes Vite's module-preload helper (MIT) |

THIRD_PARTY_NOTICES.md carries the notices.
