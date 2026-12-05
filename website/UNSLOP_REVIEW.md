# Unslop review

Method: the signs list in Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), applied to the built site. Screens looked at as images: 3 views from the passing QA run (desktop first screen, tablet at 200% text, phone at 250% text). The case explorer and the chart were checked in code and through the QA steps, overflow checks and narrow-column checks, not by eye in this pass.

## Audit and fixes

| Sign | Where | Fix |
|---|---|---|
| Colored border used as decoration | First-screen card had a 4px mulberry left border; the selected case had a 4px mulberry top border | Removed both. The card keeps a hairline and a small neutral shadow; the selected case is marked by its label and the pressed grid button |
| Accent spread over chrome | Claim ids in the evidence list were mulberry | Claim ids now use the muted text color, so the accent stays on NUTMEG, the selected dataset and the one primary action |
| Hairlines heavier than needed | Section rules at 14% (light) and 16% (dark) opacity | 10% and 12% |
| Uneven rhythm under a heading | The plain section heading "The paper: what NUTMEG sets out to do" sat on its first paragraph with no gap | 16px below section headings, matching the disclosures |
| Disclosure marker off the line | The chevron sat at the vertical middle of headings that wrap to 3 to 5 lines at 250% text | Aligned to the first line |
| Word breaks where none are needed | Hyphenation broke words such as "accuracy" and "reliable" at desktop widths | Hyphenation kept only under 40rem, where it helps 250% text |

## Signs checked and not present

- No hue gradients, gradient text, glows, blobs or glass. The only pattern is the hatch on the coverage strip, one neutral.
- No emoji, no icon set; the disclosure marker is drawn in CSS.
- Weights 400 and 500 only, sentence case everywhere, no tracked uppercase labels, no italic, tabular figures for counts.
- One primary action on the first screen, no badges, no greeting, no exclamation marks, no trailing periods on buttons or headings.
- One chart with one accent: NUTMEG in mulberry with round markers and a solid line, the per-subpopulation fit in graphite with square markers and a dashed line.
- Motion only on request: the divisiveness walk is user-started, 6 steps, pauses on hidden tabs and is hidden under reduced motion; transitions are color and a 120 ms chevron turn.
- Template check: the headline, the coverage strip and the 3 by 6 grid of datasets come from this study and would not fit another one.

## Rerun after the fixes

QA after the fixes: 41 of 41 checks passed (qa/qa-report.json). The earlier reports are in qa/history/: the first run failed 2 checks at 250% text on a phone (page overflow from the first screen, and headings and chart labels squeezed into narrow columns), the second failed 1 (the compare select overflowed), the third passed before this review.
