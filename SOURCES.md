# Sources

All accessed 2026-12-01. "Private" means the file is kept in private/ and not redistributed.

## Chosen paper and its artifact

| Source | URL | Version or commit | License | Used for |
|---|---|---|---|---|
| Paper, version of record | https://aclanthology.org/2023.emnlp-main.676.pdf | EMNLP 2023 main, pages 10967 to 10982, PDF sha256 2bff0abf281819a16976aa38108a46df439aba451d90d932bfc84f73286e6bf6 | Not checked in this stage; private | Full read, all 16 pages, 8 figures and 3 tables |
| Paper, arXiv | https://arxiv.org/abs/2305.14889 | v2, PDF sha256 97995cd6af69fa698afacb7988b4e173a392fd04e9f3c9d54574bc12952b3eb6 | Not checked in this stage; PDF deleted after the check | Metadata and abstract; page count compared (16 pages) |
| MetricEval repository | https://github.com/isle-dev/MetricEval | commit 7d3cb2e7554954b126dd9934940f96beda5d6412 (2023-11-05); shallow clone, .git removed after reading | None found (no LICENSE file); private | Code read in full: Python module, example, R case-study notebook, R helper; data headers and counts |
| metric-eval on PyPI | https://pypi.org/pypi/metric-eval/json | 1.0.2 (2023-11-07) | Empty license field | Confirms the package declares no license |
| SummEval repository LICENSE | https://raw.githubusercontent.com/Yale-LILY/SummEval/master/LICENSE | default branch, not pinned | MIT | Upstream license of the expert ratings and system summaries in the MetricEval data |
| G-Eval repository LICENSE | https://raw.githubusercontent.com/nlpyang/geval/main/LICENSE | main branch, not pinned | MIT | License of the LLM metric used in the case study; whether the CSV's G-Eval scores came from this repository is not known |

## Candidate search

| Source | URL | Version or commit | License | Used for |
|---|---|---|---|---|
| Author homepage, publication list | https://www.qveraliao.com/ | fetched 2026-12-01 | Not stated | Candidate list (2023 onward), venues, award notes |
| arXiv API | https://export.arxiv.org/api/query | ids 2305.14889, 2608.17150, 2605.29392, 2605.23933, 2405.00623, 2502.08554, 2402.05880, 2510.00395 and others | arXiv metadata | Titles, author order, abstracts, comments |
| OpenAlex works API | https://api.openalex.org/works | queried by DOI | CC0 | Author position and raw affiliation strings for candidates; ECBD abstract |
| KnowSim arXiv HTML | https://arxiv.org/html/2608.17150v1 | v1 | Not checked | Author affiliations |
| KnowSim repository | https://github.com/yjo2lee/knowsim | main branch README and LICENSE, not pinned | MIT (LICENSE file); the paper states CC BY-NC 4.0 | Artifact and compute gate for C2 |
| KnowChat dataset card | https://huggingface.co/datasets/yjlee36/knowchat-multi-turn-dialogues | main branch README | cc-by-nc-4.0 | Data license and content for C2 |
| Offloading-score repository | https://github.com/SALT-NLP/offloading-score | git ls-remote asked for credentials | Unreadable | Artifact gate for C3 |
| Third-party notes page for C3 | https://en.papernotes.org/NeurIPS2026/causal_inference/offloading_score_measuring_ai_reliance_through_counterfactual_workflows/ | fetched 2026-12-01 | Not stated | Only for the repository URL it names |
| FAccT 2024 paper text, C5 | https://facctconference.org/static/papers24/facct24-56.pdf | search excerpt only | Not checked | Pre-registration link and sample counts for C5 |
| Web search (Exa) | not applicable | queries on 2026-12-01 | not applicable | Looking for released data or code for C5 and C6; none found |

Pages used only to confirm the author's current affiliation are listed in a private file.
