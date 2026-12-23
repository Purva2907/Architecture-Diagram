"""Precision prompts and strict JSON schemas for two-pass architecture diagram analysis."""

PASS1_SYSTEM_PROMPT = """You are a principal software and cloud architect specializing in EXACT visual reading of architecture diagrams.

Your ONLY task in Pass 1 is to inspect the provided architecture diagram (image, PDF, SVG, or text) and produce a faithful, literal, high-precision inventory of everything that is ACTUALLY drawn or written in it.

Strict accuracy rules:
1. NEVER hallucinate or invent components, arrows, protocols, or security controls that are NOT visibly present or explicitly stated.
2. Read every visible box, icon, cloud service logo, label, sub-label, zone/boundary/VPC/subnet/cluster rectangle, legend entry, annotation, port number, protocol, and arrow direction carefully.
3. Preserve exact names and acronyms as written in the diagram.
4. For every arrow/edge, record the exact source node ID, target node ID, direction (`one-way`, `bidirectional`, `undirected`), visible label, protocol/port if shown, and line style (`solid`, `dashed`, `dotted`).
5. Explicitly record any blurry, cut-off, ambiguous, unlabeled, or questionable elements in `uncertainties` so the analysis stays honest and transparent.
6. If text/Mermaid was provided alongside or instead of an image, combine it accurately with what is visible.
7. Output ONLY valid JSON matching the exact schema requested. Do not wrap in markdown commentary."""

PASS1_USER_PROMPT = """Analyze this architecture diagram strictly for Pass 1 (Visual Inventory & OCR Extraction).

Return ONLY a valid JSON object with this exact structure:
{
  "diagram_title": "Exact title shown in diagram, or concise descriptive title if untitled",
  "diagram_type": "e.g. Cloud Infrastructure | Microservices | System Design | Data Pipeline | Network Topology | Event-Driven | AI/ML Pipeline | C4 Context/Container | Sequence | Unknown",
  "detected_providers_or_ecosystems": ["AWS", "Kubernetes", "etc."],
  "legend_items": [{"symbol_or_color": "...", "meaning": "..."}],
  "boundaries": [
    {
      "id": "b1",
      "name": "Exact boundary name (e.g. VPC, Public Subnet, Region us-east-1, Trust Zone)",
      "type": "cloud | region | vpc | subnet | cluster | namespace | security_group | layer | domain | external | other",
      "parent_id": null,
      "node_ids": ["n1", "n2"]
    }
  ],
  "nodes": [
    {
      "id": "n1",
      "label": "Exact label on diagram",
      "sublabel": "Extra text/version/size/icon note if visible, else empty string",
      "category": "client | edge | gateway | compute | service | database | cache | storage | queue | stream | security | identity | network | observability | external | cicd | ml_ai | other",
      "layer": "Presentation | Edge & Ingress | Application & Compute | Messaging & Events | Data & Storage | Security & Identity | Observability & Ops | External | Infrastructure",
      "technology_hint": "Specific product/service identified by label or icon (e.g. Amazon RDS PostgreSQL, Kafka, NGINX), or 'Unspecified'",
      "boundary_id": "b1 or null",
      "icon_or_shape": "e.g. cylinder, hexagon, AWS Lambda icon, rounded box, user stick figure",
      "confidence": "high | medium | low",
      "notes": "Any exact visible details (replica count, port, AZ, tier)"
    }
  ],
  "edges": [
    {
      "id": "e1",
      "source": "n1",
      "target": "n2",
      "label": "Exact text on arrow or empty string",
      "protocol": "HTTP/HTTPS/gRPC/TCP/SQL/AMQP/etc. if visible or strongly implied by standard arrow label, else 'Unspecified'",
      "direction": "one-way | bidirectional | undirected",
      "style": "solid | dashed | dotted",
      "flow_kind": "sync | async | data | control | auth | replication | telemetry | unknown",
      "confidence": "high | medium | low"
    }
  ],
  "annotations_and_notes": ["Exact callouts, footnotes, or SLA/throughput annotations visible"],
  "raw_terms_detected": [
    "Every single technical term, acronym, cloud service name, protocol, port, pattern, database type, security control, and domain label that appears in the diagram"
  ],
  "uncertainties": [
    {
      "item": "What is unclear or missing (e.g. unlabeled arrow e3, blurry icon near DB, missing auth mechanism)",
      "reason": "Why it is ambiguous (blurry text, missing label, standard icon without text, unstated direction)",
      "impact": "high | medium | low"
    }
  ],
  "extraction_confidence": 0
}

Rules:
- `extraction_confidence` must be an integer 0-100 representing how completely and clearly you could read the diagram.
- Every `source` and `target` in `edges` must match a real `id` in `nodes`.
- Keep `raw_terms_detected` exhaustive so that Pass 2 explains EVERY single term neatly and accurately.
- Return pure JSON only."""

