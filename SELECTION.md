# Paper selection: Q. Vera Liao (University of Michigan)

Checked 2026-12-01. Candidates come from the selected-publications list on her homepage (https://www.qveraliao.com/), restricted to 2023 onward, plus one arXiv paper that lists a Q. Vera Liao among its authors. Authorship was checked against arXiv author lists, the paper's own title page where noted, and OpenAlex authorship records (raw affiliation strings).

Feasibility gate, in order: authorship (her name and affiliation on the paper), access (open full text), artifact (released code, benchmark or study data, with the license file read), data (public, licensed, governance checked if it is human-study data), compute fit (CPU-only Apple laptop, free tools, no paid API, no new participants), scale (a scale at which the paper's effect should still show). A candidate that fails any step is out, whatever its substance score.

Substance score out of 100: scientific value 30, centrality to her research 25, headroom for a useful follow-up 20, scale invariance 15, application and fit 10.

## C1. Evaluating Evaluation Metrics: A Framework for Analyzing NLG Evaluation Metrics using Measurement Theory (chosen)

- Venue: EMNLP 2023 main conference, pages 10967 to 10982.
- Authors: Ziang Xiao, Susu Zhang, Vivian Lai, Q. Vera Liao. Liao is author 4 of 4 (last). The title page prints her affiliation as Microsoft Research Montréal; Xiao and Zhang are marked as equal contributors.
- Open access: https://aclanthology.org/2023.emnlp-main.676.pdf (DOI 10.18653/v1/2023.emnlp-main.676), also arXiv 2305.14889v2.
- Code: https://github.com/isle-dev/MetricEval at commit 7d3cb2e (2023-11-05). It holds a Python module (metric-eval, 225 lines) and the R notebook that produced the paper's case study (776 lines). The repository has no LICENSE file and the PyPI release metric-eval 1.0.2 has an empty license field, so the code counts as unlicensed. It is used only in private/, and the estimators are reimplemented from the paper's equations.
- Data: one supplementary CSV with 1,700 rows (17 summarization systems x 100 CNN/Daily Mail articles). Each row has 12 expert ratings (3 experts x 4 dimensions), two runs of each automatic metric, and two runs of G-Eval with GPT-3.5 and GPT-4. The expert ratings and system summaries come from SummEval, whose repository is MIT licensed (Yale-LILY/SummEval, LICENSE read). The combined CSV, including the second-run scores, carries no license of its own, so its rows stay private and public files report only statistics computed from it.
- Ethics and data governance: the human data are SummEval's expert ratings of system summaries, released under MIT, with raters named only Expert 1 to 3. There are no participant-level personal records and no new participants. The CSV also contains news-derived text (system and reference summaries); those text columns stay private.
- Gate: authorship pass; access pass; artifact pass with the license caveat above; data pass; compute pass (the reliability, consistency and MTMM analyses are numpy and scipy statistics on a 1,700-row table and should take seconds); scale pass (the paper's full scale, 17 systems x 100 items, fits on this laptop, so nothing is scaled down). One step is open: the paper's factor scores come from an ordinal confirmatory factor analysis run with R lavaan, and R is not installed here. The feasibility stage decides between a prebuilt R binary and a Python substitute; until then that step is unrun.
- Scores: scientific value 23/30 (a measurement-theory framework with one case study; its claims about LLM-metric stability and about conflated expert dimensions can be checked directly); centrality 22/25 (evaluation is one of the three transparency topics her homepage names, and she is last author); headroom 17/20 (17 systems serve as examinees, which the authors' own notebook calls fewer than the 30 it recommends; no coefficient carries an interval; the subsampling behind Figure 3 is unseeded; one benchmark only, as the Limitations section says); scale invariance 15/15; application and fit 9/10 (Python statistics on public data, CPU only, no API). Total 86/100.

## C2. KnowSim: Evaluating Information Calibration in LLM Assistants with User Simulators that Learn

- Venue: EMNLP 2026 (ACL Anthology 2026.emnlp-main.1307); arXiv 2608.17150v1.
- Authors: Yoonjoo Lee, Hyoungwook Jin, Tae Soo Kim, Shaoyang Zhang, Philippe Laban, Q. Vera Liao. Liao is author 6 of 6 (last), affiliation University of Michigan in the arXiv HTML.
- Code: https://github.com/yjo2lee/knowsim. Its LICENSE file is MIT (2026, Yoonjoo Lee), but the paper's artifact statement says the simulator code and the dataset are released under CC BY-NC 4.0. The two statements disagree.
- Data: KnowChat, 705 human-assistant sessions on Hugging Face (yjlee36/knowchat-multi-turn-dialogues), card license cc-by-nc-4.0. It includes pre and post knowledge assessments, survey ratings and participant background, so it is released human-study data. An ethics and data-governance check (consent scope, re-identification risk) would be required before use; it was not run because the paper was not chosen.
- Gate: authorship pass; access pass; artifact pass with the license conflict noted; data pending the governance check; compute fail (the README asks for provider API keys, every simulated turn calls an LLM, and the paper runs the simulator against 9 LLMs; swapping in a small local model would change the simulator itself, so the human-alignment result might not carry over); scale partial.
- Scores: value 25, centrality 22, headroom 16, scale invariance 4, fit 5. Total 72/100.

## C3. Offloading Score: Measuring AI Reliance Through Counterfactual Workflows

- Venue: NeurIPS 2026 per her homepage; arXiv 2605.29392v1.
- Authors: Vishakh Padmakumar, Lujain Ibrahim, Zora Zhiruo Wang, Jennifer Wang, Q. Vera Liao, Diyi Yang. Liao is author 5 of 6; OpenAlex lists her affiliation as University of Michigan.
- Code: a third-party notes page names github.com/SALT-NLP/offloading-score. On 2026-12-01 a git ls-remote of that URL asked for credentials, so it is not public, and no LICENSE could be read.
- Data: a user study with 40 developers (screen recordings, keystrokes, clicks); no public release found.
- Gate: authorship pass; access pass; artifact fail; data fail; compute fail (workflow induction and counterfactual simulation use LLMs).
- Scores: value 26, centrality 20, headroom 15, scale invariance 3, fit 3. Total 67/100.

## C4. KT4EQG: Personalized Exercise Question Generation via Knowledge Tracing

- Venue: COLM 2026 per her homepage; arXiv 2605.23933v2.
- Authors: Xinyi Gao, Qiucheng Wu, Lu Ding, Q. Vera Liao, Kaizhi Qian, Ying Xu, Shiyu Chang, Yang Zhang. Liao is author 4 of 8; OpenAlex lists her affiliation as University of Michigan.
- Code: none linked in the arXiv abstract or comments; no wider search was made.
- Data: XES3G5M and MOOCRadar, named in the abstract; licenses not checked because the compute gate already fails.
- Gate: authorship pass; access pass; artifact not found; compute fail (the method trains an LLM-based question generator).
- Scores: value 20, centrality 13, headroom 12, scale invariance 3, fit 3. Total 51/100.

## C5. "I'm Not Sure, But...": Examining the Impact of Large Language Models' Uncertainty Expression on User Reliance and Trust

- Venue: FAccT 2024 (DOI 10.1145/3630106.3658941); arXiv 2405.00623v2.
- Authors: Sunnie S. Y. Kim, Q. Vera Liao, Mihaela Vorvoreanu, Stephanie Ballard, Jennifer Wortman Vaughan. Liao is author 2 of 5; OpenAlex raw affiliation "Microsoft, Canada".
- Artifact: the paper cites a pre-registration at https://osf.io/mnrp9, and a Hugging Face Space (sunniesuhyoung/LLMuncertainty) exists; its contents were not opened. A web search on 2026-12-01 found no participant-level data release.
- Gate: authorship pass; access pass; artifact fail (no released study data found); compute fail (the primary result is a between-subjects experiment with 404 analyzed responses out of 656 collected, and new participants are not allowed here).
- Scores: value 27, centrality 24, headroom 14, scale invariance 0, fit 3. Total 68/100.

<!-- slopscan-ignore: ai-vocab (the next heading is the paper's exact title) -->
## C6. Fostering Appropriate Reliance on Large Language Models: The Role of Explanations, Sources, and Inconsistencies

- Venue: CHI 2025 (DOI 10.1145/3706598.3714020), Best Paper Honorable Mention per her homepage; arXiv 2502.08554v1.
- Authors: Sunnie S. Y. Kim, Jennifer Wortman Vaughan, Q. Vera Liao, Tania Lombrozo, Olga Russakovsky. Liao is author 3 of 5; OpenAlex raw affiliation "Microsoft Research, Montreal, Quebec, Canada".
- Artifact: a web search on 2026-12-01 returned the paper, talk and author pages, no data or code release.
- Gate: authorship pass; access pass; artifact fail; compute fail (a think-aloud study and a pre-registered experiment with 308 responses; new participants are not allowed).
- Scores: value 27, centrality 24, headroom 14, scale invariance 0, fit 3. Total 68/100.

## C7. Generative Echo Chamber? Effects of LLM-Powered Search Systems on Diverse Information Seeking

- Venue: CHI 2024 (DOI 10.1145/3613904.3642459), Best Paper per her homepage; arXiv 2402.05880v2.
- Authors: Nikhil Sharma, Q. Vera Liao, Ziang Xiao. Liao is author 2 of 3; OpenAlex raw affiliation "Microsoft Research, Canada".
- Artifact: the arXiv comment says supplementary material would come with the CHI version. The ACM Digital Library blocks scripted access, so it was not checked.
- Gate: authorship pass; access pass; artifact unverified; compute fail (two experiments with participants).
- Scores: value 26, centrality 20, headroom 13, scale invariance 0, fit 3. Total 62/100.

## C8. ECBD: Evidence-Centered Benchmark Design for NLP

- Venue: ACL 2024 (DOI 10.18653/v1/2024.acl-long.861).
- Authors: Yu Lu Liu, Su Lin Blodgett, Jackie Chi Kit Cheung, Q. Vera Liao, Alexandra Olteanu, Ziang Xiao. Liao is author 4 of 6; OpenAlex raw affiliation "Microsoft Research, Montréal, Canada".
- Artifact: a five-module framework applied as documentation case studies to BoolQ, SuperGLUE and HELM (abstract). There is no computational experiment to rerun.
- Gate: authorship pass; access pass; artifact fail.
- Scores: value 22, centrality 22, headroom 10, scale invariance 0, fit 3. Total 57/100.

## C9. SAGE-Music: Low-Latency Symbolic Music Generation via Attribute-Specialized Key-Value Head Sharing (arXiv listing, not on her homepage)

- arXiv 2510.00395 lists 13 authors with "Q. Vera Liao" as author 12 and Hao-Wen Dong last. The paper is not on her homepage's selected list, and no official page confirms that this is the same person.
- Gate: authorship unconfirmed, fail. Its headline claim is latency, a wall-clock timing result, which this study avoids by design. Not scored.

## Why C1 won

C1 is the only candidate that passes every gate at the paper's full scale: public data, no participants, CPU-only statistics, and analysis code that can be read and reimplemented. It also has the highest substance score, 86/100, against 72/100 for the runner-up C2, which fails the compute gate on per-turn LLM calls. C1's limits are known in advance: the code has no license (reimplement, keep the original in private/), the combined CSV has no license (publish statistics only), and the ordinal factor analysis needs a tool decision. None of them blocks the reliability and validity analyses.
