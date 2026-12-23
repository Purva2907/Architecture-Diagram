/* ArchLens v2 app controller — universal ingestion, PDF rendering, live preview, and all 12 sections */
(() => {
  const SECTION_META = {
    upload: { title: "Upload & Analyze", sub: "Accepts Image, SVG, PDF, JSON, Draw.io XML, Mermaid, PlantUML, YAML, Terraform, URL & Text" },
    overview: { title: "Overview", sub: "Executive summary, score gauge, radar chart, reconstructed diagram & uncertainties" },
    components: { title: "Components & Layers", sub: "Searchable catalog of every box, boundary, dependency & SPOF" },
    flows: { title: "Data & Control Flows", sub: "Step-by-step request, auth, and asynchronous event traces" },
    glossary: { title: "Term Glossary", sub: "Every single term, acronym, protocol & pattern explained neatly and accurately" },
    analysis: { title: "Risk & Deep Analysis", sub: "Security, Reliability, Scalability, Data, Performance, Ops & Cost" },
    questions: { title: "Questions to Ask", sub: "Principal-architect review questions with checkable notes & custom additions" },
    improvements: { title: "Structure Improvements", sub: "Prioritized P0–P3 roadmap, interactive matrix & upgraded diagram" },
    chat: { title: "Ask the Diagram", sub: "Real live follow-up Q&A grounded in your diagram & analysis" },
    report: { title: "Full Report & Export", sub: "Compile, print to PDF, or export HTML / Markdown / JSON / CSV" },
    history: { title: "History", sub: "Saved analyses stored locally in SQLite (plus JSON import)" },
    settings: { title: "Model Settings", sub: "Configure real Vision AI providers & test live connectivity" },
  };

  const QUICK_SAMPLES = {
    mermaid: `flowchart LR
  U["Web/Mobile Client"] -->|HTTPS| CDN["CloudFront CDN + WAF"]
  CDN -->|HTTPS| GW["API Gateway (JWT)"]
  GW -->|REST| OS["Order Service"]
  GW -->|REST| PS["Product Service"]
  PS -->|RESP| R["Redis Cache"]
  OS -->|SQL| DB["PostgreSQL Primary"]
  OS -.->|Event| Q["SQS Queue + DLQ"]
  Q -.->|Consume| W["Notification Worker"]`,
    graph_json: JSON.stringify({
      title: "Payments Microservices Graph",
      nodes: [
        { id: "c1", label: "Mobile App", layer: "Client" },
        { id: "g1", label: "API Gateway", layer: "Edge" },
        { id: "s1", label: "Payments API", layer: "Service" },
        { id: "s2", label: "Ledger Service", layer: "Service" },
        { id: "d1", label: "PostgreSQL", layer: "Database" },
        { id: "q1", label: "Kafka Topic", layer: "Messaging" },
      ],
      edges: [
        { source: "c1", target: "g1", protocol: "HTTPS" },
        { source: "g1", target: "s1", protocol: "gRPC" },
        { source: "s1", target: "q1", protocol: "Kafka" },
        { source: "q1", target: "s2", protocol: "Kafka" },
        { source: "s2", target: "d1", protocol: "SQL/TLS" },
      ],
    }, null, 2),
    openapi_json: JSON.stringify({
      openapi: "3.0.3",
      info: { title: "Checkout API", version: "1.0.0" },
      servers: [{ url: "https://api.example.com/v1" }],
      paths: {
        "/auth/token": { post: { summary: "Issue JWT token" } },
        "/products": { get: { summary: "List catalog" } },
        "/orders": { post: { summary: "Create order" }, get: { summary: "List orders" } },
        "/webhooks/stripe": { post: { summary: "Stripe payment confirmation" } },
      },
    }, null, 2),
    compose: `services:
  nginx:
    image: nginx:alpine
    ports: ["443:443"]
  api:
    build: ./api
    depends_on: [postgres, redis, rabbitmq]
  worker:
    build: ./worker
    depends_on: [rabbitmq, postgres]
  postgres:
    image: postgres:16
  redis:
    image: redis:7-alpine
  rabbitmq:
    image: rabbitmq:3-management`,
    plain: `Users access our SaaS analytics web app over HTTPS through Cloudflare CDN into a Load Balancer and two stateless FastAPI servers inside a private VPC. FastAPI reads dashboards from Redis cache, writes operational records to PostgreSQL RDS, and pushes heavy CSV export jobs to Celery backed by Redis. Workers save generated exports to S3 and send completion emails via SES.`,
  };

  const state = {
    section: "landing",
    user: null,
    notifications: [],
    unreadNotifs: 0,
    config: null,
    current: null,
    history: [],
    upload: {
      mode: "image",
      dataUrl: "",
      mime: "",
      name: "",
      size: 0,
      text: "",
      context: "",
      detailLevel: "thorough",
      urlInput: "",
      attachments: [],
      parsePreview: null,
      pdfDoc: null,
      pdfPage: 1,
      pdfPageCount: 0,
      pdfPreviewUrl: "",
    },
    activeJob: null,
    pollTimer: null,
    parseDebounce: null,
    overviewGraphMode: "svg",
    impGraphMode: "svg",
    highlightImpId: null,
    selectedNodeId: null,
    activeFlowId: null,
    activeAnalysisDim: "security",
    showAddQuestion: false,
    chatLoading: false,
    settingsProvider: "gemini",
    discoveredModels: {},
    reportSections: new Set(["overview", "components", "flows", "glossary", "analysis", "questions", "improvements", "uncertainties"]),
    filters: { compSearch: "", compLayer: "All", spofOnly: false, glossSearch: "", glossCat: "All", glossSort: "default", analysisSev: "All", qCat: "All", qStatus: "all", qSearch: "", impHorizon: "All", impPrio: "All", histSearch: "" },
    lightboxZoom: 1,
  };

  window.showToast = (msg, kind = "info") => {
    const stack = document.getElementById("toastStack");
    const el = document.createElement("div");
    el.className = `toast ${kind}`;
    el.textContent = msg;
    stack.appendChild(el);
    setTimeout(() => el.remove(), 4200);
  };

  async function api(url, opts = {}) {
    const res = await fetch(url, {
      headers: { "Content-Type": "application/json", ...(opts.headers || {}) },
      ...opts,
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || `Request failed (${res.status})`);
    return data;
  }

  function downloadBlob(content, filename, mime) {
    const blob = new Blob([content], { type: mime });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = filename;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1500);
  }

  function updateSidebarMeta() {
    const cfg = state.config || {};
    const active = cfg.active_provider || "gemini";
    const meta = (cfg.provider_meta || {})[active] || {};
    const pCfg = (cfg.providers || {})[active] || {};
    const ready = !meta.requires_key || pCfg.has_key;

    document.getElementById("modelStatusDot").className = `status-dot ${ready ? "ready" : ""}`;
    document.getElementById("activeModelLabel").textContent = ready
      ? `${meta.name?.split(" ")[0] || active}: ${pCfg.model || meta.default_model || ""}`
      : `Setup AI Model`;

    const r = state.current;
    document.getElementById("badge-overview").textContent = r?.pass2?.overview?.overall_score != null ? `${r.pass2.overview.overall_score}` : "";
    const cvBadge = document.getElementById("badge-canvas");
    if (cvBadge) cvBadge.textContent = r ? `${(r.pass1?.nodes || []).length}` : "";
    document.getElementById("badge-components").textContent = r ? `${(r.pass1?.nodes || []).length}` : "";
    document.getElementById("badge-flows").textContent = r ? `${(r.pass2?.flows || []).length}` : "";
    document.getElementById("badge-glossary").textContent = r ? `${(r.pass2?.glossary || []).length}` : "";
    const findingsCount = r ? Object.values(r.pass2?.analysis || {}).reduce((acc, d) => acc + ((d?.findings || []).length), 0) : 0;
    document.getElementById("badge-analysis").textContent = r ? `${findingsCount}` : "";
    document.getElementById("badge-questions").textContent = r ? `${window.ArchViews.getAllQuestions(r).length}` : "";
    document.getElementById("badge-improvements").textContent = r ? `${((r.pass2?.improvements?.items) || []).length}` : "";
    document.getElementById("badge-history").textContent = state.history.length ? `${state.history.length}` : "";

    document.querySelectorAll(".nav-item.requires-analysis").forEach((btn) => {
      btn.classList.toggle("disabled-hint", !r);
    });
  }

  function renderTopbarActions() {
    const host = document.getElementById("topbarActions");
    const r = state.current;
    const authBtn = state.user
      ? `<button class="btn btn-sm" id="logoutBtn" title="${window.ArchExports.esc(state.user.email)}">${window.ArchExports.esc(state.user.name)} &middot; Sign Out</button>`
      : `<button class="btn btn-sm" id="openAuthBtn">Sign In</button>`;
    const notifBtn = `<button class="btn btn-sm" id="markNotifReadBtn" title="Mark notifications read">&#128276;${state.unreadNotifs ? ` <span class="badge badge-cyan">${state.unreadNotifs}</span>` : ""}</button>`;

    if (!r || state.section === "upload" || state.section === "settings" || state.section === "history" || state.section === "landing") {
      host.innerHTML = `${notifBtn}${authBtn}<button class="btn btn-sm" data-goto="settings">Model Settings</button>`;
    } else {
      host.innerHTML = `
        ${r.is_sample ? `<span class="badge badge-violet">Sample Demo</span>` : `<span class="badge badge-green">${window.ArchExports.esc(r.model || r.provider)}</span>`}
        <button class="btn btn-sm" data-goto="report">&#128196; Export</button>
        <button class="btn btn-sm btn-primary" data-goto="upload">+ New</button>
        ${notifBtn}${authBtn}
      `;
    }
    host.querySelector("#openAuthBtn")?.addEventListener("click", () => document.getElementById("authModal").classList.remove("hidden"));
    host.querySelector("#logoutBtn")?.addEventListener("click", async () => {
      await api("/api/auth/logout", { method: "POST" });
      state.user = null;
      await refreshHistory();
      await refreshNotifications();
      renderActiveSection();
      window.showToast("Signed out.", "info");
    });
    host.querySelector("#markNotifReadBtn")?.addEventListener("click", async () => {
      await api("/api/notifications/read", { method: "POST" });
      await refreshNotifications();
      renderTopbarActions();
      window.showToast(state.notifications[0]?.message || "All notifications read.", "info");
    });
  }

  function renderActiveSection() {
    const views = window.ArchViews;
    const map = {
      landing: views.renderLanding,
      upload: views.renderUpload,
      overview: views.renderOverview,
      canvas: views.renderCanvas,
      components: views.renderComponents,
      flows: views.renderFlows,
      glossary: views.renderGlossary,
      analysis: views.renderAnalysis,
      questions: views.renderQuestions,
      improvements: views.renderImprovements,
      chat: views.renderChat,
      report: views.renderReport,
      history: views.renderHistory,
      settings: views.renderSettings,
    };

    const sec = state.section;
    const meta = SECTION_META[sec] || SECTION_META.upload;
    document.getElementById("topbarTitle").textContent = meta.title;
    document.getElementById("topbarSub").textContent = (sec !== "upload" && sec !== "history" && sec !== "settings" && state.current)
      ? `${state.current.title} — ${meta.sub}`
      : meta.sub;

    document.querySelectorAll(".nav-item").forEach((b) => b.classList.toggle("active", b.dataset.section === sec));
    document.querySelectorAll(".section-view").forEach((el) => el.classList.remove("active"));
    const target = document.getElementById(`view-${sec}`);
    target.classList.add("active");
    target.innerHTML = map[sec](state);

    updateSidebarMeta();
    renderTopbarActions();
    wireSectionEvents(sec, target);

    if (sec === "canvas" && state.current) {
      window.ArchCanvas.mount(document.getElementById("archCanvasMount"), state.current, (nid) => {
        state.selectedNodeId = nid;
        goto("components");
      });
    }
    if (sec === "overview" && state.overviewGraphMode === "mermaid" && state.current?.pass2?.current_diagram_mermaid) {
      window.ArchDiagrams.tryRenderMermaid(document.getElementById("overviewMermaidMount"), state.current.pass2.current_diagram_mermaid);
    }
    if (sec === "improvements" && state.impGraphMode === "mermaid" && state.current) {
      window.ArchDiagrams.tryRenderMermaid(document.getElementById("impCurMermaid"), state.current.pass2?.current_diagram_mermaid);
      window.ArchDiagrams.tryRenderMermaid(document.getElementById("impNewMermaid"), state.current.pass2?.improvements?.improved_diagram_mermaid);
    }
    if (sec === "simulator") {
      root.querySelector("#simNodeSelect")?.addEventListener("change", (e) => { state.simTargetId = e.target.value; renderActiveSection(); });
      root.querySelectorAll("[data-sim-scen]").forEach((b) => b.addEventListener("click", () => { state.simScenario = b.dataset.simScen; renderActiveSection(); }));
    }

    if (sec === "chat") {
      const box = document.getElementById("chatMessages");
      if (box) box.scrollTop = box.scrollHeight;
    }
  }

  function goto(sec) {
    if (!SECTION_META[sec]) return;
    state.section = sec;
    document.getElementById("sidebar").classList.remove("open");
    document.getElementById("mobileBackdrop").classList.add("hidden");
    window.scrollTo({ top: 0, behavior: "instant" });
    renderActiveSection();
  }

  function updateParsePreviewDOM() {
    const host = document.getElementById("parsePreviewHost");
    if (!host) return;
    const preview = state.upload.parsePreview;
    const esc = window.ArchExports.esc;
    if (!preview || preview.format === "empty") {
      host.innerHTML = "";
      return;
    }
    host.innerHTML = `
      <div class="notice notice-blue" style="margin-top:12px;margin-bottom:0;">
        <span>&#9889;</span>
        <div class="small">
          <strong>Auto-Detected: ${esc(preview.label || preview.format)}</strong>
          ${(preview.hints || []).length ? `<div>${esc(preview.hints.join(" · "))}</div>` : ""}
          ${preview.format === "archlens_report_json" ? `<button class="btn btn-sm btn-primary" style="margin-top:6px;" id="directReimportBtn">Re-Import Directly into History</button>` : ""}
        </div>
      </div>
    `;
    document.getElementById("directReimportBtn")?.addEventListener("click", async () => {
      try {
        const parsed = JSON.parse(state.upload.text);
        const rec = await api("/api/analyses/import-json", { method: "POST", body: JSON.stringify({ record: parsed, filename: state.upload.name }) });
        state.current = rec;
        await refreshHistory();
        window.showToast("Re-imported report without using AI tokens!", "success");
        goto("overview");
      } catch (err) { window.showToast(err.message, "error"); }
    });
  }

  function scheduleParsePreview() {
    clearTimeout(state.parseDebounce);
    state.parseDebounce = setTimeout(async () => {
      const txt = state.upload.text || "";
      if (!txt.trim()) {
        state.upload.parsePreview = null;
        updateParsePreviewDOM();
        return;
      }
      try {
        state.upload.parsePreview = await api("/api/parse-preview", {
          method: "POST",
          body: JSON.stringify({ text: txt, filename: state.upload.name }),
        });
        if (state.section === "upload") updateParsePreviewDOM();
      } catch { /* ignore */ }
    }, 320);
  }

  async function renderPdfPageToPng(fileOrArrayBuffer, pageNum = 1) {
    if (!window.pdfjsLib) return null;
    try {
      window.pdfjsLib.GlobalWorkerOptions.workerSrc = "https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js";
      const data = fileOrArrayBuffer instanceof ArrayBuffer ? fileOrArrayBuffer : await fileOrArrayBuffer.arrayBuffer();
      const doc = await window.pdfjsLib.getDocument({ data }).promise;
      state.upload.pdfDoc = doc;
      state.upload.pdfPageCount = doc.numPages;
      state.upload.pdfPage = Math.max(1, Math.min(doc.numPages, pageNum));
      const page = await doc.getPage(state.upload.pdfPage);
      const viewport = page.getViewport({ scale: 2.0 });
      const canvas = document.createElement("canvas");
      canvas.width = viewport.width;
      canvas.height = viewport.height;
      await page.render({ canvasContext: canvas.getContext("2d"), viewport }).promise;
      return canvas.toDataURL("image/png");
    } catch {
      return null;
    }
  }

  async function handleUploadedFile(file) {
    if (!file) return;
    const ext = (file.name.split(".").pop() || "").toLowerCase();
    const isTextLike = file.type.startsWith("text/") || ["json", "xml", "drawio", "mmd", "mermaid", "puml", "plantuml", "dot", "gv", "yaml", "yml", "tf", "hcl", "md", "txt", "csv"].includes(ext);

    if (isTextLike) {
      const reader = new FileReader();
      reader.onload = async () => {
        const txt = String(reader.result || "");
        state.upload.text = txt;
        state.upload.name = file.name;
        state.upload.size = file.size;
        state.upload.mime = file.type || "text/plain";
        state.upload.dataUrl = "";
        state.upload.mode = ext === "json" ? "json" : "text";
        try {
          state.upload.parsePreview = await api("/api/parse-preview", {
            method: "POST",
            body: JSON.stringify({ text: txt, filename: file.name }),
          });
        } catch { /* ignore */ }
        renderActiveSection();
        window.showToast(`Loaded ${file.name} (${state.upload.parsePreview?.label || "source"})`, "success");
      };
      reader.readAsText(file);
      return;
    }

    if (file.type === "application/pdf" || ext === "pdf") {
      const reader = new FileReader();
      reader.onload = async () => {
        state.upload.mode = "pdf";
        state.upload.dataUrl = String(reader.result || "");
        state.upload.mime = "application/pdf";
        state.upload.name = file.name;
        state.upload.size = file.size;
        state.upload.pdfPreviewUrl = "";
        renderActiveSection();
        const pngUrl = await renderPdfPageToPng(file, 1);
        if (pngUrl) {
          state.upload.pdfPreviewUrl = pngUrl;
          renderActiveSection();
          window.showToast(`PDF rendered cleanly (${state.upload.pdfPageCount} page${state.upload.pdfPageCount > 1 ? "s" : ""})`, "success");
        } else {
          window.showToast(`PDF attached: ${file.name} (native PDF mode)`, "info");
        }
      };
      reader.readAsDataURL(file);
      return;
    }

    const reader = new FileReader();
    reader.onload = () => {
      state.upload.mode = "image";
      state.upload.dataUrl = String(reader.result || "");
      state.upload.mime = file.type || (ext === "svg" ? "image/svg+xml" : "image/png");
      state.upload.name = file.name || "pasted-diagram.png";
      state.upload.size = file.size || 0;
      state.upload.parsePreview = null;
      renderActiveSection();
      window.showToast(`Image ready: ${state.upload.name}`, "success");
    };
    reader.readAsDataURL(file);
  }

  async function importReportJsonFile(file) {
    if (!file) return;
    try {
      const parsed = JSON.parse(await file.text());
      const rec = await api("/api/analyses/import-json", {
        method: "POST",
        body: JSON.stringify({ record: parsed, filename: file.name }),
      });
      state.current = rec;
      await refreshHistory();
      window.showToast("Imported saved ArchLens report!", "success");
      goto("overview");
    } catch (err) {
      window.showToast("Import failed: " + err.message, "error");
    }
  }

  async function convertSvgDataUrlToPngIfNeeded(dataUrl, mime) {
    if (mime !== "image/svg+xml") return dataUrl;
    return new Promise((resolve) => {
      const img = new Image();
      img.onload = () => {
        const ratio = (img.naturalHeight || 720) / (img.naturalWidth || 1200);
        const w = Math.max(img.naturalWidth || 1200, 1280);
        const h = Math.max(img.naturalHeight || 720, Math.round(w * ratio));
        const canvas = document.createElement("canvas");
        canvas.width = w;
        canvas.height = h;
        const ctx = canvas.getContext("2d");
        ctx.fillStyle = "#ffffff";
        ctx.fillRect(0, 0, w, h);
        ctx.drawImage(img, 0, 0, w, h);
        resolve(canvas.toDataURL("image/png"));
      };
      img.onerror = () => resolve(dataUrl);
      img.src = dataUrl;
    });
  }

  async function loadSample() {
    try {
      state.current = await api("/api/sample");
      state.selectedNodeId = null;
      state.activeFlowId = null;
      goto("overview");
      window.showToast("Loaded sample walkthrough.", "info");
    } catch (err) {
      window.showToast(err.message, "error");
    }
  }

  async function startAnalysis() {
    const u = state.upload;
    const textEl = document.getElementById("diagramTextInput");
    if (textEl) u.text = textEl.value;
    u.context = document.getElementById("userContextInput")?.value || u.context;
    u.detailLevel = document.getElementById("detailLevelSelect")?.value || u.detailLevel;

    if (!u.dataUrl && !u.text.trim() && !(u.attachments || []).length) {
      window.showToast("Please upload or paste a diagram (image, PDF, JSON, code, URL, or text) first.", "error");
      return;
    }

    try {
      let sendDataUrl = u.dataUrl;
      let sendMime = u.mime;
      // For PDF, prefer rendered high-res PNG when using providers without native PDF support
      const activeProv = state.config?.active_provider || "gemini";
      const supportsPdf = state.config?.provider_meta?.[activeProv]?.supports_pdf;
      if (u.mime === "application/pdf" && !supportsPdf && u.pdfPreviewUrl) {
        sendDataUrl = u.pdfPreviewUrl;
        sendMime = "image/png";
      } else if (sendDataUrl && sendMime === "image/svg+xml") {
        sendDataUrl = await convertSvgDataUrlToPngIfNeeded(sendDataUrl, sendMime);
      }

      const resp = await api("/api/analyze", {
        method: "POST",
        body: JSON.stringify({
          image_data_url: sendDataUrl,
          source_filename: u.name,
          source_type: u.mode,
          diagram_text: u.text,
          attachments: u.attachments,
          user_context: u.context,
          detail_level: u.detailLevel,
        }),
      });
      state.activeJob = { id: resp.job_id, status: "queued", stage: "starting", progress: 6, message: "Starting real 2-pass analysis..." };
      renderActiveSection();
      pollJob(resp.job_id);
    } catch (err) {
      state.activeJob = { status: "failed", stage: "error", progress: 100, message: err.message, error: err.message };
      renderActiveSection();
      window.showToast(err.message, "error");
    }
  }

  function pollJob(jobId) {
    if (state.pollTimer) clearInterval(state.pollTimer);
    state.pollTimer = setInterval(async () => {
      try {
        const job = await api(`/api/jobs/${jobId}`);
        state.activeJob = job;
        if (state.section === "upload") renderActiveSection();
        if (job.status === "completed") {
          clearInterval(state.pollTimer);
          state.pollTimer = null;
          state.current = await api(`/api/analyses/${job.analysis_id}`);
          state.selectedNodeId = null;
          state.activeFlowId = null;
          await refreshHistory();
          window.showToast("Real architecture analysis complete!", "success");
          goto("overview");
        } else if (job.status === "failed") {
          clearInterval(state.pollTimer);
          state.pollTimer = null;
          window.showToast(job.error || "Analysis failed.", "error");
        }
      } catch (err) {
        clearInterval(state.pollTimer);
        state.pollTimer = null;
        window.showToast(err.message, "error");
      }
    }, 1500);
  }

  async function refreshHistory() {
    try {
      const data = await api("/api/analyses");
      state.history = data.items || [];
      updateSidebarMeta();
    } catch { /* ignore */ }
  }

  async function refreshNotifications() {
    try {
      const data = await api("/api/notifications");
      state.notifications = data.items || [];
      state.unreadNotifs = data.unread || 0;
    } catch { /* ignore */ }
  }

  function openLightbox(src, title) {
    state.lightboxZoom = 1;
    const img = document.getElementById("lightboxImg");
    img.src = src;
    img.style.transform = "scale(1)";
    document.getElementById("lbZoomPct").textContent = "100%";
    document.getElementById("lightboxTitle").textContent = title || "Architecture Diagram";
    document.getElementById("lightboxModal").classList.remove("hidden");
  }

  function keepFocusRender(inputId, setter) {
    return (e) => {
      setter(e.target.value);
      const pos = e.target.selectionStart;
      renderActiveSection();
      const next = document.getElementById(inputId);
      if (next) { next.focus(); if (pos != null) next.setSelectionRange(pos, pos); }
    };
  }

  async function renameAnalysisPrompt(id, currentTitle) {
    const next = prompt("Enter a new title for this analysis:", currentTitle || "");
    if (!next || !next.trim()) return;
    try {
      await api(`/api/analyses/${encodeURIComponent(id)}`, { method: "PATCH", body: JSON.stringify({ title: next.trim() }) });
      if (state.current?.id === id) state.current.title = next.trim();
      await refreshHistory();
      renderActiveSection();
      window.showToast("Title updated.", "success");
    } catch (err) { window.showToast(err.message, "error"); }
  }

  function wireSectionEvents(sec, root) {
    root.querySelectorAll("[data-goto]").forEach((el) => el.addEventListener("click", (e) => { e.preventDefault(); goto(el.dataset.goto); }));
    root.querySelector("#emptyLoadSample")?.addEventListener("click", loadSample);

    if (sec === "landing") {
      root.querySelector("#landingDemoBtn")?.addEventListener("click", loadSample);
    }

    if (sec === "upload") {
      root.querySelector("#loadSampleBtn")?.addEventListener("click", loadSample);
      root.querySelector("#importReportBtnTop")?.addEventListener("click", () => root.querySelector("#importJsonFileInput")?.click());
      root.querySelector("#importJsonFileInput")?.addEventListener("change", (e) => importReportJsonFile(e.target.files?.[0]));
      root.querySelector("#directReimportBtn")?.addEventListener("click", async () => {
        try {
          const parsed = JSON.parse(state.upload.text);
          const rec = await api("/api/analyses/import-json", { method: "POST", body: JSON.stringify({ record: parsed, filename: state.upload.name }) });
          state.current = rec;
          await refreshHistory();
          window.showToast("Re-imported report without using AI tokens!", "success");
          goto("overview");
        } catch (err) { window.showToast(err.message, "error"); }
      });

      root.querySelectorAll("[data-upload-mode]").forEach((b) => b.addEventListener("click", () => { state.upload.mode = b.dataset.uploadMode; renderActiveSection(); }));
      root.querySelector("#clearUploadBtn")?.addEventListener("click", () => {
        Object.assign(state.upload, { dataUrl: "", mime: "", name: "", size: 0, text: "", parsePreview: null, pdfDoc: null, pdfPage: 1, pdfPageCount: 0, pdfPreviewUrl: "", attachments: [] });
        renderActiveSection();
      });

      const fileInput = root.querySelector("#diagramFileInput");
      const dz = root.querySelector("#uploadDropzone");
      dz?.addEventListener("click", () => fileInput?.click());
      dz?.addEventListener("dragover", (e) => { e.preventDefault(); dz.classList.add("dragover"); });
      dz?.addEventListener("dragleave", () => dz.classList.remove("dragover"));
      dz?.addEventListener("drop", (e) => { e.preventDefault(); dz.classList.remove("dragover"); if (e.dataTransfer?.files?.[0]) handleUploadedFile(e.dataTransfer.files[0]); });
      fileInput?.addEventListener("change", () => handleUploadedFile(fileInput.files?.[0]));
      root.querySelector("#uploadTextFileBtn")?.addEventListener("click", () => fileInput?.click());

      root.querySelector("#pdfPageSelect")?.addEventListener("change", async (e) => {
        const pg = parseInt(e.target.value, 10) || 1;
        if (state.upload.pdfDoc) {
          const p = await state.upload.pdfDoc.getPage(pg);
          const vp = p.getViewport({ scale: 2.0 });
          const c = document.createElement("canvas");
          c.width = vp.width; c.height = vp.height;
          await p.render({ canvasContext: c.getContext("2d"), viewport: vp }).promise;
          state.upload.pdfPage = pg;
          state.upload.pdfPreviewUrl = c.toDataURL("image/png");
          renderActiveSection();
        }
      });

      root.querySelectorAll("[data-insert-sample]").forEach((b) => b.addEventListener("click", () => {
        state.upload.text = QUICK_SAMPLES[b.dataset.insertSample] || "";
        state.upload.name = b.dataset.insertSample;
        scheduleParsePreview();
        renderActiveSection();
      }));

      root.querySelector("#diagramTextInput")?.addEventListener("input", (e) => { state.upload.text = e.target.value; scheduleParsePreview(); });
      root.querySelector("#importUrlInput")?.addEventListener("input", (e) => { state.upload.urlInput = e.target.value; });
      root.querySelector("#fetchUrlBtn")?.addEventListener("click", async () => {
        const url = (root.querySelector("#importUrlInput")?.value || "").trim();
        if (!url) return window.showToast("Please paste a public URL first.", "error");
        try {
          window.showToast("Fetching diagram...", "info");
          const res = await api("/api/fetch-url", { method: "POST", body: JSON.stringify({ url }) });
          state.upload.name = res.name;
          state.upload.mime = res.mime;
          state.upload.size = res.size;
          if (res.kind === "binary") {
            state.upload.dataUrl = res.data_url;
            state.upload.text = res.text || "";
          } else {
            state.upload.dataUrl = "";
            state.upload.text = res.text || "";
            state.upload.parsePreview = res.preview || null;
          }
          renderActiveSection();
          window.showToast(`Fetched ${res.name} (${res.mime})`, "success");
        } catch (err) { window.showToast(err.message, "error"); }
      });

      const attInput = root.querySelector("#extraAttachInput");
      root.querySelector("#addAttachBtn")?.addEventListener("click", () => attInput?.click());
      attInput?.addEventListener("change", async () => {
        for (const f of Array.from(attInput.files || [])) {
          const text = await f.text();
          state.upload.attachments.push({ name: f.name, size: f.size, text });
        }
        renderActiveSection();
      });
      root.querySelectorAll("[data-rm-attach]").forEach((b) => b.addEventListener("click", () => {
        state.upload.attachments.splice(Number(b.dataset.rmAttach), 1);
        renderActiveSection();
      }));

      root.querySelector("#userContextInput")?.addEventListener("input", (e) => { state.upload.context = e.target.value; });
      root.querySelector("#detailLevelSelect")?.addEventListener("change", (e) => { state.upload.detailLevel = e.target.value; });
      root.querySelector("#startAnalyzeBtn")?.addEventListener("click", startAnalysis);
    }

    if (sec === "overview") {
      root.querySelector("#renameAnalysisBtn")?.addEventListener("click", () => renameAnalysisPrompt(state.current.id, state.current.title));
      root.querySelector("#openLightboxBtn")?.addEventListener("click", () => openLightbox(state.current.image_data_url, state.current.title));
      root.querySelector("#overviewOriginalImg")?.addEventListener("click", () => openLightbox(state.current.image_data_url, state.current.title));
      root.querySelectorAll("[data-ov-mode]").forEach((b) => b.addEventListener("click", () => { state.overviewGraphMode = b.dataset.ovMode; renderActiveSection(); }));
      root.querySelector("#copyCurrentMermaid")?.addEventListener("click", () => window.ArchExports.copyText(state.current.pass2.current_diagram_mermaid, "Mermaid code copied"));
      root.querySelector("#dlOverviewSvgBtn")?.addEventListener("click", () => {
        const svgEl = root.querySelector("#overviewReconstructedHost svg");
        if (svgEl) downloadBlob(svgEl.outerHTML, "architecture-current.svg", "image/svg+xml");
        else window.showToast("Switch to Interactive SVG mode to download SVG.", "info");
      });
      root.querySelectorAll("#overviewReconstructedHost .svg-node").forEach((g) => g.addEventListener("click", () => { state.selectedNodeId = g.dataset.nodeId; goto("components"); }));
    }

    if (sec === "components") {
      root.querySelector("#compSearchInput")?.addEventListener("input", keepFocusRender("compSearchInput", (v) => { state.filters.compSearch = v; }));
      root.querySelector("#spofOnlyToggle")?.addEventListener("change", (e) => { state.filters.spofOnly = e.target.checked; renderActiveSection(); });
      root.querySelectorAll("[data-comp-layer]").forEach((b) => b.addEventListener("click", () => { state.filters.compLayer = b.dataset.compLayer; renderActiveSection(); }));
      root.querySelectorAll("[data-select-node]").forEach((el) => el.addEventListener("click", (e) => { e.preventDefault(); state.selectedNodeId = el.dataset.selectNode; renderActiveSection(); }));
      root.querySelector("#copyCompJsonBtn")?.addEventListener("click", () => {
        const id = state.selectedNodeId || state.current.pass1?.nodes?.[0]?.id;
        const node = (state.current.pass1?.nodes || []).find((n) => n.id === id);
        const det = (state.current.pass2?.component_details || []).find((d) => d.node_id === id);
        window.ArchExports.copyText(JSON.stringify({ node, details: det }, null, 2), "Component JSON copied!");
      });
    }

    if (sec === "flows") {
      root.querySelectorAll("[data-select-flow]").forEach((b) => b.addEventListener("click", () => { state.activeFlowId = b.dataset.selectFlow; renderActiveSection(); }));
    }

    if (sec === "glossary") {
      root.querySelector("#glossSearchInput")?.addEventListener("input", keepFocusRender("glossSearchInput", (v) => { state.filters.glossSearch = v; }));
      root.querySelector("#toggleGlossSortBtn")?.addEventListener("click", () => { state.filters.glossSort = state.filters.glossSort === "az" ? "default" : "az"; renderActiveSection(); });
      root.querySelectorAll("[data-gloss-cat]").forEach((b) => b.addEventListener("click", () => { state.filters.glossCat = b.dataset.glossCat; renderActiveSection(); }));
      root.querySelectorAll("[data-gloss-jump]").forEach((b) => b.addEventListener("click", () => { state.filters.glossCat = "All"; state.filters.glossSearch = b.dataset.glossJump; renderActiveSection(); }));
      root.querySelectorAll("[data-copy-term]").forEach((b) => b.addEventListener("click", () => {
        const glossary = [...(state.current.pass2?.glossary || [])];
        if (state.filters.glossSort === "az") glossary.sort((x, y) => String(x.term).localeCompare(String(y.term)));
        const activeCat = state.filters.glossCat || "All";
        const q = (state.filters.glossSearch || "").toLowerCase();
        const filtered = glossary.filter((g) => (activeCat === "All" || (g.category || "Concept") === activeCat) && (!q || `${g.term} ${g.acronym_expansion} ${g.plain_explanation} ${g.technical_definition} ${g.role_in_this_diagram}`.toLowerCase().includes(q)));
        const g = filtered[Number(b.dataset.copyTerm)];
        if (g) window.ArchExports.copyText(`**${g.term}** (${g.category})\nPlain: ${g.plain_explanation}\nTechnical: ${g.technical_definition}\nIn Diagram: ${g.role_in_this_diagram}`, `Copied "${g.term}"`);
      }));
    }

    if (sec === "analysis") {
      root.querySelectorAll("[data-analysis-dim]").forEach((b) => b.addEventListener("click", () => { state.activeAnalysisDim = b.dataset.analysisDim; renderActiveSection(); }));
      root.querySelectorAll("[data-analysis-sev]").forEach((b) => b.addEventListener("click", () => { state.filters.analysisSev = b.dataset.analysisSev; renderActiveSection(); }));
    }

    if (sec === "questions") {
      root.querySelector("#qSearchInput")?.addEventListener("input", keepFocusRender("qSearchInput", (v) => { state.filters.qSearch = v; }));
      root.querySelector("#qStatusFilter")?.addEventListener("change", (e) => { state.filters.qStatus = e.target.value; renderActiveSection(); });
      root.querySelectorAll("[data-q-cat]").forEach((b) => b.addEventListener("click", () => { state.filters.qCat = b.dataset.qCat; renderActiveSection(); }));
      root.querySelector("#copyAllQsBtn")?.addEventListener("click", () => {
        const md = window.ArchViews.getAllQuestions(state.current).map((q, i) => `${i + 1}. **[${q.priority} | ${q.category}]** ${q.question}\n   - *Why:* ${q.why_it_matters}\n   - *Strong Answer:* ${q.what_good_looks_like}`).join("\n\n");
        window.ArchExports.copyText(md, "All review questions copied!");
      });
      root.querySelector("#toggleAddQBtn")?.addEventListener("click", () => { state.showAddQuestion = !state.showAddQuestion; renderActiveSection(); });
      root.querySelector("#cancelNewQBtn")?.addEventListener("click", () => { state.showAddQuestion = false; renderActiveSection(); });
      root.querySelector("#saveNewQBtn")?.addEventListener("click", async () => {
        const text = root.querySelector("#newQText").value.trim();
        if (!text) return window.showToast("Please enter a question.", "error");
        try {
          const res = await api(`/api/analyses/${encodeURIComponent(state.current.id)}/questions`, {
            method: "POST",
            body: JSON.stringify({ new_question: { category: root.querySelector("#newQCat").value, priority: root.querySelector("#newQPrio").value, question: text, why_it_matters: root.querySelector("#newQWhy").value.trim() } }),
          });
          state.current.custom_questions = res.custom_questions;
          state.showAddQuestion = false;
          renderActiveSection();
          window.showToast("Custom question added!", "success");
        } catch (err) { window.showToast(err.message, "error"); }
      });
      root.querySelectorAll("[data-del-q]").forEach((btn) => btn.addEventListener("click", async () => {
        try {
          const res = await api(`/api/analyses/${encodeURIComponent(state.current.id)}/questions/${encodeURIComponent(btn.dataset.delQ)}`, { method: "DELETE" });
          state.current.custom_questions = res.custom_questions;
          state.current.question_states = res.question_states;
          renderActiveSection();
          window.showToast("Question removed.", "info");
        } catch (err) { window.showToast(err.message, "error"); }
      }));

      const saveQState = async (qid, reviewed, note) => {
        try {
          const res = await api(`/api/analyses/${encodeURIComponent(state.current.id)}/questions`, { method: "POST", body: JSON.stringify({ question_id: qid, reviewed, note }) });
          state.current.question_states = res.question_states;
          renderActiveSection();
        } catch (err) { window.showToast(err.message, "error"); }
      };
      root.querySelectorAll("[data-q-check]").forEach((cb) => cb.addEventListener("change", () => saveQState(cb.dataset.qCheck, cb.checked, root.querySelector(`[data-q-note="${cb.dataset.qCheck}"]`)?.value || "")));
      root.querySelectorAll("[data-q-save]").forEach((btn) => btn.addEventListener("click", async () => {
        const qid = btn.dataset.qSave;
        await saveQState(qid, Boolean(root.querySelector(`[data-q-check="${qid}"]`)?.checked), root.querySelector(`[data-q-note="${qid}"]`)?.value || "");
        window.showToast("Meeting note saved.", "success");
      }));
    }

    if (sec === "improvements") {
      root.querySelectorAll("[data-imp-horizon]").forEach((b) => b.addEventListener("click", () => { state.filters.impHorizon = b.dataset.impHorizon; renderActiveSection(); }));
      root.querySelectorAll("[data-imp-prio]").forEach((b) => b.addEventListener("click", () => { state.filters.impPrio = b.dataset.impPrio; renderActiveSection(); }));
      root.querySelectorAll("[data-imp-mode]").forEach((b) => b.addEventListener("click", () => { state.impGraphMode = b.dataset.impMode; renderActiveSection(); }));
      root.querySelector("#copyImprovedMermaid")?.addEventListener("click", () => window.ArchExports.copyText(state.current.pass2.improvements.improved_diagram_mermaid, "Improved Mermaid copied"));
      root.querySelector("#dlImprovedSvgBtn")?.addEventListener("click", () => {
        const svgEl = root.querySelector("#improvedGraphHost svg");
        if (svgEl) downloadBlob(svgEl.outerHTML, "architecture-improved.svg", "image/svg+xml");
        else window.showToast("Switch to Interactive SVG mode to download SVG.", "info");
      });
      root.querySelectorAll("[data-imp-jump]").forEach((dot) => dot.addEventListener("click", () => {
        state.filters.impHorizon = "All";
        state.filters.impPrio = "All";
        state.highlightImpId = dot.dataset.impJump;
        renderActiveSection();
        setTimeout(() => document.getElementById(`imp-card-${dot.dataset.impJump}`)?.scrollIntoView({ behavior: "smooth", block: "center" }), 60);
      }));
    }

    if (sec === "simulator") {
      root.querySelector("#simNodeSelect")?.addEventListener("change", (e) => { state.simTargetId = e.target.value; renderActiveSection(); });
      root.querySelectorAll("[data-sim-scen]").forEach((b) => b.addEventListener("click", () => { state.simScenario = b.dataset.simScen; renderActiveSection(); }));
    }

    if (sec === "chat") {
      const sendChat = async (question) => {
        if (!question.trim() || state.chatLoading) return;
        state.chatLoading = true;
        renderActiveSection();
        try {
          const res = await api(`/api/analyses/${encodeURIComponent(state.current.id)}/chat`, { method: "POST", body: JSON.stringify({ question }) });
          state.current.chat_history = res.chat_history;
        } catch (err) { window.showToast(err.message, "error"); }
        finally { state.chatLoading = false; renderActiveSection(); }
      };
      root.querySelector("#chatForm")?.addEventListener("submit", (e) => { e.preventDefault(); sendChat(root.querySelector("#chatInput")?.value || ""); });
      root.querySelector("#chatInput")?.addEventListener("keydown", (e) => {
        if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); sendChat(e.target.value || ""); }
      });
      root.querySelectorAll("[data-chat-prompt]").forEach((b) => b.addEventListener("click", () => sendChat(b.dataset.chatPrompt)));
      root.querySelector("#clearChatBtn")?.addEventListener("click", async () => {
        if (!confirm("Clear chat history for this diagram?")) return;
        await api(`/api/analyses/${encodeURIComponent(state.current.id)}/chat/clear`, { method: "POST" });
        state.current.chat_history = [];
        renderActiveSection();
      });
      root.querySelectorAll("[data-copy-chat]").forEach((b) => b.addEventListener("click", () => {
        const msg = state.current.chat_history?.[Number(b.dataset.copyChat)];
        if (msg) window.ArchExports.copyText(msg.content, "Answer copied!");
      }));
    }

    if (sec === "report") {
      root.querySelector("#printReportBtn")?.addEventListener("click", () => window.print());
      root.querySelector("#rpSelectAllBtn")?.addEventListener("click", () => { state.reportSections = new Set(["overview", "components", "flows", "glossary", "analysis", "questions", "improvements", "uncertainties"]); renderActiveSection(); });
      root.querySelector("#rpSelectMinBtn")?.addEventListener("click", () => { state.reportSections = new Set(["overview", "questions", "improvements"]); renderActiveSection(); });
      root.querySelectorAll("[data-rp-sec]").forEach((cb) => cb.addEventListener("change", () => { if (cb.checked) state.reportSections.add(cb.dataset.rpSec); else state.reportSections.delete(cb.dataset.rpSec); renderActiveSection(); }));
      root.querySelector("#copyReportMdBtn")?.addEventListener("click", async () => {
        const secs = Array.from(state.reportSections).join(",");
        const res = await fetch(`/api/analyses/${encodeURIComponent(state.current.id)}/export?format=md&sections=${encodeURIComponent(secs)}`);
        window.ArchExports.copyText(await res.text(), "Full Markdown report copied!");
      });
    }

    if (sec === "history") {
      root.querySelector("#histSearchInput")?.addEventListener("input", keepFocusRender("histSearchInput", (v) => { state.filters.histSearch = v; }));
      root.querySelector("#histImportJsonBtn")?.addEventListener("click", () => root.querySelector("#histImportJsonInput")?.click());
      root.querySelector("#histImportJsonInput")?.addEventListener("change", (e) => importReportJsonFile(e.target.files?.[0]));
      root.querySelectorAll("[data-open-history]").forEach((b) => b.addEventListener("click", async () => {
        try {
          state.current = await api(`/api/analyses/${encodeURIComponent(b.dataset.openHistory)}`);
          state.selectedNodeId = null;
          state.activeFlowId = null;
          goto("overview");
        } catch (err) { window.showToast(err.message, "error"); }
      }));
      root.querySelectorAll("[data-rename-history]").forEach((b) => b.addEventListener("click", () => {
        const item = state.history.find((h) => h.id === b.dataset.renameHistory);
        renameAnalysisPrompt(b.dataset.renameHistory, item?.title || "");
      }));
      root.querySelectorAll("[data-del-history]").forEach((b) => b.addEventListener("click", async () => {
        if (!confirm("Delete this saved analysis?")) return;
        try {
          await api(`/api/analyses/${encodeURIComponent(b.dataset.delHistory)}`, { method: "DELETE" });
          if (state.current?.id === b.dataset.delHistory) state.current = null;
          await refreshHistory();
          renderActiveSection();
          window.showToast("Analysis deleted.", "success");
        } catch (err) { window.showToast(err.message, "error"); }
      }));
    }

    if (sec === "settings") {
      const selProv = state.settingsProvider || state.config?.active_provider || "gemini";
      root.querySelectorAll("[data-select-provider]").forEach((el) => el.addEventListener("click", () => { state.settingsProvider = el.dataset.selectProvider; renderActiveSection(); }));
      root.querySelector("#toggleKeyVisBtn")?.addEventListener("click", () => {
        const inp = root.querySelector("#cfgApiKey");
        if (inp) inp.type = inp.type === "password" ? "text" : "password";
      });
      root.querySelector("#cfgTemp")?.addEventListener("input", (e) => {
        const lbl = root.querySelector("#cfgTempVal");
        if (lbl) lbl.textContent = e.target.value;
      });
      root.querySelector("#detectOllamaBtn")?.addEventListener("click", async () => {
        const st = root.querySelector("#testConnStatus");
        st.textContent = "Scanning local Ollama...";
        try {
          const base = root.querySelector("#cfgBaseUrl").value.trim();
          const res = await api(`/api/ollama/models?base_url=${encodeURIComponent(base)}`);
          if (res.ok && res.models.length) {
            state.discoveredModels.ollama = res.models;
            renderActiveSection();
            window.showToast(`Found ${res.models.length} local Ollama models!`, "success");
          } else {
            st.textContent = res.error || "No models found in Ollama.";
            st.style.color = "var(--amber)";
          }
        } catch (err) { st.textContent = err.message; st.style.color = "var(--red)"; }
      });
      root.querySelector("#setActiveProvBtn")?.addEventListener("click", async () => {
        state.config = await api("/api/config", { method: "POST", body: JSON.stringify({ active_provider: selProv }) });
        renderActiveSection();
        window.showToast("Active provider updated!", "success");
      });
      root.querySelector("#clearKeyBtn")?.addEventListener("click", async () => {
        state.config = await api("/api/config", { method: "POST", body: JSON.stringify({ providers: { [selProv]: { clear_key: true } } }) });
        renderActiveSection();
        window.showToast("Saved key cleared.", "info");
      });
      root.querySelector("#saveSettingsBtn")?.addEventListener("click", async () => {
        const pUpdate = { model: root.querySelector("#cfgModel").value.trim(), base_url: root.querySelector("#cfgBaseUrl").value.trim() };
        const keyVal = root.querySelector("#cfgApiKey").value.trim();
        if (keyVal) pUpdate.api_key = keyVal;
        try {
          state.config = await api("/api/config", {
            method: "POST",
            body: JSON.stringify({ active_provider: selProv, temperature: parseFloat(root.querySelector("#cfgTemp").value), providers: { [selProv]: pUpdate } }),
          });
          renderActiveSection();
          window.showToast("Model settings saved locally!", "success");
        } catch (err) { window.showToast(err.message, "error"); }
      });
      root.querySelector("#testConnBtn")?.addEventListener("click", async () => {
        const st = root.querySelector("#testConnStatus");
        st.textContent = "Testing real connection...";
        st.style.color = "var(--muted)";
        try {
          const res = await api("/api/test-connection", {
            method: "POST",
            body: JSON.stringify({
              provider: selProv,
              api_key: root.querySelector("#cfgApiKey").value.trim(),
              model: root.querySelector("#cfgModel").value.trim(),
              base_url: root.querySelector("#cfgBaseUrl").value.trim(),
            }),
          });
          if (Array.isArray(res.available_models) && res.available_models.length) {
            state.discoveredModels[selProv] = res.available_models;
            renderActiveSection();
            const nextSt = document.getElementById("testConnStatus");
            if (nextSt) { nextSt.textContent = "✓ " + res.message; nextSt.style.color = "var(--green)"; }
          } else {
            st.textContent = "✓ " + res.message;
            st.style.color = "var(--green)";
          }
          window.showToast(res.message, "success");
        } catch (err) {
          st.textContent = "✗ " + err.message;
          st.style.color = "var(--red)";
          window.showToast(err.message, "error");
        }
      });
    }
  }

  function wireGlobalEvents() {
    document.querySelectorAll(".nav-item").forEach((b) => b.addEventListener("click", () => goto(b.dataset.section)));
    document.getElementById("activeModelPill").addEventListener("click", () => goto("settings"));
    document.getElementById("topbarActions").addEventListener("click", (e) => { const btn = e.target.closest("[data-goto]"); if (btn) goto(btn.dataset.goto); });

    const closeMenu = () => {
      document.getElementById("sidebar").classList.remove("open");
      document.getElementById("mobileBackdrop").classList.add("hidden");
    };
    document.getElementById("sidebarOpen").addEventListener("click", () => {
      document.getElementById("sidebar").classList.add("open");
      document.getElementById("mobileBackdrop").classList.remove("hidden");
    });
    document.getElementById("sidebarClose").addEventListener("click", closeMenu);
    document.getElementById("mobileBackdrop").addEventListener("click", closeMenu);

    const savedTheme = localStorage.getItem("archlens-theme") || "dark";
    document.documentElement.setAttribute("data-theme", savedTheme);
    document.getElementById("themeToggle").addEventListener("click", () => {
      const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", next);
      localStorage.setItem("archlens-theme", next);
    });

    window.addEventListener("paste", (e) => {
      const items = e.clipboardData?.items || [];
      for (const it of items) {
        if (it.type.startsWith("image/")) {
          const f = it.getAsFile();
          if (f) { handleUploadedFile(f); if (state.section !== "upload") goto("upload"); }
          break;
        }
      }
    });

    const setZoom = (z) => {
      state.lightboxZoom = Math.max(0.3, Math.min(4, z));
      document.getElementById("lightboxImg").style.transform = `scale(${state.lightboxZoom})`;
      document.getElementById("lbZoomPct").textContent = `${Math.round(state.lightboxZoom * 100)}%`;
    };
    document.getElementById("lbZoomIn").addEventListener("click", () => setZoom(state.lightboxZoom + 0.25));
    document.getElementById("lbZoomOut").addEventListener("click", () => setZoom(state.lightboxZoom - 0.25));
    document.getElementById("lbReset").addEventListener("click", () => setZoom(1));
    document.getElementById("lbClose").addEventListener("click", () => document.getElementById("lightboxModal").classList.add("hidden"));
    document.getElementById("lightboxStage").addEventListener("wheel", (e) => {
      if (e.ctrlKey || !document.getElementById("lightboxModal").classList.contains("hidden")) {
        e.preventDefault();
        setZoom(state.lightboxZoom + (e.deltaY < 0 ? 0.15 : -0.15));
      }
    }, { passive: false });
    document.getElementById("lightboxModal").addEventListener("click", (e) => { if (e.target.id === "lightboxModal") document.getElementById("lightboxModal").classList.add("hidden"); });
    window.addEventListener("keydown", (e) => { if (e.key === "Escape") { document.getElementById("lightboxModal").classList.add("hidden"); document.getElementById("authModal")?.classList.add("hidden"); } });

    // Auth Modal wiring
    let authMode = "login";
    document.getElementById("authModalClose")?.addEventListener("click", () => document.getElementById("authModal").classList.add("hidden"));
    document.querySelectorAll("[data-auth-tab]").forEach((btn) => btn.addEventListener("click", () => {
      authMode = btn.dataset.authTab;
      document.querySelectorAll("[data-auth-tab]").forEach((b) => b.classList.toggle("active", b === btn));
      document.getElementById("authNameField").classList.toggle("hidden", authMode !== "register");
      document.getElementById("authModalTitle").textContent = authMode === "register" ? "Create ArchLens Account" : "Sign In to ArchLens";
      document.getElementById("authSubmitBtn").textContent = authMode === "register" ? "Create Account" : "Sign In";
    }));
    document.getElementById("authForm")?.addEventListener("submit", async (e) => {
      e.preventDefault();
      try {
        const email = document.getElementById("authEmail").value.trim();
        const password = document.getElementById("authPassword").value;
        const name = document.getElementById("authName").value.trim();
        const res = await api(authMode === "register" ? "/api/auth/register" : "/api/auth/login", {
          method: "POST",
          body: JSON.stringify(authMode === "register" ? { email, name, password } : { email, password }),
        });
        state.user = res.user;
        document.getElementById("authModal").classList.add("hidden");
        await refreshHistory();
        await refreshNotifications();
        renderActiveSection();
        window.showToast(`Welcome, ${res.user.name}!`, "success");
      } catch (err) { window.showToast(err.message, "error"); }
    });
  }

  async function init() {
    wireGlobalEvents();
    try {
      const me = await api("/api/auth/me");
      state.user = me.user || null;
      state.config = await api("/api/config");
      state.settingsProvider = state.config.active_provider || "gemini";
    } catch (err) {
      window.showToast("Failed to load config: " + err.message, "error");
    }
    await Promise.all([refreshHistory(), refreshNotifications()]);
    renderActiveSection();
  }

  init();
})();
