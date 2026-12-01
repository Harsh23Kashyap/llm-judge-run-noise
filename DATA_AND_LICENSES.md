# Data and licenses

## Data used

| Source | What was used | License | Redistributed here |
|---|---|---|---|
| MetricEval (https://github.com/isle-dev/MetricEval, commit 7d3cb2e7554954b126dd9934940f96beda5d6412) | supplementary_materials/data/MetricEval_SummEval.csv: 1,700 rows, 17 systems x 100 articles, two runs of every metric; the notebook definitions read for the validator | none found (no license file) | no |
| SummEval (https://github.com/Yale-LILY/SummEval) | upstream source of the expert ratings and system summaries inside the MetricEval file | MIT | no |
| G-Eval (https://github.com/nlpyang/geval) | the LLM metric whose released scores are analysed; whether the MetricEval scores came from this repository is not known | MIT | no |

The CSV must hash to sha256 097638eb0bf5cc4184f95b35d26d22c0c7bffc46cdaab110d3a07733fb1a64ed. environment/README.md has the clone and checkout commands. It goes in private/src/MetricEval, which is never published.

## What is published

- Computed statistics: variance components, shares, intervals, coefficients and readings in results/, and the claim values the site shows in website/dist/data.json. The CSV itself and the MetricEval clone are not in any public file.
- results/split.json lists which article ids are development and which are held out.
- Raw run records that contain local file paths are withheld from the public copy by the release step and listed in deployment/WITHHELD_FROM_PUBLIC.txt when that step runs.

## Code and fonts

- Code written for this study: MIT (LICENSE).
- The estimators in src/reliability.py and validate/validate_extension.py were written from the paper's equations and its notebook's definitions. No MetricEval code is copied.
- Libre Franklin: SIL Open Font License 1.1, license text in website/public/fonts/OFL-LICENSE.
- Tools installed for building and testing, not redistributed: THIRD_PARTY_NOTICES.md.
