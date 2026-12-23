"""Universal diagram input detector and structural pre-parser.

Supports images, SVG, PDF, JSON (generic, graph, Excalidraw, OpenAPI, K8s),
Draw.io XML, Mermaid, PlantUML, Graphviz DOT, Docker Compose, Terraform HCL,
YAML, Markdown, and plain text architecture descriptions.
"""

from __future__ import annotations

import base64
import json
import re
import xml.etree.ElementTree as ET
from typing import Any


def detect_mime_from_bytes(data: bytes, filename: str = "", declared: str = "") -> str:
    """Detect reliable MIME type using magic bytes first, then filename extension."""
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"GIF87a") or data.startswith(b"GIF89a"):
        return "image/gif"
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return "image/webp"
    if data.startswith(b"BM"):
        return "image/bmp"
    if data.startswith(b"%PDF-"):
        return "application/pdf"
    if data.startswith((b"II*\x00", b"MM\x00*")):
        return "image/tiff"

    head = data[:512].decode("utf-8", errors="ignore").lstrip().lower()
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if "<svg" in head or ext == "svg":
        return "image/svg+xml"
    if ext == "json" or (head.startswith(("{", "[")) and declared in ("", "application/octet-stream", "text/plain")):
        return "application/json"
    if ext in ("xml", "drawio") or head.startswith(("<?xml", "<mxfile", "<mxgraphmodel")):
        return "application/xml"
    if ext in ("yaml", "yml"):
        return "application/x-yaml"
    if ext in ("mmd", "mermaid"):
        return "text/vnd.mermaid"
    if ext in ("puml", "plantuml"):
        return "text/x-plantuml"
    if ext in ("dot", "gv"):
        return "text/vnd.graphviz"
    if ext in ("tf", "hcl"):
        return "text/x-terraform"
    if ext == "md":
        return "text/markdown"
    if ext in ("png",):
        return "image/png"
    if ext in ("jpg", "jpeg"):
        return "image/jpeg"
    if ext in ("webp",):
        return "image/webp"
    if ext in ("pdf",):
        return "application/pdf"
    if declared and declared != "application/octet-stream":
        return declared.lower()
    return "text/plain"


def _parse_drawio_xml(text: str) -> dict[str, Any]:
    nodes: list[dict[str, str]] = []
    edges: list[dict[str, str]] = []
    try:
        root = ET.fromstring(text)
    except ET.ParseError:
        return {"format": "drawio_xml", "label": "Draw.io XML (partial)", "nodes": [], "edges": [], "hints": []}

    # Unwrap compressed diagrams if present (note: compressed mxGraphModel uses deflate+base64)
    for cell in root.iter("mxCell"):
        cid = cell.attrib.get("id", "")
        val = re.sub(r"<[^>]+>", " ", cell.attrib.get("value", "")).strip()
        val = re.sub(r"\s+", " ", val)
        if cell.attrib.get("vertex") == "1":
            nodes.append({"id": cid, "label": val or f"Node {cid}", "style": cell.attrib.get("style", "")[:60]})
        elif cell.attrib.get("edge") == "1":
            src = cell.attrib.get("source", "")
            tgt = cell.attrib.get("target", "")
            if src or tgt:
                edges.append({"id": cid, "source": src, "target": tgt, "label": val})

    return {
        "format": "drawio_xml",
        "label": "Draw.io / diagrams.net XML",
        "nodes": nodes[:200],
        "edges": edges[:400],
        "hints": [f"Extracted {len(nodes)} vertices and {len(edges)} edges directly from Draw.io XML."],
    }


