# Unslop review

Checklist: Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), SKILL.md and references/signs.md. Screens judged from the QA screenshots in qa/screenshots/, opened as images and cropped to viewport-sized parts: desktop light and dark, tablet and phone, tablet at 200% text, phone at 250% text, the five interaction steps and the 404 page.

## Direction

- Product: an independent reanalysis of MetricEval's released G-Eval runs, with a bench for choosing between the paper's two fixes.
- Character: procedural, exact, plain.
- World: an exam answer sheet printed in dropout ink; the scanner ignores the ink and reads the pencil marks.
- Moments: the split rules on the first screen and in the bench, the only coloured elements.
- Signature: the split rule, one bar per judge column cut at the run-noise share, used nowhere else.

## Audit of the first build, and the fix for each sign

Found in the screenshots of the first QA runs (reports kept in qa/history/):

1. Spacing: the left column of "Our extension" ended early, and an empty band sat beside six claim groups on the right. Fix: the visible columns now hold the primary result on one side and the averaging and control results on the other; the exploratory readings, controls, checks and limits moved into closed disclosures under Details.
2. Spacing: off-grid values, 6px in the fact rows, 14px in the step buttons and 10px in the disclosure summaries. Fix: 8, 16 and 8.
3. Details: the footer hairline ran 24px past the content column on both sides, because the border sat on the padded box. Fix: the rule moved to a pseudo-element inside the padding.
4. Type: automatic hyphenation split words at desktop widths ("exami-nees", "corre-late", and the source path "per_met-ric"). Fix: hyphenation off from 48rem up and always off in code; it stays on for phones, where long words at 250% would otherwise run past the edge.
5. Layout: the evidence sheet and the comparison sheet were stacked, so a comparison needed scrolling between them. Fix: the two sheets sit side by side when each can have 22rem, with the difference line under the pair; at large text they stack.
6. Layout: the setting line under the question broke inside "held-out". Fix: that word is kept on one line.
7. Controls: the radio buttons were fixed at 18px and looked tiny at 200% and 250% text. Fix: sized in em.
8. Copy: a metaphor ("the larger lever") and a loose description of alpha ("whether the articles rank the systems the same way"; alpha uses covariances, not ranks). Fix: plain mechanism sentences: which part of the error dominates, that more articles shrink both parts while averaging runs shrinks only the noise, and the D-study change in articles needed.
9. Motion: `.button { display: inline-flex }` overrode the hidden attribute, so under reduced motion the Play button stayed visible (the QA reduced-motion check failed). Fix: `[hidden] { display: none !important; }`.
10. Enlarged text: at 200% on the tablet the fact list squeezed values into a narrow column, and at 250% on the phone the compare picker's option text pushed the bench wider than the screen. Fix: fact rows as wrapping flex rows, a `minmax(0, 1fr)` bench column and a compare picker that can shrink.
11. Motion on load: the footer started in view and jumped down when the results rendered, and the font swap reflowed the text. The first full run measured a layout shift of .211 on mobile and .146 on desktop (Lighthouse localhost lab). Fix: main reserves the viewport height while the data loads, and the font is preloaded with `font-display: optional`. The later runs measured 0 on both.

## Signs checked and not present

No hue gradients, gradient text, glows, blobs, glass or neon borders. One accent, the dropout amber, used only for the run-noise segment, the selected-row rule and the current walk-through step; amber text (a darker shade) marks only the role tag and links. Weights 400 to 600, sentence case, no uppercase tracked labels, no italic, one number format (three decimals without a leading zero, tabular figures). No emoji, no badges or pills, no greeting headline, no exclamation marks, no hype words, no trailing periods on labels or buttons. One chart type, with one accent and muted labels. No looping motion, no `transition-all`, colour transitions only and a small press scale.

Template check: swapping the product name leaves a page about run-noise shares of G-Eval judge columns, with the split rule and the judge bench, so it would not fit another study.

## Enlarged-text screenshots

- Tablet at 200% text: the full page fits in one capture (under 16,384 px tall) and reads top to bottom with no overlap, clipping or sideways scroll.
- Phone at 250% text: the page is taller than 16,384 px. Chromium's full-page capture repeats the top of the page below that height, so the lower part of qa/screenshots/phone-text-250.png shows the first screen again; this is the capture, not the page. The QA checks for that view (no horizontal overflow, no squeezed text) run on the live page and pass, and the part of the capture above 16,384 px (the first screen, the paper half and the start of our half) reads cleanly: no overlap, no clipped words, every split rule and label legible.
- Type in the captures: the font uses `font-display: optional` to keep layout shift at 0, so a visit that does not have Libre Franklin within the short block period keeps the fallback (Helvetica Neue or Arial) for that visit. The desktop captures show Libre Franklin; which face each enlarged-text capture used was not checked glyph by glyph.

## Re-check after the C8 wording change

- What changed on the page: the control paragraph on the first screen shows the corrected C8 text ("the same summaries and articles"), and the saved-case caption no longer says "and prompts". Both are deletions. Layout, colour and type are unchanged.
- Opened 3 of the 15 screenshots from the QA run generated 2026-12-01T11:46:52Z, cropped to strips: desktop-home (top 1,100 px), tablet-text-200 (top 4,000 px) and phone-text-250 (top 8,000 px). In all three the control paragraph and the caption read cleanly, with no overlap, clipped words or sideways scroll.
- No new sign found. The other 12 screenshots were judged from qa/qa-report.json (41 of 41 checks passed).
