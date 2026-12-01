# Protocol: run noise in LLM-judge consistency, MetricEval SummEval data

Registered 2026-12-01 for the reanalysis of Xiao, Zhang, Lai and Liao, "Evaluating Evaluation Metrics" (EMNLP 2023). Sealed with `python3 -m prt seal`; the seal record is results/freeze.json.

## Status at registration

UNRUN; locally frozen. Nothing in this file has been computed on the 70 evaluation articles. The baseline (BASELINE_FIDELITY.md) and the discriminating-power check ran on the 30 development articles only (results/exposure-ledger.md).

## Question

The paper gives two separate fixes for two reliability problems: aggregate runs for unstable LLM metrics, and use more test articles for inconsistent metrics. For G-Eval with GPT-3.5, is the article-level error that lowers consistency mostly the same run-to-run noise that lowers stability, or mostly genuine system-by-article differences?

## Hypothesis

H1: for G-EVAL-3.5-CON, run-to-run noise is the larger part of the article-level error. In a crossed systems x articles x runs design, the run-noise share phi = var_e / (var_si + var_e) is above .6, where var_si is the system-by-article variance and var_e the residual (run-to-run) variance of single scores.

Mechanism: each G-Eval score is one stochastic LLM call. Noise that is independent across calls raises both the run-to-run disagreement (stability) and the article-to-article scatter of a system's scores (consistency). Coefficient alpha counts all of that scatter as article error, so for a noisy judge part of what the paper calls inconsistency would shrink with run averaging, which the paper only prescribes for stability. If instead var_si dominates (phi below .4), the scatter reflects systems doing well on different articles, which only more articles fix, and the paper's division of fixes holds.

Development estimate, stated so the reader can weigh the confirmation: on the 30 development articles phi for G-EVAL-3.5-CON was .842 (95% interval .754 to .932). The four GPT-4 columns gave .25 to .42.

## Data

- MetricEval_SummEval.csv from https://github.com/isle-dev/MetricEval at commit 7d3cb2e7554954b126dd9934940f96beda5d6412, sha256 097638eb0bf5cc4184f95b35d26d22c0c7bffc46cdaab110d3a07733fb1a64ed, 1,700 rows, 17 systems x 100 articles, kept in private/ (no license on the combined file; expert ratings and summaries trace to SummEval, MIT).
- Columns: the run 1 and run 2 columns of 35 automatic metrics and 8 G-Eval columns as listed in the paper's notebook (src/reliability.py, METRICS), plus G-EVAL-3.5-AVG and G-EVAL-4-AVG formed as the per-summary mean of the four raw dimension scores. No expert ratings and no text columns are read.
- Public outputs contain computed statistics only, never rows.

## Evaluation cohort

- Rule fixed before any score was read: sorted article ids, numpy default_rng(20261201).choice(ids, 30, replace=False) gives the development slice; the other 70 articles are the evaluation cohort. Both lists, with the data hash, are in results/split.json, which is sealed.
- Evaluation cohort: 70 articles x 17 systems x 2 runs = 2,380 scores per metric column.
- Development slice used before the seal: the baseline, the power check and a smoke test of the runner functions, all on the 30 development articles.

## Methods

- Normalization as in the paper (Appendix A.2): per column and per run, inverse normal of the empirical CDF with the proportion clamped to .001 + .998p, then standardized; computed over the 1,190 cohort scores of that run.
- Generalizability study per column: random-effects ANOVA of the fully crossed systems x articles x runs design (src/reliability.py, gstudy), expected-mean-square estimators for the seven variance components, negative estimates kept in the record and truncated at zero where a ratio needs it.
- Primary estimator: phi = var_e / (var_si + var_e). Exact 95% interval from the pivot (MS_si / MS_e) / (1 + 2 rho) ~ F(1104, 1104), rho = var_si / var_e, under the normal random-effects model (phi_test).
- System-by-run share at 100 articles, pi(100) = var_sr / (var_sr + var_e / 100), with the F test MS_sr / MS_e on (16, 1104) degrees of freedom and the exact interval from (MS_sr / MS_e) / (1 + 70 theta) ~ F(16, 1104), theta = var_sr / var_e (sr_test).
- The paper's own coefficients on the cohort: stability (Pearson correlation of the 17 system means between runs), alpha of each run and of the two-run mean, alpha projected to 100 articles by Spearman-Brown.
- Runner: scripts/run_extension.py, invoked through scripts/receipt_run.py so the run leaves a gzip receipt. It checks the seal first, creates a new run folder and refuses an existing one, writes every output once, and logs progress to progress.jsonl.