def _parse_json_structure(text: str) -> dict[str, Any]:
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        return {
            "format": "invalid_json",
            "label": "JSON (syntax issue)",
            "error": str(exc),
            "nodes": [],
            "edges": [],
            "hints": [f"JSON parse warning: {exc}. Raw text will still be sent to the AI model."],
        }

    # Excalidraw JSON
    if isinstance(data, dict) and data.get("type") == "excalidraw" and isinstance(data.get("elements"), list):
        els = [e for e in data["elements"] if not e.get("isDeleted")]
        texts = [str(e.get("text", "")).strip() for e in els if e.get("type") == "text" and str(e.get("text", "")).strip()]
        arrows = [e for e in els if e.get("type") in ("arrow", "line")]
        shapes = [e for e in els if e.get("type") in ("rectangle", "ellipse", "diamond")]
        return {
            "format": "excalidraw_json",
            "label": "Excalidraw JSON Diagram",
            "nodes": [{"id": f"ex{i+1}", "label": t} for i, t in enumerate(texts[:150])],
            "edges": [],
            "hints": [f"Found {len(shapes)} shapes, {len(arrows)} arrows/lines, and {len(texts)} text labels."],
        }

    # OpenAPI / Swagger JSON
    if isinstance(data, dict) and ("openapi" in data or "swagger" in data) and isinstance(data.get("paths"), dict):
        paths = list(data["paths"].keys())
        servers = [s.get("url", "") for s in (data.get("servers") or []) if isinstance(s, dict)]
        return {
            "format": "openapi_json",
            "label": f"OpenAPI Spec ({data.get('info', {}).get('title', 'API')})",
            "nodes": [{"id": f"ep{i+1}", "label": p} for i, p in enumerate(paths[:80])],
            "edges": [],
            "hints": [f"Title: {data.get('info', {}).get('title', 'N/A')}", f"Endpoints: {len(paths)}", f"Servers: {', '.join(servers[:5]) or 'none'}"],
        }

    # Explicit graph JSON: { nodes: [...], edges|links|connections: [...] }
    if isinstance(data, dict) and isinstance(data.get("nodes"), list):
        raw_edges = data.get("edges") or data.get("links") or data.get("connections") or []
        nodes = [
            {"id": str(n.get("id") or n.get("name") or f"n{i+1}"), "label": str(n.get("label") or n.get("name") or n.get("title") or n.get("id") or f"Node {i+1}")}
            for i, n in enumerate(data["nodes"][:250])
            if isinstance(n, dict)
        ]
        edges = [
            {
                "id": str(e.get("id") or f"e{i+1}"),
                "source": str(e.get("source") or e.get("from") or ""),
                "target": str(e.get("target") or e.get("to") or ""),
                "label": str(e.get("label") or e.get("protocol") or ""),
            }
            for i, e in enumerate(raw_edges[:500])
            if isinstance(e, dict)
        ]
        return {
            "format": "graph_json",
            "label": "Structured Graph JSON",
            "nodes": nodes,
            "edges": edges,
            "hints": [f"Parsed {len(nodes)} nodes and {len(edges)} edges directly from JSON graph."],
        }

    # Terraform JSON state / plan
    if isinstance(data, dict) and ("planned_values" in data or "values" in data or "terraform_version" in data):
        resources: list[str] = []
        root_mod = ((data.get("planned_values") or data.get("values") or {}).get("root_module") or {})
        for r in (root_mod.get("resources") or []):
            if isinstance(r, dict):
                resources.append(f"{r.get('type','')}.{r.get('name','')}")
        return {
            "format": "terraform_json",
            "label": "Terraform Plan/State JSON",
            "nodes": [{"id": f"tf{i+1}", "label": res} for i, res in enumerate(resources[:120])],
            "edges": [],
            "hints": [f"Detected {len(resources)} Terraform resources."],
        }

    # ArchLens exported report JSON
    if isinstance(data, dict) and "pass1" in data and "pass2" in data:
        return {
            "format": "archlens_report_json",
            "label": "ArchLens Exported Report JSON",
            "nodes": (data.get("pass1") or {}).get("nodes") or [],
            "edges": (data.get("pass1") or {}).get("edges") or [],
            "hints": ["This is an ArchLens report export! You can re-import it directly in History without re-running AI."],
        }

    # Generic JSON summary
    if isinstance(data, dict):
        keys = list(data.keys())[:25]
        return {
            "format": "generic_json",
            "label": "JSON Architecture Document",
            "nodes": [],
            "edges": [],
            "hints": [f"Valid JSON object with {len(data)} top-level keys: {', '.join(keys[:12])}"],
        }
    return {
        "format": "generic_json",
        "label": "JSON Array Document",
        "nodes": [],
        "edges": [],
        "hints": [f"Valid JSON array with {len(data)} items."],
    }


