# Third-party notices

## Shipped with the site

- Libre Franklin, copyright 2020 The Libre Franklin Project Authors (https://github.com/googlefonts/Libre-Franklin), SIL Open Font License 1.1. The latin subset woff2 is in website/src/fonts/ and is built into website/dist/assets/; the license text, kept verbatim, is website/public/fonts/OFL-LICENSE, copied to website/dist/fonts/OFL-LICENSE.

## Used in the design review, not shipped

- Unslop by Damir Sokolovsky (https://x.com/heydamir, https://heydamir.design/unslop), licensed CC BY 4.0, read at commit 620163e. Its SKILL.md and references/signs.md were the checklist for website/UI-SPEC.md and website/UNSLOP_REVIEW.md. No code, text or image from it is copied into the site.

## Data and code behind the numbers

- MetricEval (https://github.com/isle-dev/MetricEval, commit 7d3cb2e7554954b126dd9934940f96beda5d6412) has no license file. Its code and combined data file stay in private/ and are not redistributed; the estimators were reimplemented from the paper's equations, and only computed statistics are published.
- SummEval (https://github.com/Yale-LILY/SummEval), MIT license: upstream source of the expert ratings and system summaries in the MetricEval data. Neither is redistributed here.
- G-Eval (https://github.com/nlpyang/geval), MIT license: the LLM metric whose released scores are analysed. Whether the scores in the MetricEval file came from this repository is not known.

## Build and test tools (installed from lockfiles, not redistributed)

- Vite 7.3.8, MIT license (LICENSE.md in the vite npm package). Its module-preload helper is part of the built bundle in website/dist/assets/.
- TypeScript 5.9.3, Apache License 2.0 (LICENSE.txt in the typescript npm package). Build time only.
- numpy 2.5.5 and scipy 1.18.1, BSD 3-Clause; pytest 9.2.0, MIT. Pinned in environment/uv.lock and installed into environment/.venv, which is not shipped.
