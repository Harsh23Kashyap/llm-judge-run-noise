# Gap analysis: Xiao, Zhang, Lai, Liao, "Evaluating Evaluation Metrics" (EMNLP 2023)

Written 2026-12-01 from the full read of the paper (16 of 16 pages) and the notebook at commit 7d3cb2e. Values marked "read from plot" are readings of a figure, not numbers printed in the paper.

## Demonstrated

- Framework: classical test theory applied to NLG metrics. The 17 summarization systems are the examinees, the 100 CNN/Daily Mail articles are the items, and a metric's benchmark score is a system's mean over the items. Reliability is split into Metric Stability (Pearson correlation of the 17 system means between two scoring runs of the same outputs, Section 3.1.1) and Metric Consistency (coefficient alpha over the 100 items, Eq. 2). Validity uses an MTMM table, an ordinal confirmatory factor analysis of the expert ratings, and Kendall tau between system-level metric means and expert factor scores.
- Data: SummEval, 1,700 summaries (17 systems x 100 articles), 3 experts x 4 dimensions on a 1 to 5 scale. Every automatic metric was computed twice; G-Eval was run twice with GPT-3.5 and twice with GPT-4, 4 dimensions each.
- Results used here: most metrics are stable; G-Eval is less stable, and GPT-4 more stable than GPT-3.5 (Section 4.1.1). G-EVAL-3.5-CON is the only stability below .90 (near .88, read from plot, Figure 5). In the ROUGE family, consistency falls as n-gram length grows (Figure 2, read from plot: ROUGE-1 .958 to ROUGE-4 .884). G-EVAL-3.5-CON consistency rises from near .38 at 10 articles to near .90 at 100 (Figure 3, read from plot, unnormalized second-run scores).
- Advice drawn from these results (Section 4.1.1): "for less stable LLM-based metrics, the metric user should consider aggregating scores over multiple runs, and for less consistent metrics such as ROUGE-4, the evaluator should consider using a larger test dataset."
- Assumptions stated by the paper: stability estimates reliability only if each system's true score is the same in both runs and the error variance is equal across runs (Section 3.1.1); alpha is a lower bound on reliability; results depend on the benchmark (Limitations). The notebook adds that alpha with 17 examinees is below the 30 it recommends.

## Reproducible here

- Stability, consistency, consistency by number of articles, the expert MTMM table and Kendall tau are numpy and scipy statistics on a 1,700-row table. They can be reimplemented from the paper's equations without the unlicensed code, which stays in private/.
- Reference values: the text prints METEOR consistency .966 and a .38 standard deviation of METEOR system means. Every other stability and consistency value exists only as a plotted point, so a reproduction can be checked against plot readings with about .005 reading error.
- Not reproducible at this stage: the ordinal CFA (R lavaan), so Table 3, the CFA fit indices, the factor scores, and the concurrent-validity values of Figures 4 and 8. R is not installed, and an R install was not made because disk space on this laptop is low. The Figure 2 columns G-EVAL-3.5-AVG and G-EVAL-4-AVG have no code in the notebook, so how they were formed is not known.

## Weakness

- The paper treats instability and inconsistency as two separate problems with two separate fixes (more runs, more articles). Both are parts of one variance decomposition with systems, articles and runs as crossed facets (generalizability theory). Under that model, with A the between-system variance, B the system-by-article variance divided by the number of articles, C the system-by-run variance, and E the residual variance divided by the number of articles, all four on the scale of one run's system means: stability = (A + B)/(A + B + C + E) and alpha = (A + C)/(A + B + C + E). So stability minus alpha equals (B minus C) divided by the variance of the system means.
- Consequence: if the two runs are exchangeable replicates (C = 0), stability cannot fall below consistency in expectation, and the run-to-run error E shrinks with more articles just as it shrinks with more runs. Only a system-by-run term, a shift between runs that differs by system, makes stability fall below consistency and puts a ceiling on stability that no number of articles lifts. The paper's two plotted values for G-EVAL-3.5-CON (stability near .88 in Figure 5, consistency near .90 at 100 articles in Figure 3) sit on the side that needs C > 0, though Figure 3 used unnormalized scores and both are plot readings.
- The stability estimator assumes exchangeable runs and the paper does not test that assumption. Whether the advice "aggregate over runs" is needed, or whether more articles would do the same job, depends on C, which the paper does not estimate.
- No interval is reported for any coefficient, and 17 systems leave 16 degrees of freedom for every system-level quantity.

## Prior work

- Generalizability theory (Cronbach, Gleser, Nanda and Rajaratnam 1972; Brennan 2001) is the standard extension of classical test theory to several error facets. The paper cites classical sources (Allen and Yen 2001; Spearman 1910) but does not use it.
- Recent LLM-judge work applies it. Anand (2026, arXiv 2609.27787) treats the system as the object of measurement and shows that with one judge, generalizability is capped by a system-by-judge term regardless of item count; runs enter that model as replicates nested within cells. The Total Evaluation Error framework (arXiv 2604.11581) also treats replications as within-cell noise. Liu (2026, SSRN 6432598) decomposes LLM annotation variance with the item as the object of measurement. Haldar and Hockenmaier (2025, arXiv 2510.27106) measure LLM-judge intra-rater reliability over three runs on SummEval at the summary level. Links and the search are in IDEAS.md.
- The search found no work that tests a system-by-run interaction for a single LLM judge, or that reanalyses the MetricEval two-run G-Eval scores to test the paper's mitigation advice. The decomposition is not new; applying it to test run exchangeability on this paper's own data is what remains.

## Outcomes

- Useful: for each G-Eval column, an estimate with an interval of the share of run-to-run error in a 100-article system mean that more articles cannot remove, and a test of whether the runs are exchangeable. Either direction is useful: a large share means the paper's "aggregate over runs" advice is necessary, a share near zero means more articles would serve stability as well as more runs.
- Tie: the interval cannot separate a dominant system-by-run share from a negligible one at 17 systems. The discriminating-power check decides before the seal whether this design can resolve the endpoint.
- Failure: the pipeline fails its controls (deterministic metrics do not show zero run variance, or a synthetic system-by-run shift injected into a deterministic metric is not recovered), or the baseline does not reproduce the paper's stability and consistency values within the tolerance set in BASELINE_FIDELITY.md.