## Control

- Strongest equally informed comparison: the same estimator on G-Eval with GPT-4, which scored the same summaries with the same four prompts, so the GPT-3.5 against GPT-4 contrast holds the outputs, articles and prompts fixed and changes only the judge. Reported per dimension as the bootstrap difference in phi.
- Non-LLM stochastic metric: BLANC, whose two runs differ on the development slice.
- Negative control: every automatic column whose raw runs are identical must give a zero residual (relative to MS_si below 1e-20). If not, the pipeline is wrong and the primary result is not interpreted.
- Positive controls on the cohort's ROUGE-1 scores: (a) independent noise with variance equal to ROUGE-1's var_si added to each run, true phi .5, must fall inside the 99.9% interval; (b) a system-specific shift added to run 2 with a true pi(100) of .9 must fall inside its 99.9% interval with F test p below .001. Seed 20261205.

## Primary endpoint

phi for G-EVAL-3.5-CON on the evaluation cohort, with its exact 95% interval. Numerical target: lower bound above .6.

Reading, fixed now: supported if the lower bound is above .6; contradicted if the upper bound is below .4; tie if the whole interval lies within .4 to .6; inconclusive otherwise. If any control fails, the reading is "not interpreted".

## Analysis plan

- Independent unit: the article for article-level components (69 article degrees of freedom per system contrast, 1,104 residual degrees of freedom); the system for system-level components (16 degrees of freedom). Scores are crossed-clustered by system and by article; the crossed ANOVA models both, and runs are the replication facet.
- Minimum detectable effect and sample size: at 17 x 70 x 2 the expected 95% interval for phi is about plus or minus .045 at phi .5 and about .06 wide at phi .3 (results/power/power-check-phi.json). P(supported) is .966 at a true phi of .70, .489 at .65 and .025 at .60; P(contradicted) is 1.000 at .30 and .025 at .40; P(tie) is .984 at .50. At the development estimate (.842) P(supported) is 1.000. The design therefore resolves the endpoint unless the true phi lies within about .05 of .4 or .6.
- Discordant-pair floor: not applicable to the primary endpoint, which is a ratio of variance components, not a paired binary outcome. The secondary run-to-run rank agreement reports discordant system pairs out of 136 without a decision attached.
- Equivalence margin for a tie: the whole 95% interval for phi within .4 to .6.
- Method details: exact F-pivot intervals as above; article bootstrap (2,000 resamples, seed 20261204) as a sensitivity check that does not rely on normality; raw-score phi as a scale check.
- Seeds: split 20261201, baseline Figure 3 draws 20261202, power simulation 20261203, bootstrap 20261204, controls 20261205.
- Inconclusive: an interval that crosses .4 or .6 without meeting a reading above; a disagreement between the exact interval and the bootstrap interval on the reading is reported beside the result, and the exact interval decides.
- Multiplicity: one primary test. The other seven G-Eval columns and BLANC get the same reading as secondary measures, labelled exploratory.

## Secondary measures

