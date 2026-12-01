# Substance

## What an expert learns

In MetricEval's two released G-Eval runs, .840 of the article-level error that coefficient alpha charges to GPT-3.5 on consistency is run-to-run noise (exact 95% interval .784 to .898, 17 systems x 70 held-out articles), so averaging the two runs raises that column's alpha from .870 and .874 to .920 on the same articles, while for GPT-4 on the same summaries the share is .244 (.220 to .270) and more articles stay the fix the paper names.

## Strongest objection

Two runs of unknown provenance cannot separate noise from a change in the judge between runs. The paper does not say when the runs were made, with which snapshot or with which decoding settings. With one score per system, article and run, the residual also holds any system-by-article-by-run interaction, so a judge change that moves particular summaries would be counted as noise. The design can test a shift that is specific to a system, but that test has 16 degrees of freedom and cannot rule one out: for this column pi(100) is .349 with an interval from 0 to .758.

What answers part of it: a shift shared by all systems sits in the run main effect, and a system-specific shift sits in the system-by-run component, so neither inflates phi. The gain in alpha from averaging the two runs (.870 and .874 to .920) is observed directly and does not depend on the variance model. The exact interval assumes normal random effects, and the article bootstrap (.777 to .899) and the raw-score phi (.788, .732 to .845) give the same reading. What stays open is whether a third run made today with a known snapshot gives the same share, which needs paid API calls and is unrun.

## Auditor verdict

Accept. Re-audited on 2026-12-01, after the C8 wording fix, by a reviewer who did not build the package. All 23 claims in claims.json trace to the result fields and files they cite, and each claim text appears word for word in the site data (website/dist/data.json). The primary reading rests on 70 held-out articles x 17 systems x 2 runs, a rule sealed before those scores were read, controls that passed (31 of 31 identical-run columns gave zero run noise, and injected shares of .5 and .9 were recovered inside their 99.9% intervals), a validator written without reading the producer code (24 of 24 checks, 8 of 8 planted corruptions rejected) and a byte-identical clean rerun.

Two limits bound what an expert should take from it. The sealed protocol states the development estimate (.842 on 30 other articles) beside the .6 threshold, and its power check puts the chance of a supported reading at 1.000 at that estimate, so the held-out test shows the estimate carries over to new articles; it was never likely to fail. The strongest objection above also stands: two runs of unknown provenance cannot separate sampling noise from a judge change between runs that moves particular summaries.

Not thin: the result says which of the paper's two fixes applies to which G-Eval column, with denominators, and the GPT-4 contrast (.244, .220 to .270) comes from the same summaries and articles.

The wording correction is made. C8, CLAIMS.md and the site's saved-case caption said GPT-4 used the same prompts, and no source shows that: the paper describes G-Eval as "a set of prompts along with generated CoT" with no settings per model. They now say "the same summaries and articles", and AMENDMENT-1.md corrects the same phrase in the sealed PROTOCOL.md line 44. No number or reading changed.
