/* ArchLens v2 — Dedicated, executive-grade separate-section views */
window.ArchViews = (() => {
  const { esc, renderMarkdown, formatRichText, severityBadge, scoreColor } = window.ArchExports;
  const { renderGraphSVG, renderRadarSVG, renderEffortImpactSVG, renderScoreRingSVG } = window.ArchDiagrams;

  const noAnalysisCard = (title, msg) => `
    <div class="empty-state">
      <div style="font-size:40px;margin-bottom:10px;opacity:0.85;">&#9673;</div>
      <h2 style="margin:0 0 6px;">${esc(title)}</h2>
      <p class="muted" style="max-width:480px;margin:0 auto 20px;">${esc(msg)}</p>
      <div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;">
        <button class="btn btn-primary" data-goto="upload">Upload a Diagram</button>
        <button class="btn" id="emptyLoadSample">&#9654; Explore Sample Walkthrough</button>
      </div>
    </div>
  `;

  function getAllQuestions(rec) {
    return [
      ...((rec?.pass2?.questions_to_ask) || []),
      ...((rec?.custom_questions) || []),
    ];
  }

  function renderLanding() {
    return `
      <div class="landing-hero">
        <div class="landing-grid-bg"></div>
        <div class="landing-hero-inner">
          <div>
            <div class="landing-eyebrow">&#10022; Architecture Intelligence Platform</div>
            <h2 class="landing-title">Understand Every Connection. Master Every Architecture.</h2>
            <p class="landing-sub">Transform complex architecture diagrams into intelligent insights. Explore interactive components, visualize live data flows, identify security &amp; reliability risks, and generate executive reports.</p>
            <div style="display:flex;gap:12px;flex-wrap:wrap;">
              <button class="btn btn-primary btn-lg" data-goto="upload">&#9889; Analyze Architecture</button>
              <button class="btn btn-lg" id="landingDemoBtn" style="background:rgba(255,255,255,0.08);border-color:rgba(255,255,255,0.18);color:#fff;">&#9654; Explore Demo</button>
            </div>
          </div>

          <div class="landing-preview-card">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
              <span class="small mono" style="color:#22d3ee;">LIVE ARCHITECTURE GRAPH</span>
              <span class="badge badge-green">2-Pass Vision AI</span>
            </div>
            <svg viewBox="0 0 460 220" width="100%" style="display:block;">
              <defs>
                <marker id="lhArr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">
                  <path d="M 0 0 L 10 5 L 0 10 z" fill="#6366f1"/>
                </marker>
              </defs>
              <path id="lh-e1" d="M 105 55 C 145 55, 145 110, 185 110" fill="none" stroke="#6366f1" stroke-width="1.8" marker-end="url(#lhArr)"/>
              <path id="lh-e2" d="M 105 165 C 145 165, 145 110, 185 110" fill="none" stroke="#22d3ee" stroke-width="1.8" marker-end="url(#lhArr)"/>
              <path id="lh-e3" d="M 285 110 C 320 110, 320 55, 355 55" fill="none" stroke="#6366f1" stroke-width="1.8" marker-end="url(#lhArr)"/>
              <path id="lh-e4" d="M 285 110 C 320 110, 320 165, 355 165" fill="none" stroke="#a78bfa" stroke-width="1.8" stroke-dasharray="5 4" marker-end="url(#lhArr)"/>
              <circle r="3" fill="#22d3ee"><animateMotion dur="2s" repeatCount="indefinite"><mpath href="#lh-e1"/></animateMotion></circle>
              <circle r="3" fill="#22d3ee"><animateMotion dur="2.4s" repeatCount="indefinite"><mpath href="#lh-e2"/></animateMotion></circle>
              <circle r="3" fill="#818cf8"><animateMotion dur="1.8s" repeatCount="indefinite"><mpath href="#lh-e3"/></animateMotion></circle>
              <circle r="3" fill="#a78bfa"><animateMotion dur="2.6s" repeatCount="indefinite"><mpath href="#lh-e4"/></animateMotion></circle>
              <rect x="12" y="33" width="93" height="44" rx="9" fill="#151a24" stroke="#38bdf8" stroke-width="1.5"/>
              <text x="58" y="59" text-anchor="middle" font-size="11.5" font-weight="700" fill="#f8fafc">Web Client</text>
              <rect x="12" y="143" width="93" height="44" rx="9" fill="#151a24" stroke="#fbbf24" stroke-width="1.5"/>
              <text x="58" y="169" text-anchor="middle" font-size="11.5" font-weight="700" fill="#f8fafc">Edge CDN</text>
              <rect x="185" y="86" width="100" height="48" rx="10" fill="#151a24" stroke="#6366f1" stroke-width="2"/>
              <text x="235" y="114" text-anchor="middle" font-size="12" font-weight="700" fill="#f8fafc">API Gateway</text>
              <rect x="355" y="33" width="95" height="44" rx="9" fill="#151a24" stroke="#34d399" stroke-width="1.5"/>
              <text x="402" y="59" text-anchor="middle" font-size="11.5" font-weight="700" fill="#f8fafc">PostgreSQL</text>
              <rect x="355" y="143" width="95" height="44" rx="9" fill="#151a24" stroke="#a78bfa" stroke-width="1.5"/>
              <text x="402" y="169" text-anchor="middle" font-size="11.5" font-weight="700" fill="#f8fafc">Event Queue</text>
            </svg>
            <div style="display:flex;gap:8px;margin-top:10px;flex-wrap:wrap;">
              <span class="badge badge-cyan">Interactive Canvas</span>
              <span class="badge badge-violet">Complete Glossary</span>
              <span class="badge badge-red">SPOF &amp; Risk Audit</span>
            </div>
          </div>
        </div>
      </div>

      <div class="landing-section">
        <h3 class="landing-section-title">Platform Capabilities</h3>
        <p class="muted small" style="margin:0 0 14px;">Everything you need to decode, audit, and improve any software or cloud architecture.</p>
        <div class="grid-3">
          <div class="card"><strong>&#9670; Interactive Architecture Canvas</strong><p class="small muted" style="margin:6px 0 0;">Zoom, pan, drag nodes, highlight incoming/outgoing dependencies, and watch live data-flow particles.</p></div>
          <div class="card"><strong>&#128214; Complete Term Glossary</strong><p class="small muted" style="margin:6px 0 0;">Every acronym, protocol, database, and pattern explained in both plain English and precise engineering terms.</p></div>
          <div class="card"><strong>&#9888; 7-Pillar Risk &amp; SPOF Audit</strong><p class="small muted" style="margin:6px 0 0;">Security, Reliability, Scalability, Data Consistency, Performance, Observability, and Cost findings.</p></div>
          <div class="card"><strong>&#63; Principal Review Questions</strong><p class="small muted" style="margin:6px 0 0;">Checkable design-review questions with why they matter, strong-answer criteria, and saved team notes.</p></div>
          <div class="card"><strong>&#10024; Structure Improvement Roadmap</strong><p class="small muted" style="margin:6px 0 0;">Prioritized P0–P3 upgrades, Effort-vs-Impact matrix, and a side-by-side proposed improved diagram.</p></div>
          <div class="card"><strong>&#128196; Executive Reports &amp; Chat</strong><p class="small muted" style="margin:6px 0 0;">Live contextual Q&amp;A with Architecture Doctor plus printable PDF, HTML, Markdown, JSON, and CSV exports.</p></div>
        </div>
      </div>

      <div class="card" style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:14px;">
        <div>
          <h3 style="margin:0 0 4px;">Ready to inspect your own architecture?</h3>
          <div class="small muted">Upload an image, PDF, SVG, JSON, Draw.io XML, Mermaid, PlantUML, Terraform, or URL.</div>
        </div>
        <div style="display:flex;gap:10px;">
          <button class="btn btn-primary" data-goto="upload">Analyze Architecture</button>
          <button class="btn" data-goto="settings">Configure AI Model</button>
        </div>
      </div>

      <footer class="landing-footer">
        <div><strong>ArchLens</strong> &middot; Architecture Diagram Intelligence Platform</div>
        <div>Local-first SQLite storage &middot; Zero fabricated AI outputs</div>
      </footer>
    `;
  }

  function renderCanvas(state) {
    if (!state.current) {
      return noAnalysisCard("No Architecture Loaded", "Upload a diagram or open the sample walkthrough to explore the interactive Architecture Canvas.");
    }
    return `<div id="archCanvasMount"></div>`;
  }

  function renderUpload(state) {
    const cfg = state.config || {};
    const active = cfg.active_provider || "gemini";
    const meta = (cfg.provider_meta || {})[active] || {};
    const pState = (cfg.providers || {})[active] || {};
    const ready = !meta.requires_key || pState.has_key;
    const job = state.activeJob;
    const u = state.upload;
    const mode = u.mode || "image";
    const preview = u.parsePreview;

    let modeBody = "";
    if (mode === "image") {
      modeBody = !u.dataUrl ? `
        <div class="dropzone" id="uploadDropzone">
          <div class="dropzone-icon">&#128444;</div>
          <div style="font-weight:700;font-size:15px;margin-bottom:4px;">Drop any image or SVG, click to browse, or press Ctrl+V</div>
          <div class="muted small">Accepts PNG, JPG, JPEG, WEBP, GIF, BMP, TIFF, AVIF, and SVG (SVG auto-converts to crisp PNG)</div>
        </div>
      ` : `
        <div class="preview-box">
          <img src="${u.dataUrl}" alt="Uploaded diagram preview">
          <div class="small muted" style="margin-top:8px;">
            <strong>${esc(u.name)}</strong> (${esc(u.mime)} &middot; ${Math.round((u.size || 0) / 1024)} KB)
          </div>
        </div>
      `;
    } else if (mode === "pdf") {
      modeBody = !u.dataUrl ? `
        <div class="dropzone" id="uploadDropzone">
          <div class="dropzone-icon">&#128196;</div>
          <div style="font-weight:700;font-size:15px;margin-bottom:4px;">Drop a PDF architecture diagram or click to browse</div>
          <div class="muted small">Multi-page PDFs supported! Gemini &amp; Claude read PDF natively; we also auto-render pages to PNG for OpenAI / OpenRouter / Ollama.</div>
        </div>
      ` : `
        <div class="preview-box">
          ${u.pdfPreviewUrl
            ? `<img src="${u.pdfPreviewUrl}" alt="Rendered PDF page preview">`
            : `<div style="padding:26px;"><strong>PDF Ready:</strong> ${esc(u.name)} (${Math.round((u.size || 0) / 1024)} KB)</div>`
          }
          <div style="display:flex;align-items:center;justify-content:center;gap:10px;margin-top:10px;flex-wrap:wrap;">
            <span class="badge badge-cyan">${esc(u.name)}</span>
            ${u.pdfPageCount > 1 ? `
              <label class="small" style="display:flex;align-items:center;gap:6px;">
                Page:
                <select id="pdfPageSelect" style="width:auto;padding:4px 8px;">
                  ${Array.from({ length: u.pdfPageCount }, (_, i) => `<option value="${i + 1}" ${u.pdfPage === i + 1 ? "selected" : ""}>${i + 1} / ${u.pdfPageCount}</option>`).join("")}
                </select>
              </label>
            ` : ""}
            ${u.pdfPreviewUrl ? `<span class="badge badge-green">Rendered to PNG</span>` : `<span class="badge badge-blue">Native PDF mode</span>`}
          </div>
        </div>
      `;
    } else if (mode === "json") {
      modeBody = `
        <div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:8px;">
          <button class="btn btn-sm" id="uploadTextFileBtn">&#8679; Load .JSON File</button>
          <button class="btn btn-sm btn-ghost" data-insert-sample="graph_json">Sample Graph JSON</button>
          <button class="btn btn-sm btn-ghost" data-insert-sample="openapi_json">Sample OpenAPI JSON</button>
        </div>
        <textarea id="diagramTextInput" class="code-editor" placeholder='Paste ANY JSON diagram or spec here: { "nodes": [...], "edges": [...] }, Excalidraw JSON, OpenAPI/Swagger JSON, Terraform JSON, or custom architecture JSON...'>${esc(u.text || "")}</textarea>
      `;
    } else if (mode === "text") {
      modeBody = `
        <div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:8px;">
          <button class="btn btn-sm" id="uploadTextFileBtn">&#8679; Load File (.mmd, .puml, .drawio, .xml, .yaml, .tf, .dot, .md, .txt)</button>
          <button class="btn btn-sm btn-ghost" data-insert-sample="mermaid">Sample Mermaid</button>
          <button class="btn btn-sm btn-ghost" data-insert-sample="compose">Sample Docker Compose</button>
          <button class="btn btn-sm btn-ghost" data-insert-sample="plain">Sample Text</button>
        </div>
        <textarea id="diagramTextInput" class="code-editor" placeholder="Paste Mermaid, PlantUML, Draw.io XML, Graphviz DOT, Docker Compose YAML, Kubernetes manifests, Terraform HCL, Markdown, or plain English architecture notes...">${esc(u.text || "")}</textarea>
      `;
    } else if (mode === "url") {
      modeBody = `
        <div class="field">
          <label class="field-label" for="importUrlInput">Public Diagram URL (Image, SVG, PDF, JSON, Mermaid, YAML, or Text)</label>
          <div style="display:flex;gap:8px;">
            <input type="url" id="importUrlInput" placeholder="https://raw.githubusercontent.com/.../architecture.png or .mmd / .json" value="${esc(u.urlInput || "")}">
            <button class="btn btn-primary" id="fetchUrlBtn">Fetch</button>
          </div>
          <div class="small muted" style="margin-top:6px;">Safely fetched server-side with private/local IP blocking (SSRF protection) and 12 MB limit.</div>
        </div>
        ${u.dataUrl ? `<div class="preview-box"><img src="${u.dataUrl}" alt="Fetched diagram"><div class="small muted" style="margin-top:6px;">Fetched: <strong>${esc(u.name)}</strong> (${esc(u.mime)})</div></div>` : ""}
        ${u.text && !u.dataUrl ? `<pre style="max-height:190px;overflow:auto;background:var(--surface-2);border:1px solid var(--border);padding:10px;border-radius:8px;font-size:12px;"><code>${esc(u.text.slice(0, 2000))}</code></pre>` : ""}
      `;
    }

    const stepState = (key) => {
      if (!job) return "";
      const order = ["starting", "pass1", "pass2", "saving", "done"];
      const cur = order.indexOf(job.stage || "starting");
      const me = order.indexOf(key);
      if (job.status === "failed") return "";
      if (cur > me || job.status === "completed") return "done";
      if (cur === me) return "active";
      return "";
    };

    return `
      <div class="hero-banner">
        <div>
          <h2>Decode Any Architecture Diagram Accurately</h2>
          <p>Upload an <strong>Image, Screenshot, SVG, PDF, JSON, Draw.io XML, Mermaid, PlantUML, Docker Compose, Kubernetes YAML, Terraform, URL, or plain text</strong>. Our real 2-pass Vision &amp; Architecture engine reads every element verbatim, explains every term cleanly, audits all 7 pillars, writes review questions, and proposes a stronger structure.</p>
          <div class="hero-pills">
            <span class="hero-pill">PNG / JPG / WEBP / SVG</span>
            <span class="hero-pill">Multi-Page PDF</span>
            <span class="hero-pill">JSON &amp; Excalidraw</span>
            <span class="hero-pill">Draw.io XML</span>
            <span class="hero-pill">Mermaid / PlantUML / DOT</span>
            <span class="hero-pill">YAML / Terraform / IaC</span>
          </div>
        </div>
        <div style="display:flex;flex-direction:column;gap:8px;position:relative;z-index:2;">
          <button class="btn" style="background:rgba(255,255,255,0.95);color:#0f172a;border-color:transparent;" id="loadSampleBtn">&#9654; Try Sample Demo</button>
          <button class="btn" style="background:rgba(255,255,255,0.14);color:#fff;border-color:rgba(255,255,255,0.3);" id="importReportBtnTop">&#8681; Import Saved JSON</button>
        </div>
      </div>

      ${!ready ? `
        <div class="notice notice-amber">
          <span>&#9888;</span>
          <div style="flex:1;">
            <strong>Real AI Model Needed:</strong> ${esc(meta.name || active)} requires an API key before analyzing your own uploads (or switch to <strong>Local Ollama</strong> to run privately without a key).
            <button class="btn btn-sm" style="margin-left:10px;" data-goto="settings">Open Model Settings</button>
          </div>
        </div>
      ` : `
        <div class="notice notice-green">
          <span>&#10003;</span>
          <div>Ready to analyze accurately using <strong>${esc(meta.name || active)} / ${esc(pState.model || meta.default_model || "")}</strong>.</div>
        </div>
      `}

      <div class="grid-2" style="align-items:start;">
        <div class="card">
          <div class="card-header">
            <h3 class="card-title">1. Choose Diagram Input Type</h3>
            ${(u.dataUrl || u.text) ? `<button class="btn btn-sm btn-ghost" id="clearUploadBtn">Clear Input</button>` : ""}
          </div>

          <div class="mode-tabs" role="tablist">
            <button class="mode-tab ${mode === "image" ? "active" : ""}" data-upload-mode="image">&#128444; Image / SVG</button>
            <button class="mode-tab ${mode === "pdf" ? "active" : ""}" data-upload-mode="pdf">&#128196; PDF</button>
            <button class="mode-tab ${mode === "json" ? "active" : ""}" data-upload-mode="json">&#123;&#125; JSON</button>
            <button class="mode-tab ${mode === "text" ? "active" : ""}" data-upload-mode="text">&#9000; Text / Code</button>
            <button class="mode-tab ${mode === "url" ? "active" : ""}" data-upload-mode="url">&#128279; From URL</button>
          </div>

          <input type="file" id="diagramFileInput" class="hidden" accept="${mode === "pdf" ? ".pdf,application/pdf" : mode === "json" ? ".json,application/json" : mode === "text" ? ".txt,.md,.mmd,.mermaid,.puml,.plantuml,.dot,.gv,.drawio,.xml,.yaml,.yml,.tf,.hcl,.json" : "image/*,.svg,.pdf,.json,.xml,.drawio,.mmd,.puml,.yaml,.yml,.tf,.txt,.md"}">
          <input type="file" id="extraAttachInput" class="hidden" multiple accept=".txt,.md,.json,.yaml,.yml,.xml,.drawio,.mmd,.puml,.tf,.hcl,.dot,.csv">
          <input type="file" id="importJsonFileInput" class="hidden" accept=".json,application/json">

          ${modeBody}

          <div id="parsePreviewHost">
          ${preview && preview.format !== "empty" ? `
            <div class="notice notice-blue" style="margin-top:12px;margin-bottom:0;">
              <span>&#9889;</span>
              <div class="small">
                <strong>Auto-Detected: ${esc(preview.label || preview.format)}</strong>
                ${(preview.hints || []).length ? `<div>${esc(preview.hints.join(" · "))}</div>` : ""}
                ${preview.format === "archlens_report_json" ? `<button class="btn btn-sm btn-primary" style="margin-top:6px;" id="directReimportBtn">Re-Import Directly into History</button>` : ""}
              </div>
            </div>
          ` : ""}
          </div>

          <div style="margin-top:14px;padding-top:12px;border-top:1px dashed var(--border);">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;">
              <span class="small muted"><strong>Optional Supporting Files:</strong> Attach extra JSON, YAML, Terraform, API specs, or notes alongside your diagram.</span>
              <button class="btn btn-sm" id="addAttachBtn">+ Attach File</button>
            </div>
            ${(u.attachments || []).length ? `
              <div class="attach-list">
                ${u.attachments.map((a, i) => `<span class="attach-pill">&#128206; ${esc(a.name)} <button data-rm-attach="${i}" title="Remove">&times;</button></span>`).join("")}
              </div>
            ` : ""}
          </div>
        </div>

        <div class="card">
          <div class="card-header">
            <h3 class="card-title">2. Analysis Configuration</h3>
            <button class="btn btn-sm" data-goto="settings">Switch Model</button>
          </div>

          <div class="field">
            <label class="field-label">Active Real Model</label>
            <div style="padding:11px 13px;border-radius:10px;background:var(--surface-2);border:1px solid var(--border);display:flex;justify-content:space-between;align-items:center;">
              <div>
                <strong>${esc(meta.name || active)}</strong>
                <div class="mono small muted">${esc(pState.model || meta.default_model || "")}</div>
              </div>
              <span class="badge ${ready ? "badge-green" : "badge-amber"}">${ready ? "Ready" : "Key Needed"}</span>
            </div>
          </div>

          <div class="field">
            <label class="field-label" for="detailLevelSelect">Analysis Depth</label>
            <select id="detailLevelSelect">
              <option value="concise" ${u.detailLevel === "concise" ? "selected" : ""}>Concise — Fast, explains every term + top 8–12 questions</option>
              <option value="thorough" ${u.detailLevel === "thorough" ? "selected" : ""}>Thorough (Recommended) — Complete glossary + 14–20 questions + full roadmap</option>
              <option value="exhaustive" ${u.detailLevel === "exhaustive" ? "selected" : ""}>Exhaustive — Deep principal-architect audit + 18–28 questions + 8–12 upgrades</option>
            </select>
          </div>

          <div class="field">
            <label class="field-label" for="userContextInput">System Context (optional — improves tailored questions &amp; suggestions)</label>
            <textarea id="userContextInput" placeholder="e.g., E-commerce platform handling 20k RPS peak, PCI/SOC2 compliance, AWS region ap-south-1, budget-sensitive startup team...">${esc(u.context || "")}</textarea>
          </div>

          <button class="btn btn-primary btn-lg" id="startAnalyzeBtn" style="width:100%;" ${job && (job.status === "queued" || job.status === "running") ? "disabled" : ""}>
            &#9889; Run Real 2-Pass Architecture Analysis
          </button>
          <div class="small muted" style="margin-top:8px;text-align:center;">
            All inputs are pre-parsed, verified, and stored locally in SQLite. Zero fabricated responses.
          </div>

          ${job ? `
            <div class="progress-card" id="jobProgressCard">
              <div style="display:flex;justify-content:space-between;align-items:center;">
                <strong>${job.status === "failed" ? "&#10007; Analysis Error" : job.status === "completed" ? "&#10003; Complete" : "Running Real 2-Pass Pipeline..."}</strong>
                <span class="mono small">${job.progress || 0}%</span>
              </div>
              <div class="stepper">
                <div class="step-item ${stepState("starting")}">1. Parse</div>
                <div class="step-item ${stepState("pass1")}">2. Read Diagram</div>
                <div class="step-item ${stepState("pass2")}">3. Deep Analysis</div>
                <div class="step-item ${stepState("saving")}">4. Save Report</div>
              </div>
              <div class="progress-bar-track"><div class="progress-bar-fill" style="width:${job.progress || 0}%;${job.status === "failed" ? "background:var(--red);" : ""}"></div></div>
              <div class="small">${esc(job.message || "")}</div>
              ${job.pass1_preview ? `<div class="small muted" style="margin-top:6px;">Pass 1 verified <strong>${job.pass1_preview.nodes}</strong> components, <strong>${job.pass1_preview.edges}</strong> edges (Confidence: ${job.pass1_preview.confidence}%).</div>` : ""}
              ${job.status === "failed" ? `<div class="small" style="color:var(--red);margin-top:6px;">${esc(job.error || "")}</div>` : ""}
            </div>
          ` : ""}
        </div>
      </div>

      <div class="card" style="margin-top:16px;">
        <h3 class="card-title" style="margin-bottom:10px;">Every Separate Section You Receive</h3>
        <div class="grid-4">
          <div style="padding:12px;border-radius:10px;background:var(--surface-2);border:1px solid var(--border);">
            <strong>Overview &amp; Graphs</strong>
            <div class="small muted">Radial score gauge, 6-pillar radar, zoomable original + interactive reconstructed SVG/Mermaid &amp; uncertainty check.</div>
          </div>
          <div style="padding:12px;border-radius:10px;background:var(--surface-2);border:1px solid var(--border);">
            <strong>Every Term Explained</strong>
            <div class="small muted">Complete glossary: plain-English meaning, accurate technical definition, role here, trade-offs &amp; related terms.</div>
          </div>
          <div style="padding:12px;border-radius:10px;background:var(--surface-2);border:1px solid var(--border);">
            <strong>Deep Analysis &amp; Q&amp;A</strong>
            <div class="small muted">7-pillar audit (Security, SPOFs, Scale, Data, Perf, Ops, Cost), checkable review questions &amp; live AI chat.</div>
          </div>
          <div style="padding:12px;border-radius:10px;background:var(--surface-2);border:1px solid var(--border);">
            <strong>Improvements &amp; Report</strong>
            <div class="small muted">P0–P3 roadmap, clickable Effort-vs-Impact matrix, improved diagram &amp; PDF/HTML/MD/JSON/CSV exports.</div>
          </div>
        </div>
      </div>
    `;
  }

  function renderOverview(state) {
    const rec = state.current;
    if (!rec) return noAnalysisCard("No Architecture Loaded", "Upload your own diagram (image, PDF, JSON, code, or URL) or explore the sample walkthrough.");
    const p1 = rec.pass1 || {};
    const p2 = rec.pass2 || {};
    const ov = p2.overview || {};
    const pillars = ov.pillar_scores || [];
    const unc = p1.uncertainties || [];
    const score = Number(ov.overall_score || 0);

    return `
      ${rec.is_sample ? `<div class="notice notice-blue"><span>&#8505;</span><div><strong>Sample Walkthrough:</strong> Exploring a pre-computed demo diagram. To analyze your own file with a real AI model, visit <a href="#" data-goto="upload">Upload &amp; Analyze</a>.</div></div>` : ""}

      <div class="grid-kpi">
        <div class="kpi-card" style="display:flex;align-items:center;gap:14px;">
          ${renderScoreRingSVG(score, 74)}
          <div>
            <div class="kpi-label">Overall Score</div>
            <div style="font-weight:700;font-size:14px;margin-top:3px;">${esc(ov.maturity_level || "Rated")}</div>
            <div class="kpi-foot">${rec.duration_ms ? `${(rec.duration_ms / 1000).toFixed(1)}s analysis` : "Evidence-based"}</div>
          </div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">Read Confidence</div>
          <div class="kpi-value">${esc(p1.extraction_confidence ?? "—")}%</div>
          <div class="kpi-foot">Pass 1 visual accuracy</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">Components</div>
          <div class="kpi-value">${(p1.nodes || []).length}</div>
          <div class="kpi-foot">${(p1.edges || []).length} edges &middot; ${(p1.boundaries || []).length} boundaries</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">Terms Explained</div>
          <div class="kpi-value">${(p2.glossary || []).length}</div>
          <div class="kpi-foot"><a href="#" data-goto="glossary">Open Glossary &rarr;</a></div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">Questions to Ask</div>
          <div class="kpi-value">${getAllQuestions(rec).length}</div>
          <div class="kpi-foot"><a href="#" data-goto="questions">Review Checklist &rarr;</a></div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">Improvements</div>
          <div class="kpi-value">${((p2.improvements || {}).items || []).length}</div>
          <div class="kpi-foot"><a href="#" data-goto="improvements">View Roadmap &rarr;</a></div>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
            <h3 class="card-title">Executive Summary</h3>
            <button class="btn btn-sm btn-ghost" id="renameAnalysisBtn" title="Rename this analysis">&#9998; Rename</button>
          </div>
          <div style="display:flex;gap:6px;flex-wrap:wrap;">
            <span class="badge badge-blue">${esc(ov.architecture_style || p1.diagram_type || "Architecture")}</span>
            ${rec.is_sample ? `<span class="badge badge-violet">Sample Demo</span>` : `<span class="badge badge-green">${esc(rec.provider)} / ${esc(rec.model)}</span>`}
            ${rec.source_type && rec.source_type !== "image" ? `<span class="badge badge-cyan">${esc(rec.source_type)}</span>` : ""}
          </div>
        </div>
        <p style="font-size:14.5px;margin:0 0 12px;color:var(--text);">${formatRichText(ov.summary || "")}</p>
        <div class="small muted" style="margin-bottom:10px;"><strong>Intended Use Case:</strong> ${formatRichText(ov.intended_use_case || "Unspecified")}</div>
        <div style="display:flex;gap:6px;flex-wrap:wrap;">
          ${(ov.primary_patterns || []).map((pat) => `<span class="badge badge-violet">${esc(pat)}</span>`).join("")}
          ${(p1.detected_providers_or_ecosystems || []).map((ec) => `<span class="badge">${esc(ec)}</span>`).join("")}
        </div>
      </div>

      <div class="grid-2" style="margin-top:16px;">
        <div class="card">
          <div class="card-header">
            <h3 class="card-title">Original Input</h3>
            ${rec.image_data_url && rec.mime_type !== "application/pdf" ? `<button class="btn btn-sm" id="openLightboxBtn">&#128269; Zoom Fullscreen</button>` : ""}
          </div>
          <div class="diagram-frame">
            ${rec.image_data_url && rec.mime_type !== "application/pdf"
              ? `<img src="${rec.image_data_url}" alt="Original diagram" id="overviewOriginalImg">`
              : rec.diagram_text
                ? `<pre style="margin:0;padding:12px;font-size:12px;white-space:pre-wrap;"><code>${esc(rec.diagram_text.slice(0, 8000))}</code></pre>`
                : `<div class="muted" style="padding:36px;text-align:center;">PDF analyzed directly by vision model. View reconstructed graph &rarr;</div>`
            }
          </div>
        </div>

        <div class="card">
          <div class="card-header">
            <h3 class="card-title">Reconstructed Architecture Graph</h3>
            <div style="display:flex;gap:6px;flex-wrap:wrap;">
              <button class="btn btn-sm ${state.overviewGraphMode === "svg" ? "btn-primary" : ""}" data-ov-mode="svg">Interactive SVG</button>
              <button class="btn btn-sm ${state.overviewGraphMode === "mermaid" ? "btn-primary" : ""}" data-ov-mode="mermaid">Mermaid</button>
              <button class="btn btn-sm" id="dlOverviewSvgBtn" title="Download SVG">&#8681; SVG</button>
              ${p2.current_diagram_mermaid ? `<button class="btn btn-sm" id="copyCurrentMermaid">Copy</button>` : ""}
            </div>
          </div>
          <div class="diagram-frame svg-host" id="overviewReconstructedHost">
            ${state.overviewGraphMode === "svg" ? renderGraphSVG(p1, { markerId: "ovCur" }) : `<div id="overviewMermaidMount">Rendering Mermaid...</div>`}
          </div>
          <div class="small muted" style="margin-top:6px;">Click any component box in Interactive SVG mode to jump to its full inspector.</div>
        </div>
      </div>

      <div class="grid-2" style="margin-top:16px;">
        <div class="card">
          <h3 class="card-title" style="margin-bottom:10px;">6-Pillar Health Radar</h3>
          ${renderRadarSVG(pillars)}
        </div>
        <div class="card">
          <h3 class="card-title" style="margin-bottom:6px;">Pillar Score Breakdown</h3>
          ${pillars.map((p) => `
            <div class="pillar-row">
              <div class="pillar-head">
                <strong>${esc(p.pillar)}</strong>
                <span>${severityBadge(p.status)} <strong class="mono" style="margin-left:6px;color:${scoreColor(p.score)};">${esc(p.score)}/100</strong></span>
              </div>
              <div class="pillar-track"><div class="pillar-fill" style="width:${Math.max(4, Number(p.score) || 0)}%;background:${scoreColor(p.score)};"></div></div>
              <div class="small muted">${formatRichText(p.rationale)}</div>
            </div>
          `).join("")}
        </div>
      </div>

      <div class="grid-2" style="margin-top:16px;">
        <div class="card" style="border-left:4px solid var(--green);">
          <h3 class="card-title" style="margin-bottom:8px;">Key Strengths Observed</h3>
          <ul style="margin:0;padding-left:18px;">
            ${(ov.key_strengths || []).map((s) => `<li style="margin-bottom:5px;">${formatRichText(s)}</li>`).join("") || `<li class="muted">None recorded.</li>`}
          </ul>
        </div>
        <div class="card" style="border-left:4px solid var(--amber);">
          <h3 class="card-title" style="margin-bottom:8px;">Critical Gaps &amp; Omissions</h3>
          <ul style="margin:0;padding-left:18px;">
            ${(ov.critical_gaps || []).map((g) => `<li style="margin-bottom:5px;">${formatRichText(g)}</li>`).join("") || `<li class="muted">None recorded.</li>`}
          </ul>
        </div>
      </div>

      ${(ov.assumptions || []).length || unc.length ? `
        <div class="grid-2" style="margin-top:16px;">
          <div class="card">
            <h3 class="card-title" style="margin-bottom:8px;">Explicit Assumptions</h3>
            <ul style="margin:0;padding-left:18px;">
              ${(ov.assumptions || []).map((a) => `<li class="small" style="margin-bottom:5px;">${formatRichText(a)}</li>`).join("") || `<li class="muted small">None needed.</li>`}
            </ul>
          </div>
          <div class="card">
            <h3 class="card-title" style="margin-bottom:8px;">Extraction Uncertainties (${unc.length})</h3>
            ${unc.length ? `<div class="table-wrap"><table><thead><tr><th>Impact</th><th>Item</th><th>Reason</th></tr></thead><tbody>
              ${unc.map((u) => `<tr><td>${severityBadge(u.impact)}</td><td><strong>${esc(u.item)}</strong></td><td class="small muted">${formatRichText(u.reason)}</td></tr>`).join("")}
            </tbody></table></div>` : `<div class="small muted">All visible elements read cleanly.</div>`}
          </div>
        </div>
      ` : ""}
    `;
  }

  function renderComponents(state) {
    const rec = state.current;
    if (!rec) return noAnalysisCard("No Components Yet", "Analyze a diagram to inspect every component, layer, boundary, and dependency.");
    const nodes = rec.pass1?.nodes || [];
    const edges = rec.pass1?.edges || [];
    const detailMap = new Map((rec.pass2?.component_details || []).map((d) => [d.node_id, d]));
    const boundaries = new Map((rec.pass1?.boundaries || []).map((b) => [b.id, b]));
    const layers = ["All", ...new Set(nodes.map((n) => n.layer || "Other"))];
    const q = (state.filters.compSearch || "").toLowerCase();
    const layer = state.filters.compLayer || "All";
    const spofOnly = Boolean(state.filters.spofOnly);

    const filtered = nodes.filter((n) => {
      const d = detailMap.get(n.id) || {};
      if (layer !== "All" && (n.layer || "Other") !== layer) return false;
      if (spofOnly && !d.is_spof) return false;
      if (q && !`${n.id} ${n.label} ${n.sublabel} ${n.technology_hint} ${d.role || ""}`.toLowerCase().includes(q)) return false;
      return true;
    });

    const selectedId = state.selectedNodeId || (filtered[0]?.id || nodes[0]?.id);
    const selNode = nodes.find((n) => n.id === selectedId);
    const selDetail = selNode ? (detailMap.get(selNode.id) || {}) : {};
    const incoming = selNode ? edges.filter((e) => e.target === selNode.id) : [];
    const outgoing = selNode ? edges.filter((e) => e.source === selNode.id) : [];

    return `
      <div class="toolbar">
        <div class="search-wrap">
          <input type="search" id="compSearchInput" placeholder="Search component, ID, tech, or role..." value="${esc(state.filters.compSearch || "")}">
        </div>
        <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;">
          <label style="display:flex;align-items:center;gap:6px;font-size:13px;cursor:pointer;">
            <input type="checkbox" id="spofOnlyToggle" ${spofOnly ? "checked" : ""}> SPOFs only
          </label>
          <a class="btn btn-sm" href="/api/analyses/${encodeURIComponent(rec.id)}/export?format=csv&kind=components">&#8681; Export CSV</a>
        </div>
      </div>

      <div class="chip-row">
        ${layers.map((l) => `<button class="chip ${layer === l ? "active" : ""}" data-comp-layer="${esc(l)}">${esc(l)}</button>`).join("")}
      </div>

      <div class="split-layout">
        <div>
          ${filtered.map((n) => {
            const d = detailMap.get(n.id) || {};
            const b = boundaries.get(n.boundary_id);
            return `
              <div class="comp-item ${n.id === selectedId ? "selected" : ""}" data-select-node="${esc(n.id)}">
                <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:4px;">
                  <div>
                    <code>${esc(n.id)}</code>
                    <strong style="margin-left:6px;font-size:14px;">${esc(n.label)}</strong>
                    ${n.sublabel ? `<span class="small muted">&middot; ${esc(n.sublabel)}</span>` : ""}
                  </div>
                  <div style="display:flex;gap:4px;flex-wrap:wrap;">
                    ${d.is_spof ? `<span class="badge badge-red">SPOF</span>` : ""}
                    <span class="badge badge-blue">${esc(n.category || "component")}</span>
                  </div>
                </div>
                <div class="small muted">${formatRichText(d.role || n.notes || n.technology_hint || "")}</div>
                <div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:6px;">
                  <span class="badge">${esc(n.layer || "Layer")}</span>
                  ${n.technology_hint && n.technology_hint !== "Unspecified" ? `<span class="badge badge-cyan">${esc(n.technology_hint)}</span>` : ""}
                  ${b ? `<span class="badge badge-violet">${esc(b.name)}</span>` : ""}
                </div>
              </div>
            `;
          }).join("") || `<div class="card muted">No components match your filter.</div>`}
        </div>

        <div class="inspector-sticky">
          ${selNode ? `
            <div class="card">
              <div class="card-header">
                <div>
                  <code>${esc(selNode.id)}</code>
                  <h3 class="card-title" style="margin-top:4px;font-size:17px;">${esc(selNode.label)}</h3>
                  <div class="small muted">${esc(selNode.technology_hint || selNode.sublabel || "")}</div>
                </div>
                <div style="display:flex;gap:6px;flex-direction:column;align-items:flex-end;">
                  ${selDetail.is_spof ? `<span class="badge badge-red">Single Point of Failure</span>` : `<span class="badge badge-green">Redundant / Non-SPOF</span>`}
                  <button class="btn btn-sm btn-ghost" id="copyCompJsonBtn">Copy JSON</button>
                </div>
              </div>

              <div class="field"><span class="glossary-field-label">Role in Architecture</span><div>${formatRichText(selDetail.role || "—")}</div></div>
              <div class="field"><span class="glossary-field-label">Why It Exists</span><div>${formatRichText(selDetail.why_it_exists || "—")}</div></div>
              <div class="field"><span class="glossary-field-label">Scaling Behavior</span><div>${formatRichText(selDetail.scaling_behavior || "—")}</div></div>
              <div class="field"><span class="glossary-field-label">Failure Mode &amp; Impact</span><div>${formatRichText(selDetail.failure_mode || "—")}</div></div>
              <div class="field"><span class="glossary-field-label">Security Considerations</span><div>${formatRichText(selDetail.security_considerations || "—")}</div></div>

              <div class="grid-2" style="gap:10px;margin-bottom:12px;">
                <div style="padding:10px;background:var(--surface-2);border-radius:9px;border:1px solid var(--border);">
                  <span class="glossary-field-label">Incoming (${incoming.length})</span>
                  ${incoming.map((e) => `<div class="small"><a href="#" data-select-node="${esc(e.source)}"><code>${esc(e.source)}</code></a> &rarr; ${esc(e.protocol || e.label || "call")}</div>`).join("") || `<div class="small muted">Entrypoint</div>`}
                </div>
                <div style="padding:10px;background:var(--surface-2);border-radius:9px;border:1px solid var(--border);">
                  <span class="glossary-field-label">Outgoing (${outgoing.length})</span>
                  ${outgoing.map((e) => `<div class="small">&rarr; <a href="#" data-select-node="${esc(e.target)}"><code>${esc(e.target)}</code></a> (${esc(e.protocol || e.label || "call")})</div>`).join("") || `<div class="small muted">Leaf node</div>`}
                </div>
              </div>

              ${(selDetail.key_metrics_to_monitor || []).length ? `<div class="field"><span class="glossary-field-label">Metrics to Monitor</span><div style="display:flex;gap:5px;flex-wrap:wrap;">${selDetail.key_metrics_to_monitor.map((m) => `<span class="badge badge-cyan">${esc(m)}</span>`).join("")}</div></div>` : ""}
              ${(selDetail.alternatives || []).length ? `<div class="field" style="margin-bottom:0;"><span class="glossary-field-label">Alternatives</span><div style="display:flex;gap:5px;flex-wrap:wrap;">${selDetail.alternatives.map((a) => `<span class="badge">${esc(a)}</span>`).join("")}</div></div>` : ""}
            </div>
          ` : ""}
        </div>
      </div>

      ${(rec.pass1?.boundaries || []).length ? `
        <div class="card" style="margin-top:16px;">
          <h3 class="card-title" style="margin-bottom:10px;">Boundaries &amp; Trust Zones (${rec.pass1.boundaries.length})</h3>
          <div class="table-wrap"><table><thead><tr><th>ID</th><th>Name</th><th>Type</th><th>Contained Nodes</th></tr></thead><tbody>
            ${rec.pass1.boundaries.map((b) => `<tr><td><code>${esc(b.id)}</code></td><td><strong>${esc(b.name)}</strong></td><td><span class="badge badge-violet">${esc(b.type)}</span></td><td>${(b.node_ids || []).map((id) => `<a href="#" data-select-node="${esc(id)}"><code>${esc(id)}</code></a>`).join(" ")}</td></tr>`).join("")}
          </tbody></table></div>
        </div>
      ` : ""}

      <div class="card" style="margin-top:16px;">
        <h3 class="card-title" style="margin-bottom:10px;">All Connections &amp; Interfaces (${edges.length})</h3>
        <div class="table-wrap"><table><thead><tr><th>Edge</th><th>From &rarr; To</th><th>Protocol</th><th>Kind / Style</th><th>Label</th></tr></thead><tbody>
          ${edges.map((e) => `<tr><td><code>${esc(e.id)}</code></td><td><code>${esc(e.source)}</code> &rarr; <code>${esc(e.target)}</code></td><td><span class="badge badge-cyan">${esc(e.protocol || "Unspecified")}</span></td><td>${esc(e.flow_kind || "")} &middot; ${esc(e.style || "solid")}</td><td>${esc(e.label || "—")}</td></tr>`).join("")}
        </tbody></table></div>
      </div>
    `;
  }

  function renderFlows(state) {
    const rec = state.current;
    if (!rec) return noAnalysisCard("No Data Flows Yet", "Analyze a diagram to trace end-to-end request, auth, and async event flows.");
    const flows = rec.pass2?.flows || [];
    if (!flows.length) return `<div class="card muted">No flows were extracted for this diagram.</div>`;
    const activeId = state.activeFlowId || flows[0].id;
    const flow = flows.find((f) => f.id === activeId) || flows[0];
    const nodeMap = new Map((rec.pass1?.nodes || []).map((n) => [n.id, n.label]));

    return `
      <div class="subtabs">
        ${flows.map((f) => `<button class="subtab ${f.id === flow.id ? "active" : ""}" data-select-flow="${esc(f.id)}">${esc(f.name)} <span class="badge" style="margin-left:5px;">${(f.steps || []).length} steps</span></button>`).join("")}
      </div>

      <div class="card">
        <div class="card-header">
          <div>
            <h3 class="card-title" style="font-size:17px;">${esc(flow.name)}</h3>
            <div class="small muted" style="margin-top:4px;"><strong>Trigger:</strong> ${formatRichText(flow.trigger || "")}</div>
          </div>
          <div style="display:flex;gap:6px;">
            <span class="badge badge-blue">${esc(flow.flow_type || "Flow")}</span>
            <span class="badge badge-violet">Latency: ${esc(flow.latency_profile || "Unknown")}</span>
          </div>
        </div>
        <p style="margin:0 0 10px;">${formatRichText(flow.summary || "")}</p>
        <div style="display:flex;gap:5px;flex-wrap:wrap;align-items:center;margin-bottom:12px;">
          <span class="small muted"><strong>Path:</strong></span>
          ${(flow.steps || []).map((s, i) => `${i === 0 ? `<code>${esc(s.from_id)}</code>` : ""} &rarr; <code>${esc(s.to_id)}</code>`).join(" ")}
        </div>
        ${flow.reliability_notes ? `<div class="notice notice-amber" style="margin-bottom:0;"><span>&#9888;</span><div><strong>Reliability Notes:</strong> ${formatRichText(flow.reliability_notes)}</div></div>` : ""}

        <div class="flow-timeline">
          ${(flow.steps || []).map((s) => `
            <div class="flow-step">
              <div class="flow-step-num">${esc(s.step_number)}</div>
              <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:4px;">
                <div>
                  <strong>${esc(nodeMap.get(s.from_id) || s.from_id)}</strong> <code>${esc(s.from_id)}</code>
                  &nbsp;&rarr;&nbsp;
                  <strong>${esc(nodeMap.get(s.to_id) || s.to_id)}</strong> <code>${esc(s.to_id)}</code>
                </div>
                <div style="display:flex;gap:5px;">
                  <span class="badge badge-cyan">${esc(s.protocol || "Protocol")}</span>
                  <span class="badge ${s.sync_or_async === "async" ? "badge-violet" : "badge-blue"}">${esc(s.sync_or_async || "sync")}</span>
                </div>
              </div>
              <div>${formatRichText(s.action || "")}</div>
              ${s.payload_hint ? `<div class="small muted" style="margin-top:4px;"><strong>Payload:</strong> ${formatRichText(s.payload_hint)}</div>` : ""}
              ${s.risk_note ? `<div class="small" style="margin-top:4px;color:var(--amber);"><strong>&#9888; Risk:</strong> ${formatRichText(s.risk_note)}</div>` : ""}
            </div>
          `).join("")}
        </div>
      </div>
    `;
  }

  function renderGlossary(state) {
    const rec = state.current;
    if (!rec) return noAnalysisCard("No Glossary Yet", "Analyze a diagram to get neat, accurate explanations for every single term, protocol, acronym, and component.");
    const glossary = [...(rec.pass2?.glossary || [])];
    if (state.filters.glossSort === "az") glossary.sort((a, b) => String(a.term).localeCompare(String(b.term)));
    const cats = ["All", ...new Set(glossary.map((g) => g.category || "Concept"))];
    const activeCat = state.filters.glossCat || "All";
    const q = (state.filters.glossSearch || "").toLowerCase();

    const filtered = glossary.filter((g) => {
      if (activeCat !== "All" && (g.category || "Concept") !== activeCat) return false;
      if (q && !`${g.term} ${g.acronym_expansion} ${g.plain_explanation} ${g.technical_definition} ${g.role_in_this_diagram}`.toLowerCase().includes(q)) return false;
      return true;
    });

    return `
      <div class="toolbar">
        <div class="search-wrap">
          <input type="search" id="glossSearchInput" placeholder="Search any term, acronym, protocol, or concept..." value="${esc(state.filters.glossSearch || "")}">
        </div>
        <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
          <span class="small muted"><strong>${filtered.length}</strong> / ${glossary.length} terms</span>
          <button class="btn btn-sm ${state.filters.glossSort === "az" ? "btn-primary" : ""}" id="toggleGlossSortBtn">A–Z Sort</button>
          <a class="btn btn-sm" href="/api/analyses/${encodeURIComponent(rec.id)}/export?format=csv&kind=glossary">&#8681; CSV</a>
        </div>
      </div>

      <div class="chip-row">
        ${cats.map((c) => `<button class="chip ${activeCat === c ? "active" : ""}" data-gloss-cat="${esc(c)}">${esc(c)}</button>`).join("")}
      </div>

      <div class="glossary-grid">
        ${filtered.map((g, idx) => `
          <article class="glossary-card">
            <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;">
              <div>
                <h3>${esc(g.term)}</h3>
                ${g.acronym_expansion ? `<div class="small muted">${esc(g.acronym_expansion)}</div>` : ""}
              </div>
              <div style="display:flex;gap:4px;align-items:center;">
                <span class="badge badge-violet">${esc(g.category || "Concept")}</span>
                <button class="btn btn-sm btn-ghost" data-copy-term="${idx}" title="Copy explanation" style="padding:3px 6px;">&#128203;</button>
              </div>
            </div>
            <div class="glossary-block plain">
              <span class="glossary-field-label" style="color:var(--accent);">Plain Explanation</span>
              ${formatRichText(g.plain_explanation || "")}
            </div>
            <div class="glossary-block">
              <span class="glossary-field-label">Technical Definition</span>
              ${formatRichText(g.technical_definition || "")}
            </div>
            <div class="glossary-block">
              <span class="glossary-field-label">Role In This Diagram</span>
              ${formatRichText(g.role_in_this_diagram || "")}
              ${(g.appears_in_node_ids || []).length ? `<div style="margin-top:5px;">${g.appears_in_node_ids.map((id) => `<code>${esc(id)}</code>`).join(" ")}</div>` : ""}
            </div>
            <div class="small muted">
              <span class="glossary-field-label">Trade-offs &amp; Pitfalls</span>
              ${formatRichText(g.tradeoffs_and_pitfalls || "—")}
            </div>
            ${(g.related_terms || []).length ? `<div style="display:flex;gap:5px;flex-wrap:wrap;margin-top:auto;">${g.related_terms.map((rt) => `<span class="badge" style="cursor:pointer;" data-gloss-jump="${esc(rt)}">${esc(rt)}</span>`).join("")}</div>` : ""}
          </article>
        `).join("") || `<div class="card muted">No glossary terms match your search.</div>`}
      </div>
    `;
  }

  function renderAnalysis(state) {
    const rec = state.current;
    if (!rec) return noAnalysisCard("No Analysis Yet", "Analyze a diagram to inspect risks, single points of failure, bottlenecks, security, observability, and cost.");
    const a = rec.pass2?.analysis || {};
    const dims = [
      ["security", "Security"],
      ["reliability", "Reliability & SPOFs"],
      ["scalability", "Scalability"],
      ["data_consistency", "Data Consistency"],
      ["performance", "Performance"],
      ["observability", "Observability"],
      ["cost", "Cost & Efficiency"],
    ];
    const activeDim = state.activeAnalysisDim || "security";
    const cur = a[activeDim] || {};
    const sevFilter = state.filters.analysisSev || "All";
    const findings = (cur.findings || []).filter((f) => sevFilter === "All" || String(f.severity || "").toLowerCase() === sevFilter.toLowerCase());

    return `
      <div class="pillar-mini-grid">
        ${dims.map(([k, lbl]) => {
          const fl = (a[k] || {}).findings || [];
          const crit = fl.filter((f) => /critical|high/i.test(f.severity || "")).length;
          return `
            <div class="pillar-mini ${activeDim === k ? "active" : ""}" data-analysis-dim="${k}">
              <div style="font-size:12px;font-weight:700;">${esc(lbl)}</div>
              <div style="display:flex;align-items:center;justify-content:space-between;margin-top:6px;">
                <span class="small muted">${fl.length} findings</span>
                ${crit ? `<span class="badge badge-red">${crit} High+</span>` : `<span class="badge badge-green">Clear</span>`}
              </div>
            </div>
          `;
        }).join("")}
      </div>

      <div class="card">
        <div class="card-header">
          <h3 class="card-title" style="font-size:17px;">${esc((dims.find(([k]) => k === activeDim) || ["", activeDim])[1])}</h3>
          <div style="display:flex;gap:5px;flex-wrap:wrap;">
            ${["All", "Critical", "High", "Medium", "Low"].map((sv) => `<button class="chip ${sevFilter === sv ? "active" : ""}" data-analysis-sev="${sv}">${sv}</button>`).join("")}
          </div>
        </div>
        <p style="margin:0;color:var(--text-2);">${formatRichText(cur.summary || "No summary provided.")}</p>
      </div>

      ${(cur.single_points_of_failure || []).length ? `
        <div class="card" style="margin-top:14px;border-left:4px solid var(--red);">
          <h3 class="card-title" style="margin-bottom:10px;">Identified Single Points of Failure (SPOFs)</h3>
          <div class="table-wrap"><table><thead><tr><th>Component</th><th>Blast Radius</th><th>Impact</th><th>Mitigation</th></tr></thead><tbody>
            ${cur.single_points_of_failure.map((s) => `<tr><td><code>${esc(s.node_id)}</code></td><td>${severityBadge(s.blast_radius)}</td><td>${formatRichText(s.impact)}</td><td>${formatRichText(s.mitigation)}</td></tr>`).join("")}
          </tbody></table></div>
        </div>
      ` : ""}

      ${(cur.bottlenecks || []).length ? `
        <div class="card" style="margin-top:14px;border-left:4px solid var(--amber);">
          <h3 class="card-title" style="margin-bottom:10px;">Scalability Bottlenecks</h3>
          <div class="table-wrap"><table><thead><tr><th>Component</th><th>Reason</th><th>Trigger</th><th>Mitigation</th></tr></thead><tbody>
            ${cur.bottlenecks.map((b) => `<tr><td><code>${esc(b.node_id)}</code></td><td>${formatRichText(b.reason)}</td><td class="muted">${formatRichText(b.trigger_condition)}</td><td>${formatRichText(b.mitigation)}</td></tr>`).join("")}
          </tbody></table></div>
        </div>
      ` : ""}

      ${(cur.cost_drivers || []).length ? `<div class="card" style="margin-top:14px;"><h3 class="card-title" style="margin-bottom:8px;">Primary Cost Drivers</h3><div style="display:flex;gap:6px;flex-wrap:wrap;">${cur.cost_drivers.map((cd) => `<span class="badge badge-amber">${esc(cd)}</span>`).join("")}</div></div>` : ""}

      <div style="margin-top:14px;">
        ${findings.map((f) => `
          <div class="card">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:6px;">
              <div>${severityBadge(f.severity)} <strong style="margin-left:6px;font-size:14.5px;">${esc(f.title)}</strong></div>
              <span class="badge">${esc(f.status || "Finding")}</span>
            </div>
            <p style="margin:0 0 8px;color:var(--text-2);">${formatRichText(f.description)}</p>
            <div style="padding:10px 12px;border-radius:8px;background:var(--green-soft);font-size:13px;">
              <strong style="color:var(--green);">Recommendation:</strong> ${formatRichText(f.recommendation)}
            </div>
            ${(f.affected_ids || []).length ? `<div style="margin-top:8px;" class="small muted">Affected: ${f.affected_ids.map((id) => `<code>${esc(id)}</code>`).join(" ")}</div>` : ""}
          </div>
        `).join("") || `<div class="card muted">No findings match the selected severity filter.</div>`}
      </div>
    `;
  }

  function renderQuestions(state) {
    const rec = state.current;
    if (!rec) return noAnalysisCard("No Questions Yet", "Analyze a diagram to generate sharp, principal-level architecture review questions to ask your team.");
    const allQs = getAllQuestions(rec);
    const qStates = rec.question_states || {};
    const reviewedCount = allQs.filter((q) => qStates[q.id]?.reviewed).length;
    const cats = ["All", ...new Set(allQs.map((q) => q.category || "General"))];
    const activeCat = state.filters.qCat || "All";
    const activeStatus = state.filters.qStatus || "all";
    const search = (state.filters.qSearch || "").toLowerCase();

    const filtered = allQs.filter((q) => {
      if (activeCat !== "All" && (q.category || "General") !== activeCat) return false;
      const isRev = Boolean(qStates[q.id]?.reviewed);
      if (activeStatus === "open" && isRev) return false;
      if (activeStatus === "reviewed" && !isRev) return false;
      if (search && !`${q.question} ${q.why_it_matters} ${q.category}`.toLowerCase().includes(search)) return false;
      return true;
    });
    const pct = allQs.length ? Math.round((reviewedCount / allQs.length) * 100) : 0;

    return `
      <div class="card" style="margin-bottom:14px;">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:8px;">
          <div><strong>Checklist Progress:</strong> ${reviewedCount} of ${allQs.length} reviewed (${pct}%)</div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <input type="search" id="qSearchInput" placeholder="Search questions..." value="${esc(state.filters.qSearch || "")}" style="width:200px;padding:6px 10px;">
            <select id="qStatusFilter" style="width:auto;padding:6px 10px;">
              <option value="all" ${activeStatus === "all" ? "selected" : ""}>All</option>
              <option value="open" ${activeStatus === "open" ? "selected" : ""}>Open Only</option>
              <option value="reviewed" ${activeStatus === "reviewed" ? "selected" : ""}>Reviewed Only</option>
            </select>
            <button class="btn btn-sm" id="copyAllQsBtn">Copy Markdown</button>
            <a class="btn btn-sm" href="/api/analyses/${encodeURIComponent(rec.id)}/export?format=csv&kind=questions">&#8681; CSV</a>
            <button class="btn btn-primary btn-sm" id="toggleAddQBtn">+ Add Question</button>
          </div>
        </div>
        <div class="progress-bar-track" style="margin:0;background:var(--surface-3);"><div class="progress-bar-fill" style="width:${pct}%;background:var(--green);"></div></div>
      </div>

      ${state.showAddQuestion ? `
        <div class="card" style="margin-bottom:14px;border-color:var(--accent);">
          <h3 class="card-title" style="margin-bottom:10px;">Add Custom Review Question</h3>
          <div class="grid-2">
            <div class="field"><label class="field-label">Category</label>
              <select id="newQCat"><option>Security</option><option>Reliability</option><option>Scalability</option><option>Data Consistency</option><option>Performance</option><option>Observability</option><option>Cost</option><option>Governance &amp; Ops</option><option>Trade-offs</option></select>
            </div>
            <div class="field"><label class="field-label">Priority</label>
              <select id="newQPrio"><option>Critical</option><option>High</option><option selected>Medium</option><option>Low</option></select>
            </div>
          </div>
          <div class="field"><label class="field-label">Question</label><input type="text" id="newQText" placeholder="e.g., How do we recover if the primary region goes down?"></div>
          <div class="field"><label class="field-label">Why It Matters (optional)</label><input type="text" id="newQWhy" placeholder="Impact if unanswered..."></div>
          <div style="display:flex;gap:8px;"><button class="btn btn-primary btn-sm" id="saveNewQBtn">Save Question</button><button class="btn btn-sm" id="cancelNewQBtn">Cancel</button></div>
        </div>
      ` : ""}

      <div class="chip-row">
        ${cats.map((c) => `<button class="chip ${activeCat === c ? "active" : ""}" data-q-cat="${esc(c)}">${esc(c)}</button>`).join("")}
      </div>

      ${filtered.map((q, idx) => {
        const st = qStates[q.id] || {};
        return `
          <div class="question-card ${st.reviewed ? "reviewed" : ""}">
            <div class="question-top">
              <input type="checkbox" class="q-check" data-q-check="${esc(q.id)}" ${st.reviewed ? "checked" : ""}>
              <div style="flex:1;min-width:0;">
                <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:5px;">
                  <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;">
                    ${severityBadge(q.priority)}
                    <span class="badge badge-violet">${esc(q.category)}</span>
                    ${q.is_custom ? `<span class="badge badge-cyan">Custom</span>` : ""}
                    ${(q.related_ids || []).map((id) => `<code>${esc(id)}</code>`).join("")}
                  </div>
                  ${q.is_custom ? `<button class="btn btn-sm btn-danger" data-del-q="${esc(q.id)}">Delete</button>` : ""}
                </div>
                <div style="font-size:15px;font-weight:700;margin-bottom:8px;">${idx + 1}. ${formatRichText(q.question)}</div>
                <div class="grid-2" style="gap:10px;margin-bottom:8px;">
                  <div class="glossary-block"><span class="glossary-field-label">Why Ask This</span>${formatRichText(q.why_it_matters || "")}</div>
                  <div class="glossary-block" style="background:var(--green-soft);border-color:rgba(5,150,105,0.2);"><span class="glossary-field-label" style="color:var(--green);">What a Strong Answer Looks Like</span>${formatRichText(q.what_good_looks_like || "")}</div>
                </div>
                <div style="display:flex;gap:8px;align-items:flex-end;">
                  <div style="flex:1;">
                    <label class="glossary-field-label">Team Answer / Meeting Notes</label>
                    <input type="text" data-q-note="${esc(q.id)}" value="${esc(st.note || "")}" placeholder="Record the decision or follow-up action...">
                  </div>
                  <button class="btn btn-sm" data-q-save="${esc(q.id)}">Save</button>
                </div>
              </div>
            </div>
          </div>
        `;
      }).join("") || `<div class="card muted">No questions match this filter.</div>`}
    `;
  }

  function renderImprovements(state) {
    const rec = state.current;
    if (!rec) return noAnalysisCard("No Improvement Roadmap Yet", "Analyze a diagram to get prioritized P0–P3 suggestions and a proposed improved architecture diagram.");
    const imp = rec.pass2?.improvements || {};
    const items = imp.items || [];
    const horizon = state.filters.impHorizon || "All";
    const prio = state.filters.impPrio || "All";
    const filtered = items.filter((it) => {
      if (horizon !== "All" && !String(it.horizon || "").toLowerCase().includes(horizon.toLowerCase())) return false;
      if (prio !== "All" && !String(it.priority || "").toUpperCase().includes(prio)) return false;
      return true;
    });

    return `
      <div class="grid-2" style="margin-bottom:16px;">
        <div class="card">
          <h3 class="card-title" style="margin-bottom:8px;">Structure Improvement Summary</h3>
          <p style="margin:0 0 12px;color:var(--text-2);">${formatRichText(imp.summary || "")}</p>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <span class="badge badge-green">Quick Wins: ${(imp.quick_wins || []).length}</span>
            <span class="badge badge-blue">Medium-Term: ${(imp.medium_term || []).length}</span>
            <span class="badge badge-violet">Long-Term: ${(imp.long_term || []).length}</span>
          </div>
          <div class="small muted" style="margin-top:10px;">Tip: Click any numbered circle on the matrix to highlight &amp; scroll to that upgrade.</div>
        </div>
        <div class="card">
          <h3 class="card-title" style="margin-bottom:6px;">Effort vs. Impact Matrix (Interactive)</h3>
          ${renderEffortImpactSVG(items)}
        </div>
      </div>

      <div class="toolbar">
        <div class="chip-row" style="margin:0;">
          ${["All", "Quick Win", "Medium-Term", "Long-Term"].map((h) => `<button class="chip ${horizon === h ? "active" : ""}" data-imp-horizon="${esc(h)}">${esc(h)}</button>`).join("")}
        </div>
        <div class="chip-row" style="margin:0;">
          ${["All", "P0", "P1", "P2", "P3"].map((p) => `<button class="chip ${prio === p ? "active" : ""}" data-imp-prio="${p}">${p}</button>`).join("")}
        </div>
      </div>

      <div>
        ${filtered.map((it) => {
          const origIdx = items.indexOf(it) + 1;
          const isHi = state.highlightImpId === it.id;
          return `
            <div class="card imp-card ${isHi ? "highlighted" : ""}" id="imp-card-${esc(it.id)}">
              <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:10px;flex-wrap:wrap;margin-bottom:8px;">
                <div>
                  <span class="badge" style="margin-right:4px;">#${origIdx}</span>
                  ${severityBadge(it.priority)}
                  <strong style="font-size:15.5px;margin-left:6px;">${esc(it.title)}</strong>
                </div>
                <div style="display:flex;gap:5px;flex-wrap:wrap;">
                  <span class="badge badge-violet">${esc(it.horizon || "")}</span>
                  <span class="badge">${esc(it.category || "")}</span>
                  <span class="badge badge-cyan">Effort ${esc(it.effort)}/5</span>
                  <span class="badge badge-green">Impact ${esc(it.impact)}/5</span>
                </div>
              </div>
              <p style="margin:0 0 6px;"><strong>Problem:</strong> ${formatRichText(it.problem)}</p>
              <p style="margin:0 0 10px;"><strong>Recommendation:</strong> ${formatRichText(it.recommendation)}</p>
              <div class="before-after">
                <div class="ba-box ba-before"><strong>Before:</strong> ${formatRichText(it.before_state || "")}</div>
                <div class="ba-box ba-after"><strong>After:</strong> ${formatRichText(it.after_state || "")}</div>
              </div>
              <div class="grid-2" style="gap:10px;margin-top:8px;">
                <div class="small"><strong>Expected Benefits:</strong> ${(it.expected_benefits || []).map((b) => `&#10003; ${esc(b)}`).join(" &nbsp;&middot;&nbsp; ")}</div>
                <div class="small muted"><strong>Trade-offs:</strong> ${formatRichText(it.tradeoffs || "—")}</div>
              </div>
              ${(it.implementation_steps || []).length ? `<div class="small" style="margin-top:8px;padding-top:8px;border-top:1px dashed var(--border);"><strong>Steps:</strong> ${it.implementation_steps.map((s, i) => `<strong>${i + 1}.</strong> ${esc(s)}`).join(" &nbsp;&rarr;&nbsp; ")}</div>` : ""}
            </div>
          `;
        }).join("") || `<div class="card muted">No improvements match this filter.</div>`}
      </div>

      <div class="card" style="margin-top:18px;">
        <div class="card-header">
          <h3 class="card-title">Current vs. Proposed Improved Architecture</h3>
          <div style="display:flex;gap:6px;flex-wrap:wrap;">
            <button class="btn btn-sm ${state.impGraphMode === "svg" ? "btn-primary" : ""}" data-imp-mode="svg">Interactive SVG</button>
            <button class="btn btn-sm ${state.impGraphMode === "mermaid" ? "btn-primary" : ""}" data-imp-mode="mermaid">Mermaid</button>
            <button class="btn btn-sm" id="dlImprovedSvgBtn">&#8681; Download SVG</button>
            ${imp.improved_diagram_mermaid ? `<button class="btn btn-sm" id="copyImprovedMermaid">Copy Mermaid</button>` : ""}
          </div>
        </div>
        <div class="grid-2">
          <div>
            <div class="small muted" style="font-weight:700;margin-bottom:6px;">CURRENT ARCHITECTURE</div>
            <div class="diagram-frame svg-host">
              ${state.impGraphMode === "svg" ? renderGraphSVG(rec.pass1, { markerId: "impCur" }) : `<div id="impCurMermaid">Rendering Mermaid...</div>`}
            </div>
          </div>
          <div>
            <div class="small" style="font-weight:700;margin-bottom:6px;color:var(--green);">PROPOSED IMPROVED ARCHITECTURE (Green = New, Blue = Upgraded)</div>
            <div class="diagram-frame svg-host" id="improvedGraphHost">
              ${state.impGraphMode === "svg"
                ? (imp.improved_graph?.nodes?.length ? renderGraphSVG(imp.improved_graph, { markerId: "impNew", showStatus: true }) : `<pre style="font-size:12px;"><code>${esc(imp.improved_diagram_mermaid || "Not provided")}</code></pre>`)
                : `<div id="impNewMermaid">Rendering Mermaid...</div>`
              }
            </div>
          </div>
        </div>
      </div>
    `;
  }

  function renderChat(state) {
    const rec = state.current;
    if (!rec) return noAnalysisCard("Load a Diagram First", "Open or analyze a diagram to ask real contextual follow-up questions.");
    const history = rec.chat_history || [];
    const starters = [
      "Walk me through the biggest failure risk simply.",
      "Explain every security gap in this diagram.",
      "Which upgrade gives the biggest reliability gain for minimal cost?",
      "What happens during a sudden 10x traffic spike?",
    ];

    return `
      <div class="toolbar" style="margin-bottom:10px;">
        <div class="chip-row" style="margin:0;">
          ${starters.map((s) => `<button class="chip" data-chat-prompt="${esc(s)}">${esc(s)}</button>`).join("")}
        </div>
        ${history.length ? `<button class="btn btn-sm btn-danger" id="clearChatBtn">Clear Chat</button>` : ""}
      </div>

      <div class="chat-shell">
        <div class="chat-messages" id="chatMessages">
          ${history.length === 0 ? `
            <div class="muted" style="text-align:center;margin:auto;max-width:440px;">
              <div style="font-size:28px;margin-bottom:8px;">&#128172;</div>
              <strong>Ask anything about <em>${esc(rec.title)}</em></strong>
              <p class="small">Answers are powered by your configured real AI model grounded in the original diagram, Pass 1 inventory, and Pass 2 deep analysis.</p>
            </div>
          ` : history.map((m, i) => `
            <div class="chat-bubble ${m.role === "user" ? "user" : "assistant"}">
              ${m.role === "user" ? esc(m.content) : renderMarkdown(m.content)}
              ${m.role === "assistant" ? `
                <div style="display:flex;justify-content:space-between;align-items:center;margin-top:8px;gap:8px;">
                  <span class="small muted">${esc(m.model || "")}</span>
                  <button class="btn btn-sm btn-ghost" data-copy-chat="${i}" style="padding:2px 6px;">Copy</button>
                </div>
              ` : ""}
            </div>
          `).join("")}
          ${state.chatLoading ? `<div class="chat-bubble assistant muted">Analyzing with real model...</div>` : ""}
        </div>

        <form class="chat-composer" id="chatForm">
          <textarea id="chatInput" rows="1" placeholder="Ask a follow-up question... (Enter to send, Shift+Enter for new line)" ${state.chatLoading ? "disabled" : ""}></textarea>
          <button type="submit" class="btn btn-primary" ${state.chatLoading ? "disabled" : ""}>Send</button>
        </form>
      </div>
    `;
  }

  function renderReport(state) {
    const rec = state.current;
    if (!rec) return noAnalysisCard("No Report Available", "Analyze a diagram first to generate a printable, downloadable architecture review report.");
    const sectionsMeta = [
      ["overview", "Overview & Scores"],
      ["components", "Components & Connections"],
      ["flows", "Data & Control Flows"],
      ["glossary", "Complete Term Glossary"],
      ["analysis", "7-Pillar Risk Analysis"],
      ["questions", "Questions to Ask"],
      ["improvements", "Improvement Suggestions"],
      ["uncertainties", "Extraction Uncertainties"],
    ];
    const sel = state.reportSections;
    const secParam = Array.from(sel).join(",");
    const p1 = rec.pass1 || {};
    const p2 = rec.pass2 || {};
    const ov = p2.overview || {};
    const allQs = getAllQuestions(rec);
    const qStates = rec.question_states || {};

    return `
      <div class="card no-print" style="margin-bottom:16px;">
        <div class="card-header">
          <h3 class="card-title">Build &amp; Export Full Report</h3>
          <div style="display:flex;gap:7px;flex-wrap:wrap;">
            <button class="btn btn-primary btn-sm" id="printReportBtn">&#128424; Print / Save PDF</button>
            <a class="btn btn-sm" href="/api/analyses/${encodeURIComponent(rec.id)}/export?format=html&sections=${encodeURIComponent(secParam)}">&#8681; HTML</a>
            <a class="btn btn-sm" href="/api/analyses/${encodeURIComponent(rec.id)}/export?format=md&sections=${encodeURIComponent(secParam)}">&#8681; Markdown</a>
            <a class="btn btn-sm" href="/api/analyses/${encodeURIComponent(rec.id)}/export?format=json">&#8681; Full JSON</a>
            <a class="btn btn-sm" href="/api/analyses/${encodeURIComponent(rec.id)}/export?format=csv&kind=glossary">&#8681; Glossary CSV</a>
            <button class="btn btn-sm" id="copyReportMdBtn">Copy MD</button>
          </div>
        </div>
        <div style="display:flex;gap:12px;flex-wrap:wrap;align-items:center;">
          ${sectionsMeta.map(([key, label]) => `<label style="display:flex;align-items:center;gap:5px;font-size:12.5px;cursor:pointer;"><input type="checkbox" data-rp-sec="${key}" ${sel.has(key) ? "checked" : ""}> ${esc(label)}</label>`).join("")}
          <button class="btn btn-sm btn-ghost" id="rpSelectAllBtn">All</button>
          <button class="btn btn-sm btn-ghost" id="rpSelectMinBtn">Executive</button>
        </div>
      </div>

      <article class="report-preview-paper">
        <div style="font-size:11px;font-weight:700;letter-spacing:0.12em;color:#2563eb;">ARCHLENS ARCHITECTURE REVIEW REPORT</div>
        <h1 style="margin:6px 0 6px;font-size:28px;">${esc(ov.title || p1.diagram_title || rec.title)}</h1>
        <div style="color:#475569;font-size:13px;margin-bottom:16px;">
          Model: <strong>${rec.is_sample ? "Sample Walkthrough (Demo)" : esc(rec.provider + " / " + rec.model)}</strong> &middot;
          Confidence: <strong>${esc(p1.extraction_confidence ?? "N/A")}%</strong> &middot;
          Score: <strong>${esc(ov.overall_score ?? "N/A")}/100</strong> (${esc(ov.maturity_level || "")})
        </div>

        ${sel.has("overview") ? `<h2>1. Executive Overview</h2><p>${formatRichText(ov.summary || "")}</p><table><thead><tr><th>Pillar</th><th>Score</th><th>Status</th><th>Rationale</th></tr></thead><tbody>${(ov.pillar_scores || []).map((p) => `<tr><td>${esc(p.pillar)}</td><td><strong>${esc(p.score)}/100</strong></td><td>${esc(p.status)}</td><td>${esc(p.rationale)}</td></tr>`).join("")}</tbody></table>` : ""}
        ${sel.has("components") ? `<h2>2. Components &amp; Layers (${(p1.nodes || []).length})</h2><table><thead><tr><th>ID</th><th>Component</th><th>Layer</th><th>Technology</th><th>Notes</th></tr></thead><tbody>${(p1.nodes || []).map((n) => `<tr><td><code>${esc(n.id)}</code></td><td><strong>${esc(n.label)}</strong></td><td>${esc(n.layer)}</td><td>${esc(n.technology_hint)}</td><td>${esc(n.notes || n.sublabel || "")}</td></tr>`).join("")}</tbody></table>` : ""}
        ${sel.has("flows") ? `<h2>3. Data &amp; Control Flows (${(p2.flows || []).length})</h2>${(p2.flows || []).map((f) => `<div class="rp-card"><strong>${esc(f.name)}</strong> (${esc(f.flow_type)})<p style="margin:6px 0;">${esc(f.summary)}</p><ol style="margin:0;padding-left:18px;">${(f.steps || []).map((s) => `<li><strong><code>${esc(s.from_id)}</code> &rarr; <code>${esc(s.to_id)}</code></strong> [${esc(s.protocol)}, ${esc(s.sync_or_async)}]: ${esc(s.action)}</li>`).join("")}</ol></div>`).join("")}` : ""}
        ${sel.has("glossary") ? `<h2>4. Complete Term Glossary (${(p2.glossary || []).length})</h2>${(p2.glossary || []).map((g) => `<div class="rp-card"><strong>${esc(g.term)}</strong>${g.acronym_expansion ? ` <em>(${esc(g.acronym_expansion)})</em>` : ""} &middot; <small>${esc(g.category)}</small><div><strong>Plain:</strong> ${esc(g.plain_explanation)}</div><div><strong>Technical:</strong> ${esc(g.technical_definition)}</div><div><strong>Here:</strong> ${esc(g.role_in_this_diagram)}</div></div>`).join("")}` : ""}
        ${sel.has("analysis") ? `<h2>5. Risk &amp; Deep Analysis</h2>${Object.entries(p2.analysis || {}).map(([k, dim]) => `<div class="rp-card"><strong>${esc(k.replace(/_/g, " ").toUpperCase())}</strong><p style="margin:4px 0 8px;">${esc(dim.summary || "")}</p>${(dim.findings || []).map((f) => `<div style="margin-top:6px;"><strong>[${esc(f.severity)}] ${esc(f.title)}</strong> (${esc(f.status)}): ${esc(f.description)} <em>Fix: ${esc(f.recommendation)}</em></div>`).join("")}</div>`).join("")}` : ""}
        ${sel.has("questions") ? `<h2>6. Questions to Ask (${allQs.length})</h2>${allQs.map((q, i) => { const st = qStates[q.id] || {}; return `<div class="rp-card"><strong>[${st.reviewed ? "✓" : " "}] Q${i + 1}. ${esc(q.question)}</strong> <small>(${esc(q.category)} &middot; ${esc(q.priority)})</small><div><strong>Why:</strong> ${esc(q.why_it_matters)}</div><div><strong>Good Answer:</strong> ${esc(q.what_good_looks_like)}</div>${st.note ? `<div style="color:#059669;"><strong>Notes:</strong> ${esc(st.note)}</div>` : ""}</div>`; }).join("")}` : ""}
        ${sel.has("improvements") ? `<h2>7. Structure Improvement Suggestions (${((p2.improvements || {}).items || []).length})</h2><p>${esc((p2.improvements || {}).summary || "")}</p>${((p2.improvements || {}).items || []).map((it) => `<div class="rp-card"><strong>${esc(it.priority)} — ${esc(it.title)}</strong> (${esc(it.horizon)}, Effort ${esc(it.effort)}/5, Impact ${esc(it.impact)}/5)<div><strong>Problem:</strong> ${esc(it.problem)}</div><div><strong>Recommendation:</strong> ${esc(it.recommendation)}</div><div><strong>Trade-offs:</strong> ${esc(it.tradeoffs)}</div></div>`).join("")}` : ""}
        ${sel.has("uncertainties") && (p1.uncertainties || []).length ? `<h2>8. Extraction Uncertainties</h2><ul>${p1.uncertainties.map((u) => `<li><strong>[${esc(u.impact)}] ${esc(u.item)}:</strong> ${esc(u.reason)}</li>`).join("")}</ul>` : ""}
      </article>
    `;
  }

  function renderHistory(state) {
    const allItems = state.history || [];
    const q = (state.filters.histSearch || "").toLowerCase();
    const items = allItems.filter((it) => !q || `${it.title} ${it.provider} ${it.model} ${it.source_type}`.toLowerCase().includes(q));

    return `
      <div class="toolbar">
        <div class="search-wrap">
          <input type="search" id="histSearchInput" placeholder="Search saved diagrams..." value="${esc(state.filters.histSearch || "")}">
        </div>
        <div style="display:flex;gap:8px;">
          <input type="file" id="histImportJsonInput" class="hidden" accept=".json,application/json">
          <button class="btn btn-sm" id="histImportJsonBtn">&#8681; Import Report JSON</button>
          <button class="btn btn-primary btn-sm" data-goto="upload">+ Analyze New</button>
        </div>
      </div>

      ${!items.length ? `
        <div class="empty-state">
          <h2 style="margin:0 0 6px;">${allItems.length ? "No Matching Analyses" : "No Saved Analyses Yet"}</h2>
          <p class="muted" style="margin:0 0 16px;">Every analyzed diagram is saved locally in SQLite so you can reopen, rename, compare, or re-export anytime.</p>
          <button class="btn btn-primary" data-goto="upload">Analyze Your First Diagram</button>
        </div>
      ` : `
        <div class="history-grid">
          ${items.map((it) => `
            <div class="history-card">
              <div class="history-thumb">
                ${it.thumbnail_url && it.mime_type !== "application/pdf"
                  ? `<img src="${it.thumbnail_url}" alt="${esc(it.title)}">`
                  : `<div class="muted small" style="text-align:center;padding:12px;"><strong>${esc(it.source_type || it.mime_type || "Diagram")}</strong><div class="small muted">${esc(it.source_filename || "")}</div></div>`
                }
              </div>
              <div class="history-body">
                <strong style="font-size:14.5px;">${esc(it.title)}</strong>
                <div style="display:flex;gap:5px;flex-wrap:wrap;">
                  <span class="badge ${it.is_sample ? "badge-violet" : "badge-blue"}">${it.is_sample ? "Sample" : esc(it.provider + "/" + it.model)}</span>
                  ${it.score != null ? `<span class="badge badge-green">${esc(it.score)}/100</span>` : ""}
                </div>
                <div class="small muted">${it.nodes_count} nodes &middot; ${it.glossary_count} terms &middot; ${it.questions_count} Qs &middot; ${it.improvements_count || 0} upgrades</div>
                <div class="small muted">${esc(String(it.created_at || "").slice(0, 16).replace("T", " "))}</div>
                <div style="display:flex;gap:6px;margin-top:auto;">
                  <button class="btn btn-primary btn-sm" style="flex:1;" data-open-history="${esc(it.id)}">Open</button>
                  <button class="btn btn-sm" data-rename-history="${esc(it.id)}" title="Rename">&#9998;</button>
                  <button class="btn btn-sm btn-danger" data-del-history="${esc(it.id)}">Delete</button>
                </div>
              </div>
            </div>
          `).join("")}
        </div>
      `}
    `;
  }

  function renderSettings(state) {
    const cfg = state.config || {};
    const pMeta = cfg.provider_meta || {};
    const selProv = state.settingsProvider || cfg.active_provider || "gemini";
    const meta = pMeta[selProv] || {};
    const pCfg = (cfg.providers || {})[selProv] || {};
    const suggested = Array.from(new Set([...(state.discoveredModels[selProv] || []), ...(meta.suggested_models || [])]));

    return `
      <div class="card" style="margin-bottom:16px;">
        <h3 class="card-title" style="margin-bottom:6px;">Configure Real Multimodal AI Provider</h3>
        <p class="small muted" style="margin:0 0 14px;">API keys are saved strictly locally in <code>data/config.json</code> — never exposed to exports or logs.</p>

        <div class="provider-grid">
          ${Object.values(pMeta).map((pm) => {
            const pc = (cfg.providers || {})[pm.id] || {};
            const ok = !pm.requires_key || pc.has_key;
            return `
              <div class="provider-tile ${selProv === pm.id ? "active" : ""}" data-select-provider="${esc(pm.id)}">
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;">
                  <strong style="font-size:13.5px;">${esc(pm.name)}</strong>
                  <span class="status-dot ${ok ? "ready" : ""}"></span>
                </div>
                <div class="small muted mono">${esc(pc.model || pm.default_model)}</div>
                <div style="margin-top:6px;display:flex;gap:4px;flex-wrap:wrap;">
                  ${pm.supports_pdf ? `<span class="badge badge-cyan">Native PDF</span>` : ""}
                  ${!pm.requires_key ? `<span class="badge badge-green">Local / Free</span>` : ""}
                  ${cfg.active_provider === pm.id ? `<span class="badge badge-blue">Active</span>` : ""}
                </div>
              </div>
            `;
          }).join("")}
        </div>

        <div style="padding:18px;border-radius:12px;background:var(--surface-2);border:1px solid var(--border);">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;flex-wrap:wrap;gap:8px;">
            <div>
              <strong style="font-size:15.5px;">${esc(meta.name || selProv)}</strong>
              <div class="small muted">${esc(meta.notes || "")}</div>
            </div>
            ${cfg.active_provider !== selProv ? `<button class="btn btn-sm btn-primary" id="setActiveProvBtn">Use as Active Provider</button>` : `<span class="badge badge-green">Active Provider</span>`}
          </div>

          <div class="grid-2">
            <div class="field">
              <label class="field-label" for="cfgApiKey">${meta.requires_key ? "API Key" : "API Key (Optional for Local Servers)"}</label>
              <div style="display:flex;gap:6px;">
                <input type="password" id="cfgApiKey" placeholder="${pCfg.has_key ? `Saved (${pCfg.key_preview}) — paste new key to replace` : "Paste your real API key here..."}">
                <button class="btn btn-sm" id="toggleKeyVisBtn" type="button" title="Show/Hide">&#128065;</button>
              </div>
              ${pCfg.has_key ? `<button class="btn btn-sm btn-ghost" id="clearKeyBtn" style="margin-top:4px;color:var(--red);">Remove saved key</button>` : ""}
            </div>

            <div class="field">
              <label class="field-label" for="cfgModel">Vision Model ID</label>
              <input type="text" id="cfgModel" list="modelSuggestionsList" value="${esc(pCfg.model || meta.default_model || "")}">
              <datalist id="modelSuggestionsList">${suggested.map((m) => `<option value="${esc(m)}">`).join("")}</datalist>
            </div>
          </div>

          <div class="grid-2">
            <div class="field">
              <label class="field-label" for="cfgBaseUrl">API Base URL</label>
              <input type="url" id="cfgBaseUrl" value="${esc(pCfg.base_url || meta.base_url || "")}">
            </div>
            <div class="field">
              <label class="field-label" for="cfgTemp">Temperature: <strong id="cfgTempVal">${esc(cfg.temperature ?? 0.15)}</strong> (lower = stricter literal reading)</label>
              <input type="range" id="cfgTemp" min="0" max="0.8" step="0.05" value="${esc(cfg.temperature ?? 0.15)}" style="width:100%;">
            </div>
          </div>

          <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;">
            <button class="btn btn-primary" id="saveSettingsBtn">Save Settings</button>
            <button class="btn" id="testConnBtn">Test Real Connection</button>
            ${selProv === "ollama" ? `<button class="btn" id="detectOllamaBtn">Auto-Detect Local Models</button>` : ""}
            <span id="testConnStatus" class="small"></span>
          </div>
        </div>
      </div>

      <div class="card">
        <h3 class="card-title" style="margin-bottom:8px;">Recommended Setup Tips</h3>
        <ul style="margin:0;padding-left:18px;font-size:13px;color:var(--text-2);">
          <li><strong>Google Gemini:</strong> Best default for high-accuracy reading of PNG, SVG, multi-page PDF, JSON, and large glossaries (<code>gemini-2.5-flash</code> or <code>gemini-2.5-pro</code>).</li>
          <li><strong>OpenAI / Claude:</strong> Excellent architectural reasoning and trade-off critique (<code>gpt-4o</code>, <code>gpt-4.1</code>, <code>claude-sonnet-4-20250514</code>).</li>
          <li><strong>Local Ollama (No Key):</strong> Run <code>ollama pull qwen2.5vl:7b</code> or <code>llama3.2-vision:11b</code> and click <em>Auto-Detect Local Models</em>.</li>
        </ul>
      </div>
    `;
  }

  function renderSimulator(state) {
    const rec = state.current;
    if (!rec) return noAnalysisCard("No Architecture Loaded", "Analyze a diagram or open the sample walkthrough to run hypothetical failure & traffic simulations.");
    const nodes = rec.pass1?.nodes || [];
    const edges = rec.pass1?.edges || [];
    const detailMap = new Map((rec.pass2?.component_details || []).map((d) => [d.node_id, d]));
    const targetId = state.simTargetId || (nodes[0]?.id || "");
    const scenario = state.simScenario || "crash";

    // BFS downstream impact from targetId
    const impacted = new Set();
    const queue = [targetId];
    while (queue.length) {
      const cur = queue.shift();
      for (const e of edges) {
        if (e.source === cur && !impacted.has(e.target) && e.target !== targetId) {
          impacted.add(e.target);
          queue.push(e.target);
        }
      }
    }
    const targetNode = nodes.find((n) => n.id === targetId);
    const targetDetail = detailMap.get(targetId) || {};

    return `
      <div class="notice notice-amber">
        <span>&#9889;</span>
        <div><strong>Hypothetical Graph Simulation:</strong> Traces real extracted dependencies (<code>${nodes.length}</code> nodes, <code>${edges.length}</code> edges) to estimate blast radius. Clearly distinct from verified runtime telemetry.</div>
      </div>

      <div class="grid-2" style="margin-bottom:16px;">
        <div class="card">
          <h3 class="card-title" style="margin-bottom:12px;">1. Select Component &amp; Failure Scenario</h3>
          <div class="field">
            <label class="field-label" for="simNodeSelect">Target Component</label>
            <select id="simNodeSelect">
              ${nodes.map((n) => `<option value="${esc(n.id)}" ${n.id === targetId ? "selected" : ""}>${esc(n.id)} — ${esc(n.label)} (${esc(n.layer)})</option>`).join("")}
            </select>
          </div>
          <div class="field" style="margin-bottom:0;">
            <label class="field-label">Scenario</label>
            <div class="chip-row" style="margin:0;">
              <button class="chip ${scenario === "crash" ? "active" : ""}" data-sim-scen="crash">Service Crash / Outage</button>
              <button class="chip ${scenario === "latency" ? "active" : ""}" data-sim-scen="latency">10x Latency Spike</button>
              <button class="chip ${scenario === "traffic" ? "active" : ""}" data-sim-scen="traffic">10x Traffic Surge</button>
            </div>
          </div>
        </div>

        <div class="card">
          <h3 class="card-title" style="margin-bottom:10px;">2. Simulated Blast Radius</h3>
          <div style="display:flex;gap:14px;align-items:center;margin-bottom:10px;">
            <div class="kpi-value" style="color:${impacted.size > 2 ? "var(--red)" : "var(--amber)"};">${impacted.size}</div>
            <div class="small muted">downstream component${impacted.size === 1 ? "" : "s"} directly or transitively affected if <strong>${esc(targetNode?.label || targetId)}</strong> experiences a <strong>${esc(scenario)}</strong>.</div>
          </div>
          <div style="display:flex;gap:6px;flex-wrap:wrap;">
            ${Array.from(impacted).map((id) => `<span class="badge badge-red">${esc(id)}</span>`).join("") || `<span class="badge badge-green">No downstream edges</span>`}
          </div>
        </div>
      </div>

      <div class="card">
        <h3 class="card-title" style="margin-bottom:8px;">Failure Mode &amp; Recovery Considerations for ${esc(targetNode?.label || targetId)}</h3>
        <p class="small" style="margin:0 0 8px;"><strong>Known Failure Mode:</strong> ${formatRichText(targetDetail.failure_mode || "Not specified in Pass 2.")}</p>
        <p class="small muted" style="margin:0;"><strong>Scaling Behavior:</strong> ${formatRichText(targetDetail.scaling_behavior || "Not specified.")}</p>
      </div>
    `;
  }

  return {
    renderLanding,
    renderUpload,
    renderOverview,
    renderCanvas,
    renderComponents,
    renderFlows,
    renderGlossary,
    renderAnalysis,
    renderQuestions,
    renderImprovements,
    renderSimulator,
    renderChat,
    renderReport,
    renderHistory,
    renderSettings,
    getAllQuestions,
  };
})();
