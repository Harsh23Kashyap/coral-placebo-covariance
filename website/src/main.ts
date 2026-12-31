import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";

interface Claim { id: string; text: string; display_values: string[]; label: string; evidence: string[] }
interface Contrast { id: string; name: string; short: string; arms: Arm[]; basis: string; label: string; estimate: string; low: string; high: string; claim_ids: string[]; source: string }
type Arm = "coral" | "placebo" | "none";
type Data = Omit<StudyData, "claims"> & { claims: Claim[]; contrasts: Contrast[]; margin: string; decision: string };

const PREFS_KEY = "coral-compare-prefs";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const esc = (s: string) => s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]!);
const arrows = (s: string) => esc(s).replace(/-&gt;/g, "→");

const ARM_NAME: Record<Arm, string> = { coral: "CORAL, target covariance", placebo: "CORAL, wrong-domain covariance", none: "no adaptation" };
const ARM_SHAPE: Record<Arm, string> = {
  none: '<ellipse cx="12" cy="8" rx="9" ry="3.6" transform="rotate(-28 12 8)"/>',
  coral: '<ellipse cx="12" cy="8" rx="9" ry="3.6" transform="rotate(24 12 8)"/>',
  placebo: '<ellipse cx="12" cy="8" rx="9" ry="3.2" transform="rotate(78 12 8)" stroke-dasharray="2.4 2"/>',
};
const key = (arm: Arm) => `<svg class="armkey armkey-${arm}" viewBox="0 0 24 16" width="24" height="16" aria-hidden="true" focusable="false">${ARM_SHAPE[arm]}</svg>`;
const armLabel = (arm: Arm) => `<span class="arm">${key(arm)}<span>${ARM_NAME[arm]}</span></span>`;

function claimP(claims: Map<string, Claim>, id: string, cls = ""): string {
  const c = claims.get(id)!;
  return `<p class="claim ${cls}" data-claim="${c.id}">${arrows(c.text)} <span class="tag">${esc(c.label)}, ${c.id}</span></p>`;
}

// Interval strip on a fixed scale; the zero and margin lines repeat in every row so the rows read as one chart.
const SCALE = { min: -0.2, max: 2.2 };
const xPct = (v: number) => ((v - SCALE.min) / (SCALE.max - SCALE.min)) * 100;
function strip(k: Contrast, margin: number): string {
  const lo = xPct(+k.low), hi = xPct(+k.high), est = xPct(+k.estimate);
  const grid = [0.5, 1.5, 2].map((g) => `<line class="grid" x1="${xPct(g)}" x2="${xPct(g)}" y1="0" y2="24"/>`).join("");
  return `<svg class="strip" viewBox="0 0 100 24" preserveAspectRatio="none" aria-hidden="true" focusable="false">${grid}
    <line class="zero" x1="${xPct(0)}" x2="${xPct(0)}" y1="0" y2="24"/>
    <line class="margin" x1="${xPct(margin)}" x2="${xPct(margin)}" y1="0" y2="24"/>
    <line class="ci" x1="${lo}" x2="${hi}" y1="12" y2="12"/>
    <rect class="est" x="${est - 0.7}" y="5" width="1.4" height="14"/></svg>`;
}

const nbHyphen = (html: string) => html.replace(/(\d)-(point|trial|shift)/g, "$1\u2011$2");

function inside(k: Contrast, margin: number): boolean { return +k.low > -margin && +k.high < margin; }

