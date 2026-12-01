# Findings

The data are the two released runs of every metric in MetricEval's SummEval file, from the EMNLP 2023 paper "Evaluating Evaluation Metrics: A Framework for Analyzing NLG Evaluation Metrics using Measurement Theory".

## Primary result

For G-Eval with GPT-3.5 on consistency (column G-EVAL-3.5-CON), run-to-run noise is .840 of the article-level error that coefficient alpha counts (exact 95% interval .784 to .898). The share is phi = var_e / (var_si + var_e), with var_si the system-by-article variance and var_e the residual (run-to-run) variance of single scores, from a crossed random-effects ANOVA of 17 systems x 70 held-out articles x 2 runs, 2,380 scores per column.

The protocol was sealed at 2026-12-01T13:00:51+0530, before any held-out score was read, with the rule "supported if the lower bound is above .6". The lower bound is .784, so the pre-registered hypothesis is supported. The development estimate written into the protocol was .842 (.754 to .932) on the other 30 articles.

The exact interval assumes normal random effects. Both checks on that assumption give the same reading: an article bootstrap gives .777 to .899, and phi on raw, unnormalized scores is .788 (.732 to .845).

The paper's own coefficients on the same 70 articles compare its two fixes:

- Run 1 has alpha .870 and run 2 has .874. The mean of the two runs has alpha .920, above the .908 that run 2 reaches when projected to 100 articles by Spearman-Brown.
- From the variance components, alpha of .90 needs an estimated 93 articles with one run and 55 with two runs averaged. Stability of .90 needs 142 and 50.
- The two runs order 33 of the 136 system pairs differently (Kendall tau .515).
- The column is again the least stable of the 45 columns (.852). The components project .880 at 100 articles, against about .88 read from the paper's Figure 5.

## Control

GPT-4 scored the same summaries on the same articles. The paper describes G-Eval as "a set of prompts along with generated CoT" and does not say whether the GPT-4 and GPT-3.5 runs used the same prompts or decoding settings, so the contrast holds the outputs and articles fixed, not necessarily the prompts. Its consistency share is .244 (.220 to .270). The upper bound is below .4, so the G-EVAL-4-CON reading is contradicted. The GPT-3.5 minus GPT-4 difference is .596 (article bootstrap 95% interval .526 to .666).

The pipeline controls fixed in the protocol all passed, so the primary reading is interpreted:

- Negative control: 31 of 31 automatic columns whose two raw runs are identical gave a zero residual.
- Injected noise on ROUGE-1 with a true share of .5 was recovered as .506 (99.9% interval .435 to .585).
- An injected system-specific shift with a true pi(100) of .9 was recovered as .911 (99.9% interval .754 to .981), F test p 6.3e-19.

Exploratory secondary readings, with no multiplicity adjustment: the other three GPT-3.5 dimensions are ties, with whole intervals inside .4 to .6 (coherence .492, fluency .545, relevance .526). All four GPT-4 dimensions have upper bounds below .4 (coherence .204, consistency .244, fluency .293, relevance .301), and so does BLANC (.106), the stochastic non-LLM metric used as a control. The GPT-3.5 minus GPT-4 difference is .289 for coherence (.236 to .344), .251 for fluency (.186 to .316) and .225 for relevance (.171 to .280).

## How the numbers were checked

- Separately implemented local validation: validate/validate_extension.py was written from PROTOCOL.md and the paper's notebook without reading src/ or scripts/, and imports only numpy, scipy.special and the standard library. It passed 24 of 24 checks, rejected 8 of 8 planted corruptions and reproduced 2,250 values in the results file within 1e-9 (largest difference 1.1e-14). Its primary phi is .840467 (.783553 to .898462).
- The bootstrap and the injected controls depend on the producer's random draws. The validator compared them within Monte Carlo tolerance and re-simulated both controls with its own draws, and both controls passed again.
- Clean rerun: a fresh environment built from uv.lock with `uv sync --frozen --no-cache` reran the sealed command into results/extension/rerun-1. Its extension-results.json is byte identical to run-1, with 0 differences across 1,948 numbers and 356 exact values, and all 10 readings are equal.
- Baseline (actual local execution, 30 development articles): the paper's stability and consistency pattern reproduced within the stated tolerance, with 8 of 9 consistency values inside their bands and checks T2 to T6 passing.