def _parse_mermaid(text: str) -> dict[str, Any]:
    node_map: dict[str, str] = {}
    edges: list[dict[str, str]] = []
    # Match simple Mermaid edges like A["Label"] -->|proto| B("Label")
    edge_re = re.compile(
        r"([A-Za-z0-9_.-]+)(?:\s*[\[\(\{][\"'`]?([^\]\)\}\"'`]+)[\"'`]?[\]\)\}])?\s*"
        r"(-->|---|-\.->|==>|<-->)\s*(?:\|([^|]+)\|\s*)?"
        r"([A-Za-z0-9_.-]+)(?:\s*[\[\(\{][\"'`]?([^\]\)\}\"'`]+)[\"'`]?[\]\)\}])?"
    )
    for m in edge_re.finditer(text):
        src, slbl, _arr, elbl, tgt, tlbl = m.groups()
        if src not in node_map or slbl:
            node_map[src] = (slbl or node_map.get(src) or src).strip()
        if tgt not in node_map or tlbl:
            node_map[tgt] = (tlbl or node_map.get(tgt) or tgt).strip()
        edges.append({"id": f"e{len(edges)+1}", "source": src, "target": tgt, "label": (elbl or "").strip()})

    return {
        "format": "mermaid",
        "label": "Mermaid Diagram",
        "nodes": [{"id": k, "label": v} for k, v in list(node_map.items())[:200]],
        "edges": edges[:400],
        "hints": [f"Pre-parsed {len(node_map)} nodes and {len(edges)} edges from Mermaid source."],
    }


def _parse_plantuml(text: str) -> dict[str, Any]:
    nodes: list[dict[str, str]] = []
    edges: list[dict[str, str]] = []
    for m in re.finditer(r"^\s*(?:actor|component|database|node|cloud|queue|storage|rectangle|package|participant|entity)\s+[\"']?([^\"'\n{]+?)[\"']?(?:\s+as\s+([A-Za-z0-9_]+))?\s*$", text, re.MULTILINE | re.IGNORECASE):
        lbl, alias = m.groups()
        nodes.append({"id": alias or lbl.strip(), "label": lbl.strip()})
    for m in re.finditer(r"([A-Za-z0-9_]+)\s*(?:-->|->|\.\.>|==>|<->|--)\s*([A-Za-z0-9_]+)(?:\s*:\s*(.+))?", text):
        s, t, lbl = m.groups()
        edges.append({"id": f"e{len(edges)+1}", "source": s, "target": t, "label": (lbl or "").strip()})
    return {
        "format": "plantuml",
        "label": "PlantUML Diagram",
        "nodes": nodes[:200],
        "edges": edges[:400],
        "hints": [f"Detected {len(nodes)} declarations and {len(edges)} relationships in PlantUML."],
    }


def _parse_graphviz_dot(text: str) -> dict[str, Any]:
    edges: list[dict[str, str]] = []
    nodes: set[str] = set()
    for m in re.finditer(r"\"?([A-Za-z0-9_.-]+)\"?\s*(?:->|--)\s*\"?([A-Za-z0-9_.-]+)\"?(?:\s*\[[^\]]*label=\"?([^\"\]]+)\"?[^\]]*\])?", text):
        s, t, lbl = m.groups()
        nodes.update((s, t))
        edges.append({"id": f"e{len(edges)+1}", "source": s, "target": t, "label": (lbl or "").strip()})
    return {
        "format": "graphviz_dot",
        "label": "Graphviz DOT",
        "nodes": [{"id": n, "label": n} for n in sorted(nodes)[:200]],
        "edges": edges[:400],
        "hints": [f"Detected {len(nodes)} nodes and {len(edges)} edges in Graphviz DOT."],
    }


def _parse_terraform_hcl(text: str) -> dict[str, Any]:
    resources = re.findall(r'resource\s+"([^"]+)"\s+"([^"]+)"', text)
    modules = re.findall(r'module\s+"([^"]+)"', text)
    nodes = [{"id": f"r{i+1}", "label": f"{t}.{n}"} for i, (t, n) in enumerate(resources[:150])]
    nodes += [{"id": f"m{i+1}", "label": f"module.{m}"} for i, m in enumerate(modules[:50])]
    return {
        "format": "terraform_hcl",
        "label": "Terraform HCL Infrastructure",
        "nodes": nodes,
        "edges": [],
        "hints": [f"Detected {len(resources)} Terraform resources and {len(modules)} modules."],
    }


