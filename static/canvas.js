/* Interactive Architecture Canvas — Pan, Zoom, Drag Nodes, Live Edge Routing, Data-Flow Particles & Minimap */
window.ArchCanvas = (() => {
  const { esc, formatRichText } = window.ArchExports;

  const LAYER_ORDER = [
    "Presentation", "Edge & Ingress", "Security & Identity",
    "Application & Compute", "Messaging & Events", "Data & Storage",
    "Observability & Ops", "Infrastructure", "External",
  ];

  const CAT_STYLE = {
    client:        { accent: "#38bdf8", bg: "rgba(56,189,248,0.12)" },
    edge:          { accent: "#fbbf24", bg: "rgba(251,191,36,0.12)" },
    gateway:       { accent: "#6366f1", bg: "rgba(99,102,241,0.14)" },
    identity:      { accent: "#f472b6", bg: "rgba(244,114,182,0.12)" },
    security:      { accent: "#f87171", bg: "rgba(248,113,113,0.12)" },
    compute:       { accent: "#818cf8", bg: "rgba(129,140,248,0.14)" },
    service:       { accent: "#818cf8", bg: "rgba(129,140,248,0.14)" },
    queue:         { accent: "#a78bfa", bg: "rgba(167,139,250,0.14)" },
    stream:        { accent: "#a78bfa", bg: "rgba(167,139,250,0.14)" },
    database:      { accent: "#34d399", bg: "rgba(52,211,153,0.12)" },
    cache:         { accent: "#fb923c", bg: "rgba(251,146,60,0.12)" },
    storage:       { accent: "#34d399", bg: "rgba(52,211,153,0.12)" },
    observability: { accent: "#22d3ee", bg: "rgba(34,211,238,0.12)" },
    network:       { accent: "#38bdf8", bg: "rgba(56,189,248,0.12)" },
    external:      { accent: "#94a3b8", bg: "rgba(148,163,184,0.12)" },
    other:         { accent: "#94a3b8", bg: "rgba(148,163,184,0.12)" },
  };

  function layerRank(layer) {
    const idx = LAYER_ORDER.findIndex((l) => l.toLowerCase() === String(layer || "").toLowerCase());
    if (idx !== -1) return idx;
    const s = String(layer || "").toLowerCase();
    if (s.includes("client") || s.includes("present")) return 0;
    if (s.includes("edge") || s.includes("gate")) return 1;
    if (s.includes("sec") || s.includes("ident") || s.includes("auth")) return 2;
    if (s.includes("app") || s.includes("comp") || s.includes("service")) return 3;
    if (s.includes("mess") || s.includes("event") || s.includes("queue")) return 4;
    if (s.includes("data") || s.includes("stor") || s.includes("db")) return 5;
    if (s.includes("obs") || s.includes("monit")) return 6;
    if (s.includes("ext")) return 8;
    return 3;
  }

  function computeInitialPositions(nodes) {
    const colMap = new Map();
    for (const n of nodes) {
      const r = layerRank(n.layer);
      if (!colMap.has(r)) colMap.set(r, []);
      colMap.get(r).push(n);
    }
    const cols = Array.from(colMap.entries()).sort((a, b) => a[0] - b[0]);
    const pos = {};
    const nodeW = 190, nodeH = 74, colGap = 90, rowGap = 36, padX = 60, padY = 60;
    const maxRows = Math.max(...cols.map(([, list]) => list.length), 1);
    const totalH = maxRows * nodeH + (maxRows - 1) * rowGap;
    cols.forEach(([, list], cIdx) => {
      const x = padX + cIdx * (nodeW + colGap);
      const colH = list.length * nodeH + (list.length - 1) * rowGap;
      const startY = padY + (totalH - colH) / 2;
      list.forEach((n, rIdx) => {
        pos[n.id] = { x, y: startY + rIdx * (nodeH + rowGap), w: nodeW, h: nodeH };
      });
    });
    return pos;
  }

  function mount(container, rec, onSelectCallback) {
    if (!container || !rec) return;
    const nodes = rec.pass1?.nodes || [];
    const edges = rec.pass1?.edges || [];
    const boundaries = rec.pass1?.boundaries || [];
    const detailMap = new Map((rec.pass2?.component_details || []).map((d) => [d.node_id, d]));
    if (!nodes.length) {
      container.innerHTML = `<div class="empty-state"><h3>No Canvas Nodes</h3><p class="muted">Analyze a diagram to explore it interactively.</p></div>`;
      return;
    }

    const pos = computeInitialPositions(nodes);
    let pan = { x: 20, y: 20 };
    let zoom = 1;
    let selectedId = nodes[0]?.id || null;
    let search = "";
    let layerFilter = "All";
    let showParticles = true;
    let dragState = null;

    const layers = ["All", ...new Set(nodes.map((n) => n.layer || "Other"))];

    container.innerHTML = `
      <div class="canvas-shell">
        <div class="canvas-toolbar">
          <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;flex:1;">
            <input type="search" id="cvSearch" placeholder="Filter nodes..." style="width:190px;padding:6px 10px;">
            <select id="cvLayer" style="width:auto;padding:6px 10px;">
              ${layers.map((l) => `<option value="${esc(l)}">${esc(l)}</option>`).join("")}
            </select>
            <label class="small" style="display:flex;align-items:center;gap:5px;cursor:pointer;">
              <input type="checkbox" id="cvParticles" checked> Data Flow
            </label>
          </div>
          <div style="display:flex;gap:6px;align-items:center;">
            <button class="btn btn-sm" id="cvZoomOut">-</button>
            <span class="mono small" id="cvZoomPct">100%</span>
            <button class="btn btn-sm" id="cvZoomIn">+</button>
            <button class="btn btn-sm" id="cvFitBtn">Fit</button>
            <button class="btn btn-sm" id="cvResetBtn">Reset Layout</button>
          </div>
        </div>

        <div class="canvas-body">
          <div class="canvas-viewport" id="cvViewport">
            <svg id="cvSvg" width="100%" height="100%">
              <defs>
                <pattern id="cvGrid" width="28" height="28" patternUnits="userSpaceOnUse">
                  <path d="M 28 0 L 0 0 0 28" fill="none" stroke="rgba(148,163,184,0.08)" stroke-width="1"/>
                </pattern>
                <marker id="cvArr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
                  <path d="M 0 0 L 10 5 L 0 10 z" fill="#6366f1"/>
                </marker>
                <marker id="cvArrHi" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
                  <path d="M 0 0 L 10 5 L 0 10 z" fill="#22d3ee"/>
                </marker>
              </defs>
              <rect width="100%" height="100%" fill="url(#cvGrid)"/>
              <g id="cvWorld"></g>
            </svg>

            <div class="canvas-minimap" id="cvMinimap" title="Minimap">
              <svg id="cvMiniSvg" viewBox="0 0 1400 900" width="160" height="102"></svg>
            </div>
          </div>

          <aside class="canvas-inspector" id="cvInspector"></aside>
        </div>
      </div>
    `;

    const svgEl = container.querySelector("#cvSvg");
    const worldEl = container.querySelector("#cvWorld");
    const miniSvg = container.querySelector("#cvMiniSvg");
    const inspectorEl = container.querySelector("#cvInspector");

    function renderInspector() {
      const n = nodes.find((x) => x.id === selectedId);
      if (!n) {
        inspectorEl.innerHTML = `<div class="muted small" style="padding:16px;">Click any component node to inspect its connections, purpose, and risks.</div>`;
        return;
      }
      const d = detailMap.get(n.id) || {};
      const incoming = edges.filter((e) => e.target === n.id);
      const outgoing = edges.filter((e) => e.source === n.id);
      const st = CAT_STYLE[n.category] || CAT_STYLE.other;

      inspectorEl.innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;margin-bottom:10px;">
          <div>
            <code style="color:${st.accent};">${esc(n.id)}</code>
            <h3 style="margin:4px 0 2px;font-size:16px;">${esc(n.label)}</h3>
            <div class="small muted">${esc(n.technology_hint || n.sublabel || n.layer)}</div>
          </div>
          ${d.is_spof ? `<span class="badge badge-red">SPOF</span>` : `<span class="badge badge-green">Healthy</span>`}
        </div>
        <div class="field"><span class="glossary-field-label">Purpose</span><div class="small">${formatRichText(d.role || n.notes || "—")}</div></div>
        <div class="field"><span class="glossary-field-label">Scaling</span><div class="small muted">${formatRichText(d.scaling_behavior || "—")}</div></div>
        <div class="field"><span class="glossary-field-label">Failure Mode</span><div class="small muted">${formatRichText(d.failure_mode || "—")}</div></div>
        <div class="field"><span class="glossary-field-label">Incoming (${incoming.length})</span>
          ${incoming.map((e) => `<div class="small"><code>${esc(e.source)}</code> &rarr; ${esc(e.protocol || e.label || "call")}</div>`).join("") || `<div class="small muted">Entrypoint</div>`}
        </div>
        <div class="field"><span class="glossary-field-label">Outgoing (${outgoing.length})</span>
          ${outgoing.map((e) => `<div class="small">&rarr; <code>${esc(e.target)}</code> (${esc(e.protocol || e.label || "call")})</div>`).join("") || `<div class="small muted">Leaf</div>`}
        </div>
        <button class="btn btn-sm btn-primary" id="cvOpenFullComp" style="width:100%;">Open Full Component View</button>
      `;
      inspectorEl.querySelector("#cvOpenFullComp")?.addEventListener("click", () => {
        if (onSelectCallback) onSelectCallback(n.id);
      });
    }

    function draw() {
      worldEl.setAttribute("transform", `translate(${pan.x}, ${pan.y}) scale(${zoom})`);
      container.querySelector("#cvZoomPct").textContent = `${Math.round(zoom * 100)}%`;

      const connectedIds = new Set();
      if (selectedId) {
        connectedIds.add(selectedId);
        edges.forEach((e) => {
          if (e.source === selectedId) connectedIds.add(e.target);
          if (e.target === selectedId) connectedIds.add(e.source);
        });
      }

      const matchesFilter = (n) => {
        if (layerFilter !== "All" && (n.layer || "Other") !== layerFilter) return false;
        if (search && !`${n.id} ${n.label} ${n.technology_hint}`.toLowerCase().includes(search)) return false;
        return true;
      };

      let boundaryHtml = "";
      boundaries.forEach((b) => {
        const members = (b.node_ids || []).map((id) => pos[id]).filter(Boolean);
        if (!members.length) return;
        const minX = Math.min(...members.map((m) => m.x)) - 18;
        const minY = Math.min(...members.map((m) => m.y)) - 30;
        const maxX = Math.max(...members.map((m) => m.x + m.w)) + 18;
        const maxY = Math.max(...members.map((m) => m.y + m.h)) + 16;
        boundaryHtml += `
          <rect x="${minX}" y="${minY}" width="${maxX - minX}" height="${maxY - minY}" rx="14"
            fill="rgba(99,102,241,0.04)" stroke="rgba(99,102,241,0.32)" stroke-width="1.4" stroke-dasharray="6 4"/>
          <text x="${minX + 12}" y="${minY + 17}" font-size="10.5" font-weight="700" fill="#818cf8">${esc((b.name || "").slice(0, 42))}</text>
        `;
      });

      let edgesHtml = "";
      edges.forEach((e, idx) => {
        const s = pos[e.source];
        const t = pos[e.target];
        if (!s || !t) return;
        const isHi = selectedId && (e.source === selectedId || e.target === selectedId);
        const dimmed = selectedId && !isHi;
        const x1 = s.x + s.w, y1 = s.y + s.h / 2;
        const x2 = t.x, y2 = t.y + t.h / 2;
        const mx = (x1 + x2) / 2;
        const d = `M ${x1} ${y1} C ${mx} ${y1}, ${mx} ${y2}, ${x2} ${y2}`;
        const stroke = isHi ? "#22d3ee" : e.flow_kind === "async" ? "#a78bfa" : "#6366f1";
        const pathId = `cv-edge-${idx}`;
        edgesHtml += `
          <path id="${pathId}" d="${d}" fill="none" stroke="${stroke}" stroke-width="${isHi ? 2.4 : 1.6}"
            ${e.style === "dashed" || e.flow_kind === "async" ? 'stroke-dasharray="6 4"' : ""}
            marker-end="url(#${isHi ? "cvArrHi" : "cvArr"})" opacity="${dimmed ? 0.18 : 0.9}"/>
        `;
        if (showParticles && !dimmed) {
          edgesHtml += `
            <circle r="${isHi ? 3.5 : 2.6}" fill="${isHi ? "#22d3ee" : "#818cf8"}">
              <animateMotion dur="${e.flow_kind === "async" ? "3.2s" : "2.2s"}" repeatCount="indefinite">
                <mpath href="#${pathId}"/>
              </animateMotion>
            </circle>
          `;
        }
        const lbl = e.label || (e.protocol && e.protocol !== "Unspecified" ? e.protocol : "");
        if (lbl && !dimmed) {
          const lx = mx;
          const ly = (y1 + y2) / 2 - 6;
          const pw = Math.min(lbl.length * 6.2 + 12, 110);
          edgesHtml += `<rect x="${lx - pw / 2}" y="${ly - 10}" width="${pw}" height="15" rx="4" fill="#090b10" stroke="rgba(255,255,255,0.08)" stroke-width="0.8"/>`;
          edgesHtml += `<text x="${lx}" y="${ly + 1}" text-anchor="middle" font-size="9.5" font-weight="600" fill="#cbd5e1">${esc(lbl.slice(0, 16))}</text>`;
        }
      });

      let nodesHtml = "";
      let miniHtml = "";
      nodes.forEach((n) => {
        const b = pos[n.id];
        if (!b) return;
        const st = CAT_STYLE[n.category] || CAT_STYLE.other;
        const d = detailMap.get(n.id) || {};
        const isSel = n.id === selectedId;
        const isDim = (selectedId && !connectedIds.has(n.id)) || !matchesFilter(n);
        nodesHtml += `
          <g class="cv-node" data-nid="${esc(n.id)}" transform="translate(${b.x}, ${b.y})" style="cursor:grab;opacity:${isDim ? 0.22 : 1};">
            ${isSel ? `<rect x="-4" y="-4" width="${b.w + 8}" height="${b.h + 8}" rx="15" fill="none" stroke="rgba(34,211,238,0.35)" stroke-width="4"/>` : ""}
            <rect width="${b.w}" height="${b.h}" rx="12" fill="#11151d" stroke="${isSel ? "#22d3ee" : d.is_spof ? "#f87171" : st.accent}" stroke-width="${isSel ? 2.2 : 1.4}"/>
            <rect x="0" y="0" width="5" height="${b.h}" rx="3" fill="${st.accent}"/>
            <circle cx="0" cy="${b.h / 2}" r="3.5" fill="#11151d" stroke="${st.accent}" stroke-width="1.5"/>
            <circle cx="${b.w}" cy="${b.h / 2}" r="3.5" fill="#11151d" stroke="${st.accent}" stroke-width="1.5"/>
            <text x="16" y="21" font-size="10" font-weight="700" fill="${st.accent}">${esc(n.id)} · ${esc((n.category || "node").toUpperCase())}</text>
            ${d.is_spof ? `<circle cx="${b.w - 14}" cy="16" r="4" fill="#f87171"><title>Single Point of Failure</title></circle>` : ""}
            <text x="16" y="42" font-size="13" font-weight="700" fill="#f8fafc">${esc((n.label || "").slice(0, 21))}</text>
            <text x="16" y="59" font-size="10.5" fill="#94a3b8">${esc((n.sublabel || n.technology_hint || "").slice(0, 24))}</text>
          </g>
        `;
        miniHtml += `<rect x="${b.x}" y="${b.y}" width="${b.w}" height="${b.h}" rx="8" fill="${isSel ? "#22d3ee" : st.accent}" opacity="0.8"/>`;
      });

      worldEl.innerHTML = boundaryHtml + edgesHtml + nodesHtml;
      const rect = svgEl.getBoundingClientRect();
      const vx = -pan.x / zoom, vy = -pan.y / zoom, vw = rect.width / zoom, vh = rect.height / zoom;
      miniSvg.innerHTML = miniHtml + `<rect x="${vx}" y="${vy}" width="${vw}" height="${vh}" fill="rgba(34,211,238,0.08)" stroke="#22d3ee" stroke-width="8" rx="6"/>`;

      worldEl.querySelectorAll(".cv-node").forEach((g) => {
        g.addEventListener("mousedown", (e) => {
          e.stopPropagation();
          const nid = g.dataset.nid;
          selectedId = nid;
          const pt = screenToWorld(e.clientX, e.clientY);
          dragState = { type: "node", nid, offX: pt.x - pos[nid].x, offY: pt.y - pos[nid].y };
          renderInspector();
          draw();
        });
      });
    }

    function screenToWorld(cx, cy) {
      const rect = svgEl.getBoundingClientRect();
      return { x: (cx - rect.left - pan.x) / zoom, y: (cy - rect.top - pan.y) / zoom };
    }

    function fitToScreen() {
      const vals = Object.values(pos);
      if (!vals.length) return;
      const minX = Math.min(...vals.map((v) => v.x));
      const minY = Math.min(...vals.map((v) => v.y));
      const maxX = Math.max(...vals.map((v) => v.x + v.w));
      const maxY = Math.max(...vals.map((v) => v.y + v.h));
      const rect = svgEl.getBoundingClientRect();
      const scaleX = (rect.width - 60) / Math.max(200, maxX - minX);
      const scaleY = (rect.height - 60) / Math.max(200, maxY - minY);
      zoom = Math.max(0.35, Math.min(1.3, Math.min(scaleX, scaleY)));
      pan.x = (rect.width - (maxX - minX) * zoom) / 2 - minX * zoom;
      pan.y = (rect.height - (maxY - minY) * zoom) / 2 - minY * zoom;
      draw();
    }

    svgEl.addEventListener("mousedown", (e) => {
      dragState = { type: "pan", startX: e.clientX - pan.x, startY: e.clientY - pan.y };
    });
    window.addEventListener("mousemove", (e) => {
      if (!dragState) return;
      if (dragState.type === "pan") {
        pan.x = e.clientX - dragState.startX;
        pan.y = e.clientY - dragState.startY;
        draw();
      } else if (dragState.type === "node") {
        const pt = screenToWorld(e.clientX, e.clientY);
        pos[dragState.nid].x = pt.x - dragState.offX;
        pos[dragState.nid].y = pt.y - dragState.offY;
        draw();
      }
    });
    window.addEventListener("mouseup", () => { dragState = null; });
    svgEl.addEventListener("wheel", (e) => {
      e.preventDefault();
      zoom = Math.max(0.3, Math.min(2.5, zoom + (e.deltaY < 0 ? 0.1 : -0.1)));
      draw();
    }, { passive: false });

    container.querySelector("#cvZoomIn").addEventListener("click", () => { zoom = Math.min(2.5, zoom + 0.15); draw(); });
    container.querySelector("#cvZoomOut").addEventListener("click", () => { zoom = Math.max(0.3, zoom - 0.15); draw(); });
    container.querySelector("#cvFitBtn").addEventListener("click", fitToScreen);
    container.querySelector("#cvResetBtn").addEventListener("click", () => { Object.assign(pos, computeInitialPositions(nodes)); fitToScreen(); });
    container.querySelector("#cvSearch").addEventListener("input", (e) => { search = e.target.value.toLowerCase(); draw(); });
    container.querySelector("#cvLayer").addEventListener("change", (e) => { layerFilter = e.target.value; draw(); });
    container.querySelector("#cvParticles").addEventListener("change", (e) => { showParticles = e.target.checked; draw(); });

    renderInspector();
    setTimeout(fitToScreen, 40);
  }

  return { mount };
})();