## What failed

- The first planned endpoint failed its power check before the seal. pi(100), the system-by-run share of run error at 100 articles, is estimated from a term with 16 degrees of freedom at 17 systems. The probability of showing the first hypothesis was .025 at a true share of .5, .284 at .7 and .673 at .8, and the probability of showing a tie was at most .055 for any true share. It became a secondary measure without a reading, and phi became the primary endpoint (PROTOCOL.md, "Design change before the seal").
- pi(100) is still unresolved on the held-out articles. Across the 10 G-Eval columns the estimates run from 0 to .53 and all 10 intervals start at 0. For G-EVAL-3.5-CON it is .349 (0 to .758), F test p .145. None of them carries a reading. The results keep theta = var_sr / var_e untruncated, and it is negative in 3 of 11 non-degenerate columns (BLANC, G-EVAL-3.5-REL, G-EVAL-4-FLU). The share and its interval are truncated at zero, so no share, interval or reading changes.
- CIDEr missed its baseline band: .966 against the paper's .934, a gap of .032 where the allowed half-width was .025. No cause was found.
- The sealed runner did not compute one listed secondary measure, the identity stability minus alpha = (var_si / n minus var_sr) / (variance of one run's system means). The validator computed it: the identity holds to 5.6e-17 with the untruncated components, and to .003 with the observed Pearson stability and the mean of the two runs' alpha.
- The sealed runner cannot be called twice, because its last step creates results/extension-run.json in exclusive mode. In the clean rerun it exited 1 after writing its results, as predicted from the code before the rerun. The rerun results are byte identical to run-1.

## Limits

- The two runs are the paper's released scores. The paper does not say when they were made, with which model snapshot or with which decoding settings. The share describes these two runs and says nothing about other runs of GPT-3.5.
- With one score per system, article and run, the residual also holds any system-by-article-by-run interaction. A change in the judge between runs that moved particular summaries would be counted as noise. A shift shared by all systems goes into the run main effect, and a system-specific shift goes into the system-by-run component, so neither raises phi.
- 34 of 45 columns have identical runs after normalization, so their phi is 0 by construction and says nothing about noise: the 31 columns with identical raw runs, plus BertScore p, r and f1, whose raw runs differ but give the same ranks.
- System-level quantities come from 17 systems, the same systems as in the development slice (results/exposure-ledger.md).
- The design resolves the primary endpoint unless the true phi lies within about .05 of .4 or .6. The primary interval clears .6 by .184.
- The D-study never reports fewer than 2 articles. By the formula, 5 of 44 values would reach .90 with 1 article (the stability rows of BLANC, G-EVAL-4-AVG and G-EVAL-4-COH). The G-EVAL-3.5-CON values above are not affected.
- The package forms G-EVAL-3.5-AVG and G-EVAL-4-AVG as the per-summary mean of the four raw dimension scores. The paper's notebook has no code for them.
- No validity question is covered (factor structure, concurrent validity). Those need the expert-rating factor analysis, which is unrun.
- MetricEval's code and combined data file carry no license. They stay in private/, the estimators were reimplemented from the paper's equations, and only computed statistics are published.
- The paper advises aggregating runs for less stable LLM metrics and a larger test set for less consistent ones. For this judge and dimension the result adds that run averaging also raises consistency. No number or recommendation in the paper is contradicted, and LOCAL_STATUS.json records sensitive_finding false.

## Unrun

- The ordinal confirmatory factor analysis and everything that depends on it: Table 3, the CFA fit, factor scores, Figures 4 and 8, and Table 2's expert diagonal. It needs R with lavaan, which is not installed because disk space is low. No script for it was written, so there is no command to run yet.
- A third G-Eval run made now with a known model snapshot, to test whether a new run gives the same share. It needs paid API calls, and no script for it was written.