def _parse_docker_compose(text: str) -> dict[str, Any]:
    svc_block = re.search(r"(?:^|\n)services:\s*\n((?:[ \t]+.+\n?|\n)*)", text)
    services: list[str] = []
    if svc_block:
        services = re.findall(r"^\s{2}([A-Za-z0-9_.-]+):\s*$", svc_block.group(1), re.MULTILINE)
    return {
        "format": "docker_compose",
        "label": "Docker Compose YAML",
        "nodes": [{"id": s, "label": s} for s in services[:100]],
        "edges": [],
        "hints": [f"Detected {len(services)} services: {', '.join(services[:12]) or 'none'}"],
    }


def _parse_kubernetes_yaml(text: str) -> dict[str, Any]:
    kinds = re.findall(r"^\s*kind:\s*([A-Za-z0-9]+)", text, re.MULTILINE)
    names = re.findall(r"^\s*name:\s*([A-Za-z0-9_.-]+)", text, re.MULTILINE)
    return {
        "format": "kubernetes_yaml",
        "label": "Kubernetes YAML Manifest",
        "nodes": [{"id": f"k{i+1}", "label": f"{k}: {names[i] if i < len(names) else ''}".strip(": ")} for i, k in enumerate(kinds[:100])],
        "edges": [],
        "hints": [f"Detected {len(kinds)} Kubernetes resources ({', '.join(sorted(set(kinds))[:8])})."],
    }


def analyze_text_input(text: str, filename: str = "") -> dict[str, Any]:
    """Auto-detect format of any text/code/JSON/XML diagram source and extract structural hints."""
    raw = (text or "").strip()
    if not raw:
        return {"format": "empty", "label": "Empty", "nodes": [], "edges": [], "hints": []}

    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    low = raw.lower()

    if ext in ("drawio", "xml") or "<mxfile" in low or "<mxgraphmodel" in low:
        if "<mxcell" in low or "<mxfile" in low or "<mxgraphmodel" in low:
            return _parse_drawio_xml(raw)

    if ext == "json" or raw.startswith(("{", "[")):
        res = _parse_json_structure(raw)
        if res["format"] != "invalid_json" or ext == "json":
            return res

    if ext in ("mmd", "mermaid") or re.match(r"^\s*(flowchart|graph|sequencediagram|classdiagram|statediagram|erdiagram|c4context|c4container|architecture-beta)", low):
        return _parse_mermaid(raw)

    if ext in ("puml", "plantuml") or "@startuml" in low:
        return _parse_plantuml(raw)

    if ext in ("dot", "gv") or re.match(r"^\s*(di)?graph\s+", low):
        return _parse_graphviz_dot(raw)

    if ext in ("tf", "hcl") or re.search(r'^\s*resource\s+"[^"]+"\s+"[^"]+"', raw, re.MULTILINE):
        return _parse_terraform_hcl(raw)

    if "apiVersion:" in raw and "kind:" in raw:
        return _parse_kubernetes_yaml(raw)

    if re.search(r"^\s*services:\s*$", raw, re.MULTILINE) and ("image:" in raw or "build:" in raw or "ports:" in raw):
        return _parse_docker_compose(raw)

    if ext == "svg" or (raw.startswith("<svg") and "</svg>" in low):
        texts = re.findall(r"<text[^>]*>([^<]+)</text>", raw, re.IGNORECASE)
        clean_t = [t.strip() for t in texts if t.strip()][:120]
        return {
            "format": "svg_vector",
            "label": "SVG Vector Diagram",
            "nodes": [{"id": f"t{i+1}", "label": t} for i, t in enumerate(clean_t)],
            "edges": [],
            "hints": [f"SVG contains {len(clean_t)} readable text labels."],
        }

    return {
        "format": "plain_text",
        "label": "Markdown / Architecture Description" if ext == "md" else "Text Architecture Input",
        "nodes": [],
        "edges": [],
        "hints": [f"{len(raw)} characters, {len(raw.splitlines())} lines ready for deep AI reading."],
    }


def extract_text_from_data_url(data_url: str) -> tuple[str, str]:
    """Decode text content when a user uploads a text/JSON/XML/SVG/YAML/code file as a data URL."""
    m = re.match(r"^data:([^;,]+);base64,(.+)$", data_url or "", re.DOTALL)
    if not m:
        return "", ""
    mime = m.group(1).strip().lower()
    raw = base64.b64decode(m.group(2))
    return raw.decode("utf-8", errors="replace"), mime


