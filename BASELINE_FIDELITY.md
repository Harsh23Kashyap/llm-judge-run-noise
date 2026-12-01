# Baseline fidelity: Metric Stability and Metric Consistency (Section 4.1.1, Figures 2, 3 and 5)

Reported, Ours and Tolerance were written on 2026-12-01 before the baseline script was run. Verdict is appended after the run.

## Reported

Values come from the EMNLP 2023 PDF. Only the METEOR numbers are printed in the text; every other value is a reading of a plotted point (about .005 reading error) taken during the full read and recorded in private/notes/reading-notes.md.

- Text, Section 4.1.1: METEOR consistency .966; standard deviation of the METEOR system means .38; standard error of measurement .38 x sqrt(1 - .966), about .07.
- Figure 2, consistency, read from plot: ROUGE-1 .958, ROUGE-2 .937, ROUGE-3 .910, ROUGE-4 .884, SUPERT .991, BLANC .984, CIDEr .934, BLEURT .934.
- Figure 2, stability, read from plot: G-EVAL-3.5-AVG about .991, G-EVAL-4-AVG about .998.
- Figure 5, stability, read from plot: G-EVAL-3.5-CON about .88, the only stability below .90 among all expert and metric scores.
- Figure 3, read from plot: G-EVAL-3.5-CON consistency near .38 at 10 articles (unnormalized second-run scores).
- Text, Section 4.1.1: most metrics achieved high stability; G-Eval showed more measurement error in stability than the other metrics, GPT-4 more stable than GPT-3.5; in the ROUGE family a longer n-gram makes the metric less consistent.

## Ours

- Same data file (private/src/MetricEval/supplementary_materials/data/MetricEval_SummEval.csv, sha256 097638eb0bf5cc4184f95b35d26d22c0c7bffc46cdaab110d3a07733fb1a64ed) and the notebook's column map: run 1 and run 2 columns as listed in MetricEval_CaseStudy.Rmd, 35 automatic metric columns and 8 G-Eval columns.
- Development slice only: 30 of the 100 articles, drawn with numpy default_rng(20261201) from the sorted article ids, all 17 systems, 510 summaries. The paper used all 100 articles. The other 70 articles are the evaluation cohort and are not read before the seal.
- Normalization: the paper's transform (inverse normal of the empirical CDF, proportion clamped to .001 + .998p, then standardized with the sample standard deviation) applied per column and per run over the 510 development rows, not over all 1,700 rows.
- Consistency: coefficient alpha with systems as examinees and articles as items on the normalized second-run scores, as in the notebook. Alpha at 30 articles is lower than at 100 by construction, so each value is projected to 100 articles with the Spearman-Brown formula, k = 100/30.
- Stability: Pearson correlation of the 17 system means between run 1 and run 2, each run normalized separately, as in the notebook, on 30 articles. No projection is applied, because the projection depends on the variance components this study is about.
- Figure 3: alpha on unnormalized second-run G-Eval scores, 200 draws per size with a fixed seed (the notebook has none), sizes 10, 20 and 30 only.
- G-EVAL-3.5-AVG and G-EVAL-4-AVG: the notebook has no code for them. Ours takes the per-summary mean of the four raw dimension scores for each run and then normalizes it like any other column. This is a guess.
- Python 3.13.14 with numpy 2.5.5 and scipy 1.18.1, reimplemented from the paper's equations; the unlicensed notebook code was read but not run or copied.

## Tolerance

Stated before running. Uncertainty from using 30 articles is estimated by a leave-one-article-out jackknife on the development slice.

- T1, consistency: for each of the 9 metrics with a reported value (METEOR and the 8 Figure 2 readings), the reported value lies within the projected 100-article alpha plus or minus (1.96 jackknife standard errors + .005). Passes if at least 8 of the 9 do.
- T2, ROUGE order: projected consistency ROUGE-1 > ROUGE-2 > ROUGE-3 > ROUGE-4.
- T3, stability of non-LLM metrics: the median stability of the 35 automatic metric columns is at least .99, and none is below .90.
- T4, stability of LLM metrics: the lowest stability among all 43 metric columns belongs to a G-EVAL-3.5 column, and G-EVAL-4-AVG stability is at least G-EVAL-3.5-AVG stability.
- T5, Figure 3: G-EVAL-3.5-CON mean alpha over the 10-article draws within .38 plus or minus .10.
- T6, METEOR scale: the standard deviation of the METEOR system means within .38 plus or minus .05, and the implied 100-article standard error of measurement within .07 plus or minus .02.
- Verdict rule: within tolerance if T1 to T6 all pass. Any failure gets a written discrepancy decision (cause found, or reported as unexplained) before PROTOCOL.md is sealed. Tolerances are not changed after the run.

## Verdict

Run on 2026-12-01 after the three sections above were written: `scripts/run_baseline.py` through `scripts/receipt_run.py`, exit 0, 1.8 s. Receipt results/baseline/receipt-dev-baseline.json.gz; output results/baseline/dev-baseline.json; log results/baseline/dev-baseline.log; tolerance check results/baseline/fidelity-check.json (`scripts/check_fidelity.py`). Evidence label: actual local execution, development slice only.

- T1 passes, 8 of 9. Projected 100-article consistency against the reported value: METEOR .963 against .966; ROUGE-1 .955 against .958; ROUGE-2 .944 against .937; ROUGE-3 .930 against .910; ROUGE-4 .895 against .884; SUPERT .991 against .991; BLANC .984 against .984; BLEURT .922 against .934. CIDEr misses: .966 against .934, a gap of .032 where the allowed half-width was .025. No cause was found; the CIDEr scores come straight from the data file, so the gap is article sampling, a plot misreading, or a difference not visible from here. It is reported as unexplained.
- T2 passes: ROUGE-1 .955 > ROUGE-2 .944 > ROUGE-3 .930 > ROUGE-4 .895.
- T3 passes: median stability of the 35 automatic columns 1.000, lowest .995 (BLANC). On the 30 development articles, 31 of the 35 automatic columns have identical raw scores in both runs; BLANC and the three BertScore columns differ, and BertScore differs only below rank resolution (its normalized runs are identical).
- T4 passes: the lowest stability of the 43 columns is G-EVAL-3.5-CON, .772 at 30 articles; G-EVAL-4-AVG .990 against G-EVAL-3.5-AVG .963. The paper's plotted AVG values (about .991 and .998) are higher, but our AVG construction is a guess and 30 articles is not 100.
- T5 passes: mean alpha of G-EVAL-3.5-CON over 10-article draws .324 against about .38.
- T6 passes: standard deviation of METEOR system means .388 against .38; implied 100-article standard error of measurement .075 against .07.

Verdict: within tolerance under the stated rule. The baseline reproduces the paper's stability and consistency pattern on 30 development articles, with one unexplained single-metric gap (CIDEr).
