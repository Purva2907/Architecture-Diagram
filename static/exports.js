/* Safe escaping, lightweight markdown rendering, and export helpers */
window.ArchExports = (() => {
  function esc(val) {
    return String(val ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function renderMarkdown(md) {
    if (!md) return "";
    let s = esc(md);
    // Code blocks
    s = s.replace(/```([\w-]*)\n([\s\S]*?)```/g, (_, lang, code) =>
      `<pre style="background:var(--surface-3);padding:10px 12px;border-radius:8px;overflow:auto;font-size:12px;"><code>${code}</code></pre>`
    );
    // Inline code
    s = s.replace(/`([^`]+)`/g, "<code>$1</code>");
    // Bold / italic
    s = s.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    s = s.replace(/\*([^*\n]+)\*/g, "<em>$1</em>");
    // Headings
    s = s.replace(/^### (.+)$/gm, "<h4 style='margin:12px 0 4px;'>$1</h4>");
    s = s.replace(/^## (.+)$/gm, "<h3 style='margin:14px 0 6px;'>$1</h3>");
    s = s.replace(/^# (.+)$/gm, "<h2 style='margin:14px 0 6px;'>$1</h2>");
    // Bullet lines -> simple grouped lists
    const lines = s.split("\n");
    const out = [];
    let inList = false;
    for (const line of lines) {
      const m = line.match(/^\s*[-*] (.+)$/);
      if (m) {
        if (!inList) { out.push("<ul style='margin:6px 0;padding-left:20px;'>"); inList = true; }
        out.push(`<li>${m[1]}</li>`);
      } else {
        if (inList) { out.push("</ul>"); inList = false; }
        if (line.trim() === "") out.push("<br>");
        else if (line.startsWith("<h") || line.startsWith("<pre")) out.push(line);
        else out.push(`<p style="margin:4px 0;">${line}</p>`);
      }
    }
    if (inList) out.push("</ul>");
    return out.join("\n");
  }

  function formatRichText(text) {
    return esc(text || "").replace(/`([^`]+)`/g, "<code>$1</code>");
  }

  async function copyText(text, label = "Copied to clipboard") {
    try {
      await navigator.clipboard.writeText(text);
      window.showToast?.(label, "success");
    } catch {
      const ta = document.createElement("textarea");
      ta.value = text;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      ta.remove();
      window.showToast?.(label, "success");
    }
  }

  function severityBadge(sev) {
    const k = String(sev || "info").toLowerCase();
    let cls = "badge-cyan";
    if (k.includes("critical") || k === "p0 critical") cls = "badge-red";
    else if (k.includes("high") || k === "p1 high") cls = "badge-amber";
    else if (k.includes("medium") || k === "p2 medium") cls = "badge-blue";
    else if (k.includes("low") || k.includes("solid") || k.includes("strong")) cls = "badge-green";
    return `<span class="badge ${cls}">${esc(sev)}</span>`;
  }

  function scoreColor(score) {
    const n = Number(score) || 0;
    if (n >= 80) return "#059669";
    if (n >= 65) return "#2563eb";
    if (n >= 50) return "#d97706";
    return "#dc2626";
  }

  return { esc, renderMarkdown, formatRichText, copyText, severityBadge, scoreColor };
})();

