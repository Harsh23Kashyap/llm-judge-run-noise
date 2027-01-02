(function(){const t=document.createElement("link").relList;if(t&&t.supports&&t.supports("modulepreload"))return;for(const s of document.querySelectorAll('link[rel="modulepreload"]'))i(s);new MutationObserver(s=>{for(const n of s)if(n.type==="childList")for(const d of n.addedNodes)d.tagName==="LINK"&&d.rel==="modulepreload"&&i(d)}).observe(document,{childList:!0,subtree:!0});function a(s){const n={};return s.integrity&&(n.integrity=s.integrity),s.referrerPolicy&&(n.referrerPolicy=s.referrerPolicy),s.crossOrigin==="use-credentials"?n.credentials="include":s.crossOrigin==="anonymous"?n.credentials="omit":n.credentials="same-origin",n}function i(s){if(s.ep)return;s.ep=!0;const n=a(s);fetch(s.href,n)}})();async function N(){const e=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!e.ok)throw new Error(`HTTP ${e.status}`);const t=await e.json();if(t.schema!==1||!Array.isArray(t.claims)||!Array.isArray(t.cases)||t.cases.length===0||!Array.isArray(t.differences)||!t.rule)throw new Error("unexpected data shape");return t}function R(e,t,a,i){const s={schema:1,package_version:a.package_version,data_sha256:a.data_sha256,claim_ids:i,exported_at:new Date().toISOString(),...t},n=new Blob([JSON.stringify(s,null,1)],{type:"application/json"}),d=document.createElement("a");d.href=URL.createObjectURL(n),d.download=e,d.click(),URL.revokeObjectURL(d.href)}const x=window.matchMedia("(prefers-reduced-motion: reduce)");class I{constructor(t,a,i,s){this.steps=t,this.intervalMs=a,this.onStep=i,this.onState=s,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(x.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(t){this.step=Math.max(0,Math.min(t,this.steps-1)),this.onStep(this.step)}stop(t){window.clearInterval(this.timer),this.timer=void 0,this.onState(t)}}function H(e,t){try{const a=localStorage.getItem(e);if(!a)return t;const i=JSON.parse(a);return typeof i=="object"&&i!==null?{...t,...i}:t}catch{return t}}function B(e,t){try{localStorage.setItem(e,JSON.stringify(t))}catch{}}const p=document.querySelector("#status"),k=document.querySelector("#error"),$=document.querySelector("#app"),T="study-011-bench",f=["COH","CON","FLU","REL"],D={primary:"Primary endpoint","control judge":"Control judge",exploratory:"Exploratory reading"},o=e=>e.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;"),g=e=>e.charAt(0).toUpperCase()+e.slice(1),b=e=>Math.round(parseFloat(e)*1e3)/10;let r,P=new Map,u="G-EVAL-3.5-CON",v="G-EVAL-4-CON",m=1,h;function C(e){const t=P.get(e);if(!t)throw new Error(`missing claim ${e}`);return t}function c(e,t){if(!C(e).display_values.includes(t))throw new Error(`${t} is not a display value of ${e}`);return t}function y(e){const t=r.cases.find(a=>a.column===e);if(!t)throw new Error(`unknown column ${e}`);return t}function G(e){return r.cases.find(t=>t.dimension===e.dimension&&t.judge!==e.judge).column}function A(e,t){return e.dimension!==t.dimension||e.judge===t.judge?null:r.differences.find(a=>a.dimension===e.dimension)??null}function l(e){return`<ul class="claim-list">${e.map(t=>{const a=C(t);return`<li><p>${o(a.text)}</p><p class="claim-meta">Claim ${t}, ${o(a.label)}</p></li>`}).join("")}</ul>`}function M(e){return e.reading==="supported"?`Supported: the lower bound is above ${r.rule.high}`:e.reading==="contradicted"?`Contradicted: the upper bound is below ${r.rule.low}`:e.reading==="tie"?`Tie: the whole interval lies within ${r.rule.low} to ${r.rule.high}`:g(e.reading)}function F(e){return`${e.reading==="supported"?"Most of the error that alpha counts here is run-to-run noise.":e.reading==="contradicted"?"Most of the error that alpha counts here is system-by-article difference.":"Run noise and system-by-article differences are of similar size here."} More articles shrink both parts, while averaging runs shrinks only the noise. Averaging two runs changes the articles needed for alpha ${c(e.claims.dstudy,".90")} from ${e.alpha_1run} to ${e.alpha_2run}.`}function O(e){const t=b(e.phi),a=b(e.lo),i=b(e.hi),s=b(r.rule.low),n=b(r.rule.high),d=`${e.judge}, ${e.dimension}: run-noise share ${e.phi}, exact 95% interval ${e.lo} to ${e.hi}, reading ${e.reading}`;return`<div class="rule" role="img" aria-label="${o(d)}">
    <div class="rule-track">
      <span class="bracket" style="left:${a}%;width:${(i-a).toFixed(1)}%"></span>
      <span class="seg seg-noise" style="width:calc(${t}% - 1px)"></span>
      <span class="seg seg-rest" style="left:calc(${t}% + 1px);width:calc(${(100-t).toFixed(1)}% - 1px)"></span>
      <span class="notch" style="left:${s}%"></span>
      <span class="notch" style="left:${n}%"></span>
    </div>
    <div class="rule-scale" aria-hidden="true"><span class="tick-start">0</span><span style="left:${s}%">${r.rule.low}</span><span style="left:${n}%">${r.rule.high}</span><span class="tick-end">1</span></div>
  </div>`}function L(e){return`<div class="rule-block">
    <p class="rule-head"><span class="rule-name">${o(e.judge)}, ${o(e.dimension)}</span><span class="rule-value">${e.phi} <span class="muted">(${e.lo} to ${e.hi})</span></span></p>
    ${O(e)}
    <p class="rule-reading">${o(M(e))}</p>
  </div>`}function U(){return`<ul class="legend">
    <li><span class="swatch swatch-noise" aria-hidden="true"></span>Run-to-run noise, the part that averaging runs removes</li>
    <li><span class="swatch swatch-rest" aria-hidden="true"></span>System-by-article differences, which only more articles shrink</li>
    <li><span class="swatch swatch-bracket" aria-hidden="true"></span>Exact 95% interval of the noise share</li>
    <li><span class="swatch swatch-notch" aria-hidden="true"></span>Sealed reading boxes: below ${r.rule.low} contradicted, ${r.rule.low} to ${r.rule.high} tie, above ${r.rule.high} supported</li>
  </ul>`}function J(){const e=y("G-EVAL-3.5-CON"),t=y("G-EVAL-4-CON");return`<section class="hero" aria-labelledby="question">
    <div class="hero-text">
      <h1 id="question">How much of an LLM judge's article-level error is run-to-run noise?</h1>
      <p class="finding">Run-to-run noise accounted for <strong>84.0%</strong> of the article-level error counted by coefficient alpha for GPT-3.5 consistency scores, versus <strong>24.4%</strong> for GPT-4 on the same 70 articles.</p>
      <p class="actions"><a class="button primary" href="#bench">Compare the saved judge scores</a></p>
      <details>
        <summary>Study setup, intervals, and controls</summary>
        <p>Both judges scored summaries from 17 systems in two released runs. Prompts and decoding settings may differ between models.</p>
        <p>${o(C("C1").text)}</p>
        <p>${o(C("C2").text)}</p>
        <p>${o(C("C8").text)}</p>
        <p>The checks with identical runs, injected noise, and an injected system shift all passed.</p>
      </details>
    </div>
    <figure class="sheet hero-figure" aria-labelledby="hero-caption">
      ${L(e)}
      ${L(t)}
      ${U()}
      <figcaption id="hero-caption">Saved case: the same summaries and articles scored twice by each judge. Each bar is the article-level error that coefficient alpha counts, cut at the run-noise share.</figcaption>
    </figure>
  </section>`}function V(){return`<section class="section half" aria-labelledby="paper-title">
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
        <p>The case study uses SummEval news summaries from ${c("C1","17")} systems, with every automatic metric computed twice, including G-Eval with GPT-3.5 and with GPT-4 as the judge. Its advice: aggregate several runs for metrics with low stability, and use more test articles for metrics with low consistency.</p>
      </div>
      <div>
        <h3>Baseline: stability and consistency on ${c("C13","30")} development articles</h3>
        ${l(["C13","C14"])}
        <h3>Held-out repeat: stability of GPT-3.5 consistency on ${c("C1","70")} articles</h3>
        ${l(["C12"])}
        <h3>Not run: the factor analysis and new G-Eval runs</h3>
        ${l(["C21"])}
      </div>
    </div>
  </section>`}function z(){const e=c("C1","70");return`<section class="section half" aria-labelledby="ours-title">
    <h2 id="ours-title">Our extension: how much of alpha's article error is run noise</h2>
    <p class="lede">The paper's two fixes are separate: averaging runs for stability, more articles for consistency. Coefficient alpha treats the way a system's standing shifts from article to article as error, and that shift mixes system-by-article differences with run-to-run noise. More articles shrink both, while averaging runs shrinks only the noise. The run-noise share is phi = var_e / (var_si + var_e), estimated from a crossed systems by articles by runs analysis of variance of MetricEval's two released runs, on articles held out from all earlier work.</p>
    <div class="columns">
      <div>
        <h3>Primary result: GPT-3.5 consistency, ${e} held-out articles</h3>
        ${l(["C1","C2","C3"])}
      </div>
      <div>
        <h3>Averaging the two runs: GPT-3.5 consistency, ${e} held-out articles</h3>
        ${l(["C5","C6","C7"])}
        <h3>Control judge: GPT-4 consistency on the same summaries and ${e} articles</h3>
        ${l(["C8"])}
      </div>
    </div>
    <p class="muted">Exploratory readings for the other seven columns, the pipeline controls, the validator, the clean rerun and the limits are under Details, below the bench.</p>
  </section>`}function Y(){return f.map(e=>{const t=r.cases.filter(i=>i.dimension_code===e),a=t[0].dimension;return`<div class="case-group" role="group" aria-labelledby="grp-${e}">
      <p id="grp-${e}" class="group-label">${g(a)}</p>
      ${t.map(i=>`<label class="case" data-column="${i.column}"><input type="radio" name="case" value="${i.column}"><span class="case-judge">${o(i.judge)}</span><span class="case-share">${i.phi}</span></label>`).join("")}
    </div>`}).join("")}function W(){return`<section class="walk sheet" aria-labelledby="walk-title">
    <h3 id="walk-title">Walk through the four dimensions</h3>
    <p class="muted">Compare GPT-3.5 and GPT-4 on one dimension at a time. Playback pauses when you leave the tab.</p>
    <div class="walk-controls">
      <button id="play" class="button" type="button">Play</button>
      <button id="pause" class="button" type="button">Pause</button>
      <button id="reset" class="button" type="button">Reset</button>
    </div>
    <ol class="walk-steps">
      ${f.map((e,t)=>`<li><button id="step-${t+1}" class="step" type="button" data-step="${t}">${g(r.cases.find(a=>a.dimension_code===e).dimension)}</button></li>`).join("")}
    </ol>
    <p id="playstate" class="playstate" aria-live="polite">Not started</p>
  </section>`}function K(){return`<section id="bench" tabindex="-1" class="section" aria-labelledby="bench-title">
    <h2 id="bench-title">Judge bench: the eight G-Eval columns on ${c("C1","70")} held-out articles</h2>
    <p class="lede">Pick a judge column, read its evidence, compare it with a second column, then export the comparison. The bundled checker, website/tools/check_export.py, accepts an export only when every value, claim id and the data hash match this page's data.</p>
    <div class="bench">
      <fieldset class="case-list">
        <legend>Judge column</legend>
        ${Y()}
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
        ${W()}
      </div>
    </div>
  </section>`}const w=(e,t)=>`<div class="fact"><dt>${e}</dt><dd>${t}</dd></div>`;function j(e,t){const a=[...new Set(Object.values(e.claims))];return`<p class="role-tag">${D[e.role]??g(e.role)}</p>
    <h3 id="${t}">${o(e.judge)}, ${o(e.dimension)}</h3>
    ${O(e)}
    <dl class="facts">
      ${w("Run-noise share",e.phi)}
      ${w("Exact 95% interval",`${e.lo} to ${e.hi}`)}
      ${w("Reading under the sealed rule",o(M(e)))}
      ${w(`Articles for alpha ${c(e.claims.dstudy,".90")}, one run`,e.alpha_1run)}
      ${w(`Articles for alpha ${c(e.claims.dstudy,".90")}, two runs averaged`,e.alpha_2run)}
    </dl>
    <p class="meaning">${o(F(e))}</p>
    <p class="source-note">Claims ${a.join(", ")}. Source: <code>${o(e.source)}</code></p>`}function X(e,t){const a=A(e,t);return a?`<p class="difference"><span class="label">GPT-3.5 minus GPT-4, ${o(a.dimension)}</span> ${a.mean}, article bootstrap 95% interval ${a.lo} to ${a.hi} (mean over resamples, claim ${a.claim})</p>`:'<p class="difference muted">No difference interval exists for this pair. The protocol computed one only for the same dimension across the two judges.</p>'}function q(e=!1){const t=y(u),a=y(v);document.querySelectorAll("input[name=case]").forEach(s=>{s.checked=s.value===u}),document.querySelectorAll(".case").forEach(s=>s.classList.toggle("is-selected",s.dataset.column===u));const i=document.querySelector("#compare");i.dataset.selectedColumn!==u&&(i.replaceChildren(...r.cases.filter(s=>s.column!==u).map(s=>new Option(`${s.judge}, ${s.dimension} (${s.phi})`,s.column))),i.dataset.selectedColumn=u),i.value=v,document.querySelector("#evidence").innerHTML=j(t,"evidence-title"),document.querySelector("#comparison").innerHTML=j(a,"compare-title"),document.querySelector("#difference").innerHTML=X(t,a),document.querySelector("#bench-status").textContent=e?`${t.judge}, ${t.dimension}: ${t.phi} run-noise share. Compared with ${a.judge}, ${a.dimension}: ${a.phi}.`:"",document.querySelectorAll(".step").forEach(s=>{const n=f[Number(s.dataset.step)];t.dimension_code===n&&a.dimension_code===n&&t.judge==="GPT-3.5"&&a.judge==="GPT-4"?s.setAttribute("aria-current","step"):s.removeAttribute("aria-current")})}function S(e,t,a=!0){u=e,v=t&&t!==e&&r.cases.some(s=>s.column===t)?t:G(y(e)),q(a),B(T,{selected:u,compared:v})}function E(e){return`step ${e+1} of ${f.length}, ${r.cases.find(t=>t.dimension_code===f[e]).dimension}`}function Z(){const e=document.querySelector("#playstate"),t=document.querySelector("#play"),a=document.querySelector("#pause"),i=()=>{t.hidden=x.matches,a.hidden=x.matches};i(),x.addEventListener("change",i),h=new I(f.length,1800,s=>{m=s;const n=f[s];S(`G-EVAL-3.5-${n}`,`G-EVAL-4-${n}`,!1)},s=>{const n=s==="playing"?`Playing, ${E(m)}`:s==="paused"?`Paused at ${E(m)}`:`Done, ${E(m)}`;e.textContent=g(n),t.setAttribute("aria-pressed",String(s==="playing"))}),t.addEventListener("click",()=>{m>=f.length-1&&h.reset(),h.jump(m),h.play()}),a.addEventListener("click",()=>h.pause()),document.querySelector("#reset").addEventListener("click",()=>{m=0,h.reset()}),document.querySelectorAll(".step").forEach(s=>s.addEventListener("click",()=>{h.pause(),h.jump(Number(s.dataset.step)),e.textContent=g(`Showing ${E(m)}`)}))}function Q(){const e=y(u),t=y(v),a=A(e,t),i=[...new Set([...Object.values(e.claims),...Object.values(t.claims),...a?[a.claim]:[]])].sort((s,n)=>Number(s.slice(1))-Number(n.slice(1)));R(`study-011-${e.column}-vs-${t.column}.json`,{kind:"judge-bench comparison",selected:e,compared:t,difference:a,reading_rule:r.rule.text},r,i)}function ee(){const e=c("C1","70"),t=[[`GPT-3.5 consistency, ${e} held-out articles`,["C1","C2","C3","C5","C6","C7","C12","C18","C20"]],[`GPT-4 consistency, the same summaries and ${e} articles`,["C8"]],[`Exploratory: the other G-Eval columns, ${e} held-out articles`,["C9","C11","C22","C23"]],[`Pipeline controls and checks, ${e} held-out articles`,["C10","C15","C16"]],[`Baseline on ${c("C13","30")} development articles`,["C13","C14"]],[`Before the seal: ${c("C4","30")} development articles and ${c("C17","17")} systems`,["C4","C17"]],["Prior work and what was not run",["C19","C21"]]],a=new Set(t.flatMap(([,s])=>s)),i=r.claims.map(s=>s.id).filter(s=>!a.has(s));return i.length&&t.push(["Claims not yet grouped by setting",i]),t.map(([s,n])=>`<h3>${o(s)}</h3>${l(n)}`).join("")}function te(){return`<section class="section" aria-labelledby="more-title">
    <h2 id="more-title">Details, evidence and sources</h2>
    <details id="d-application"><summary>Application: how the judge bench works</summary>
      <p>The column list holds the eight G-Eval judge columns, grouped by dimension, each with its run-noise share. Choosing one fills the evidence sheet: the split rule, the share and its exact interval, the reading under the sealed rule, the articles the variance components say alpha needs with one run and with two runs averaged, the claim ids and the source pointer into the results file. The compare picker defaults to the other judge on the same dimension, the only pairs for which the protocol computed a difference interval. The walk-through steps through the four dimensions. The export is a JSON file. Run python3 website/tools/check_export.py on it to confirm its values, claim ids and data hash.</p>
    </details>
    <details id="d-extension"><summary>Extension: protocol, controls and checks</summary>
      <p>The protocol was written and sealed before any held-out score was read. Hypothesis: for G-Eval with GPT-3.5 on consistency, run-to-run noise is the larger part of the article-level error. Reading rule, as stored with the results: ${o(r.rule.text)}. The other seven G-Eval columns get the same reading as exploratory secondary measures, with no multiplicity adjustment.</p>
      <h3>Development estimate: GPT-3.5 consistency on ${c("C4","30")} development articles</h3>
      ${l(["C4"])}
      <h3>Design change before the seal: the system-by-run share at ${c("C17","17")} systems</h3>
      ${l(["C17"])}
      <h3>Pipeline controls on the ${c("C1","70")} held-out articles</h3>
      ${l(["C10"])}
      <h3>Checks on the held-out results: validator and clean rerun</h3>
      ${l(["C15","C16"])}
      <h3>Prior work on LLM judges and generalizability theory</h3>
      ${l(["C19"])}
    </details>
    <details id="d-exploratory"><summary>Exploratory: the other seven G-Eval columns</summary>
      <h3>Exploratory readings: G-Eval coherence, consistency, fluency and relevance, ${c("C1","70")} held-out articles</h3>
      ${l(["C11","C22","C9","C23"])}
    </details>
    <details id="d-reproduction"><summary>Reproduction: the baseline on development articles</summary>
      <p>Before the extension, the paper's stability and coefficient alpha were recomputed on the development articles and compared with values printed in the paper's text and read from its figures, within tolerances written down before the run. The estimators were reimplemented from the paper's equations, because the released code carries no license.</p>
      ${l(["C13","C14"])}
    </details>
    <details id="d-methods"><summary>Methods and limits</summary>
      <p>Scores are normalized per column and run as in the paper's appendix (inverse normal of the empirical distribution, then standardized). A random-effects analysis of variance of the fully crossed systems by articles by runs design gives the variance components. The exact interval for the share assumes normal random effects. An article bootstrap and the share on raw scores check that assumption. With one score per system, article and run, the residual also holds any system-by-article-by-run interaction, so a change in the judge between runs that moved particular summaries would count as noise. Most automatic metric columns have identical runs, so their share is zero by construction and says nothing about noise. The bench shows only the G-Eval columns.</p>
      <h3>Limits: what two released GPT-3.5 runs can say</h3>
      ${l(["C18","C20"])}
      <h3>Not run</h3>
      ${l(["C21"])}
    </details>
    <details id="d-evidence"><summary>Evidence: every claim with its evidence label</summary>
      ${ee()}
      <p class="muted">Data sha256 <code>${o(r.data_sha256)}</code>, computed over <code>data.json</code> with its <code>data_sha256</code> field removed and serialized by Python's <code>json.dumps</code> with sorted keys, not over the file as saved. Package version ${o(r.package_version)}.</p>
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
  </section>`}function se(e){r=e,P=new Map(e.claims.map(n=>[n.id,n])),$.innerHTML=`${J()}${V()}${z()}${K()}${te()}`;const t=H(T,{selected:u,compared:v}),a=n=>typeof n=="string"&&e.cases.some(d=>d.column===n),i=a(t.selected)?t.selected:"G-EVAL-3.5-CON",s=a(t.compared)&&t.compared!==i?t.compared:void 0;u=i,v=s??G(y(i)),q(),document.querySelectorAll("input[name=case]").forEach(n=>n.addEventListener("change",()=>{h?.pause(),S(n.value)})),document.querySelector("#compare").addEventListener("change",n=>{h?.pause(),S(u,n.target.value)}),document.querySelector("#export").addEventListener("click",Q),Z()}async function _(){p.classList.remove("sr-only"),p.setAttribute("aria-busy","true"),p.textContent="Loading saved results",k.hidden=!0;try{const e=await N();se(e),$.hidden=!1,$.setAttribute("data-ready",""),p.setAttribute("aria-busy","false"),p.textContent="Saved results loaded",p.classList.add("sr-only")}catch{$.hidden=!0,$.innerHTML="",p.setAttribute("aria-busy","false"),p.textContent="",k.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{_()});_();
