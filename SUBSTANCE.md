# Substance

## What an expert learns

In Experiment 1's synthetic design, MACE fitted separately on each subpopulation ties NUTMEG on items with a minority annotator (mean difference -0.0029, 95% interval -0.0049 to -0.0009, 18 datasets), so the gain over single-label methods there comes from the subpopulation labels, and NUTMEG's lead over all items at divisiveness 0.6 or more comes from the items without a minority annotator, where the released code gives every item one constant label instead of the imputation Section 3 describes.

## Strongest objection

The tie is close to built in: the data come from NUTMEG's own generative story with two groups, equal spam rates and within-group variability 0, where the likelihood factorizes by subpopulation, so an equally informed per-subpopulation fit should match it. The test says nothing about real data such as POPQUORN, about correlated or cross-group annotator behaviour where joint fitting could help, or about the method with a corrected presence test. The directional lean toward the per-subpopulation fit (20 of 22 discordant items) is under the registered 30-item floor and cannot be read as a win.

## Auditor verdict

Accept. The extension asks a question the paper leaves open (does NUTMEG need to model the subpopulations jointly), answers it with a test registered before the run that met its precision floor (half-width 0.0020 against 0.01 over 18 datasets), and the result survived a validator that imports no producer code (25 of 25 checks, 10 of 10 planted corruptions rejected) and a clean rerun (0 differences over 740 dataset fields and 85 analysis fields). The finding on items without a minority annotator rests on a code path this audit re-read at the pinned commit (nutmeg.py line 507), and it changes how the paper's lead over all items at divisiveness 0.6 or more should be read. The objection above is real and is stated beside the result; it limits the scope to this synthetic design, it does not make the package thin. Not checked by the auditor: a rerun on a second machine (unrun), and anything about real annotation data.
