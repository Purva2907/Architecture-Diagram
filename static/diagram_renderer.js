/* Pure-SVG interactive architecture graph renderer, radar chart, effort-impact matrix, and optional Mermaid support */
window.ArchDiagrams = (() => {
  const { esc } = window.ArchExports;

  const LAYER_ORDER = [
    "Presentation",
    "Edge & Ingress",
    "Security & Identity",
    "Application & Compute",
    "Messaging & Events",
    "Data & Storage",
    "Observability & Ops",
    "Infrastructure",
    "External",
  ];

  const CAT_COLORS = {
    client:        { bg: "#f8fafc", stroke: "#334155", text: "#0f172a" },
    edge:          { bg: "#fef3c7", stroke: "#d97706", text: "#92400e" },
    gateway:       { bg: "#dbeafe", stroke: "#2563eb", text: "#1e3a8a" },
    identity:      { bg: "#fce7f3", stroke: "#db2777", text: "#831843" },
    security:      { bg: "#fee2e2", stroke: "#dc2626", text: "#7f1d1d" },
    compute:       { bg: "#e0e7ff", stroke: "#4f46e5", text: "#312e81" },
    service:       { bg: "#e0e7ff", stroke: "#4f46e5", text: "#312e81" },
    queue:         { bg: "#f3e8ff", stroke: "#7c3aed", text: "#4c1d95" },
    stream:        { bg: "#f3e8ff", stroke: "#7c3aed", text: "#4c1d95" },
    database:      { bg: "#dcfce7", stroke: "#16a34a", text: "#14532d" },
    cache:         { bg: "#ffedd5", stroke: "#ea580c", text: "#7c2d12" },
    storage:       { bg: "#dcfce7", stroke: "#059669", text: "#064e3b" },
    observability: { bg: "#cffafe", stroke: "#0891b2", text: "#164e63" },
    network:       { bg: "#e0f2fe", stroke: "#0284c7", text: "#0c4a6e" },
    ml_ai:         { bg: "#fae8ff", stroke: "#c026d3", text: "#701a75" },
    cicd:          { bg: "#f1f5f9", stroke: "#475569", text: "#1e293b" },
    external:      { bg: "#f1f5f9", stroke: "#475569", text: "#1e293b" },
    other:         { bg: "#f8fafc", stroke: "#64748b", text: "#0f172a" },
  };

  function layerRank(layer) {
    const idx = LAYER_ORDER.findIndex((l) => l.toLowerCase() === String(layer || "").toLowerCase());
    if (idx !== -1) return idx;
    const s = String(layer || "").toLowerCase();
    if (s.includes("client") || s.includes("present")) return 0;
    if (s.includes("edge") || s.includes("ingress") || s.includes("gate")) return 1;
    if (s.includes("sec") || s.includes("ident") || s.includes("auth")) return 2;
    if (s.includes("app") || s.includes("comp") || s.includes("service")) return 3;
    if (s.includes("mess") || s.includes("event") || s.includes("queue")) return 4;
    if (s.includes("data") || s.includes("stor") || s.includes("db")) return 5;
    if (s.includes("obs") || s.includes("monit")) return 6;
    if (s.includes("ext")) return 8;
    return 3;
  }

  function truncate(str, maxLen = 22) {
    const s = String(str || "");
    return s.length > maxLen ? s.slice(0, maxLen - 1) + "…" : s;
  }

  /** Build a clean left-to-right layered SVG diagram directly from extracted nodes/edges/boundaries */
  function renderGraphSVG(graph, options = {}) {
    const nodes = (graph?.nodes || []).filter((n) => n && n.id);
    const edges = (graph?.edges || []).filter((e) => e && e.source && e.target);
    const boundaries = graph?.boundaries || [];
    if (!nodes.length) {
      return `<div class="muted" style="padding:36px;text-align:center;">No structured graph nodes available.</div>`;
    }

    const highlightId = options.highlightId || null;
    const markerId = options.markerId || "gArr";
    const showStatus = Boolean(options.showStatus);

    // Group nodes into columns by layer rank
    const colMap = new Map();
    for (const n of nodes) {
      const r = layerRank(n.layer);
      if (!colMap.has(r)) colMap.set(r, []);
      colMap.get(r).push(n);
    }
    const sortedCols = Array.from(colMap.entries()).sort((a, b) => a[0] - b[0]);

    const nodeW = 158;
    const nodeH = 62;
    const colGap = 68;
    const rowGap = 28;
    const padX = 36;
    const padY = 42;
    const maxRows = Math.max(...sortedCols.map(([, list]) => list.length), 1);
    const totalH = Math.max(260, padY * 2 + maxRows * nodeH + (maxRows - 1) * rowGap);
    const totalW = Math.max(640, padX * 2 + sortedCols.length * nodeW + (sortedCols.length - 1) * colGap);

    const pos = new Map();
    sortedCols.forEach(([, list], cIdx) => {
      const x = padX + cIdx * (nodeW + colGap);
      const colH = list.length * nodeH + (list.length - 1) * rowGap;
      const startY = (totalH - colH) / 2;
      list.forEach((n, rIdx) => {
        pos.set(n.id, { x, y: startY + rIdx * (nodeH + rowGap), w: nodeW, h: nodeH, node: n });
      });
    });

    // Boundary boxes enclosing member nodes
    let boundarySvg = "";
    for (const b of boundaries) {
      const members = (b.node_ids || []).map((id) => pos.get(id)).filter(Boolean);
      if (!members.length) continue;
      const minX = Math.min(...members.map((m) => m.x)) - 14;
      const minY = Math.min(...members.map((m) => m.y)) - 26;
      const maxX = Math.max(...members.map((m) => m.x + m.w)) + 14;
      const maxY = Math.max(...members.map((m) => m.y + m.h)) + 14;
      boundarySvg += `
        <rect x="${minX}" y="${minY}" width="${maxX - minX}" height="${maxY - minY}" rx="12"
          fill="rgba(59,130,246,0.05)" stroke="#3b82f6" stroke-width="1.4" stroke-dasharray="6 4"/>
        <text x="${minX + 10}" y="${minY + 15}" font-size="10.5" font-weight="700" fill="#1d4ed8">${esc(truncate(b.name, 42))}</text>
      `;
    }

    // Column labels
    let headerSvg = "";
    sortedCols.forEach(([rank], cIdx) => {
      const x = padX + cIdx * (nodeW + colGap) + nodeW / 2;
      const lbl = LAYER_ORDER[rank] || "Layer";
      headerSvg += `<text x="${x}" y="18" text-anchor="middle" font-size="10" font-weight="700" fill="#64748b" letter-spacing="0.04em">${esc(lbl.toUpperCase())}</text>`;
    });

    // Edges
    let edgeSvg = "";
    for (const e of edges) {
      const s = pos.get(e.source);
      const t = pos.get(e.target);
      if (!s || !t) continue;
      const isAsync = e.style === "dashed" || e.flow_kind === "async" || e.flow_kind === "telemetry";
      const isDotted = e.style === "dotted" || e.flow_kind === "telemetry";
      const color = e.flow_kind === "async" ? "#7c3aed" : e.flow_kind === "auth" ? "#db2777" : e.flow_kind === "telemetry" ? "#0891b2" : "#475569";
      const dash = isDotted ? "3 3" : isAsync ? "6 4" : "";

      let x1, y1, x2, y2, cx1, cy1, cx2, cy2;
      if (Math.abs(s.x - t.x) < 10) {
        // Same column vertical arrow
        x1 = s.x + s.w / 2;
        x2 = t.x + t.w / 2;
        y1 = s.y < t.y ? s.y + s.h : s.y;
        y2 = s.y < t.y ? t.y : t.y + t.h;
        cx1 = x1 + 26;
        cy1 = (y1 + y2) / 2;
        cx2 = x2 + 26;
        cy2 = (y1 + y2) / 2;
      } else if (s.x < t.x) {
        x1 = s.x + s.w;
        y1 = s.y + s.h / 2;
        x2 = t.x;
        y2 = t.y + t.h / 2;
        const midX = (x1 + x2) / 2;
        cx1 = midX; cy1 = y1; cx2 = midX; cy2 = y2;
      } else {
        x1 = s.x;
        y1 = s.y + s.h / 2;
        x2 = t.x + t.w;
        y2 = t.y + t.h / 2;
        const midX = (x1 + x2) / 2;
        cx1 = midX; cy1 = y1 + 32; cx2 = midX; cy2 = y2 + 32;
      }
      const d = `M ${x1} ${y1} C ${cx1} ${cy1}, ${cx2} ${cy2}, ${x2} ${y2}`;
      const midLx = (x1 + cx1 + cx2 + x2) / 4;
      const midLy = (y1 + cy1 + cy2 + y2) / 4 - 4;
      const lbl = e.label || (e.protocol && e.protocol !== "Unspecified" ? e.protocol : "");
      edgeSvg += `<path d="${d}" fill="none" stroke="${color}" stroke-width="1.6" ${dash ? `stroke-dasharray="${dash}"` : ""} marker-end="url(#${markerId}-${e.flow_kind === 'async' ? 'a' : 's'})" ${e.direction === "bidirectional" ? `marker-start="url(#${markerId}-s)"` : ""} opacity="0.88"/>`;
      if (lbl) {
        edgeSvg += `<rect x="${midLx - Math.min(lbl.length * 3.1, 46)}" y="${midLy - 9}" width="${Math.min(lbl.length * 6.2 + 8, 92)}" height="14" rx="4" fill="#ffffff" opacity="0.92"/>`;
        edgeSvg += `<text x="${midLx}" y="${midLy + 1}" text-anchor="middle" font-size="9.5" font-weight="600" fill="${color}">${esc(truncate(lbl, 16))}</text>`;
      }
    }

    // Nodes
    let nodeSvg = "";
    for (const [id, box] of pos.entries()) {
      const n = box.node;
      const pal = CAT_COLORS[n.category] || CAT_COLORS.other;
      const isHi = highlightId && highlightId === id;
      const statusBorder = showStatus && n.status === "added" ? "#059669" : showStatus && n.status === "modified" ? "#2563eb" : pal.stroke;
      const strokeW = isHi ? 3 : showStatus && n.status && n.status !== "unchanged" ? 2.4 : 1.7;
      const badgeText = showStatus && n.status === "added" ? "NEW" : showStatus && n.status === "modified" ? "UPGRADED" : "";
      nodeSvg += `
        <g class="svg-node" data-node-id="${esc(id)}" style="cursor:pointer;">
          <rect x="${box.x}" y="${box.y}" width="${box.w}" height="${box.h}" rx="10"
            fill="${pal.bg}" stroke="${isHi ? '#f59e0b' : statusBorder}" stroke-width="${strokeW}"/>
          <text x="${box.x + box.w / 2}" y="${box.y + 26}" text-anchor="middle" font-size="12" font-weight="700" fill="${pal.text}">${esc(truncate(n.label, 20))}</text>
          <text x="${box.x + box.w / 2}" y="${box.y + 43}" text-anchor="middle" font-size="10" fill="#475569">${esc(truncate(n.sublabel || n.technology_hint || "", 23))}</text>
          <text x="${box.x + 7}" y="${box.y + 13}" font-size="8.5" font-weight="700" fill="#64748b">${esc(id)}</text>
          ${badgeText ? `<rect x="${box.x + box.w - (badgeText === "NEW" ? 34 : 54)}" y="${box.y - 7}" width="${badgeText === "NEW" ? 32 : 52}" height="14" rx="7" fill="${badgeText === "NEW" ? "#059669" : "#2563eb"}"/><text x="${box.x + box.w - (badgeText === "NEW" ? 18 : 28)}" y="${box.y + 3}" text-anchor="middle" font-size="8" font-weight="700" fill="#fff">${badgeText}</text>` : ""}
        </g>
      `;
    }

    return `
      <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${totalW} ${totalH}" width="${totalW}" height="${totalH}" font-family="-apple-system, BlinkMacSystemFont, Segoe UI, sans-serif">
        <defs>
          <marker id="${markerId}-s" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
            <path d="M 0 0 L 10 5 L 0 10 z" fill="#475569"/>
          </marker>
          <marker id="${markerId}-a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
            <path d="M 0 0 L 10 5 L 0 10 z" fill="#7c3aed"/>
          </marker>
        </defs>
        <rect width="${totalW}" height="${totalH}" rx="8" fill="#ffffff"/>
        ${headerSvg}
        ${boundarySvg}
        ${edgeSvg}
        ${nodeSvg}
      </svg>
    `;
  }

  /** Clean SVG Radar chart for the 6 architectural pillar scores */
  function renderRadarSVG(pillars) {
    if (!pillars || pillars.length < 3) return "";
    const cx = 150, cy = 140, r = 92;
    const count = pillars.length;
    const angle = (i) => (Math.PI * 2 * i) / count - Math.PI / 2;

    let rings = "";
    for (const frac of [0.25, 0.5, 0.75, 1]) {
      const pts = pillars.map((_, i) => `${cx + Math.cos(angle(i)) * r * frac},${cy + Math.sin(angle(i)) * r * frac}`).join(" ");
      rings += `<polygon points="${pts}" fill="none" stroke="var(--border-strong)" stroke-width="1"/>`;
    }
    let axes = "";
    let labels = "";
    pillars.forEach((p, i) => {
      const ax = cx + Math.cos(angle(i)) * r;
      const ay = cy + Math.sin(angle(i)) * r;
      axes += `<line x1="${cx}" y1="${cy}" x2="${ax}" y2="${ay}" stroke="var(--border)" stroke-width="1"/>`;
      const lx = cx + Math.cos(angle(i)) * (r + 24);
      const ly = cy + Math.sin(angle(i)) * (r + 18);
      const shortName = String(p.pillar || "").split("&")[0].trim().split(" ")[0];
      labels += `<text x="${lx}" y="${ly}" text-anchor="middle" dominant-baseline="middle" font-size="11" font-weight="600" fill="var(--text-2)">${esc(shortName)} (${p.score})</text>`;
    });
    const dataPts = pillars.map((p, i) => {
      const frac = Math.max(0.05, Math.min(1, (Number(p.score) || 0) / 100));
      return `${cx + Math.cos(angle(i)) * r * frac},${cy + Math.sin(angle(i)) * r * frac}`;
    }).join(" ");

    const dots = pillars.map((p, i) => {
      const frac = Math.max(0.05, Math.min(1, (Number(p.score) || 0) / 100));
      return `<circle cx="${cx + Math.cos(angle(i)) * r * frac}" cy="${cy + Math.sin(angle(i)) * r * frac}" r="4" fill="#2563eb" stroke="#fff" stroke-width="1.5"/>`;
    }).join("");

    return `
      <svg viewBox="0 0 300 280" width="300" height="280" style="max-width:100%;height:auto;display:block;margin:0 auto;">
        ${rings}${axes}
        <polygon points="${dataPts}" fill="rgba(37,99,235,0.2)" stroke="#2563eb" stroke-width="2"/>
        ${dots}${labels}
      </svg>
    `;
  }

  /** Effort vs Impact SVG scatter matrix for improvements */
  function renderEffortImpactSVG(items) {
    if (!items || !items.length) return "";
    const W = 420, H = 250, padL = 44, padB = 34, padT = 18, padR = 18;
    const plotW = W - padL - padR;
    const plotH = H - padT - padB;
    const xOf = (effort) => padL + ((Math.max(1, Math.min(5, Number(effort) || 3)) - 0.5) / 5) * plotW;
    const yOf = (impact) => padT + plotH - ((Math.max(1, Math.min(5, Number(impact) || 3)) - 0.5) / 5) * plotH;

    let dots = "";
    items.forEach((it, idx) => {
      // Slight deterministic jitter so overlapping points stay clickable/visible
      const jx = ((idx % 3) - 1) * 9;
      const jy = ((Math.floor(idx / 3) % 3) - 1) * 8;
      const x = xOf(it.effort) + jx;
      const y = yOf(it.impact) + jy;
      const p = String(it.priority || "");
      const col = p.includes("P0") ? "#dc2626" : p.includes("P1") ? "#d97706" : p.includes("P2") ? "#2563eb" : "#7c3aed";
      dots += `<g class="matrix-dot" data-imp-jump="${esc(it.id || idx)}" style="cursor:pointer;"><circle cx="${x}" cy="${y}" r="12" fill="${col}" opacity="0.92" stroke="#fff" stroke-width="1.5"/><text x="${x}" y="${y + 3.5}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#fff">${idx + 1}</text><title>${esc(it.title)} (Effort ${it.effort}/5, Impact ${it.impact}/5) — click to jump</title></g>`;
    });

    return `
      <svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" style="max-width:100%;height:auto;display:block;margin:0 auto;">
        <rect x="${padL}" y="${padT}" width="${plotW / 2}" height="${plotH / 2}" fill="rgba(5,150,105,0.10)"/>
        <rect x="${padL + plotW / 2}" y="${padT}" width="${plotW / 2}" height="${plotH / 2}" fill="rgba(37,99,235,0.06)"/>
        <rect x="${padL}" y="${padT + plotH / 2}" width="${plotW / 2}" height="${plotH / 2}" fill="rgba(148,163,184,0.06)"/>
        <rect x="${padL + plotW / 2}" y="${padT + plotH / 2}" width="${plotW / 2}" height="${plotH / 2}" fill="rgba(220,38,38,0.05)"/>
        <rect x="${padL}" y="${padT}" width="${plotW}" height="${plotH}" fill="none" stroke="var(--border-strong)"/>
        <line x1="${padL + plotW / 2}" y1="${padT}" x2="${padL + plotW / 2}" y2="${padT + plotH}" stroke="var(--border-strong)" stroke-dasharray="4 3"/>
        <line x1="${padL}" y1="${padT + plotH / 2}" x2="${padL + plotW}" y2="${padT + plotH / 2}" stroke="var(--border-strong)" stroke-dasharray="4 3"/>
        <text x="${padL + 8}" y="${padT + 14}" font-size="10" font-weight="700" fill="#059669">QUICK WINS</text>
        <text x="${padL + plotW - 8}" y="${padT + 14}" text-anchor="end" font-size="10" font-weight="700" fill="#2563eb">MAJOR PROJECTS</text>
        <text x="${padL + 8}" y="${padT + plotH - 8}" font-size="10" font-weight="600" fill="var(--muted)">FILL-INS</text>
        <text x="${padL + plotW - 8}" y="${padT + plotH - 8}" text-anchor="end" font-size="10" font-weight="600" fill="#dc2626">DEFER / RETHINK</text>
        <text x="${padL + plotW / 2}" y="${H - 8}" text-anchor="middle" font-size="11" font-weight="600" fill="var(--text-2)">Implementation Effort (1 = Low → 5 = High)</text>
        <text x="14" y="${padT + plotH / 2}" text-anchor="middle" font-size="11" font-weight="600" fill="var(--text-2)" transform="rotate(-90 14 ${padT + plotH / 2})">Impact (1 → 5)</text>
        ${dots}
      </svg>
    `;
  }

  /** Crisp animated circular score gauge SVG */
  function renderScoreRingSVG(score, size = 78) {
    const val = Math.max(0, Math.min(100, Number(score) || 0));
    const r = (size - 10) / 2;
    const c = 2 * Math.PI * r;
    const offset = c * (1 - val / 100);
    const col = val >= 80 ? "#059669" : val >= 65 ? "#2563eb" : val >= 50 ? "#d97706" : "#dc2626";
    return `
      <svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}" style="display:block;">
        <circle cx="${size/2}" cy="${size/2}" r="${r}" fill="none" stroke="var(--surface-3)" stroke-width="7"/>
        <circle cx="${size/2}" cy="${size/2}" r="${r}" fill="none" stroke="${col}" stroke-width="7"
          stroke-linecap="round" stroke-dasharray="${c.toFixed(1)}" stroke-dashoffset="${offset.toFixed(1)}"
          transform="rotate(-90 ${size/2} ${size/2})"/>
        <text x="${size/2}" y="${size/2 + 1}" text-anchor="middle" dominant-baseline="middle"
          font-size="19" font-weight="800" fill="var(--text)">${val}</text>
      </svg>
    `;
  }

  /** Render optional Mermaid diagram if CDN script loaded */
  async function tryRenderMermaid(targetEl, code) {
    if (!targetEl || !code) return false;
    if (!window.mermaid) {
      targetEl.innerHTML = `<pre style="padding:12px;margin:0;overflow:auto;font-size:12px;background:var(--surface-2);border-radius:8px;"><code>${esc(code)}</code></pre><div class="small muted" style="margin-top:6px;">Mermaid CDN is offline; showing raw Mermaid source above.</div>`;
      return false;
    }
    try {
      const dark = document.documentElement.getAttribute("data-theme") === "dark";
      window.mermaid.initialize({ startOnLoad: false, theme: dark ? "dark" : "default", securityLevel: "strict" });
      const id = "mmd-" + Math.random().toString(36).slice(2, 9);
      const { svg } = await window.mermaid.render(id, code);
      targetEl.innerHTML = svg;
      return true;
    } catch {
      targetEl.innerHTML = `<pre style="padding:12px;margin:0;overflow:auto;font-size:12px;background:var(--surface-2);border-radius:8px;"><code>${esc(code)}</code></pre>`;
      return false;
    }
  }

  return { renderGraphSVG, renderRadarSVG, renderEffortImpactSVG, renderScoreRingSVG, tryRenderMermaid };
})();

