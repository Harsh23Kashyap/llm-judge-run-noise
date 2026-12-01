# UI spec: run noise in G-Eval's consistency scores

Written before the site code. The research object is a variance split: the article-level error that coefficient alpha counts, divided into run-to-run noise (which averaging runs removes) and system-by-article differences (which only more articles shrink). Every visual choice below comes from that split.

## Audience and job

- Readers who build or audit LLM-judge evaluations, including the paper's authors. They know alpha and test-retest stability, but not this package.
- Job on the first screen: read the question, the finding with its denominator and interval, the GPT-4 control and one saved case drawn to scale, then take one action (open the judge bench).
- Job in the bench: pick one of the eight G-Eval judge columns, read its evidence, compare it with a second column and export a record that `tools/check_export.py` accepts.

## Direction

- Product: an independent reanalysis of MetricEval's released G-Eval runs, with a bench for choosing between the paper's two fixes.
- Character: procedural, exact, plain.
- World: an exam answer sheet. Forms are printed in a dropout ink that the scanner ignores, and the pencil marks are what get read. Here the amber part of each bar is the error that averaging runs makes drop out, and the graphite part is what stays.
- Moment: the split rules. One on the first screen pair (GPT-3.5 and GPT-4 on consistency), and the same rule in the bench for any column.
- Signature: the split rule (below), used only where a run-noise share is drawn.

## Type pairing

- Libre Franklin (variable, weights 400 to 600, OFL 1.1, self-hosted woff2 in `public/fonts/`) for headings, text and figures, with `font-variant-numeric: tabular-nums` for every number. Franklin Gothic is the face of printed forms and test booklets, which matches the world.
- One family only. No mono face for data labels and no italic for emphasis. Weights: 400 text, 500 labels and figures, 600 for the page title only.
- Scale on a 16px base, ratio about 1.25: 13, 14, 16, 20, 25, 32, 40. Line height 1.55 for text, 1.15 for headings. Text measure capped at 68ch.

## Palette with contrast

Values and every declared pair are in `palette.json`; `python3 -m prt contrast` passes all 32 pairs.

| Role | Light | Dark | Lowest ratio |
|---|---|---|---|
| Page | #f6f5f1 | #1a1916 | |
| Sheet (figures, bench, evidence) | #ffffff | #24231f | |
| Text | #23221f | #ecebe6 | 13.18 |
| Secondary text | #4f4d47 | #c4c1b8 | 7.75 |
| Muted text | #66635b | #a3a095 | 5.5 |
| Amber text and links | #8a5200 | #e3a04a | 5.86 |
| Dropout amber (run-noise segment, selection rule) | #e07800 | #e07800 | 3.06 on the sheet |
| Graphite (system-by-article segment) | #55524b | #9a968b | 5.32 |
| Control border | #8a877e | #86837a | 3.29 |

- The dropout amber is drawn only on the sheet colour, where it clears 3:1; it never sits on the page tint (2.9:1).
- The two bar segments are separated by a 2px gap of sheet colour, so each one meets 3:1 against its own background and they never rely on hue alone. Each segment also carries a text label.
- Registry accent: #e07800, claimed with `prt registry-claim` (CIEDE2000 15.7 from the nearest entry). A first pick, #cf7c00, failed the claim at 14.5 from a newer entry and was dropped before any building.

## Spacing

4px grid. Steps 4, 8, 12, 16, 24, 32, 48, 64. Inside a group 8 to 12, between groups 24 to 32, between page sections 64. Sheets pad 24 (16 on phones). Radius 8 for controls, 12 for sheets, nothing pill-shaped.

## Layout archetype

Answer-sheet split. First screen: the question, the finding and the control in the left column; the two consistency split rules on a white sheet in the right column, then one primary action. Below: the paper half and our half, each under headings that name their own setting (judge, dimension and article set), then the judge bench (column list, evidence sheet, compare picker, four-step walk-through, export), then closed disclosures for the application, extension, reproduction, methods and limits, evidence, and sources and licenses. Under 56rem everything stacks in reading order, and label and value lists use `.pair-list` so they stack at 200% and 250% text.

## Signature visualisation

Split rule. One horizontal bar, 0 to 1, stands for the article-level error of one judge column. It is cut at the run-noise share phi: the left part in dropout amber is run-to-run noise, the right part in graphite is system-by-article error. A thin bracket above the cut spans the exact 95% interval. Under the bar, two notches at .4 and .6 mark the pre-registered reading boxes (contradicted below .4, tie inside, supported above .6), printed like answer boxes on a form. Every number on or beside the rule comes from claims.json through `public/data.json`; the 0 and 1 ends are axis labels listed in `claims-allow.txt`.

## Control states

- Column list: radio buttons styled as rows. Idle: no fill. Hover (pointer only): sheet fill. Focus: 3px ring in text colour, offset 2px. Selected: sheet fill, 4px dropout amber rule on the left edge, label weight 500.
- Compare picker: native select with the control border; the first option is the other judge on the same dimension.
- Buttons: primary is filled in text colour with sheet-coloured text; secondary is a 1px control border. Disabled buttons drop to the muted colour and `aria-disabled` stays readable.
- Walk-through: Play, Pause and Reset plus four step buttons; the current step has `aria-current="step"`.
- Loading: status line with `aria-busy="true"`. Error: an explained message and a Retry button.

## Motion

- Only the walk-through moves: four steps, one per G-Eval dimension, 1.8 s apart, user-started, pausable, finite, and paused when the tab is hidden.
- Under reduced motion the Play button is hidden and the four step buttons remain, so every state is reachable without movement.
- Colour and background transitions only, 120 ms ease-out. No entrance animation, no looping motion, no animated layout properties.

## Copy tone

Plain and specific. Sentence case. Numbers carry their denominators and intervals. Labels and buttons have no trailing period and no exclamation marks. Exploratory readings say so where they appear. Every number shown comes from claims.json.

## References used

1. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e): one rich moment with quiet chrome, a single accent, the signs list used for `UNSLOP_REVIEW.md`. Decision: the split rules are the only coloured element; navigation, buttons and text stay in the neutral ramp.
2. The /ui skill's design-lead method and its colour rule: a token plan and a signature critiqued against defaults, no purple or neon, none of the five default looks. Decision: a cool paper page with a white sheet, a sans family and no mono data labels, instead of cream, a serif and terracotta.
3. Optical mark answer sheets printed in a dropout colour. Decision: the accent is a dropout amber, and the amber part of each bar is the error that averaging runs would remove.
4. Generalizability theory texts (Shavelson and Webb 1991; Brennan 2001) draw variance components as overlapping circles. Decision: one stacked bar per column instead, because the reading here is a single share judged against two thresholds.
5. WCAG 2.2 success criteria 1.4.3 and 1.4.11. Decision: 4.5:1 for text, 3:1 for bar segments, borders and the focus ring, declared in `palette.json` and checked by `prt contrast`.
