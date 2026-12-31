(function(){const a=document.createElement("link").relList;if(a&&a.supports&&a.supports("modulepreload"))return;for(const s of document.querySelectorAll('link[rel="modulepreload"]'))i(s);new MutationObserver(s=>{for(const t of s)if(t.type==="childList")for(const r of t.addedNodes)r.tagName==="LINK"&&r.rel==="modulepreload"&&i(r)}).observe(document,{childList:!0,subtree:!0});function o(s){const t={};return s.integrity&&(t.integrity=s.integrity),s.referrerPolicy&&(t.referrerPolicy=s.referrerPolicy),s.crossOrigin==="use-credentials"?t.credentials="include":s.crossOrigin==="anonymous"?t.credentials="omit":t.credentials="same-origin",t}function i(s){if(s.ep)return;s.ep=!0;const t=o(s);fetch(s.href,t)}})();async function k(){const e=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!e.ok)throw new Error(`HTTP ${e.status}`);const a=await e.json();if(a.schema!==1||!Array.isArray(a.claims))throw new Error("unexpected data shape");return a}function q(e,a,o,i){const s={schema:1,package_version:o.package_version,data_sha256:o.data_sha256,claim_ids:i,exported_at:new Date().toISOString(),...a},t=new Blob([JSON.stringify(s,null,1)],{type:"application/json"}),r=document.createElement("a");r.href=URL.createObjectURL(t),r.download=e,r.click(),URL.revokeObjectURL(r.href)}function P(e,a){try{const o=localStorage.getItem(e);if(!o)return a;const i=JSON.parse(o);return typeof i=="object"&&i!==null?{...a,...i}:a}catch{return a}}function j(e,a){try{localStorage.setItem(e,JSON.stringify(a))}catch{}}const C=window.matchMedia("(prefers-reduced-motion: reduce)");class _{constructor(a,o,i,s){this.steps=a,this.intervalMs=o,this.onStep=i,this.onState=s,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(C.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(a){this.step=Math.max(0,Math.min(a,this.steps-1)),this.onStep(this.step)}stop(a){window.clearInterval(this.timer),this.timer=void 0,this.onState(a)}}const O="coral-compare-prefs",v=document.querySelector("#status"),E=document.querySelector("#error"),l=document.querySelector("#app"),w=e=>e.replace(/[&<>"']/g,a=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[a]),x=e=>w(e).replace(/-&gt;/g,"→"),I={coral:"CORAL, target covariance",placebo:"CORAL, wrong-domain covariance",none:"no adaptation"},D={none:'<ellipse cx="12" cy="8" rx="9" ry="3.6" transform="rotate(-28 12 8)"/>',coral:'<ellipse cx="12" cy="8" rx="9" ry="3.6" transform="rotate(24 12 8)"/>',placebo:'<ellipse cx="12" cy="8" rx="9" ry="3.2" transform="rotate(78 12 8)" stroke-dasharray="2.4 2"/>'},F=e=>`<svg class="armkey armkey-${e}" viewBox="0 0 24 16" width="24" height="16" aria-hidden="true" focusable="false">${D[e]}</svg>`,S=e=>`<span class="arm">${F(e)}<span>${I[e]}</span></span>`;function b(e,a,o=""){const i=e.get(a);return`<p class="claim ${o}" data-claim="${i.id}">${x(i.text)} <span class="tag">${w(i.label)}, ${i.id}</span></p>`}const L={min:-.2,max:2.2},y=e=>(e-L.min)/(L.max-L.min)*100;function T(e,a){const o=y(+e.low),i=y(+e.high),s=y(+e.estimate);return`<svg class="strip" viewBox="0 0 100 24" preserveAspectRatio="none" aria-hidden="true" focusable="false">${[.5,1.5,2].map(r=>`<line class="grid" x1="${y(r)}" x2="${y(r)}" y1="0" y2="24"/>`).join("")}
    <line class="zero" x1="${y(0)}" x2="${y(0)}" y1="0" y2="24"/>
    <line class="margin" x1="${y(a)}" x2="${y(a)}" y1="0" y2="24"/>
    <line class="ci" x1="${o}" x2="${i}" y1="12" y2="12"/>
    <rect class="est" x="${s-.7}" y="5" width="1.4" height="14"/></svg>`}const V=e=>e.replace(/(\d)-(point|trial|shift)/g,"$1‑$2");function M(e,a){return+e.low>-a&&+e.high<a}function N(e){const a=new Map(e.claims.map(t=>[t.id,t])),o=new Map(e.contrasts.map(t=>[t.id,t])),i=+e.margin,s=o.get("target-vs-wrong");l.innerHTML=V(`
  <section class="hero" aria-labelledby="question">
    <div class="hero-text">
      <h1 id="question">How much accuracy does CORAL gain from the target’s own covariance?</h1>
      <p class="lead">CORAL (Sun, Feng and Saenko) adapts a classifier to a new image domain by matching second-order statistics: it whitens the source features and re-colors them with the target's covariance. The paper's Table 1 reports 12-shift averages on Office-Caltech10 of 46.7 for CORAL and 37.8 for no adaptation.</p>
      <p>We asked whether a covariance from the wrong domain does almost as well. In our run of 240 trials on the same 12 shifts, the target's covariance beat a wrong domain's by ${s.estimate} points (95 percent interval ${s.low} to ${s.high}). The registered prediction was a drop of at least ${e.margin} point. The interval sits inside that margin, so the registered decision is a tie.</p>
      <p>In our reproduction with a linear SVM, the ordering the paper reports held: CORAL beat no adaptation on 12 of 12 shifts.</p>
      <p class="actions"><a class="button primary" href="#compare">Compare the contrasts</a> <a class="quiet-link" href="#checks">How each number was checked</a></p>
    </div>
    <figure class="saved" aria-labelledby="saved-title">
      <h2 class="eyebrow" id="saved-title">Saved comparison from our 240-trial run</h2>
      <p class="saved-pair">${S("coral")} <span class="vs">against</span> ${S("placebo")}</p>
      <p class="figure-big"><span class="num">${s.estimate}</span> points</p>
      <p class="muted">95 percent interval ${s.low} to ${s.high}, ${w(s.basis)}</p>
      <div class="strip-row solo">${T(s,i)}</div>
      <figcaption class="muted">Solid line: no difference. Dashed line: the registered ${e.margin}-point margin. The interval sits inside it, so this is a tie. Label: ${w(s.label)}.</figcaption>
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
            ${["Source","Whitened","Target color","Wrong-domain color"].map((t,r)=>`<li><button type="button" class="step" data-step="${r}" aria-pressed="false">${t}</button></li>`).join("")}
          </ol>
        </div>
        <ol class="schematic-static" aria-label="Alignment steps, static">
          ${R.map((t,r)=>`<li><svg viewBox="0 0 240 160" aria-hidden="true" focusable="false"><ellipse class="target-ref" cx="120" cy="80" rx="70" ry="28" transform="rotate(24 120 80)"/><ellipse class="still${r===3?" wrong":""}" cx="120" cy="80" rx="${t.rx}" ry="${t.ry}" transform="rotate(${t.rot} 120 80)"/></svg><span>${t.text}</span></li>`).join("")}
        </ol>
        <figcaption id="schem-cap" class="muted">Schematic, not measured covariances. The first three steps follow the paper's covariance illustration, and the fourth is our placebo arm. The grey outline is the target's shape.</figcaption>
      </figure>
    </div>
  </section>

  <section id="reproduction" class="band" aria-labelledby="repro-h">
    <h2 id="repro-h">Our reproduction against Table 1: the same 12 shifts, a linear SVM in every arm</h2>
    <div class="prose">
      <p>We reimplemented CORAL in Python and ran it on the SURF features shipped with the released code. The paper describes a linear SVM, so every arm here uses one, with C chosen by cross-validation on the source.</p>
      ${b(a,"C6")}
      ${b(a,"C8")}
      <p>We read the higher baseline as a difference in setup: the released code calls LIBSVM without a kernel flag, and LIBSVM then defaults to an RBF kernel, while our baseline is linear. The CORAL gains in our extension are therefore measured against a linear no-adaptation baseline.</p>
      <h3>Development slice: the released code's RBF kernel</h3>
      ${b(a,"C9")}
    </div>
  </section>

  <section id="extension" class="band" aria-labelledby="ext-h">
    <h2 id="ext-h">Our extension: CORAL with a wrong domain's covariance, 240 trials</h2>
    <div class="prose">
      <p>The placebo arm runs the same whitening and re-coloring, but takes the covariance from a domain that is neither the source nor the target, with no more images than the target has. If the target's own statistics matter, the placebo should lose clearly.</p>
      <p class="arms">${S("none")} ${S("coral")} ${S("placebo")}</p>
      ${["C1","C2","C3","C4","C7"].map(t=>b(a,t)).join("")}
      <h3>Against no adaptation in the same 240 trials, linear SVM</h3>
      ${b(a,"C5")}
      <p>Both gains are against our linear no-adaptation baseline; the reproduction section above shows how that baseline differs from the paper's.</p>
      <h3>The same run without D→A and D→C</h3>
      ${b(a,"C10")}
      <h3>Chosen regularization in the 240-trial run</h3>
      ${b(a,"C11")}
    </div>
  </section>

  <section id="compare" class="band app" aria-labelledby="cmp-h">
    <h2 id="cmp-h">Compare two contrasts from the 240-trial run</h2>
    <p class="prose">Pick two contrasts. Each row is a measured difference in accuracy, in points, with its 95 percent interval. The ${e.margin}-point margin was registered for the first contrast; the other rows are drawn against it for scale.</p>
    <div class="pickers">
      <label for="pick-a">Contrast A <select id="pick-a">${e.contrasts.map(t=>`<option value="${t.id}">${x(t.short)}</option>`).join("")}</select></label>
      <button id="swap" type="button">Swap A and B</button>
      <label for="pick-b">Contrast B <select id="pick-b">${e.contrasts.map(t=>`<option value="${t.id}">${x(t.short)}</option>`).join("")}</select></label>
    </div>
    <p id="pair-status" class="muted pair-status" aria-live="polite"></p>
    <div class="forest" role="list" aria-label="All four contrasts on one scale">
      ${e.contrasts.map(t=>`
      <div class="forest-row" role="listitem" data-id="${t.id}">
        <p class="forest-label"><span class="pick-mark" data-mark="${t.id}"></span> ${x(t.name)}</p>
        <div class="strip-row">${T(t,i)}</div>
        <p class="forest-value"><span class="num">${t.estimate}</span> <span class="muted">(${t.low} to ${t.high})</span></p>
      </div>`).join("")}
    </div>
    <p class="muted legend">Solid line: no difference. Dashed line: the ${e.margin}-point margin. Bars: 95 percent intervals; the mark is the estimate.</p>
    <div class="table-wrap scroll-region" role="region" aria-label="Side-by-side comparison" tabindex="0">
      <table class="compare">
        <caption class="visually-hidden">Contrast A and contrast B side by side</caption>
        <thead><tr><th scope="col">Field</th><th scope="col">Contrast A</th><th scope="col">Contrast B</th></tr></thead>
        <tbody>
          <tr><th scope="row">Arms</th><td id="row-a-arms"></td><td id="row-b-arms"></td></tr>
          <tr><th scope="row">Estimate, points</th><td id="row-a-estimate" class="num"></td><td id="row-b-estimate" class="num"></td></tr>
          <tr><th scope="row">95 percent interval</th><td id="row-a-interval" class="num"></td><td id="row-b-interval" class="num"></td></tr>
          <tr><th scope="row">Against the ${e.margin}-point margin</th><td id="row-a-margin"></td><td id="row-b-margin"></td></tr>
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
    <div class="prose">${b(a,"C12")}${b(a,"C13")}
      <h3>Not run</h3>${b(a,"C14")}</div>
  </section>

  <section class="band disclosures" aria-label="Methods, evidence and sources">
    <details id="methods"><summary>Methods and limits</summary><div class="disclosure-body prose">
      <p>Each trial samples a labeled source set and tests on the whole target domain. No adaptation trains on the source features as they are. CORAL whitens the source features with the source covariance and re-colors them with the target covariance. The placebo re-colors with the covariance of a domain that is neither source nor target and averages over both such domains. The primary endpoint is the 12-shift mean of per-trial CORAL accuracy minus placebo accuracy.</p>
      <p>Limits: one benchmark and 12 shifts that share domains, so the result is claimed for these shifts only. A linear SVM in every arm; the placebo test was not run with the released code's RBF baseline, its precomputed-kernel CORAL or deep features. The rerun reused the same locked environment, so it does not test a rebuild.</p>
    </div></details>
    <details id="evidence"><summary>Evidence: every claim with its label and files</summary><div class="disclosure-body">
      <ul class="evidence-list">${e.claims.map(t=>`<li><p>${x(t.text)}</p><p class="tag">${w(t.label)}, ${t.id}</p><ul class="files">${t.evidence.map(r=>`<li><code>${w(r)}</code></li>`).join("")}</ul></li>`).join("")}</ul>
    </div></details>
    <details id="sources"><summary>Sources and licenses</summary><div class="disclosure-body prose">
      <p>Paper: Baochen Sun, Jiashi Feng and Kate Saenko, Return of Frustratingly Easy Domain Adaptation, AAAI 2016, <a href="https://arxiv.org/abs/1511.05547v2">arXiv 1511.05547v2</a>.</p>
      <p>Code: the authors' MATLAB release, <a href="https://github.com/VisionLearningGroup/CORAL">VisionLearningGroup/CORAL</a>, carries no license file, so none of it is copied here; CORAL was reimplemented in Python with numpy, scipy and scikit-learn.</p>
      <p>Data: the Office-Caltech10 SURF features shipped with that release; no license is stated, so they are used locally and not redistributed by this site.</p>
      <p>Design review: Unslop by Damir Sokolovsky, CC BY 4.0. Site tooling: Vite (MIT License) and TypeScript (Apache License).</p>
    </div></details>
  </section>`),H(e,o),U()}const R=[{rot:-28,rx:70,ry:24,text:"Source features: their covariance has its own shape"},{rot:0,rx:46,ry:46,text:"Whitened: the source covariance is removed"},{rot:24,rx:70,ry:28,text:"Re-colored with the target covariance: CORAL"},{rot:78,rx:64,ry:22,text:"Re-colored with a wrong domain's covariance: our placebo"}];function U(){const e=l.querySelector(".mover"),a=e.querySelector("ellipse"),o=l.querySelector("#step-caption"),i=l.querySelector("#play"),s=l.querySelector("#pause"),t=l.querySelector("#playstate"),r=[...l.querySelectorAll(".step")],$=h=>{const m=R[h];e.style.transform=`rotate(${m.rot}deg) scale(${m.rx/70}, ${m.ry/70})`,a.classList.toggle("wrong",h===3),o.textContent=m.text,r.forEach((u,n)=>u.setAttribute("aria-pressed",String(n===h)))},A={playing:"Playing",paused:"Paused",done:"Done"},c=new _(R.length,1400,$,h=>{t.textContent=A[h],s.disabled=h!=="playing",i.textContent=h==="done"?"Play again":"Play the four steps"});i.addEventListener("click",()=>{i.textContent==="Play again"&&c.reset(),c.play()}),s.addEventListener("click",()=>c.pause()),r.forEach((h,m)=>h.addEventListener("click",()=>{c.pause(),c.jump(m)}));const p=()=>{i.hidden=C.matches,s.hidden=C.matches};C.addEventListener("change",p),p(),$(0)}function H(e,a){const o=+e.margin,i=l.querySelector("#pick-a"),s=l.querySelector("#pick-b"),t=l.querySelector("#pair-status"),r={a:"target-vs-wrong",b:"coral-vs-none"},$=P(O,r),A=u=>typeof u=="string"&&a.has(u);let c=A($.a)?$.a:r.a,p=A($.b)?$.b:r.b;const h=(u,n)=>{const d=(f,g)=>{l.querySelector(`#row-${u}-${f}`).innerHTML=g};d("arms",`${S(n.arms[0])} <span class="vs">against</span> ${S(n.arms[1])}`),d("estimate",n.estimate),d("interval",`${n.low} to ${n.high}`),d("margin",M(n,o)?"Inside: within the margin":"Above the margin"),d("basis",x(n.basis)),d("label",w(n.label)),d("evidence",`<code>${w(n.source)}</code><br>${n.claim_ids.join(", ")}`)},m=()=>{i.value=c,s.value=p;const u=a.get(c),n=a.get(p);h("a",u),h("b",n),l.querySelectorAll(".forest-row").forEach(d=>{const f=d.dataset.id;d.classList.toggle("is-a",f===c),d.classList.toggle("is-b",f===p),d.querySelector(".pick-mark").textContent=f===c&&f===p?"A and B":f===c?"A":f===p?"B":""}),t.textContent=`A: ${u.name}. B: ${n.name}.`.replace(/->/g,"→"),j(O,{a:c,b:p})};i.addEventListener("change",()=>{c=i.value,m()}),s.addEventListener("change",()=>{p=s.value,m()}),l.querySelector("#swap").addEventListener("click",()=>{[c,p]=[p,c],m()}),l.querySelector("#export").addEventListener("click",()=>{const u=g=>({id:g.id,name:g.name,estimate:g.estimate,low:g.low,high:g.high,label:g.label,source:g.source,claim_ids:g.claim_ids,interval_inside_margin:M(g,o)}),n=a.get(c),d=a.get(p),f=[...new Set([...n.claim_ids,...d.claim_ids])];q("coral-contrast-comparison.json",{comparison:{a:u(n),b:u(d),margin:e.margin,decision:e.decision}},e,f)}),m()}async function B(){v.hidden=!1,v.setAttribute("aria-busy","true"),v.textContent="Loading saved results",E.hidden=!0;try{const e=await k();if(!Array.isArray(e.contrasts)||typeof e.margin!="string")throw new Error("unexpected data shape");N(e),l.hidden=!1,l.setAttribute("data-ready",""),v.setAttribute("aria-busy","false"),v.textContent="Saved results loaded",v.hidden=!0}catch{v.setAttribute("aria-busy","false"),v.textContent="",E.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{B()});B();
