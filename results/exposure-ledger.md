# Exposure ledger

What part of the data was seen, when, and by which step. Evaluation cohort: the 70 articles listed under "evaluation" in results/split.json, all 17 systems, both runs. Development slice: the other 30 articles.

| When (2026-12-01) | Step | Rows or values seen | Evaluation cohort touched |
|---|---|---|---|
| Stage 3 | Reading | Header, row count (1,700), 17 system ids, 100 article ids; no score values | No |
| Stage 4 to 8 | scripts/make_split.py | Article and system ids; a count of empty cells over the 86 used score columns (0); no score values printed or stored | Ids only |
| Stage 4 to 8 | scripts/run_baseline.py, scripts/check_fidelity.py | Summary statistics (stability, alpha, jackknife errors, Figure 3 means) of 45 columns on the 510 development summaries | No |
| Stage 4 to 8 | scripts/power_check.py, scripts/power_check_phi.py | Variance components, system-by-run F tests and run-noise shares of all columns on the development summaries; exact outcome probabilities at the cohort size | No |
| Stage 4 to 8 | Smoke test of the runner functions (analysis, controls, 50-draw bootstrap) in an interactive session, nothing written | Same development summaries | No |

Caveat that the split cannot remove: the development slice and the evaluation cohort share the same 17 systems and the same two runs. Anything that lives at the system level (between-system variance, a system-by-run shift) is common to both, so the development values are informative about those parts of the evaluation result. Article-level quantities (the primary endpoint's run noise and system-by-article interaction) are estimated from different articles. The seal fixes the analysis before any evaluation score is read; it protects against analysis choices tuned to the evaluation articles, not against knowing the development estimates, which are reported in PROTOCOL.md.