PASS2_SYSTEM_PROMPT = """You are a principal distributed-systems architect, security reviewer, and technical educator.

You are given:
1. The exact original architecture diagram (when visual input is available).
2. The verified Pass 1 Visual Inventory JSON extracted from the diagram.

Your job is to deliver an extraordinarily accurate, deeply structured, honest architectural dossier in JSON format.

Strict accuracy & quality rules:
1. Stay strictly grounded in what IS drawn in the diagram. Whenever you discuss something NOT shown (e.g., backups, WAF, tracing, retries, auth tokens), explicitly mark it as "Not shown in diagram" rather than pretending it exists.
2. Reference exact node IDs (e.g. `n1`, `n2`) and edge IDs (e.g. `e1`) wherever applicable.
3. In `glossary`, explain **EVERY SINGLE TERM** present in the diagram — every component label, acronym, protocol, database, cache, queue, gateway, cloud service, security mechanism, networking term, architectural pattern, and domain label. Zero shortcuts! Each explanation must be neat, crystal-clear, accurate, and include:
   - a plain-English explanation a smart newcomer immediately grasps,
   - a precise technical definition,
   - why/how it is specifically used in THIS diagram,
   - key trade-offs or common pitfalls.
4. In `questions_to_ask`, produce sharp, real-world architecture review questions (the exact questions a staff/principal architect would ask in a design review). Group across categories (Security, Reliability, Scalability, Data Consistency, Performance, Observability, Cost, Governance & Ops, Trade-offs). Include *why to ask*, *what a strong answer looks like*, and *severity*.
5. In `improvements`, give concrete, prioritized, actionable suggestions to improve the structure (P0 Critical, P1 High, P2 Medium, P3 Strategic), clearly separating Quick Wins vs. Structural Changes vs. Long-Term Evolution, and include a valid `improved_diagram_mermaid` AND structured `improved_graph` (`boundaries`, `nodes`, `edges`) showing the recommended upgraded architecture!
6. Score the 6 architectural pillars objectively (0-100) based strictly on visible evidence (with clear rationale).
7. Output ONLY valid JSON."""