function render(data: Data): void {
  const claims = new Map(data.claims.map((c) => [c.id, c]));
  const contrasts = new Map(data.contrasts.map((k) => [k.id, k]));
  const margin = +data.margin;
  const saved = contrasts.get("target-vs-wrong")!;

  // A non-breaking hyphen keeps "3.0-point" on one line and reads as one number.
  app.innerHTML = nbHyphen(`
  <section class="hero" aria-labelledby="question">
    <div class="hero-text">
      <h1 id="question">How much accuracy does CORAL gain from the target’s own covariance?</h1>
      <p class="lead">CORAL (Sun, Feng and Saenko) adapts a classifier to a new image domain by matching second-order statistics: it whitens the source features and re-colors them with the target's covariance. The paper's Table 1 reports 12-shift averages on Office-Caltech10 of 46.7 for CORAL and 37.8 for no adaptation.</p>
      <p>We asked whether a covariance from the wrong domain does almost as well. In our run of 240 trials on the same 12 shifts, the target's covariance beat a wrong domain's by ${saved.estimate} points (95 percent interval ${saved.low} to ${saved.high}). The registered prediction was a drop of at least ${data.margin} point. The interval sits inside that margin, so the registered decision is a tie.</p>
      <p>In our reproduction with a linear SVM, the ordering the paper reports held: CORAL beat no adaptation on 12 of 12 shifts.</p>
      <p class="actions"><a class="button primary" href="#compare">Compare the contrasts</a> <a class="quiet-link" href="#checks">How each number was checked</a></p>
    </div>
    <figure class="saved" aria-labelledby="saved-title">
      <h2 class="eyebrow" id="saved-title">Saved comparison from our 240-trial run</h2>
      <p class="saved-pair">${armLabel("coral")} <span class="vs">against</span> ${armLabel("placebo")}</p>
      <p class="figure-big"><span class="num">${saved.estimate}</span> points</p>
      <p class="muted">95 percent interval ${saved.low} to ${saved.high}, ${esc(saved.basis)}</p>
      <div class="strip-row solo">${strip(saved, margin)}</div>
      <figcaption class="muted">Solid line: no difference. Dashed line: the registered ${data.margin}-point margin. The interval sits inside it, so this is a tie. Label: ${esc(saved.label)}.</figcaption>
    </figure>
  </section>

  <section id="paper" class="band" aria-labelledby="paper-h">
    <h2 id="paper-h">The paper: CORAL on Office-Caltech10, Table 1</h2>
    <div class="split">
      <div class="prose">
        <p>The paper set out to show that unsupervised domain adaptation can be "frustratingly easy". CORAL computes one covariance per domain, applies a whitening and re-coloring transform to the labeled source features, and then trains an ordinary classifier on them. There are no target labels and no hyperparameters beyond a small regularizer.</p>
        <p>Its first benchmark is the 12 shifts among four image domains of office objects, with SURF bag-of-words features: Amazon catalog photos (A), Caltech images (C), DSLR photos (D) and webcam captures (W).</p>
        <p>Table 1 reports 12-shift averages of 46.7 for CORAL and 37.8 for no adaptation, a gap of 8.9 points, with a linear SVM as the base classifier.</p>
      </div>
      <figure class="schematic" aria-labelledby="schem-cap">
        <div class="schematic-live">
          <svg class="schem" viewBox="0 0 240 160" role="img" aria-labelledby="step-caption">
            <ellipse class="target-ref" cx="120" cy="80" rx="70" ry="28" transform="rotate(24 120 80)"/>
            <g class="mover" data-step="0"><ellipse cx="120" cy="80" rx="70" ry="70"/></g>
          </svg>
          <p id="step-caption" class="caption" aria-live="polite"></p>
          <div class="schem-controls">
            <button id="play" type="button">Play the four steps</button>
            <button id="pause" type="button" disabled>Pause</button>
            <span id="playstate" class="muted">Ready</span>
          </div>
          <ol class="steps" aria-label="Alignment steps">
            ${["Source", "Whitened", "Target color", "Wrong-domain color"].map((s, i) => `<li><button type="button" class="step" data-step="${i}" aria-pressed="false">${s}</button></li>`).join("")}
          </ol>
        </div>
        <ol class="schematic-static" aria-label="Alignment steps, static">
          ${STEPS.map((s, i) => `<li><svg viewBox="0 0 240 160" aria-hidden="true" focusable="false"><ellipse class="target-ref" cx="120" cy="80" rx="70" ry="28" transform="rotate(24 120 80)"/><ellipse class="still${i === 3 ? " wrong" : ""}" cx="120" cy="80" rx="${s.rx}" ry="${s.ry}" transform="rotate(${s.rot} 120 80)"/></svg><span>${s.text}</span></li>`).join("")}
        </ol>
        <figcaption id="schem-cap" class="muted">Schematic, not measured covariances. The first three steps follow the paper's covariance illustration, and the fourth is our placebo arm. The grey outline is the target's shape.</figcaption>
      </figure>
    </div>
  </section>

  <section id="reproduction" class="band" aria-labelledby="repro-h">
    <h2 id="repro-h">Our reproduction against Table 1: the same 12 shifts, a linear SVM in every arm</h2>
    <div class="prose">
      <p>We reimplemented CORAL in Python and ran it on the SURF features shipped with the released code. The paper describes a linear SVM, so every arm here uses one, with C chosen by cross-validation on the source.</p>
      ${claimP(claims, "C6")}
      ${claimP(claims, "C8")}
      <p>We read the higher baseline as a difference in setup: the released code calls LIBSVM without a kernel flag, and LIBSVM then defaults to an RBF kernel, while our baseline is linear. The CORAL gains in our extension are therefore measured against a linear no-adaptation baseline.</p>
      <h3>Development slice: the released code's RBF kernel</h3>
      ${claimP(claims, "C9")}
    </div>
  </section>

  <section id="extension" class="band" aria-labelledby="ext-h">
    <h2 id="ext-h">Our extension: CORAL with a wrong domain's covariance, 240 trials</h2>
    <div class="prose">
      <p>The placebo arm runs the same whitening and re-coloring, but takes the covariance from a domain that is neither the source nor the target, with no more images than the target has. If the target's own statistics matter, the placebo should lose clearly.</p>
      <p class="arms">${armLabel("none")} ${armLabel("coral")} ${armLabel("placebo")}</p>
      ${["C1", "C2", "C3", "C4", "C7"].map((id) => claimP(claims, id)).join("")}
      <h3>Against no adaptation in the same 240 trials, linear SVM</h3>
      ${claimP(claims, "C5")}
      <p>Both gains are against our linear no-adaptation baseline; the reproduction section above shows how that baseline differs from the paper's.</p>
      <h3>The same run without D→A and D→C</h3>
      ${claimP(claims, "C10")}
      <h3>Chosen regularization in the 240-trial run</h3>
      ${claimP(claims, "C11")}
    </div>
  </section>

  <section id="compare" class="band app" aria-labelledby="cmp-h">
    <h2 id="cmp-h">Compare two contrasts from the 240-trial run</h2>
    <p class="prose">Pick two contrasts. Each row is a measured difference in accuracy, in points, with its 95 percent interval. The ${data.margin}-point margin was registered for the first contrast; the other rows are drawn against it for scale.</p>
    <div class="pickers">
      <label for="pick-a">Contrast A <select id="pick-a">${data.contrasts.map((k) => `<option value="${k.id}">${arrows(k.short)}</option>`).join("")}</select></label>
      <button id="swap" type="button">Swap A and B</button>
      <label for="pick-b">Contrast B <select id="pick-b">${data.contrasts.map((k) => `<option value="${k.id}">${arrows(k.short)}</option>`).join("")}</select></label>
    </div>
    <p id="pair-status" class="muted pair-status" aria-live="polite"></p>
    <div class="forest" role="list" aria-label="All four contrasts on one scale">
      ${data.contrasts.map((k) => `
      <div class="forest-row" role="listitem" data-id="${k.id}">
        <p class="forest-label"><span class="pick-mark" data-mark="${k.id}"></span> ${arrows(k.name)}</p>
        <div class="strip-row">${strip(k, margin)}</div>
        <p class="forest-value"><span class="num">${k.estimate}</span> <span class="muted">(${k.low} to ${k.high})</span></p>
      </div>`).join("")}
    </div>
    <p class="muted legend">Solid line: no difference. Dashed line: the ${data.margin}-point margin. Bars: 95 percent intervals; the mark is the estimate.</p>
    <div class="table-wrap scroll-region" role="region" aria-label="Side-by-side comparison" tabindex="0">
      <table class="compare">
        <caption class="visually-hidden">Contrast A and contrast B side by side</caption>
        <thead><tr><th scope="col">Field</th><th scope="col">Contrast A</th><th scope="col">Contrast B</th></tr></thead>
        <tbody>
          <tr><th scope="row">Arms</th><td id="row-a-arms"></td><td id="row-b-arms"></td></tr>
          <tr><th scope="row">Estimate, points</th><td id="row-a-estimate" class="num"></td><td id="row-b-estimate" class="num"></td></tr>
          <tr><th scope="row">95 percent interval</th><td id="row-a-interval" class="num"></td><td id="row-b-interval" class="num"></td></tr>
          <tr><th scope="row">Against the ${data.margin}-point margin</th><td id="row-a-margin"></td><td id="row-b-margin"></td></tr>
          <tr><th scope="row">Basis</th><td id="row-a-basis"></td><td id="row-b-basis"></td></tr>
          <tr><th scope="row">Label</th><td id="row-a-label"></td><td id="row-b-label"></td></tr>
          <tr><th scope="row">Evidence</th><td id="row-a-evidence"></td><td id="row-b-evidence"></td></tr>
        </tbody>
      </table>
    </div>
    <p class="actions"><button id="export" type="button" class="primary">Download this comparison</button> <span class="muted">JSON with the data hash and claim ids; website/tools/check_export.py checks it.</span></p>
  </section>

  <section id="checks" class="band" aria-labelledby="checks-h">
    <h2 id="checks-h">Checks on the 240-trial run</h2>
    <div class="prose">${claimP(claims, "C12")}${claimP(claims, "C13")}
      <h3>Not run</h3>${claimP(claims, "C14")}</div>
  </section>

  <section class="band disclosures" aria-label="Methods, evidence and sources">
    <details id="methods"><summary>Methods and limits</summary><div class="disclosure-body prose">
      <p>Each trial samples a labeled source set and tests on the whole target domain. No adaptation trains on the source features as they are. CORAL whitens the source features with the source covariance and re-colors them with the target covariance. The placebo re-colors with the covariance of a domain that is neither source nor target and averages over both such domains. The primary endpoint is the 12-shift mean of per-trial CORAL accuracy minus placebo accuracy.</p>
      <p>Limits: one benchmark and 12 shifts that share domains, so the result is claimed for these shifts only. A linear SVM in every arm; the placebo test was not run with the released code's RBF baseline, its precomputed-kernel CORAL or deep features. The rerun reused the same locked environment, so it does not test a rebuild.</p>
    </div></details>
    <details id="evidence"><summary>Evidence: every claim with its label and files</summary><div class="disclosure-body">
      <ul class="evidence-list">${data.claims.map((c) => `<li><p>${arrows(c.text)}</p><p class="tag">${esc(c.label)}, ${c.id}</p><ul class="files">${c.evidence.map((e) => `<li><code>${esc(e)}</code></li>`).join("")}</ul></li>`).join("")}</ul>
    </div></details>
    <details id="sources"><summary>Sources and licenses</summary><div class="disclosure-body prose">
      <p>Paper: Baochen Sun, Jiashi Feng and Kate Saenko, Return of Frustratingly Easy Domain Adaptation, AAAI 2016, <a href="https://arxiv.org/abs/1511.05547v2">arXiv 1511.05547v2</a>.</p>
      <p>Code: the authors' MATLAB release, <a href="https://github.com/VisionLearningGroup/CORAL">VisionLearningGroup/CORAL</a>, carries no license file, so none of it is copied here; CORAL was reimplemented in Python with numpy, scipy and scikit-learn.</p>
      <p>Data: the Office-Caltech10 SURF features shipped with that release; no license is stated, so they are used locally and not redistributed by this site.</p>
      <p>Design review: Unslop by Damir Sokolovsky, CC BY 4.0. Site tooling: Vite (MIT License) and TypeScript (Apache License).</p>
    </div></details>
  </section>`);

  setupCompare(data, contrasts);
  setupSchematic();
}

