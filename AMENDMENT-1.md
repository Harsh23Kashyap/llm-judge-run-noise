# Amendment 1: what the control holds fixed

Written 2026-12-01, after the seal of 2026-12-01T13:00:51+0530 (results/freeze.json). PROTOCOL.md stays unedited. This file corrects one sentence in it.

## Correction

PROTOCOL.md line 44, under Control, says G-Eval with GPT-4 "scored the same summaries with the same four prompts, so the GPT-3.5 against GPT-4 contrast holds the outputs, articles and prompts fixed and changes only the judge". No source supports "the same four prompts", or "prompts" in the list of what the contrast holds fixed.

Read the control as follows. GPT-4 and GPT-3.5 scored the same summaries of the same articles. The paper does not say whether the two judges used the same prompts or decoding settings, so the contrast holds the outputs and articles fixed, not necessarily the prompts.

## Sources checked

- The paper (Xiao, Zhang, Lai and Liao, "Evaluating Evaluation Metrics", EMNLP 2023, https://aclanthology.org/2023.emnlp-main.676.pdf): the audit (AUDIT.md, Claims checked) reports that it describes G-Eval as "a set of prompts along with generated CoT" (appendix A.1) and gives no settings per model.
- SOURCES.md and DATA_AND_LICENSES.md: whether the released G-Eval scores came from the G-Eval repository (https://github.com/nlpyang/geval) is not known, so that repository's prompt files cannot settle the question.
- The audit and the final verification (VERIFICATION.md, Paper and application on the site) found no source in the package that supports the phrase.

## Effect

- No number or reading changes. No code, data, split, setting or sealed file was edited.
- C8 in claims.json and CLAIMS.md now begins "With GPT-4 as the judge on the same summaries and articles". Its 9 display values are unchanged. FINDINGS.md line 22 already says the paper does not state whether the prompts were the same, so FINDINGS.md is unchanged.
- No new run folder. PROTOCOL.md line 89 pairs each correction with a new run folder (run-2 and so on). This correction changes no input to the runner, and the clean rerun already reproduced run-1 byte for byte (results/rerun.json, byte_identical true).