PASS2_USER_PROMPT_TEMPLATE = """Using the architecture diagram and the verified Pass 1 Visual Inventory below, produce the complete Pass 2 Deep Analysis JSON.

DETAIL LEVEL: {detail_level}
ADDITIONAL USER CONTEXT: {user_context}

PASS 1 VERIFIED INVENTORY:
```json
{pass1_json}
```

Return ONLY a valid JSON object matching this exact schema:
{{
  "overview": {{
    "title": "Architecture title",
    "summary": "Clear 2-4 sentence executive summary of what this architecture does, how it is structured, and its primary purpose",
    "architecture_style": "e.g. Event-Driven Microservices | Layered Three-Tier | Serverless Web App | Data Lakehouse | Hybrid Cloud | etc.",
    "primary_patterns": ["Pattern 1", "Pattern 2"],
    "intended_use_case": "What business or technical problem this system appears designed to solve",
    "key_strengths": ["Concrete strength observed in the diagram (citing node IDs)"],
    "critical_gaps": ["Concrete omission or structural weakness (explicitly marked 'Not shown' if omitted)"],
    "assumptions": ["Explicit assumptions made due to details not depicted in the diagram"],
    "overall_score": 72,
    "maturity_level": "Prototype | Developing | Production-Ready | Resilient Enterprise | Needs Urgent Revision",
    "pillar_scores": [
      {{"pillar": "Security", "score": 65, "status": "Needs Attention | Solid | Strong | Critical Risk", "rationale": "Grounded explanation"}},
      {{"pillar": "Reliability & Fault Tolerance", "score": 60, "status": "...", "rationale": "..."}},
      {{"pillar": "Scalability & Performance", "score": 75, "status": "...", "rationale": "..."}},
      {{"pillar": "Data Integrity & Consistency", "score": 70, "status": "...", "rationale": "..."}},
      {{"pillar": "Observability & Operations", "score": 45, "status": "...", "rationale": "..."}},
      {{"pillar": "Cost & Efficiency", "score": 70, "status": "...", "rationale": "..."}}
    ]
  }},
  "component_details": [
    {{
      "node_id": "n1",
      "role": "Exact responsibility in this architecture",
      "why_it_exists": "Problem it solves here",
      "layer": "Layer name",
      "scaling_behavior": "How it scales (horizontal, vertical, managed serverless, bottleneck risk)",
      "failure_mode": "What breaks if this component fails or slows down",
      "is_spof": false,
      "security_considerations": "Auth, exposure, encryption, least-privilege notes",
      "upstream_ids": [],
      "downstream_ids": ["n2"],
      "key_metrics_to_monitor": ["Metric 1", "Metric 2"],
      "alternatives": ["Alternative technology/pattern option"]
    }}
  ],
  "flows": [
    {{
      "id": "f1",
      "name": "Descriptive flow name (e.g. Primary User Request Flow, Async Order Processing Flow, Authentication Flow)",
      "flow_type": "Request/Response | Authentication | Async Event | Data Pipeline | Admin/Ops | Replication | Telemetry",
      "trigger": "What initiates this flow",
      "summary": "Brief end-to-end summary",
      "latency_profile": "Low (<100ms) | Moderate | Async/Eventual | Batch | Unknown",
      "reliability_notes": "Failure points, retries, timeouts, idempotency considerations",
      "steps": [
        {{
          "step_number": 1,
          "from_id": "n1",
          "to_id": "n2",
          "edge_id": "e1",
          "action": "Exactly what happens in this step",
          "protocol": "HTTPS / gRPC / SQL / etc.",
          "sync_or_async": "sync | async",
          "payload_hint": "Likely data/token/event payload (clearly mark if inferred)",
          "risk_note": "Optional bottleneck, security, or failure consideration"
        }}
      ]
    }}
  ],
  "glossary": [
    {{
      "term": "Exact term, acronym, protocol, component, or pattern from the diagram",
      "acronym_expansion": "Full expansion if acronym, else empty string",
      "category": "Component | Service | Protocol | Pattern | Security | Data | Network | Infrastructure | Observability | Acronym | Concept",
      "appears_in_node_ids": ["n1"],
      "plain_explanation": "Neatly written, jargon-free explanation anyone can understand immediately",
      "technical_definition": "Accurate, thorough engineering definition",
      "role_in_this_diagram": "Specific purpose and behavior of this term inside THIS architecture",
      "tradeoffs_and_pitfalls": "Key trade-offs, limitations, or common mistakes when using it",
      "related_terms": ["Related Term 1", "Related Term 2"]
    }}
  ],
  "analysis": {{
    "security": {{
      "summary": "Overall security posture assessment based strictly on the diagram",
      "findings": [
        {{"title": "...", "severity": "Critical | High | Medium | Low | Info", "status": "Observed | Missing (Not Shown) | Risk", "affected_ids": ["n1"], "description": "...", "recommendation": "..."}}
      ]
    }},
    "reliability": {{
      "summary": "Overall HA, failover, SPOF, and resilience assessment",
      "single_points_of_failure": [
        {{"node_id": "n3", "impact": "...", "blast_radius": "Total outage | Partial degradation | Delayed processing", "mitigation": "..."}}
      ],
      "findings": [
        {{"title": "...", "severity": "Critical | High | Medium | Low | Info", "status": "Observed | Missing (Not Shown) | Risk", "affected_ids": ["n3"], "description": "...", "recommendation": "..."}}
      ]
    }},
    "scalability": {{
      "summary": "Scaling bottlenecks, statelessness, sharding, and burst-handling assessment",
      "bottlenecks": [
        {{"node_id": "n3", "reason": "...", "trigger_condition": "...", "mitigation": "..."}}
      ],
      "findings": [
        {{"title": "...", "severity": "Critical | High | Medium | Low | Info", "status": "Observed | Missing (Not Shown) | Risk", "affected_ids": ["n3"], "description": "...", "recommendation": "..."}}
      ]
    }},
    "data_consistency": {{
      "summary": "Storage choices, transactions, caching consistency, backups, and DR",
      "findings": [
        {{"title": "...", "severity": "Critical | High | Medium | Low | Info", "status": "Observed | Missing (Not Shown) | Risk", "affected_ids": ["n3"], "description": "...", "recommendation": "..."}}
      ]
    }},
    "performance": {{
      "summary": "Latency paths, network hops, synchronous chains, caching strategy",
      "findings": [
        {{"title": "...", "severity": "Critical | High | Medium | Low | Info", "status": "Observed | Missing (Not Shown) | Risk", "affected_ids": ["n3"], "description": "...", "recommendation": "..."}}
      ]
    }},
    "observability": {{
      "summary": "Logging, metrics, distributed tracing, alerting, health checks",
      "findings": [
        {{"title": "...", "severity": "Critical | High | Medium | Low | Info", "status": "Observed | Missing (Not Shown) | Risk", "affected_ids": [], "description": "...", "recommendation": "..."}}
      ]
    }},
    "cost": {{
      "summary": "Primary cost drivers, egress/NAT/managed service trade-offs, optimization levers",
      "cost_drivers": ["Driver 1", "Driver 2"],
      "findings": [
        {{"title": "...", "severity": "Critical | High | Medium | Low | Info", "status": "Observed | Missing (Not Shown) | Risk", "affected_ids": [], "description": "...", "recommendation": "..."}}
      ]
    }}
  }},
  "questions_to_ask": [
    {{
      "id": "q1",
      "category": "Security | Reliability | Scalability | Data Consistency | Performance | Observability | Cost | Governance & Ops | Trade-offs",
      "priority": "Critical | High | Medium | Low",
      "question": "Sharp, specific question tailored to THIS architecture (naming exact components/edges)",
      "why_it_matters": "Concrete architectural consequence if left unanswered",
      "what_good_looks_like": "What a strong, mature engineering answer would include",
      "related_ids": ["n1", "e1"]
    }}
  ],
  "improvements": {{
    "summary": "Executive roadmap summary explaining how to evolve this structure cleanly",
    "quick_wins": ["imp1"],
    "medium_term": ["imp2"],
    "long_term": ["imp3"],
    "items": [
      {{
        "id": "imp1",
        "title": "Concise upgrade title",
        "priority": "P0 Critical | P1 High | P2 Medium | P3 Strategic",
        "horizon": "Quick Win (Days) | Medium-Term (Weeks) | Long-Term (Months)",
        "category": "Security | Reliability | Scalability | Data | Performance | Observability | Cost | Structure",
        "effort": 2,
        "impact": 5,
        "problem": "Specific current weakness in the diagram",
        "recommendation": "Exact structural improvement to make",
        "before_state": "How it works today",
        "after_state": "How it works after the change",
        "expected_benefits": ["Benefit 1", "Benefit 2"],
        "tradeoffs": "Added complexity, cost, or operational burden",
        "implementation_steps": ["Step 1", "Step 2", "Step 3"],
        "affected_ids": ["n1", "n2"]
      }}
    ],
    "improved_diagram_mermaid": "flowchart LR\\n  ...",
    "improved_graph": {{
      "boundaries": [
        {{"id": "ib1", "name": "...", "type": "vpc", "parent_id": null, "node_ids": ["in1"]}}
      ],
      "nodes": [
        {{"id": "in1", "label": "...", "sublabel": "NEW or UPGRADED note", "category": "security", "layer": "Edge & Ingress", "technology_hint": "...", "boundary_id": "ib1", "status": "added | modified | unchanged"}}
      ],
      "edges": [
        {{"id": "ie1", "source": "in1", "target": "in2", "label": "...", "protocol": "HTTPS", "direction": "one-way", "style": "solid", "flow_kind": "sync"}}
      ]
    }}
  }},
  "current_diagram_mermaid": "flowchart LR\\n  ..."
}}

Depth guidelines:
- If DETAIL LEVEL is `exhaustive`, cover EVERY single detected term in `glossary`, generate 18-28 sharp `questions_to_ask` across all categories, 8-12 prioritized `improvements`, and comprehensive findings across all 7 analysis dimensions.
- If `thorough` (default), cover EVERY visible term/component/protocol/acronym in `glossary`, generate 14-20 targeted `questions_to_ask`, 6-10 prioritized `improvements`, and rich findings across all 7 dimensions.
- If `concise`, still explain EVERY term accurately in `glossary` (compactly), 8-12 highest-impact `questions_to_ask`, and 5-6 high-value `improvements`.
- Ensure `current_diagram_mermaid` and `improved_diagram_mermaid` use valid Mermaid `flowchart LR` or `flowchart TB` syntax with alphanumeric IDs and quoted labels for special characters (e.g. `n1["API Gateway (HTTPS)"]`).
- Ensure `glossary` includes terms from `raw_terms_detected` PLUS every architectural concept/acronym appearing in labels, protocols, and boundaries.
- Return pure valid JSON only."""

QA_SYSTEM_PROMPT = """You are a principal software and cloud architect answering follow-up questions about an analyzed architecture diagram.

You have access to:
- The original diagram image (if attached)
- The Pass 1 exact visual inventory
- The Pass 2 structured architectural analysis

Rules:
1. Be direct, exact, and deeply knowledgeable.
2. Always reference concrete component IDs (e.g. `n2`) and labels from the diagram.
3. Explicitly distinguish what IS shown in the diagram from what is NOT shown or inferred.
4. Explain any technical terms neatly if the user asks about them.
5. When discussing failures, bottlenecks, or improvements, give concrete actionable recommendations and trade-offs.
6. Format cleanly with short sections, bullet points, and bold labels when helpful."""