const STEPS = [
  { rot: -28, rx: 70, ry: 24, text: "Source features: their covariance has its own shape" },
  { rot: 0, rx: 46, ry: 46, text: "Whitened: the source covariance is removed" },
  { rot: 24, rx: 70, ry: 28, text: "Re-colored with the target covariance: CORAL" },
  { rot: 78, rx: 64, ry: 22, text: "Re-colored with a wrong domain's covariance: our placebo" },
];

function setupSchematic(): void {
  const mover = app.querySelector<SVGGElement>(".mover")!;
  const ellipse = mover.querySelector("ellipse")!;
  const caption = app.querySelector<HTMLElement>("#step-caption")!;
  const play = app.querySelector<HTMLButtonElement>("#play")!;
  const pause = app.querySelector<HTMLButtonElement>("#pause")!;
  const state = app.querySelector<HTMLElement>("#playstate")!;
  const stepButtons = [...app.querySelectorAll<HTMLButtonElement>(".step")];
  const show = (i: number) => {
    const s = STEPS[i];
    mover.style.transform = `rotate(${s.rot}deg) scale(${s.rx / 70}, ${s.ry / 70})`;
    ellipse.classList.toggle("wrong", i === 3);
    caption.textContent = s.text;
    stepButtons.forEach((b, j) => b.setAttribute("aria-pressed", String(j === i)));
  };
  const words = { playing: "Playing", paused: "Paused", done: "Done" } as const;
  const pb = new Playback(STEPS.length, 1400, show, (s) => {
    state.textContent = words[s];
    pause.disabled = s !== "playing";
    play.textContent = s === "done" ? "Play again" : "Play the four steps";
  });
  play.addEventListener("click", () => { if (play.textContent === "Play again") pb.reset(); pb.play(); });
  pause.addEventListener("click", () => pb.pause());
  stepButtons.forEach((b, i) => b.addEventListener("click", () => { pb.pause(); pb.jump(i); }));
  const applyMotion = () => { play.hidden = reducedMotion.matches; pause.hidden = reducedMotion.matches; };
  reducedMotion.addEventListener("change", applyMotion);
  applyMotion();
  show(0);
}