- phi with its reading for the other 7 G-Eval columns and BLANC; bootstrap differences in phi, GPT-3.5 minus GPT-4, per dimension.
- pi(100), its F test and exact interval for every G-Eval column. The pre-seal power check found this endpoint cannot be resolved at 17 systems (below), so it is reported as an estimate with an interval and no reading.
- The paper's stability and consistency for all 45 columns on the cohort, as a held-out repeat of the baseline.
- Implied stability and alpha at 70 and 100 articles from the components; the identity stability minus alpha = (var_si / n minus var_sr) / (variance of one run's system means) checked on the cohort.
- D-study: articles needed for one-run and two-run stability and alpha of .90, for each G-Eval column.
- Alpha of the two-run mean against one run's alpha on the same 70 articles.
- Kendall tau between the run 1 and run 2 system rankings, and discordant pairs out of 136.

## Costs

CPU only, no API calls, no network. Development-slice timings: baseline 1.8 s, power check 20.9 s, phi power table 3.0 s, runner functions 0.14 s plus the bootstrap. Expected sealed run: under 5 minutes, run through `prt heavy`. Disk: results under 5 MB; the Python environment is about 100 MB and is recreated from environment/uv.lock.

## Rerun tolerance

The analysis is deterministic given the sealed code, lockfile, data hash and seeds. A clean rerun on the same lockfile must reproduce every reported number to 1e-9 absolute, and the reading of every phi interval exactly. A rerun on other library versions is a different run, reported with its version list.

## Failure handling

- The runner exits before reading any score if the seal check fails or the run folder exists.
- An exception writes FAILED.json with the traceback in the run folder and keeps the progress log; the receipt keeps stdout, stderr and input hashes.
- A failed control makes the primary reading "not interpreted"; the numbers are still written.
- Any correction after the seal is an AMENDMENT-<n>.md that states what changed and why, followed by a new run folder (run-2 and so on). Earlier run folders are never edited or deleted.

## Validation scope

- Covers: the variance decomposition of these two released runs of G-Eval (GPT-3.5 and GPT-4) and of the automatic metrics on SummEval's 17 systems and 70 held-out articles, on the paper's normalized scale.
- Does not cover: other judges, prompts, benchmarks or decoding settings; runs beyond the two released; when or with which model snapshot the runs were made (the paper does not say); any validity question (factor structure, concurrent validity), which needs the expert-rating CFA.
- The phi interval relies on normal random effects; the bootstrap and the raw-score phi are the checks on that assumption. The system-level quantities rest on 17 systems and are shared with the development slice (results/exposure-ledger.md).

## Design change before the seal

The first design (IDEAS.md, chosen hypothesis) made pi(100), the system-by-run share of run error, the primary endpoint, with H1 above .5 and a tie below .2. The discriminating-power check (results/power/power-check.json) showed it cannot be resolved at 17 systems x 70 articles: the probability of showing H1 was .025 at a true share of .5, .284 at .7 and .673 at .8, and the probability of showing a tie was at most .055 for any true share, because the system-by-run term has 16 degrees of freedom. On the development slice the GPT-3.5 system-by-run F statistics were .58 to 1.13 (G-EVAL-3.5-CON .75, p .75), so the development data point away from the first H1 rather than toward it. The F test's level at the cohort size under no system-by-run effect, simulated by resampling development residuals within systems, was .053 to .073 across the 8 G-Eval columns.

The endpoint was changed to phi, an article-level ratio with 1,104 and 1,104 degrees of freedom that the design resolves (Analysis plan), and pi(100) moved to the secondary measures without a reading. The paper's orderings that the design must show held on the development slice: G-EVAL-4-AVG stability above G-EVAL-3.5-AVG, G-EVAL-3.5-CON the least stable column, and ROUGE consistency falling with n-gram length (BASELINE_FIDELITY.md, T2 and T4).

## Unrun

- The sealed extension run. Command, from the toolkit folder: `cd ~/workspace/Personal/professor-research/toolkit && python3 -m prt heavy -- ../projects/study-011/environment/.venv/bin/python ../projects/study-011/scripts/receipt_run.py results/extension/receipt-run-1.json.gz private/src/MetricEval/supplementary_materials/data/MetricEval_SummEval.csv results/split.json src/reliability.py scripts/run_extension.py -- environment/.venv/bin/python scripts/run_extension.py run-1` (recreate the environment first with `cd ../projects/study-011/environment && uv sync --frozen --python 3.13`).
- The ordinal CFA and everything that depends on it (Table 3, CFA fit, factor scores, Figures 4 and 8, Table 2's expert diagonal). Needs R with lavaan; not installed because disk space is low.
- How the paper formed G-EVAL-3.5-AVG and G-EVAL-4-AVG (no code in the notebook).
- Separate validation of the estimators against an independent implementation, and the clean rerun.
