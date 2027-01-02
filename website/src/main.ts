import "./base.css";
import "./style.css";
import { loadData, type Claim, type Difference, type JudgeCase, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const PREF_KEY = "study-011-bench";
const DIMENSION_ORDER = ["COH", "CON", "FLU", "REL"];
const ROLE_TAG: Record<string, string> = { primary: "Primary endpoint", "control judge": "Control judge", exploratory: "Exploratory reading" };

const esc = (s: string): string => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const cap = (s: string): string => s.charAt(0).toUpperCase() + s.slice(1);
const pct = (share: string): number => Math.round(parseFloat(share) * 1000) / 10;

let data: StudyData;
let claims = new Map<string, Claim>();
let selected = "G-EVAL-3.5-CON";
let compared = "G-EVAL-4-CON";
let currentStep = 1;
let playback: Playback | undefined;

function claim(id: string): Claim {
  const c = claims.get(id);
  if (!c) throw new Error(`missing claim ${id}`);
  return c;
}

// A number written into page copy must be one of that claim's display values.
function v(id: string, value: string): string {
  if (!claim(id).display_values.includes(value)) throw new Error(`${value} is not a display value of ${id}`);
  return value;
}

function caseOf(column: string): JudgeCase {
  const c = data.cases.find((x) => x.column === column);
  if (!c) throw new Error(`unknown column ${column}`);
  return c;
}

function partnerOf(c: JudgeCase): string {
  return data.cases.find((x) => x.dimension === c.dimension && x.judge !== c.judge)!.column;
}

function differenceFor(a: JudgeCase, b: JudgeCase): Difference | null {
  if (a.dimension !== b.dimension || a.judge === b.judge) return null;
  return data.differences.find((d) => d.dimension === a.dimension) ?? null;
}

function claimList(ids: string[]): string {
  return `<ul class="claim-list">${ids.map((id) => {
    const c = claim(id);
    return `<li><p>${esc(c.text)}</p><p class="claim-meta">Claim ${id}, ${esc(c.label)}</p></li>`;
  }).join("")}</ul>`;
}

function readingText(c: JudgeCase): string {
  if (c.reading === "supported") return `Supported: the lower bound is above ${data.rule.high}`;
  if (c.reading === "contradicted") return `Contradicted: the upper bound is below ${data.rule.low}`;
  if (c.reading === "tie") return `Tie: the whole interval lies within ${data.rule.low} to ${data.rule.high}`;
  return cap(c.reading);
}

function meaning(c: JudgeCase): string {
  const split = c.reading === "supported"
    ? "Most of the error that alpha counts here is run-to-run noise."
    : c.reading === "contradicted"
      ? "Most of the error that alpha counts here is system-by-article difference."
      : "Run noise and system-by-article differences are of similar size here.";
  return `${split} More articles shrink both parts, while averaging runs shrinks only the noise. Averaging two runs changes the articles needed for alpha ${v(c.claims.dstudy, ".90")} from ${c.alpha_1run} to ${c.alpha_2run}.`;
}

function rule(c: JudgeCase): string {
  const p = pct(c.phi), lo = pct(c.lo), hi = pct(c.hi), low = pct(data.rule.low), high = pct(data.rule.high);
  const label = `${c.judge}, ${c.dimension}: run-noise share ${c.phi}, exact 95% interval ${c.lo} to ${c.hi}, reading ${c.reading}`;
  return `<div class="rule" role="img" aria-label="${esc(label)}">
    <div class="rule-track">
      <span class="bracket" style="left:${lo}%;width:${(hi - lo).toFixed(1)}%"></span>
      <span class="seg seg-noise" style="width:calc(${p}% - 1px)"></span>
      <span class="seg seg-rest" style="left:calc(${p}% + 1px);width:calc(${(100 - p).toFixed(1)}% - 1px)"></span>
      <span class="notch" style="left:${low}%"></span>
      <span class="notch" style="left:${high}%"></span>
    </div>
    <div class="rule-scale" aria-hidden="true"><span class="tick-start">0</span><span style="left:${low}%">${data.rule.low}</span><span style="left:${high}%">${data.rule.high}</span><span class="tick-end">1</span></div>
  </div>`;
}

function ruleBlock(c: JudgeCase): string {
  return `<div class="rule-block">
    <p class="rule-head"><span class="rule-name">${esc(c.judge)}, ${esc(c.dimension)}</span><span class="rule-value">${c.phi} <span class="muted">(${c.lo} to ${c.hi})</span></span></p>
    ${rule(c)}
    <p class="rule-reading">${esc(readingText(c))}</p>
  </div>`;
}

function legend(): string {
  return `<ul class="legend">
    <li><span class="swatch swatch-noise" aria-hidden="true"></span>Run-to-run noise, the part that averaging runs removes</li>
    <li><span class="swatch swatch-rest" aria-hidden="true"></span>System-by-article differences, which only more articles shrink</li>
    <li><span class="swatch swatch-bracket" aria-hidden="true"></span>Exact 95% interval of the noise share</li>
    <li><span class="swatch swatch-notch" aria-hidden="true"></span>Sealed reading boxes: below ${data.rule.low} contradicted, ${data.rule.low} to ${data.rule.high} tie, above ${data.rule.high} supported</li>
  </ul>`;
}

function hero(): string {
  const primary = caseOf("G-EVAL-3.5-CON"), control = caseOf("G-EVAL-4-CON");
  return `<section class="hero" aria-labelledby="question">
    <div class="hero-text">
      <h1 id="question">How much of an LLM judge's article-level error is run-to-run noise?</h1>
      <p class="finding">Run-to-run noise accounted for <strong>84.0%</strong> of the article-level error counted by coefficient alpha for GPT-3.5 consistency scores, versus <strong>24.4%</strong> for GPT-4 on the same 70 articles.</p>
      <p class="actions"><a class="button primary" href="#bench">Compare the saved judge scores</a></p>
      <details>
        <summary>Study setup, intervals, and controls</summary>
        <p>Both judges scored summaries from 17 systems in two released runs. Prompts and decoding settings may differ between models.</p>
        <p>${esc(claim("C1").text)}</p>
        <p>${esc(claim("C2").text)}</p>
        <p>${esc(claim("C8").text)}</p>
        <p>The checks with identical runs, injected noise, and an injected system shift all passed.</p>
      </details>
    </div>
    <figure class="sheet hero-figure" aria-labelledby="hero-caption">
      ${ruleBlock(primary)}
      ${ruleBlock(control)}
      ${legend()}
      <figcaption id="hero-caption">Saved case: the same summaries and articles scored twice by each judge. Each bar is the article-level error that coefficient alpha counts, cut at the run-noise share.</figcaption>
    </figure>
  </section>`;
}

function paperHalf(): string {
  return `<section class="section half" aria-labelledby="paper-title">
    <h2 id="paper-title">The paper: MetricEval, a measurement-theory check of NLG metrics</h2>
    <div class="columns">
      <div>
        <h3>What it set out to do</h3>
        <p>Xiao, Zhang, Lai and Liao borrow measurement theory from psychometrics to ask two questions of an evaluation metric: does it measure with little random error (reliability), and does it measure what it is meant to (validity).</p>
        <h3>Its method in plain terms</h3>
        <p>A metric is treated like a test. The summarization systems are the examinees, the benchmark's articles are the test questions, and a system's benchmark score is its mean over articles.</p>
        <ul class="plain">
          <li>Stability, a test-retest check: score the same summaries twice and correlate the systems' mean scores between the two runs.</li>
          <li>Consistency: coefficient alpha across articles, which is high when the articles agree on which systems are better.</li>
          <li>Validity: correlations with expert ratings, a multitrait-multimethod table and a factor analysis of the expert ratings.</li>
        </ul>
        <p>The case study uses SummEval news summaries from ${v("C1", "17")} systems, with every automatic metric computed twice, including G-Eval with GPT-3.5 and with GPT-4 as the judge. Its advice: aggregate several runs for metrics with low stability, and use more test articles for metrics with low consistency.</p>
      </div>
      <div>
        <h3>Baseline: stability and consistency on ${v("C13", "30")} development articles</h3>
        ${claimList(["C13", "C14"])}
        <h3>Held-out repeat: stability of GPT-3.5 consistency on ${v("C1", "70")} articles</h3>
        ${claimList(["C12"])}
        <h3>Not run: the factor analysis and new G-Eval runs</h3>
        ${claimList(["C21"])}
      </div>
    </div>
  </section>`;
}

function ourHalf(): string {
  const n = v("C1", "70");
  return `<section class="section half" aria-labelledby="ours-title">
    <h2 id="ours-title">Our extension: how much of alpha's article error is run noise</h2>
    <p class="lede">The paper's two fixes are separate: averaging runs for stability, more articles for consistency. Coefficient alpha treats the way a system's standing shifts from article to article as error, and that shift mixes system-by-article differences with run-to-run noise. More articles shrink both, while averaging runs shrinks only the noise. The run-noise share is phi = var_e / (var_si + var_e), estimated from a crossed systems by articles by runs analysis of variance of MetricEval's two released runs, on articles held out from all earlier work.</p>
    <div class="columns">
      <div>
        <h3>Primary result: GPT-3.5 consistency, ${n} held-out articles</h3>
        ${claimList(["C1", "C2", "C3"])}
      </div>
      <div>
        <h3>Averaging the two runs: GPT-3.5 consistency, ${n} held-out articles</h3>
        ${claimList(["C5", "C6", "C7"])}
        <h3>Control judge: GPT-4 consistency on the same summaries and ${n} articles</h3>
        ${claimList(["C8"])}
      </div>
    </div>
    <p class="muted">Exploratory readings for the other seven columns, the pipeline controls, the validator, the clean rerun and the limits are under Details, below the bench.</p>
  </section>`;
}

function caseList(): string {
  return DIMENSION_ORDER.map((code) => {
    const rows = data.cases.filter((c) => c.dimension_code === code);
    const dim = rows[0].dimension;
    return `<div class="case-group" role="group" aria-labelledby="grp-${code}">
      <p id="grp-${code}" class="group-label">${cap(dim)}</p>
      ${rows.map((c) => `<label class="case" data-column="${c.column}"><input type="radio" name="case" value="${c.column}"><span class="case-judge">${esc(c.judge)}</span><span class="case-share">${c.phi}</span></label>`).join("")}
    </div>`;
  }).join("");
}

function walk(): string {
  return `<section class="walk sheet" aria-labelledby="walk-title">
    <h3 id="walk-title">Walk through the four dimensions</h3>
    <p class="muted">Compare GPT-3.5 and GPT-4 on one dimension at a time. Playback pauses when you leave the tab.</p>
    <div class="walk-controls">
      <button id="play" class="button" type="button">Play</button>
      <button id="pause" class="button" type="button">Pause</button>
      <button id="reset" class="button" type="button">Reset</button>
    </div>
    <ol class="walk-steps">
      ${DIMENSION_ORDER.map((code, i) => `<li><button id="step-${i + 1}" class="step" type="button" data-step="${i}">${cap(data.cases.find((c) => c.dimension_code === code)!.dimension)}</button></li>`).join("")}
    </ol>
    <p id="playstate" class="playstate" aria-live="polite">Not started</p>
  </section>`;
}

function bench(): string {
  return `<section id="bench" tabindex="-1" class="section" aria-labelledby="bench-title">
    <h2 id="bench-title">Judge bench: the eight G-Eval columns on ${v("C1", "70")} held-out articles</h2>
    <p class="lede">Pick a judge column, read its evidence, compare it with a second column, then export the comparison. The bundled checker, website/tools/check_export.py, accepts an export only when every value, claim id and the data hash match this page's data.</p>
    <div class="bench">
      <fieldset class="case-list">
        <legend>Judge column</legend>
        ${caseList()}
      </fieldset>
      <div class="bench-main">
        <p id="bench-status" class="sr-only" role="status" aria-atomic="true"></p>
        <div class="compare-row">
          <label for="compare">Compare with</label>
          <select id="compare"></select>
        </div>
        <div class="pair">
          <article id="evidence" class="sheet evidence" aria-labelledby="evidence-title"></article>
          <article id="comparison" class="sheet evidence" aria-labelledby="compare-title"></article>
        </div>
        <div id="difference" class="difference-row"></div>
        <div class="export-row">
          <button id="export" class="button primary" type="button">Export this comparison</button>
          <p class="muted">A JSON file with both columns, the difference when one exists, the claim ids, the package version and the data sha256</p>
        </div>
        ${walk()}
      </div>
    </div>
  </section>`;
}

const fact = (label: string, value: string): string => `<div class="fact"><dt>${label}</dt><dd>${value}</dd></div>`;

function evidenceSheet(c: JudgeCase, titleId: string): string {
  const ids = [...new Set(Object.values(c.claims))];
  return `<p class="role-tag">${ROLE_TAG[c.role] ?? cap(c.role)}</p>
    <h3 id="${titleId}">${esc(c.judge)}, ${esc(c.dimension)}</h3>
    ${rule(c)}
    <dl class="facts">
      ${fact("Run-noise share", c.phi)}
      ${fact("Exact 95% interval", `${c.lo} to ${c.hi}`)}
      ${fact("Reading under the sealed rule", esc(readingText(c)))}
      ${fact(`Articles for alpha ${v(c.claims.dstudy, ".90")}, one run`, c.alpha_1run)}
      ${fact(`Articles for alpha ${v(c.claims.dstudy, ".90")}, two runs averaged`, c.alpha_2run)}
    </dl>
    <p class="meaning">${esc(meaning(c))}</p>
    <p class="source-note">Claims ${ids.join(", ")}. Source: <code>${esc(c.source)}</code></p>`;
}

function differenceBlock(a: JudgeCase, b: JudgeCase): string {
  const d = differenceFor(a, b);
  if (!d) return `<p class="difference muted">No difference interval exists for this pair. The protocol computed one only for the same dimension across the two judges.</p>`;
  return `<p class="difference"><span class="label">GPT-3.5 minus GPT-4, ${esc(d.dimension)}</span> ${d.mean}, article bootstrap 95% interval ${d.lo} to ${d.hi} (mean over resamples, claim ${d.claim})</p>`;
}

function renderBench(announce = false): void {
  const a = caseOf(selected), b = caseOf(compared);
  document.querySelectorAll<HTMLInputElement>("input[name=case]").forEach((r) => { r.checked = r.value === selected; });
  document.querySelectorAll<HTMLElement>(".case").forEach((l) => l.classList.toggle("is-selected", l.dataset.column === selected));
  const select = document.querySelector<HTMLSelectElement>("#compare")!;
  if (select.dataset.selectedColumn !== selected) {
    select.replaceChildren(...data.cases.filter((c) => c.column !== selected)
      .map((c) => new Option(`${c.judge}, ${c.dimension} (${c.phi})`, c.column)));
    select.dataset.selectedColumn = selected;
  }
  select.value = compared;
  document.querySelector("#evidence")!.innerHTML = evidenceSheet(a, "evidence-title");
  document.querySelector("#comparison")!.innerHTML = evidenceSheet(b, "compare-title");
  document.querySelector("#difference")!.innerHTML = differenceBlock(a, b);
  document.querySelector("#bench-status")!.textContent = announce ? `${a.judge}, ${a.dimension}: ${a.phi} run-noise share. Compared with ${b.judge}, ${b.dimension}: ${b.phi}.` : "";
  document.querySelectorAll<HTMLButtonElement>(".step").forEach((s) => {
    const code = DIMENSION_ORDER[Number(s.dataset.step)];
    const on = a.dimension_code === code && b.dimension_code === code && a.judge === "GPT-3.5" && b.judge === "GPT-4";
    if (on) s.setAttribute("aria-current", "step"); else s.removeAttribute("aria-current");
  });
}

function choose(column: string, other?: string, announce = true): void {
  selected = column;
  const valid = other && other !== column && data.cases.some((c) => c.column === other);
  compared = valid ? other! : partnerOf(caseOf(column));
  renderBench(announce);
  writePrefs(PREF_KEY, { selected, compared });
}

function stepLabel(i: number): string {
  return `step ${i + 1} of ${DIMENSION_ORDER.length}, ${data.cases.find((c) => c.dimension_code === DIMENSION_ORDER[i])!.dimension}`;
}

function setupPlayback(): void {
  const playstate = document.querySelector<HTMLElement>("#playstate")!;
  const play = document.querySelector<HTMLButtonElement>("#play")!;
  const pause = document.querySelector<HTMLButtonElement>("#pause")!;
  const syncMotion = (): void => { play.hidden = reducedMotion.matches; pause.hidden = reducedMotion.matches; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  playback = new Playback(DIMENSION_ORDER.length, 1800, (i) => {
    currentStep = i;
    const code = DIMENSION_ORDER[i];
    choose(`G-EVAL-3.5-${code}`, `G-EVAL-4-${code}`, false);
  }, (s) => {
    const text = s === "playing" ? `Playing, ${stepLabel(currentStep)}` : s === "paused" ? `Paused at ${stepLabel(currentStep)}` : `Done, ${stepLabel(currentStep)}`;
    playstate.textContent = cap(text);
    play.setAttribute("aria-pressed", String(s === "playing"));
  });
  play.addEventListener("click", () => {
    if (currentStep >= DIMENSION_ORDER.length - 1) playback!.reset();
    playback!.jump(currentStep);
    playback!.play();
  });
  pause.addEventListener("click", () => playback!.pause());
  document.querySelector("#reset")!.addEventListener("click", () => { currentStep = 0; playback!.reset(); });
  document.querySelectorAll<HTMLButtonElement>(".step").forEach((s) => s.addEventListener("click", () => {
    playback!.pause();
    playback!.jump(Number(s.dataset.step));
    playstate.textContent = cap(`Showing ${stepLabel(currentStep)}`);
  }));
}

function exportComparison(): void {
  const a = caseOf(selected), b = caseOf(compared);
  const diff = differenceFor(a, b);
  const ids = [...new Set([...Object.values(a.claims), ...Object.values(b.claims), ...(diff ? [diff.claim] : [])])]
    .sort((x, y) => Number(x.slice(1)) - Number(y.slice(1)));
  downloadJson(`study-011-${a.column}-vs-${b.column}.json`,
    { kind: "judge-bench comparison", selected: a, compared: b, difference: diff, reading_rule: data.rule.text }, data, ids);
}

// The ledger groups every claim under the setting it is about; a claim missing from the groups still shows, under its own heading.
function evidenceLedger(): string {
  const n = v("C1", "70");
  const groups: [string, string[]][] = [
    [`GPT-3.5 consistency, ${n} held-out articles`, ["C1", "C2", "C3", "C5", "C6", "C7", "C12", "C18", "C20"]],
    [`GPT-4 consistency, the same summaries and ${n} articles`, ["C8"]],
    [`Exploratory: the other G-Eval columns, ${n} held-out articles`, ["C9", "C11", "C22", "C23"]],
    [`Pipeline controls and checks, ${n} held-out articles`, ["C10", "C15", "C16"]],
    [`Baseline on ${v("C13", "30")} development articles`, ["C13", "C14"]],
    [`Before the seal: ${v("C4", "30")} development articles and ${v("C17", "17")} systems`, ["C4", "C17"]],
    ["Prior work and what was not run", ["C19", "C21"]],
  ];
  const placed = new Set(groups.flatMap(([, ids]) => ids));
  const rest = data.claims.map((c) => c.id).filter((id) => !placed.has(id));
  if (rest.length) groups.push(["Claims not yet grouped by setting", rest]);
  return groups.map(([title, ids]) => `<h3>${esc(title)}</h3>${claimList(ids)}`).join("");
}

function disclosures(): string {
  return `<section class="section" aria-labelledby="more-title">
    <h2 id="more-title">Details, evidence and sources</h2>
    <details id="d-application"><summary>Application: how the judge bench works</summary>
      <p>The column list holds the eight G-Eval judge columns, grouped by dimension, each with its run-noise share. Choosing one fills the evidence sheet: the split rule, the share and its exact interval, the reading under the sealed rule, the articles the variance components say alpha needs with one run and with two runs averaged, the claim ids and the source pointer into the results file. The compare picker defaults to the other judge on the same dimension, the only pairs for which the protocol computed a difference interval. The walk-through steps through the four dimensions. The export is a JSON file. Run python3 website/tools/check_export.py on it to confirm its values, claim ids and data hash.</p>
    </details>
    <details id="d-extension"><summary>Extension: protocol, controls and checks</summary>
      <p>The protocol was written and sealed before any held-out score was read. Hypothesis: for G-Eval with GPT-3.5 on consistency, run-to-run noise is the larger part of the article-level error. Reading rule, as stored with the results: ${esc(data.rule.text)}. The other seven G-Eval columns get the same reading as exploratory secondary measures, with no multiplicity adjustment.</p>
      <h3>Development estimate: GPT-3.5 consistency on ${v("C4", "30")} development articles</h3>
      ${claimList(["C4"])}
      <h3>Design change before the seal: the system-by-run share at ${v("C17", "17")} systems</h3>
      ${claimList(["C17"])}
      <h3>Pipeline controls on the ${v("C1", "70")} held-out articles</h3>
      ${claimList(["C10"])}
      <h3>Checks on the held-out results: validator and clean rerun</h3>
      ${claimList(["C15", "C16"])}
      <h3>Prior work on LLM judges and generalizability theory</h3>
      ${claimList(["C19"])}
    </details>
    <details id="d-exploratory"><summary>Exploratory: the other seven G-Eval columns</summary>
      <h3>Exploratory readings: G-Eval coherence, consistency, fluency and relevance, ${v("C1", "70")} held-out articles</h3>
      ${claimList(["C11", "C22", "C9", "C23"])}
    </details>
    <details id="d-reproduction"><summary>Reproduction: the baseline on development articles</summary>
      <p>Before the extension, the paper's stability and coefficient alpha were recomputed on the development articles and compared with values printed in the paper's text and read from its figures, within tolerances written down before the run. The estimators were reimplemented from the paper's equations, because the released code carries no license.</p>
      ${claimList(["C13", "C14"])}
    </details>
    <details id="d-methods"><summary>Methods and limits</summary>
      <p>Scores are normalized per column and run as in the paper's appendix (inverse normal of the empirical distribution, then standardized). A random-effects analysis of variance of the fully crossed systems by articles by runs design gives the variance components. The exact interval for the share assumes normal random effects. An article bootstrap and the share on raw scores check that assumption. With one score per system, article and run, the residual also holds any system-by-article-by-run interaction, so a change in the judge between runs that moved particular summaries would count as noise. Most automatic metric columns have identical runs, so their share is zero by construction and says nothing about noise. The bench shows only the G-Eval columns.</p>
      <h3>Limits: what two released GPT-3.5 runs can say</h3>
      ${claimList(["C18", "C20"])}
      <h3>Not run</h3>
      ${claimList(["C21"])}
    </details>
    <details id="d-evidence"><summary>Evidence: every claim with its evidence label</summary>
      ${evidenceLedger()}
      <p class="muted">Data sha256 <code>${esc(data.data_sha256)}</code>, computed over <code>data.json</code> with its <code>data_sha256</code> field removed and serialized by Python's <code>json.dumps</code> with sorted keys, not over the file as saved. Package version ${esc(data.package_version)}.</p>
    </details>
    <details id="d-sources"><summary>Sources and licenses</summary>
      <ul class="plain">
        <li><a href="https://aclanthology.org/2023.emnlp-main.676.pdf">The paper on the ACL Anthology</a>, the version of record read in full for this study.</li>
        <li><a href="https://github.com/isle-dev/MetricEval">The MetricEval repository</a> has no license file. Its code and combined data file were used only privately; the estimators were reimplemented from the paper's equations, and only computed statistics are published here.</li>
        <li>The expert ratings and system summaries trace to <a href="https://github.com/Yale-LILY/SummEval">SummEval</a> (MIT). G-Eval is from <a href="https://github.com/nlpyang/geval">the G-Eval repository</a> (MIT); whether the released scores came from it is not known.</li>
        <li>Type: Libre Franklin, SIL Open Font License 1.1, license text in fonts/OFL-LICENSE.</li>
        <li>The design review used the Unslop signs list by Damir Sokolovsky (CC BY 4.0) as a checklist; no code or text from it is on this page.</li>
      </ul>
    </details>
  </section>`;
}

function render(d: StudyData): void {
  data = d;
  claims = new Map(d.claims.map((c) => [c.id, c]));
  app.innerHTML = `${hero()}${paperHalf()}${ourHalf()}${bench()}${disclosures()}`;
  const prefs = readPrefs(PREF_KEY, { selected, compared });
  const known = (col: unknown): col is string => typeof col === "string" && d.cases.some((c) => c.column === col);
  const startSel = known(prefs.selected) ? prefs.selected : "G-EVAL-3.5-CON";
  const startCmp = known(prefs.compared) && prefs.compared !== startSel ? prefs.compared : undefined;
  selected = startSel;
  compared = startCmp ?? partnerOf(caseOf(startSel));
  renderBench();
  document.querySelectorAll<HTMLInputElement>("input[name=case]").forEach((r) => r.addEventListener("change", () => {
    playback?.pause();
    choose(r.value);
  }));
  document.querySelector<HTMLSelectElement>("#compare")!.addEventListener("change", (e) => {
    playback?.pause();
    choose(selected, (e.target as HTMLSelectElement).value);
  });
  document.querySelector("#export")!.addEventListener("click", exportComparison);
  setupPlayback();
}

async function start(): Promise<void> {
  status.classList.remove("sr-only");
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const d = await loadData();
    render(d);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.classList.add("sr-only");
  } catch {
    app.hidden = true;
    app.innerHTML = "";
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