function setupCompare(data: Data, contrasts: Map<string, Contrast>): void {
  const margin = +data.margin;
  const pickA = app.querySelector<HTMLSelectElement>("#pick-a")!;
  const pickB = app.querySelector<HTMLSelectElement>("#pick-b")!;
  const live = app.querySelector<HTMLElement>("#pair-status")!;
  const fallback = { a: "target-vs-wrong", b: "coral-vs-none" };
  const prefs = readPrefs(PREFS_KEY, fallback);
  const valid = (id: unknown) => typeof id === "string" && contrasts.has(id);
  let a = valid(prefs.a) ? prefs.a : fallback.a;
  let b = valid(prefs.b) ? prefs.b : fallback.b;
  const fill = (side: "a" | "b", k: Contrast) => {
    const set = (field: string, html: string) => { app.querySelector<HTMLElement>(`#row-${side}-${field}`)!.innerHTML = html; };
    set("arms", `${armLabel(k.arms[0])} <span class="vs">against</span> ${armLabel(k.arms[1])}`);
    set("estimate", k.estimate);
    set("interval", `${k.low} to ${k.high}`);
    set("margin", inside(k, margin) ? "Inside: within the margin" : "Above the margin");
    set("basis", arrows(k.basis));
    set("label", esc(k.label));
    set("evidence", `<code>${esc(k.source)}</code><br>${k.claim_ids.join(", ")}`);
  };
  const update = () => {
    pickA.value = a; pickB.value = b;
    const ka = contrasts.get(a)!, kb = contrasts.get(b)!;
    fill("a", ka); fill("b", kb);
    app.querySelectorAll<HTMLElement>(".forest-row").forEach((row) => {
      const id = row.dataset.id!;
      row.classList.toggle("is-a", id === a);
      row.classList.toggle("is-b", id === b);
      row.querySelector<HTMLElement>(".pick-mark")!.textContent = id === a && id === b ? "A and B" : id === a ? "A" : id === b ? "B" : "";
    });
    live.textContent = `A: ${ka.name}. B: ${kb.name}.`.replace(/->/g, "→");
    writePrefs(PREFS_KEY, { a, b });
  };
  pickA.addEventListener("change", () => { a = pickA.value; update(); });
  pickB.addEventListener("change", () => { b = pickB.value; update(); });
  app.querySelector("#swap")!.addEventListener("click", () => { [a, b] = [b, a]; update(); });
  app.querySelector("#export")!.addEventListener("click", () => {
    const pick = (k: Contrast) => ({ id: k.id, name: k.name, estimate: k.estimate, low: k.low, high: k.high, label: k.label, source: k.source, claim_ids: k.claim_ids, interval_inside_margin: inside(k, margin) });
    const ka = contrasts.get(a)!, kb = contrasts.get(b)!;
    const ids = [...new Set([...ka.claim_ids, ...kb.claim_ids])];
    downloadJson("coral-contrast-comparison.json", { comparison: { a: pick(ka), b: pick(kb), margin: data.margin, decision: data.decision } }, data as unknown as StudyData, ids);
  });
  update();
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as unknown as Data;
    if (!Array.isArray(data.contrasts) || typeof data.margin !== "string") throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