def build_preparse_context(parsed: dict[str, Any]) -> str:
    """Format compact ground-truth structural hints for Pass 1 prompt injection."""
    if not parsed or parsed.get("format") in ("empty", "plain_text"):
        return ""
    lines = [
        f"DETECTED SOURCE FORMAT: {parsed.get('label', parsed.get('format'))}",
    ]
    if parsed.get("hints"):
        lines.append("HINTS: " + " | ".join(parsed["hints"]))
    if parsed.get("nodes"):
        lines.append("PRE-EXTRACTED NODES (verify against full source):")
        lines.append(json.dumps(parsed["nodes"][:120], ensure_ascii=False))
    if parsed.get("edges"):
        lines.append("PRE-EXTRACTED EDGES (verify against full source):")
        lines.append(json.dumps(parsed["edges"][:200], ensure_ascii=False))
    return "\n".join(lines)


def normalize_pass1(p1: dict[str, Any]) -> dict[str, Any]:
    """Guarantee safe, well-typed Pass 1 schema so all 12 UI sections never break."""
    if not isinstance(p1, dict):
        p1 = {}
    p1.setdefault("diagram_title", "Untitled Architecture")
    p1.setdefault("diagram_type", "System Architecture")
    if not isinstance(p1.get("detected_providers_or_ecosystems"), list):
        p1["detected_providers_or_ecosystems"] = []
    if not isinstance(p1.get("legend_items"), list):
        p1["legend_items"] = []
    if not isinstance(p1.get("boundaries"), list):
        p1["boundaries"] = []
    if not isinstance(p1.get("annotations_and_notes"), list):
        p1["annotations_and_notes"] = []
    if not isinstance(p1.get("raw_terms_detected"), list):
        p1["raw_terms_detected"] = []
    if not isinstance(p1.get("uncertainties"), list):
        p1["uncertainties"] = []

    raw_nodes = p1.get("nodes") if isinstance(p1.get("nodes"), list) else []
    clean_nodes = []
    seen_ids: set[str] = set()
    for i, n in enumerate(raw_nodes, 1):
        if not isinstance(n, dict):
            continue
        nid = str(n.get("id") or f"n{i}").strip()
        if nid in seen_ids:
            nid = f"{nid}_{i}"
        seen_ids.add(nid)
        clean_nodes.append(
            {
                "id": nid,
                "label": str(n.get("label") or nid),
                "sublabel": str(n.get("sublabel") or ""),
                "category": str(n.get("category") or "service").lower(),
                "layer": str(n.get("layer") or "Application & Compute"),
                "technology_hint": str(n.get("technology_hint") or "Unspecified"),
                "boundary_id": n.get("boundary_id") or None,
                "icon_or_shape": str(n.get("icon_or_shape") or "box"),
                "confidence": str(n.get("confidence") or "medium").lower(),
                "notes": str(n.get("notes") or ""),
            }
        )
    p1["nodes"] = clean_nodes

    raw_edges = p1.get("edges") if isinstance(p1.get("edges"), list) else []
    clean_edges = []
    for i, e in enumerate(raw_edges, 1):
        if not isinstance(e, dict):
            continue
        src = str(e.get("source") or "").strip()
        tgt = str(e.get("target") or "").strip()
        if src not in seen_ids or tgt not in seen_ids:
            continue
        clean_edges.append(
            {
                "id": str(e.get("id") or f"e{i}"),
                "source": src,
                "target": tgt,
                "label": str(e.get("label") or ""),
                "protocol": str(e.get("protocol") or "Unspecified"),
                "direction": str(e.get("direction") or "one-way"),
                "style": str(e.get("style") or "solid"),
                "flow_kind": str(e.get("flow_kind") or "sync"),
                "confidence": str(e.get("confidence") or "medium"),
            }
        )
    p1["edges"] = clean_edges

    try:
        conf = int(float(p1.get("extraction_confidence", 75)))
    except (TypeError, ValueError):
        conf = 75
    p1["extraction_confidence"] = max(0, min(100, conf))
    return p1


