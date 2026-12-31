# Run-to-run noise in G-Eval scores: a reanalysis of MetricEval (EMNLP 2023)

[Study website](https://harsh23kashyap.github.io/llm-judge-run-noise/)

An independent reanalysis of the released metric scores behind "Evaluating Evaluation Metrics: A Framework for Analyzing NLG Evaluation Metrics using Measurement Theory" (Xiao, Zhang, Lai and Liao, EMNLP 2023). It reproduces part of the paper's reliability analysis, tests one extension under a sealed protocol, and includes a static site with a judge bench.

## Question

Coefficient alpha counts article-level error against an LLM judge, meaning system rankings that change when the test articles change. How much of that error is run-to-run noise, which averaging runs removes, rather than system-by-article disagreement, which only more articles fix?

## Finding

- Primary (clean rerun): for G-Eval with GPT-3.5 on consistency (G-EVAL-3.5-CON), the run-noise share phi is .840, exact 95% interval .784 to .898, from 17 systems x 70 held-out articles x 2 runs (2,380 scores). The rule sealed before any held-out score was read: supported if the lower bound is above .6. Supported.
- Control: GPT-4 scored the same summaries on the same articles. The paper does not say whether its prompts and decoding settings matched those of the GPT-3.5 runs. Its consistency share is .244 (.220 to .270), so that reading is contradicted. The difference is .596 (article bootstrap 95% interval .526 to .666).
- Pipeline controls, all passed: 31 of 31 columns with identical raw runs gave a zero residual; injected noise with a true share of .5 came back as .506 (99.9% interval .435 to .585); an injected system-specific shift with a true pi(100) of .9 came back as .911 (.754 to .981).
- For this column, averaging the two runs raises alpha from .870 and .874 to .920 on the same 70 articles. For GPT-4, more articles stay the fix the paper names.

FINDINGS.md has the full results, CLAIMS.md and claims.json the 23 claims with their evidence.

## What was reproduced, extended and built

- Reproduced (actual local execution, 30 development articles): the paper's stability and consistency pattern from its released scores. 8 of 9 consistency values fell inside their bands; CIDEr gave .966 against the paper's .934. Checks T2 to T6 passed. BASELINE_FIDELITY.md.
- Extended (locally frozen protocol, then clean rerun): a crossed random-effects G-study per metric column, the run-noise share phi with an exact interval, an article bootstrap, a raw-score check and D-study article counts. PROTOCOL.md was sealed at 2026-12-01T13:00:51+0530. The first planned endpoint, the system-by-run share pi(100), failed its power check at 17 systems before the seal and became a secondary measure without a reading.
- Checked: a separately implemented local validation (validate/) passed 24 of 24 checks and rejected 8 of 8 planted corruptions. The clean rerun from uv.lock produced a byte-identical results file.
- Built: website/, a static site. Its judge bench shows the 8 G-Eval columns. Pick one, compare it with another, step through a 4-step walk-through, or export the comparison as JSON, which website/tools/check_export.py checks against the site data.

## Install and run

Needs uv (it provides Python 3.13), git, and Node.js with npm. Every command runs from this folder.

```
cd environment && uv sync --frozen --python 3.13 && cd ..
git clone https://github.com/isle-dev/MetricEval private/src/MetricEval
git -C private/src/MetricEval checkout 7d3cb2e7554954b126dd9934940f96beda5d6412
shasum -a 256 private/src/MetricEval/supplementary_materials/data/MetricEval_SummEval.csv
```

The hash must be 097638eb0bf5cc4184f95b35d26d22c0c7bffc46cdaab110d3a07733fb1a64ed. MetricEval has no license, so its data is not included here.

- Tests: `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests/test_reliability.py`. The guard tests in tests/test_runner_guards.py import the seal check from the research toolkit this study was built with, which is not in this repository.
- Validator on the saved run: `environment/.venv/bin/python -B validate/validate_extension.py --out results/extension-validation.recheck.json`. It recomputes everything from the CSV and refuses to overwrite an existing file.
- Rerun: scripts/run_extension.py is the sealed runner. It checks the seal through the same toolkit, so a rerun needs the full handoff layout. The command is in PROTOCOL.md, Unrun. FINDINGS.md reports the clean rerun; its raw record holds local file paths, so it is kept out of this copy.
- Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` to serve it on 127.0.0.1.

## Evidence labels

Each of the 23 claims in claims.json carries one label: clean rerun for 15 (the run-1 numbers, with a byte-identical rerun), locally frozen for 2 (values fixed in the sealed protocol), actual local execution for 2 (the baseline), and one each of separately implemented local validation (the validator), released-output replay (what the released runs can and cannot say), authored diagnostic (the novelty search) and unrun (the factor analysis and new G-Eval runs). The site was locally QA checked: 41 of 41 checks passed. It is not deployed.

## Limits

- The two runs are the paper's released scores. When they were made, with which model snapshot and with which decoding settings is not stated, so the share describes these two runs only.
- With one score per system, article and run, the residual also holds any system-by-article-by-run interaction. A judge change between runs that moved particular summaries would count as noise. pi(100) for this column is .349 with an interval from 0 to .758, so a system-specific shift is not ruled out.
- 34 of 45 columns have identical runs after normalization, so their phi is 0 by construction.
- System-level quantities rest on 17 systems, the same ones as in the development slice.
- Unrun: the ordinal confirmatory factor analysis behind the paper's validity results (needs R with lavaan), and a third G-Eval run with a known snapshot (needs paid API calls). No script exists for either.

## Licenses and credits

- Code and text written for this study: MIT (LICENSE).
- Data: MetricEval (no license, not redistributed), SummEval (MIT) and G-Eval (MIT). DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md list everything used.
- Font: Libre Franklin, SIL Open Font License 1.1.
- The method and the case study are from the paper above. This repository reimplements its estimators from the paper's equations.

Built by Harsh Kashyap.

An independent study of "Evaluating Evaluation Metrics: A Framework for Analyzing NLG Evaluation Metrics using Measurement Theory" (Xiao, Zhang, Lai and Liao, EMNLP 2023); not affiliated with or endorsed by its authors.
