# UI spec: NUTMEG against MACE fitted per subpopulation

## Audience and job

Readers who work on annotation aggregation or label models, including the paper's authors. The page has one job: show what the paper set out to test, what this study reran, what the extension measured, and let a reader open any of the 18 synthetic datasets and check the counts behind the result. A reader should be able to leave with an exported case file that a bundled checker accepts.

## Direction

- Product: an independent study page for one paper, with a case explorer over the 18 datasets of the sealed run.
- Character: exact, even-handed, patient.
- World: an annotation coding sheet. Items run down the page and two inks mark the two methods being compared: mulberry for NUTMEG and graphite for MACE fitted per subpopulation. The accent also marks the selected dataset and the one primary action.
- Moment: the coverage strip in the case explorer, ruled and hatched like a tally on a coding sheet.
- Signature: the coverage strip. Each dataset's 500 items are drawn as one ruled bar split into the items at least one minority annotator labelled and the items none did (hatched). It appears in the case explorer and nowhere else.

## Type pairing

Gill Sans for headings and labels (fallbacks Gill Sans MT, Seravek, Trebuchet MS, sans-serif), Iowan Old Style for running text (fallbacks Palatino Linotype, Book Antiqua, Georgia, serif), Menlo for figures in tables and the chart (fallbacks ui-monospace, Consolas, monospace). Only local system fonts, so the page loads no font files. Weights 400 and 500, sentence case everywhere, tabular figures for every count. Scale in rem: 0.875, 1, 1.125, 1.375, 1.75, 2.25.

## Palette with contrast

Light: page #f3f5f2, raised surface #fbfcfa, text #1d2321, secondary text #434d49, muted text #59635f, accent (mulberry ink, NUTMEG and the selected case) #822b6b, control series (graphite) #4b5753, control borders #737d79. Dark: page #151918, surface #1c2120, text #e4e9e6, secondary #b8c1bd, muted #9aa5a0, accent #e08fca, control series #a7b3ae, control borders #7f8a85. Every text pair reaches 4.5 to 1 and every line or control pair 3 to 1; the measured ratios are in palette.json and the QA run's contrast check. Decorative rules use the text color at low opacity and carry no information.

## Spacing

A 4px grid: 4, 8, 12, 16, 24, 32, 48, 64. Space inside a group is smaller than space between groups: 8 to 12 inside a card, 24 between cards, 48 between sections. Reading measure capped at 68ch.

## Layout archetype

Coding sheet split. The first screen holds the question and what the paper showed on the left and one saved case card on the right (the extension's finding with its denominator, the control result, one example dataset and one action). Below it, ruled sections in reading order: the paper, the reproduction, the extension on items with a minority annotator, all 500 items including the ones no minority annotator labelled, the case explorer, then disclosures for methods and limits, evidence, and sources and licenses. Under 56rem everything stacks in that order.

## Signature visualisation

The coverage strip, drawn from this study's own object: in every dataset about a third of the 500 items have no minority annotator, and the two methods fill those items by different rules. The strip shows that split for the selected dataset, with the counts written beside it. The one measured chart is minority accuracy over all 500 items by divisiveness, mean of 3 datasets per level, two series: NUTMEG in mulberry with round markers and a solid line, the per-subpopulation fit in graphite with square markers and a dashed line, so color is never the only cue. It sits under the heading for all 500 items, and a table with the same values sits beside it in a disclosure.

## Control states

Case buttons: rest (surface, control border), hover (one surface step), focus (3px accent outline), pressed and selected (accent fill, white text, aria-pressed true). Selects: native, 44px tall, same border and focus ring. Play button: rest, playing (label changes to Pause), done (label changes to Play again). Export button: rest, focus, and a status line after the download. Loading: the status line with aria-busy true. Error: a sentence that says the saved results could not be loaded, plus Retry.

## Motion

One motion: a user-started walk through the 6 divisiveness levels at the selected spam rate, one step every 1.2 s, 6 steps, then it stops. It pauses on Pause and when the tab is hidden. Under reduced motion the Play button is hidden and the explorer stays static; every level can still be picked by hand. No entrance animations, no hover scale; transitions only on background and border color, 120 ms ease-out.

## Copy tone

Plain and specific. Every number carries its denominator or its interval, every claim sits under a heading that names its own setting, and the items no minority annotator labelled are described as a difference between the released code and the method the paper describes, in this setup.

## References used

- Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), its signs list: one accent per chart with the other series in a neutral step, sentence case labels, tabular figures, no glows or gradients, one strong moment and quiet chrome.
- WCAG 2.2 success criteria 1.4.3 and 1.4.11: the 4.5 to 1 and 3 to 1 targets in palette.json, and markers plus line styles so the chart does not rely on color alone.
- The paper's Figure 4 (Experiment 1): divisiveness on the horizontal axis and minority accuracy on the vertical axis, so a reader can hold this chart against the paper's.
- Section 3 of the paper, on imputing labels for subpopulations that did not annotate an item: the wording of the section on all 500 items.
