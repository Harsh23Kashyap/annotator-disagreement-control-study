# Third-party notices

## NUTMEG paper

Jonathan Ivey, Susan Gauch and David Jurgens, NUTMEG: Separating Signal From Noise in Annotator Disagreement, arXiv 2507.18890v1, licensed CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). The website and the written findings summarize the paper in our own words; no text or figure from it is copied.

## NUTMEG code

https://github.com/jonathanivey/NUTMEG at commit 42613c037ade637c822f91d9ffea4b60bac9af6d, MIT License, Copyright (c) 2025 Jonathan Ivey. The experiments ran this code unmodified from a local clone kept in private/. None of its files are copied into the website. NUTMEG/mace.py in that repository carries a Crowd-Kit usage example in its docstring and looks adapted from Crowd-Kit (Toloka, Apache License 2.0); it is used in place in the private clone and not redistributed.

## Unslop

Unslop by Damir Sokolovsky (https://heydamir.design/unslop, https://x.com/heydamir), commit 620163e, licensed CC BY 4.0. Its signs list was used to review the website's design (website/UNSLOP_REVIEW.md). No Unslop files are copied into this package.

## Website build tools

Vite (MIT) and TypeScript (Apache-2.0) are used at build time from website/package.json. The built JavaScript includes Vite's module-preload helper (MIT, part of Vite); everything else in website/dist is this study's own code and data.

## Python packages

Installed from environment/uv.lock, not redistributed: numpy 2.3.5, pandas 2.3.3, scipy 1.16.3 and scikit-learn 1.7.2 (BSD), attrs 26.1.0 and pytest 9.2.0 (MIT), tqdm 4.67.1 (MPL-2.0 AND MIT). Licenses as given in each package's metadata.