def normalize_pass2(p2: dict[str, Any], p1: dict[str, Any]) -> dict[str, Any]:
    """Guarantee safe, well-typed Pass 2 schema for all analysis, glossary, report & improvement views."""
    if not isinstance(p2, dict):
        p2 = {}
    ov = p2.get("overview") if isinstance(p2.get("overview"), dict) else {}
    ov.setdefault("title", p1.get("diagram_title", "Architecture Report"))
    ov.setdefault("summary", "")
    ov.setdefault("architecture_style", p1.get("diagram_type", "System Architecture"))
    ov.setdefault("intended_use_case", "Unspecified")
    for k in ("primary_patterns", "key_strengths", "critical_gaps", "assumptions"):
        if not isinstance(ov.get(k), list):
            ov[k] = []
    pillars = ov.get("pillar_scores") if isinstance(ov.get("pillar_scores"), list) else []
    clean_pillars = []
    for p in pillars:
        if not isinstance(p, dict):
            continue
        try:
            sc = max(0, min(100, int(round(float(p.get("score", 50))))))
        except (TypeError, ValueError):
            sc = 50
        clean_pillars.append(
            {
                "pillar": str(p.get("pillar") or "Pillar"),
                "score": sc,
                "status": str(p.get("status") or ("Strong" if sc >= 80 else "Solid" if sc >= 65 else "Needs Attention" if sc >= 50 else "Critical Risk")),
                "rationale": str(p.get("rationale") or ""),
            }
        )
    ov["pillar_scores"] = clean_pillars
    try:
        ov_score = int(round(float(ov.get("overall_score"))))
    except (TypeError, ValueError):
        ov_score = int(round(sum(x["score"] for x in clean_pillars) / len(clean_pillars))) if clean_pillars else 60
    ov["overall_score"] = max(0, min(100, ov_score))
    ov.setdefault("maturity_level", "Developing" if ov_score < 75 else "Production-Ready")
    p2["overview"] = ov

    p2["component_details"] = p2.get("component_details") if isinstance(p2.get("component_details"), list) else []
    p2["flows"] = p2.get("flows") if isinstance(p2.get("flows"), list) else []
    for i, f in enumerate(p2["flows"], 1):
        if isinstance(f, dict):
            f.setdefault("id", f"f{i}")
            f.setdefault("steps", [])

    p2["glossary"] = p2.get("glossary") if isinstance(p2.get("glossary"), list) else []
    analysis = p2.get("analysis") if isinstance(p2.get("analysis"), dict) else {}
    for dim in ("security", "reliability", "scalability", "data_consistency", "performance", "observability", "cost"):
        d = analysis.get(dim) if isinstance(analysis.get(dim), dict) else {}
        d.setdefault("summary", "No findings recorded.")
        d["findings"] = d.get("findings") if isinstance(d.get("findings"), list) else []
        analysis[dim] = d
    p2["analysis"] = analysis

    qs = p2.get("questions_to_ask") if isinstance(p2.get("questions_to_ask"), list) else []
    clean_qs = []
    for i, q in enumerate(qs, 1):
        if not isinstance(q, dict):
            continue
        q.setdefault("id", f"q{i}")
        q.setdefault("category", "Trade-offs")
        q.setdefault("priority", "Medium")
        q.setdefault("why_it_matters", "")
        q.setdefault("what_good_looks_like", "")
        q.setdefault("related_ids", [])
        clean_qs.append(q)
    p2["questions_to_ask"] = clean_qs

    imp = p2.get("improvements") if isinstance(p2.get("improvements"), dict) else {}
    imp.setdefault("summary", "")
    imp.setdefault("quick_wins", [])
    imp.setdefault("medium_term", [])
    imp.setdefault("long_term", [])
    items = imp.get("items") if isinstance(imp.get("items"), list) else []
    for i, it in enumerate(items, 1):
        if isinstance(it, dict):
            it.setdefault("id", f"imp{i}")
            try:
                it["effort"] = max(1, min(5, int(round(float(it.get("effort", 3))))))
            except (TypeError, ValueError):
                it["effort"] = 3
            try:
                it["impact"] = max(1, min(5, int(round(float(it.get("impact", 4))))))
            except (TypeError, ValueError):
                it["impact"] = 4
            it.setdefault("expected_benefits", [])
            it.setdefault("implementation_steps", [])
    imp["items"] = items
    p2["improvements"] = imp
    p2.setdefault("current_diagram_mermaid", "")
    return p2

