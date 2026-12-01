# Extension ideas

Written 2026-12-01, before any analysis of the score values. All candidates use only the released two-run scores; none needs new LLM calls, new ratings or participants.

## Candidates

1. Run facet of a generalizability study (chosen). Treat systems, articles and the two runs as crossed facets, estimate the system-by-run variance for each G-Eval column, and test whether the two runs behave as exchangeable replicates. Mechanism: per-summary noise averages out over articles, a system-specific shift between runs does not. Cost: an ANOVA on a 17 x n x 2 array per metric, seconds on a laptop. It directly tests the paper's advice to aggregate runs for unstable metrics.
2. Intervals for every coefficient. Bootstrap the articles and report which of the paper's orderings (ROUGE-1 above ROUGE-2 above ROUGE-3 above ROUGE-4 in consistency; GPT-4 above GPT-3.5 in stability) hold in at least 95% of resamples. Useful but descriptive: it attaches error bars to existing claims without testing a mechanism. Its machinery is reused below as a secondary measure.
3. Orthogonal against correlated factor scores for concurrent validity. The notebook correlates metrics with factor scores from an orthogonal CFA while the correlated model puts Coherence and Relevance at .86. Needs the ordinal CFA, so R with lavaan or a Python substitute checked against Table 3. Not chosen: the R install costs disk the laptop does not have now, and a substitute estimator would need its own validation first.
4. Seeded Figure 3. The notebook draws up to 200 article subsets per size with no seed. Rerun with seeds and report the Monte Carlo spread of each curve. Cheap, but it checks a plotting detail, not a scientific claim.
5. Attenuation-corrected concurrent validity. Correct each metric's correlation with the expert scores for the metric's own unreliability and for the expert score reliability, then check whether the ranking of metrics in Figure 4 changes. Needs the factor scores, so it shares the CFA blocker of candidate 3.
6. Heterotrait-monotrait ratios for the G-Eval dimensions. Replace the qualitative Campbell and Fiske reading of Table 2 with HTMT ratios (Henseler, Ringle and Sarstedt 2015) and test whether the four G-Eval prompts measure separable traits. Feasible, but it re-describes the method-bias result the paper already reports.
7. Threshold invariance across experts. Expert 3 gives Consistency 5s more readily (Table 3). Test threshold invariance with an ordinal model. Needs the ordinal CFA again, and concerns the human raters rather than the metrics.

## Novelty check

Searched 2026-12-01 for about 10 minutes, three web searches (Exa): generalizability theory for LLM judges and NLG metrics; test-retest reliability of LLM evaluators over repeated runs; work citing or reanalysing MetricEval. Closest work found:

- Anand (2026), "Ask Which, Not How Good: Sizing Benchmarks Scored by an LLM", https://arxiv.org/abs/2609.27787. System as the object of measurement; decomposes 350,000 judgments into system, item, judge and interaction components; shows that one judge caps generalizability at the system share over system plus system-by-judge variance, regardless of item count. Runs enter as replicates nested within system-item-judge cells, so a system-by-run term is assumed away rather than tested.
- "Hidden Measurement Error in LLM Pipelines Distorts Annotation, Evaluation, and Benchmarking" (2026), https://arxiv.org/abs/2604.11581. Total Evaluation Error framework with D-study projections; replications are within-cell noise.
- Liu (2026), "Generalizability Theory for LLM-as-Evaluator Reliability", SSRN 6432598, https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6432598. Item as the object of measurement across evaluator, prompt, temperature and seed facets; reports a temperature contribution of about zero.
- Haldar and Hockenmaier (2025), "Rating Roulette: Self-Inconsistency in LLM-As-A-Judge Frameworks", https://arxiv.org/abs/2510.27106. Intra-rater reliability (Krippendorff's alpha) of three open LLM judges over three runs, including SummEval; summary-level, not system-level.
- Alvarado Gonzalez et al. (2025), "Do Repetitions Matter? Strengthening Reliability in LLM Evaluations", https://arxiv.org/abs/2509.24086. Three runs per setting on a math benchmark; two runs remove about 83% of single-run rank inversions.
- Also seen: Schroeder and Wood-Doughty, "Can You Trust LLM Judgments? Reliability of LLM-as-a-Judge", https://arxiv.org/abs/2412.12509 (McDonald's omega over 100 replications).

What this leaves: G-theory for LLM judges is established, and the item-count ceiling for a judge facet is published. No work found in this search tests whether two runs of one LLM judge are exchangeable at the system level, or reanalyses MetricEval's released two-run G-Eval scores against the paper's own advice. A 10-minute search can miss work; the claim is limited to "not found".

## Chosen hypothesis

H1, stated before any score value was examined: for G-Eval with GPT-3.5, most of the run-to-run error in a system's 100-article mean comes from a system-by-run interaction, a shift between the two runs that differs by system, and not from per-summary noise that averages out over articles.

Mechanism. The paper does not say how many LLM calls or samples make one G-Eval score; this mechanism treats each score as one draw. If the calls in the two runs are independent draws from the same scoring process, run errors are independent across summaries, the system-by-run variance is zero, and a system mean's run error falls as 1/n with more articles. If something that acts on a whole system's outputs differed between the runs (a change in the served model, the prompt handling or the decoding settings; the paper does not say when the two runs were made or with which model snapshot), the shift is shared by all of a system's summaries and does not average out.

Outcomes that can be told apart, on the evaluation articles:

- H1 supported: the share of run error at 100 articles that comes from the system-by-run term, pi(100) = C/(C + E) in the notation of GAP.md, has a 95% interval entirely above .5. Then doubling runs removes at least twice as much run error as doubling articles, the paper's advice to aggregate runs is necessary, and stability has a ceiling below 1 for one run at any number of articles.
- Exchangeable runs (H0): the system-by-run F test is not significant and pi(100) is small; then stability is at least consistency in the population model and more articles serve stability as well as more runs.
- Deterministic metrics are the negative control: both runs identical, so both run components are zero.

The cohort, the equivalence margin and the decision rule are fixed in PROTOCOL.md after the discriminating-power check on the development articles.

Revised before the seal (PROTOCOL.md, "Design change before the seal"): the power check showed the system-by-run share above cannot be resolved with 17 systems, so the registered primary hypothesis is the article-level run-noise share phi for G-EVAL-3.5-CON, with the system-by-run share kept as a secondary estimate.
