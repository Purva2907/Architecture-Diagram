"""Clearly labeled pre-computed sample walkthrough so users can explore every section immediately."""

from __future__ import annotations

import base64

SAMPLE_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 560" width="1120" height="560" font-family="Segoe UI, Arial, sans-serif">
  <defs>
    <marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#475569"/>
    </marker>
    <marker id="arrAsync" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 0 L 10 5 L 0 10 z" fill="#7c3aed"/>
    </marker>
  </defs>
  <rect width="1120" height="560" fill="#f8fafc"/>
  <text x="28" y="34" font-size="18" font-weight="700" fill="#0f172a">E-Commerce Order Platform (Sample Architecture Diagram)</text>
  <text x="28" y="54" font-size="12" fill="#64748b">Client -&gt; Edge -&gt; VPC (Microservices, Redis, PostgreSQL, RabbitMQ, Worker) -&gt; External Payment</text>

  <!-- Cloud VPC boundary -->
  <rect x="330" y="82" width="590" height="445" rx="14" fill="#eff6ff" stroke="#3b82f6" stroke-width="2" stroke-dasharray="8 5"/>
  <text x="348" y="106" font-size="12" font-weight="700" fill="#1d4ed8">AWS VPC (Single Region: us-east-1)</text>

  <!-- Private subnet boundary -->
  <rect x="520" y="122" width="380" height="385" rx="10" fill="#ffffff" stroke="#94a3b8" stroke-width="1.5" stroke-dasharray="5 4"/>
  <text x="536" y="143" font-size="11" font-weight="700" fill="#475569">Private Subnet</text>

  <!-- Nodes -->
  <rect x="28" y="210" width="120" height="72" rx="10" fill="#ffffff" stroke="#0f172a" stroke-width="1.8"/>
  <text x="88" y="242" text-anchor="middle" font-size="13" font-weight="700" fill="#0f172a">Web / Mobile</text>
  <text x="88" y="261" text-anchor="middle" font-size="11" fill="#475569">SPA &amp; iOS/Android</text>

  <rect x="190" y="210" width="110" height="72" rx="10" fill="#fef3c7" stroke="#d97706" stroke-width="1.8"/>
  <text x="245" y="242" text-anchor="middle" font-size="13" font-weight="700" fill="#92400e">CloudFront</text>
  <text x="245" y="261" text-anchor="middle" font-size="11" fill="#92400e">CDN + TLS</text>

  <rect x="360" y="210" width="130" height="72" rx="10" fill="#dbeafe" stroke="#2563eb" stroke-width="1.8"/>
  <text x="425" y="242" text-anchor="middle" font-size="13" font-weight="700" fill="#1e40af">API Gateway</text>
  <text x="425" y="261" text-anchor="middle" font-size="11" fill="#1e40af">REST + JWT Auth</text>

  <rect x="360" y="340" width="130" height="66" rx="10" fill="#fce7f3" stroke="#db2777" stroke-width="1.8"/>
  <text x="425" y="370" text-anchor="middle" font-size="13" font-weight="700" fill="#9d174d">Auth Service</text>
  <text x="425" y="388" text-anchor="middle" font-size="11" fill="#9d174d">OAuth2 / OIDC</text>

  <rect x="545" y="170" width="140" height="70" rx="10" fill="#e0e7ff" stroke="#4f46e5" stroke-width="1.8"/>
  <text x="615" y="201" text-anchor="middle" font-size="13" font-weight="700" fill="#312e81">Order Service</text>
  <text x="615" y="219" text-anchor="middle" font-size="11" fill="#312e81">Node.js (x3 Pods)</text>

  <rect x="545" y="280" width="140" height="70" rx="10" fill="#e0e7ff" stroke="#4f46e5" stroke-width="1.8"/>
  <text x="615" y="311" text-anchor="middle" font-size="13" font-weight="700" fill="#312e81">Catalog Service</text>
  <text x="615" y="329" text-anchor="middle" font-size="11" fill="#312e81">Go REST API</text>

  <rect x="545" y="405" width="140" height="70" rx="10" fill="#f3e8ff" stroke="#7c3aed" stroke-width="1.8"/>
  <text x="615" y="436" text-anchor="middle" font-size="13" font-weight="700" fill="#5b21b6">RabbitMQ</text>
  <text x="615" y="454" text-anchor="middle" font-size="11" fill="#5b21b6">Single Broker</text>

  <rect x="740" y="170" width="140" height="70" rx="10" fill="#dcfce7" stroke="#16a34a" stroke-width="1.8"/>
  <text x="810" y="201" text-anchor="middle" font-size="13" font-weight="700" fill="#166534">PostgreSQL</text>
  <text x="810" y="219" text-anchor="middle" font-size="11" fill="#166534">Primary RDS (Single-AZ)</text>

  <rect x="740" y="280" width="140" height="70" rx="10" fill="#fee2e2" stroke="#dc2626" stroke-width="1.8"/>
  <text x="810" y="311" text-anchor="middle" font-size="13" font-weight="700" fill="#991b1b">Redis Cache</text>
  <text x="810" y="329" text-anchor="middle" font-size="11" fill="#991b1b">Session &amp; Catalog</text>

  <rect x="740" y="405" width="140" height="70" rx="10" fill="#e0f2fe" stroke="#0284c7" stroke-width="1.8"/>
  <text x="810" y="436" text-anchor="middle" font-size="13" font-weight="700" fill="#075985">Fulfillment Worker</text>
  <text x="810" y="454" text-anchor="middle" font-size="11" fill="#075985">Email + Inventory</text>

  <rect x="960" y="170" width="132" height="70" rx="10" fill="#f1f5f9" stroke="#334155" stroke-width="1.8"/>
  <text x="1026" y="201" text-anchor="middle" font-size="13" font-weight="700" fill="#0f172a">Stripe API</text>
  <text x="1026" y="219" text-anchor="middle" font-size="11" fill="#475569">External Payments</text>

  <rect x="960" y="405" width="132" height="70" rx="10" fill="#f1f5f9" stroke="#334155" stroke-width="1.8"/>
  <text x="1026" y="436" text-anchor="middle" font-size="13" font-weight="700" fill="#0f172a">SES / SMTP</text>
  <text x="1026" y="454" text-anchor="middle" font-size="11" fill="#475569">Email Provider</text>

  <!-- Edges -->
  <line x1="148" y1="246" x2="188" y2="246" stroke="#475569" stroke-width="1.8" marker-end="url(#arr)"/>
  <text x="168" y="238" text-anchor="middle" font-size="10" fill="#334155">HTTPS</text>

  <line x1="300" y1="246" x2="358" y2="246" stroke="#475569" stroke-width="1.8" marker-end="url(#arr)"/>
  <text x="329" y="238" text-anchor="middle" font-size="10" fill="#334155">HTTPS</text>

  <line x1="425" y1="282" x2="425" y2="338" stroke="#475569" stroke-width="1.6" marker-end="url(#arr)"/>
  <text x="456" y="314" font-size="10" fill="#334155">Verify JWT</text>

  <line x1="490" y1="228" x2="543" y2="208" stroke="#475569" stroke-width="1.8" marker-end="url(#arr)"/>
  <text x="515" y="206" text-anchor="middle" font-size="10" fill="#334155">REST</text>

  <line x1="490" y1="264" x2="543" y2="305" stroke="#475569" stroke-width="1.8" marker-end="url(#arr)"/>
  <text x="515" y="297" text-anchor="middle" font-size="10" fill="#334155">REST</text>

  <line x1="685" y1="205" x2="738" y2="205" stroke="#475569" stroke-width="1.8" marker-end="url(#arr)"/>
  <text x="712" y="198" text-anchor="middle" font-size="10" fill="#334155">SQL</text>

  <line x1="685" y1="315" x2="738" y2="315" stroke="#475569" stroke-width="1.8" marker-end="url(#arr)"/>
  <text x="712" y="308" text-anchor="middle" font-size="10" fill="#334155">RESP</text>

  <line x1="685" y1="295" x2="740" y2="225" stroke="#475569" stroke-width="1.4" stroke-dasharray="4 3" marker-end="url(#arr)"/>
  <text x="720" y="264" text-anchor="middle" font-size="9" fill="#475569">Miss</text>

  <line x1="615" y1="240" x2="615" y2="403" stroke="#7c3aed" stroke-width="1.8" stroke-dasharray="6 4" marker-end="url(#arrAsync)"/>
  <text x="577" y="384" font-size="10" fill="#6d28d9">AMQP Event</text>

  <line x1="685" y1="440" x2="738" y2="440" stroke="#7c3aed" stroke-width="1.8" stroke-dasharray="6 4" marker-end="url(#arrAsync)"/>
  <text x="712" y="432" text-anchor="middle" font-size="10" fill="#6d28d9">Consume</text>

  <path d="M 615 170 L 615 148 L 1026 148 L 1026 168" fill="none" stroke="#475569" stroke-width="1.6" marker-end="url(#arr)"/>
  <text x="820" y="142" text-anchor="middle" font-size="10" fill="#334155">HTTPS Charge API (No circuit breaker shown)</text>

  <line x1="880" y1="440" x2="958" y2="440" stroke="#475569" stroke-width="1.6" marker-end="url(#arr)"/>
  <text x="919" y="432" text-anchor="middle" font-size="10" fill="#334155">SMTP</text>
</svg>"""


def get_sample_record() -> dict:
    image_b64 = base64.b64encode(SAMPLE_SVG.encode("utf-8")).decode("ascii")
    return {
        "id": "sample-ecommerce-v1",
        "title": "E-Commerce Order Platform (Sample Demo)",
        "is_sample": True,
        "provider": "sample",
        "model": "precomputed-demo",
        "detail_level": "thorough",
        "created_at": "2026-12-23T00:00:00Z",
        "image_data_url": f"data:image/svg+xml;base64,{image_b64}",
        "mime_type": "image/svg+xml",
        "user_context": "Built-in sample walkthrough illustrating every ArchLens section before connecting your real Vision AI model.",
        "pass1": {
            "diagram_title": "E-Commerce Order Platform",
            "diagram_type": "Event-Driven Microservices (Cloud Infrastructure)",
            "detected_providers_or_ecosystems": ["AWS", "Stripe", "RabbitMQ", "PostgreSQL", "Redis", "Node.js", "Go"],
            "legend_items": [
                {"symbol_or_color": "Solid grey arrow", "meaning": "Synchronous request/response call"},
                {"symbol_or_color": "Dashed purple arrow", "meaning": "Asynchronous message/event flow"},
                {"symbol_or_color": "Dashed blue rectangle", "meaning": "AWS VPC network boundary"},
            ],
            "boundaries": [
                {"id": "b1", "name": "AWS VPC (Single Region: us-east-1)", "type": "vpc", "parent_id": None, "node_ids": ["n3", "n4", "n5", "n6", "n7", "n8", "n9", "n10"]},
                {"id": "b2", "name": "Private Subnet", "type": "subnet", "parent_id": "b1", "node_ids": ["n5", "n6", "n7", "n8", "n9", "n10"]},
            ],
            "nodes": [
                {"id": "n1", "label": "Web / Mobile", "sublabel": "SPA & iOS/Android", "category": "client", "layer": "Presentation", "technology_hint": "React/Mobile Clients", "boundary_id": None, "icon_or_shape": "rounded box", "confidence": "high", "notes": ""},
                {"id": "n2", "label": "CloudFront", "sublabel": "CDN + TLS", "category": "edge", "layer": "Edge & Ingress", "technology_hint": "AWS CloudFront", "boundary_id": None, "icon_or_shape": "rounded box", "confidence": "high", "notes": "TLS termination at edge"},
                {"id": "n3", "label": "API Gateway", "sublabel": "REST + JWT Auth", "category": "gateway", "layer": "Edge & Ingress", "technology_hint": "REST API Gateway", "boundary_id": "b1", "icon_or_shape": "rounded box", "confidence": "high", "notes": "Single entry into VPC"},
                {"id": "n4", "label": "Auth Service", "sublabel": "OAuth2 / OIDC", "category": "identity", "layer": "Security & Identity", "technology_hint": "OAuth2/OIDC Identity Provider", "boundary_id": "b1", "icon_or_shape": "rounded box", "confidence": "high", "notes": "Verifies JWT tokens"},
                {"id": "n5", "label": "Order Service", "sublabel": "Node.js (x3 Pods)", "category": "service", "layer": "Application & Compute", "technology_hint": "Node.js Microservice", "boundary_id": "b2", "icon_or_shape": "rounded box", "confidence": "high", "notes": "3 replicas drawn"},
                {"id": "n6", "label": "Catalog Service", "sublabel": "Go REST API", "category": "service", "layer": "Application & Compute", "technology_hint": "Go Microservice", "boundary_id": "b2", "icon_or_shape": "rounded box", "confidence": "high", "notes": ""},
                {"id": "n7", "label": "RabbitMQ", "sublabel": "Single Broker", "category": "queue", "layer": "Messaging & Events", "technology_hint": "RabbitMQ (AMQP)", "boundary_id": "b2", "icon_or_shape": "rounded box", "confidence": "high", "notes": "Explicitly marked Single Broker"},
                {"id": "n8", "label": "PostgreSQL", "sublabel": "Primary RDS (Single-AZ)", "category": "database", "layer": "Data & Storage", "technology_hint": "Amazon RDS PostgreSQL", "boundary_id": "b2", "icon_or_shape": "rounded box", "confidence": "high", "notes": "Explicitly Single-AZ"},
                {"id": "n9", "label": "Redis Cache", "sublabel": "Session & Catalog", "category": "cache", "layer": "Data & Storage", "technology_hint": "Redis", "boundary_id": "b2", "icon_or_shape": "rounded box", "confidence": "high", "notes": ""},
                {"id": "n10", "label": "Fulfillment Worker", "sublabel": "Email + Inventory", "category": "compute", "layer": "Application & Compute", "technology_hint": "Async Worker", "boundary_id": "b2", "icon_or_shape": "rounded box", "confidence": "high", "notes": ""},
                {"id": "n11", "label": "Stripe API", "sublabel": "External Payments", "category": "external", "layer": "External", "technology_hint": "Stripe", "boundary_id": None, "icon_or_shape": "rounded box", "confidence": "high", "notes": ""},
                {"id": "n12", "label": "SES / SMTP", "sublabel": "Email Provider", "category": "external", "layer": "External", "technology_hint": "Amazon SES", "boundary_id": None, "icon_or_shape": "rounded box", "confidence": "high", "notes": ""},
            ],
            "edges": [
                {"id": "e1", "source": "n1", "target": "n2", "label": "HTTPS", "protocol": "HTTPS", "direction": "one-way", "style": "solid", "flow_kind": "sync", "confidence": "high"},
                {"id": "e2", "source": "n2", "target": "n3", "label": "HTTPS", "protocol": "HTTPS", "direction": "one-way", "style": "solid", "flow_kind": "sync", "confidence": "high"},
                {"id": "e3", "source": "n3", "target": "n4", "label": "Verify JWT", "protocol": "HTTPS", "direction": "one-way", "style": "solid", "flow_kind": "auth", "confidence": "high"},
                {"id": "e4", "source": "n3", "target": "n5", "label": "REST", "protocol": "HTTP/REST", "direction": "one-way", "style": "solid", "flow_kind": "sync", "confidence": "high"},
                {"id": "e5", "source": "n3", "target": "n6", "label": "REST", "protocol": "HTTP/REST", "direction": "one-way", "style": "solid", "flow_kind": "sync", "confidence": "high"},
                {"id": "e6", "source": "n5", "target": "n8", "label": "SQL", "protocol": "SQL/TCP", "direction": "one-way", "style": "solid", "flow_kind": "data", "confidence": "high"},
                {"id": "e7", "source": "n6", "target": "n9", "label": "RESP", "protocol": "RESP", "direction": "one-way", "style": "solid", "flow_kind": "data", "confidence": "high"},
                {"id": "e8", "source": "n6", "target": "n8", "label": "Miss", "protocol": "SQL/TCP", "direction": "one-way", "style": "dashed", "flow_kind": "data", "confidence": "high"},
                {"id": "e9", "source": "n5", "target": "n7", "label": "AMQP Event", "protocol": "AMQP", "direction": "one-way", "style": "dashed", "flow_kind": "async", "confidence": "high"},
                {"id": "e10", "source": "n7", "target": "n10", "label": "Consume", "protocol": "AMQP", "direction": "one-way", "style": "dashed", "flow_kind": "async", "confidence": "high"},
                {"id": "e11", "source": "n5", "target": "n11", "label": "HTTPS Charge API", "protocol": "HTTPS", "direction": "one-way", "style": "solid", "flow_kind": "sync", "confidence": "high"},
                {"id": "e12", "source": "n10", "target": "n12", "label": "SMTP", "protocol": "SMTP", "direction": "one-way", "style": "solid", "flow_kind": "sync", "confidence": "high"},
            ],
            "annotations_and_notes": ["No circuit breaker shown between Order Service and Stripe API", "Single-AZ RDS PostgreSQL", "Single RabbitMQ Broker"],
            "raw_terms_detected": ["SPA", "CDN", "TLS", "VPC", "Private Subnet", "API Gateway", "REST", "JWT", "OAuth2", "OIDC", "Microservices", "RabbitMQ", "AMQP", "PostgreSQL", "RDS", "Single-AZ", "Redis", "RESP", "Cache-Aside", "Fulfillment Worker", "SMTP", "SES", "Circuit Breaker"],
            "uncertainties": [
                {"item": "Database backup & failover", "reason": "No read replicas, snapshots, or standby AZ are drawn.", "impact": "high"},
                {"item": "WAF & rate limiting", "reason": "CloudFront and API Gateway are shown, but WAF rules and throttling limits are not labeled.", "impact": "medium"},
                {"item": "Outbox / dual-write safety", "reason": "Order Service writes to both PostgreSQL (e6) and RabbitMQ (e9) with no transactional outbox shown.", "impact": "high"},
                {"item": "Webhook return path from Stripe", "reason": "Only outbound HTTPS Charge API (e11) is drawn; payment confirmation webhooks are omitted.", "impact": "medium"},
            ],
            "extraction_confidence": 96,
        },
        "pass2": {
            "overview": {
                "title": "E-Commerce Order Platform",
                "summary": "A cloud-hosted, hybrid synchronous/asynchronous microservices architecture deployed inside a single AWS region (`us-east-1`). Clients enter through CloudFront (`n2`) and an API Gateway (`n3`) backed by an Auth Service (`n4`), routing traffic to Order (`n5`) and Catalog (`n6`) services. Catalog reads use a Redis cache-aside pattern (`n9`) over PostgreSQL (`n8`), while order fulfillment is decoupled via RabbitMQ (`n7`) and a Fulfillment Worker (`n10`).",
                "architecture_style": "Event-Driven Microservices (Single-Region AWS)",
                "primary_patterns": ["API Gateway", "Cache-Aside", "Async Worker Queue", "Edge TLS Termination", "Shared Database"],
                "intended_use_case": "Online retail storefront handling catalog browsing, user authentication, synchronous payment charging, and asynchronous order fulfillment notifications.",
                "key_strengths": [
                    "Clear network separation placing compute, messaging, and data stores inside a Private Subnet (`b2`).",
                    "Asynchronous decoupling between Order Service (`n5`) and Fulfillment Worker (`n10`) via RabbitMQ (`n7`) keeps checkout latency lower.",
                    "Read-heavy catalog queries are shielded by Redis Cache (`n9`) before hitting PostgreSQL (`n8`).",
                ],
                "critical_gaps": [
                    "Single-AZ PostgreSQL RDS (`n8`) creates a critical single point of failure for both Order and Catalog services.",
                    "Single RabbitMQ broker (`n7`) can lose in-flight events or halt all fulfillment if restarted or terminated.",
                    "No observability stack (logs, metrics, distributed tracing, alerting) is shown in diagram.",
                    "No WAF, DDoS shielding, secrets management, or NAT Gateway egress control is shown in diagram.",
                ],
                "assumptions": [
                    "Order Service and Catalog Service are deployed on container orchestration (e.g., EKS/ECS) given the 'x3 Pods' label on `n5`.",
                    "Private subnet egress to Stripe (`n11`) and SES (`n12`) traverses a NAT Gateway or VPC Endpoint not drawn in the diagram.",
                ],
                "overall_score": 66,
                "maturity_level": "Developing",
                "pillar_scores": [
                    {"pillar": "Security", "score": 64, "status": "Needs Attention", "rationale": "Uses TLS, JWT/OIDC, and a Private Subnet, but omits WAF, mTLS, secrets vault, and least-privilege DB isolation."},
                    {"pillar": "Reliability & Fault Tolerance", "score": 48, "status": "Critical Risk", "rationale": "Single-AZ RDS (`n8`), single RabbitMQ broker (`n7`), single region (`b1`), and synchronous Stripe calls (`e11`) with no circuit breaker."},
                    {"pillar": "Scalability & Performance", "score": 76, "status": "Solid", "rationale": "Stateless Order pods (`x3`) and Redis cache-aside (`n9`) scale reads well, though shared PostgreSQL (`n8`) will become a write bottleneck."},
                    {"pillar": "Data Integrity & Consistency", "score": 62, "status": "Needs Attention", "rationale": "Dual-write between PostgreSQL (`e6`) and RabbitMQ (`e9`) lacks an outbox pattern; shared database couples two bounded contexts."},
                    {"pillar": "Observability & Operations", "score": 40, "status": "Critical Risk", "rationale": "No logging, Prometheus/CloudWatch metrics, OpenTelemetry tracing, dead-letter queue (DLQ), or alerting shown."},
                    {"pillar": "Cost & Efficiency", "score": 78, "status": "Solid", "rationale": "Lean single-region footprint with cache offloading avoids premature multi-region overhead, though NAT egress costs should be tracked."},
                ],
            },
            "component_details": [
                {"node_id": "n1", "role": "User-facing web SPA and mobile applications.", "why_it_exists": "Provides the storefront UI and initiates checkout/catalog requests.", "layer": "Presentation", "scaling_behavior": "Runs on client devices; zero backend compute scaling required.", "failure_mode": "Client errors or offline states leave users retrying requests (idempotency required on `n5`).", "is_spof": False, "security_considerations": "Never embed secrets; store short-lived JWTs securely (HttpOnly cookies for web, Keychain/Keystore for mobile).", "upstream_ids": [], "downstream_ids": ["n2"], "key_metrics_to_monitor": ["Core Web Vitals", "Error rate", "API latency p95"], "alternatives": ["Next.js SSR", "Flutter unified app"]},
                {"node_id": "n2", "role": "Edge CDN caching static assets and terminating public TLS.", "why_it_exists": "Lowers latency globally and absorbs static traffic before reaching the VPC.", "layer": "Edge & Ingress", "scaling_behavior": "Managed elastic edge network.", "failure_mode": "Misconfigured cache rules can serve stale data or expose private API responses.", "is_spof": False, "security_considerations": "Attach AWS WAF and enforce TLS 1.2+ with HSTS headers.", "upstream_ids": ["n1"], "downstream_ids": ["n3"], "key_metrics_to_monitor": ["Cache hit ratio", "4xx/5xx rate", "Origin latency"], "alternatives": ["Cloudflare CDN", "Fastly"]},
                {"node_id": "n3", "role": "Central ingress router enforcing REST contracts and JWT checks.", "why_it_exists": "Centralizes authentication, routing, and versioning in front of microservices.", "layer": "Edge & Ingress", "scaling_behavior": "Scales horizontally if managed (API Gateway / ALB).", "failure_mode": "Total API outage if misconfigured or rate-limited unexpectedly.", "is_spof": True, "security_considerations": "Enforce strict rate limiting, payload size caps, CORS policies, and JWT signature caching.", "upstream_ids": ["n2"], "downstream_ids": ["n4", "n5", "n6"], "key_metrics_to_monitor": ["RPS", "Gateway p99", "401/429 counts"], "alternatives": ["Envoy / Kong", "AWS ALB + Authorizer"]},
                {"node_id": "n4", "role": "Authenticates users and validates OAuth2/OIDC tokens.", "why_it_exists": "Separates identity management from business microservices.", "layer": "Security & Identity", "scaling_behavior": "If `n3` calls `n4` synchronously on EVERY request (`e3`), `n4` becomes a hot bottleneck.", "failure_mode": "All authenticated API traffic fails if `n4` is unreachable.", "is_spof": True, "security_considerations": "Switch to local JWKS signature validation at the gateway to avoid per-request auth hops.", "upstream_ids": ["n3"], "downstream_ids": [], "key_metrics_to_monitor": ["Token verify latency", "Login error rate", "JWKS rotation status"], "alternatives": ["AWS Cognito", "Auth0", "Keycloak"]},
                {"node_id": "n5", "role": "Creates orders, charges Stripe synchronously, persists to PostgreSQL, emits events.", "why_it_exists": "Core transactional checkout microservice.", "layer": "Application & Compute", "scaling_behavior": "Horizontally scaled (3 Node.js pods drawn).", "failure_mode": "Slow Stripe calls exhaust event-loop/connection pools; dual-write can lose fulfillment events.", "is_spof": False, "security_considerations": "Use idempotency keys on Stripe calls; isolate DB credentials via Secrets Manager.", "upstream_ids": ["n3"], "downstream_ids": ["n7", "n8", "n11"], "key_metrics_to_monitor": ["Checkout success rate", "Stripe timeout rate", "DB pool saturation"], "alternatives": ["Go / Java Spring Boot", "Saga Orchestrator"]},
                {"node_id": "n6", "role": "Serves product catalog reads via Redis cache-aside with PostgreSQL fallback.", "why_it_exists": "Decouples high-volume read traffic from checkout writes.", "layer": "Application & Compute", "scaling_behavior": "Stateless Go API scales horizontally easily.", "failure_mode": "Cache stampede hits `n8` directly if Redis drops or hot keys expire simultaneously.", "is_spof": False, "security_considerations": "Validate query parameters to prevent SQL injection or expensive wildcard scans.", "upstream_ids": ["n3"], "downstream_ids": ["n8", "n9"], "key_metrics_to_monitor": ["Cache hit ratio", "p95 read latency", "Go goroutine count"], "alternatives": ["Elasticsearch/OpenSearch for search"]},
                {"node_id": "n7", "role": "Message broker decoupling Order creation from Fulfillment work.", "why_it_exists": "Prevents slow email/inventory processing from blocking customer checkout.", "layer": "Messaging & Events", "scaling_behavior": "Single broker cannot fail over or scale horizontally.", "failure_mode": "Total halt of order fulfillment and risk of message loss during broker crash.", "is_spof": True, "security_considerations": "Enable TLS on AMQP (5671) and least-privilege virtual host credentials.", "upstream_ids": ["n5"], "downstream_ids": ["n10"], "key_metrics_to_monitor": ["Queue depth", "Consumer lag", "Unacked messages", "DLQ count"], "alternatives": ["AWS SQS + SNS", "RabbitMQ 3-node Quorum Cluster", "Kafka"]},
                {"node_id": "n8", "role": "Primary relational database storing both orders and catalog data.", "why_it_exists": "Provides ACID transactions for financial order records.", "layer": "Data & Storage", "scaling_behavior": "Vertically scaled single-AZ primary instance.", "failure_mode": "Complete platform outage for orders and uncached catalog reads.", "is_spof": True, "security_considerations": "Encrypt at rest (KMS), enforce TLS in transit, split schemas/DBs per service.", "upstream_ids": ["n5", "n6"], "downstream_ids": [], "key_metrics_to_monitor": ["CPU/IOPS", "Active connections", "Replication lag", "Slow queries"], "alternatives": ["RDS Multi-AZ + Read Replica", "Aurora PostgreSQL"]},
                {"node_id": "n9", "role": "In-memory cache for user sessions and catalog read results.", "why_it_exists": "Delivers sub-millisecond reads and protects PostgreSQL.", "layer": "Data & Storage", "scaling_behavior": "Memory-bound; clustered replicas needed for HA.", "failure_mode": "Thundering herd hits `n8`; sessions dropped if unpersisted.", "is_spof": False, "security_considerations": "Enable Redis AUTH/ACL and in-transit TLS.", "upstream_ids": ["n6"], "downstream_ids": [], "key_metrics_to_monitor": ["Hit rate", "Memory fragmentation", "Eviction count"], "alternatives": ["ElastiCache Redis Multi-AZ", "Valkey"]},
                {"node_id": "n10", "role": "Background consumer sending order emails and updating inventory.", "why_it_exists": "Executes retryable side effects asynchronously off the checkout path.", "layer": "Application & Compute", "scaling_behavior": "Scales horizontally by queue depth (autoscale consumers).", "failure_mode": "Poison messages stall queue if no DLQ or max-retry policy exists.", "is_spof": False, "security_considerations": "Ensure idempotent processing so duplicate deliveries never double-decrement inventory.", "upstream_ids": ["n7"], "downstream_ids": ["n12"], "key_metrics_to_monitor": ["Processing duration", "Retry count", "DLQ messages"], "alternatives": ["AWS Lambda SQS trigger"]},
                {"node_id": "n11", "role": "External payment processor charging customer cards.", "why_it_exists": "Offloads PCI-DSS payment handling to a specialized provider.", "layer": "External", "scaling_behavior": "Externally managed with API rate limits.", "failure_mode": "Latency spikes or 5xx responses stall `n5` unless timeouts and circuit breakers are set.", "is_spof": False, "security_considerations": "Verify webhook signatures; rotate restricted API keys.", "upstream_ids": ["n5"], "downstream_ids": [], "key_metrics_to_monitor": ["Charge latency", "Decline vs API error split"], "alternatives": ["Adyen", "Braintree"]},
                {"node_id": "n12", "role": "External transactional email gateway.", "why_it_exists": "Delivers order confirmation and receipt emails reliably.", "layer": "External", "scaling_behavior": "Managed service with sending quotas.", "failure_mode": "Delayed confirmations or bounce handling gaps.", "is_spof": False, "security_considerations": "Configure SPF, DKIM, DMARC, and prefer SES HTTPS API over raw SMTP.", "upstream_ids": ["n10"], "downstream_ids": [], "key_metrics_to_monitor": ["Bounce rate", "Complaint rate", "Delivery latency"], "alternatives": ["Postmark", "Resend", "SendGrid"]},
            ],
            "flows": [
                {
                    "id": "f1",
                    "name": "Primary Checkout & Order Creation Flow",
                    "flow_type": "Request/Response",
                    "trigger": "User taps 'Place Order' in Web/Mobile client (`n1`).",
                    "summary": "Synchronous authentication, payment charging, DB commit, and async handoff to RabbitMQ for fulfillment.",
                    "latency_profile": "Moderate",
                    "reliability_notes": "Highest-risk flow: combines external payment call (`e11`), DB write (`e6`), and broker publish (`e9`) without an outbox or circuit breaker.",
                    "steps": [
                        {"step_number": 1, "from_id": "n1", "to_id": "n2", "edge_id": "e1", "action": "Submit POST /orders with cart payload and Bearer JWT.", "protocol": "HTTPS", "sync_or_async": "sync", "payload_hint": "JSON cart items + JWT", "risk_note": "Add client-generated idempotency key to prevent double orders on retry."},
                        {"step_number": 2, "from_id": "n2", "to_id": "n3", "edge_id": "e2", "action": "Terminate TLS at edge and forward dynamic request to API Gateway.", "protocol": "HTTPS", "sync_or_async": "sync", "payload_hint": "Forwarded request + client IP", "risk_note": "WAF inspection not shown in diagram."},
                        {"step_number": 3, "from_id": "n3", "to_id": "n4", "edge_id": "e3", "action": "Validate JWT signature and scopes with Auth Service.", "protocol": "HTTPS", "sync_or_async": "sync", "payload_hint": "JWT token", "risk_note": "Per-request network hop adds latency and creates a hot dependency."},
                        {"step_number": 4, "from_id": "n3", "to_id": "n5", "edge_id": "e4", "action": "Route authorized request to one of 3 Order Service pods.", "protocol": "HTTP/REST", "sync_or_async": "sync", "payload_hint": "Authorized order payload", "risk_note": ""},
                        {"step_number": 5, "from_id": "n5", "to_id": "n11", "edge_id": "e11", "action": "Charge customer payment method via Stripe API.", "protocol": "HTTPS", "sync_or_async": "sync", "payload_hint": "Amount, currency, payment intent", "risk_note": "No timeout/circuit breaker shown; external slowdown stalls Order pods."},
                        {"step_number": 6, "from_id": "n5", "to_id": "n8", "edge_id": "e6", "action": "Persist confirmed order row in PostgreSQL.", "protocol": "SQL/TCP", "sync_or_async": "sync", "payload_hint": "INSERT INTO orders ...", "risk_note": "If Stripe succeeds and DB fails, customer is charged without an order!"},
                        {"step_number": 7, "from_id": "n5", "to_id": "n7", "edge_id": "e9", "action": "Publish `OrderCreated` domain event to RabbitMQ.", "protocol": "AMQP", "sync_or_async": "async", "payload_hint": "orderId, items, customerEmail", "risk_note": "Dual-write gap: if publish fails after DB commit, fulfillment never fires."},
                    ],
                },
                {
                    "id": "f2",
                    "name": "Catalog Browse (Cache-Aside Flow)",
                    "flow_type": "Request/Response",
                    "trigger": "User views product listings or detail page.",
                    "summary": "Fast read path hitting Redis first and falling back to PostgreSQL on cache misses.",
                    "latency_profile": "Low (<100ms)",
                    "reliability_notes": "Protect PostgreSQL with TTL jitter and single-flight coalescing to prevent cache stampedes.",
                    "steps": [
                        {"step_number": 1, "from_id": "n3", "to_id": "n6", "edge_id": "e5", "action": "Forward GET /catalog request to Go Catalog Service.", "protocol": "HTTP/REST", "sync_or_async": "sync", "payload_hint": "Category/product query params", "risk_note": ""},
                        {"step_number": 2, "from_id": "n6", "to_id": "n9", "edge_id": "e7", "action": "Lookup cached product payload in Redis.", "protocol": "RESP", "sync_or_async": "sync", "payload_hint": "GET catalog:sku:123", "risk_note": "Sub-ms hit keeps database load minimal."},
                        {"step_number": 3, "from_id": "n6", "to_id": "n8", "edge_id": "e8", "action": "On cache miss, query PostgreSQL and populate Redis with TTL.", "protocol": "SQL/TCP", "sync_or_async": "sync", "payload_hint": "SELECT products ...", "risk_note": "Cache invalidation policy on price/stock changes is not shown."},
                    ],
                },
                {
                    "id": "f3",
                    "name": "Async Order Fulfillment & Notification Flow",
                    "flow_type": "Async Event",
                    "trigger": "`OrderCreated` event arrives on RabbitMQ (`n7`).",
                    "summary": "Background worker consumes order events, updates inventory, and sends confirmation emails.",
                    "latency_profile": "Async/Eventual",
                    "reliability_notes": "No Dead-Letter Queue (DLQ) shown; poison messages could block retries indefinitely.",
                    "steps": [
                        {"step_number": 1, "from_id": "n7", "to_id": "n10", "edge_id": "e10", "action": "Deliver queued event to Fulfillment Worker consumer.", "protocol": "AMQP", "sync_or_async": "async", "payload_hint": "OrderCreated JSON event", "risk_note": "Requires manual ACK after processing completes."},
                        {"step_number": 2, "from_id": "n10", "to_id": "n12", "edge_id": "e12", "action": "Send order receipt email via SES/SMTP.", "protocol": "SMTP", "sync_or_async": "sync", "payload_hint": "HTML receipt email", "risk_note": "Prefer HTTPS SES API over SMTP for better retry telemetry."},
                    ],
                },
            ],
            "glossary": [
                {"term": "API Gateway", "acronym_expansion": "Application Programming Interface Gateway", "category": "Component", "appears_in_node_ids": ["n3"], "plain_explanation": "The single front door that receives all API calls and directs each one to the right backend service.", "technical_definition": "A reverse-proxy layer providing request routing, TLS termination, rate limiting, authentication enforcement, and API composition.", "role_in_this_diagram": "Routes incoming HTTPS calls from CloudFront (`n2`) to Order (`n5`) and Catalog (`n6`) services after JWT verification (`n4`).", "tradeoffs_and_pitfalls": "Centralizes security cleanly, but becomes a single point of failure and adds a hop if overloaded with heavy business logic.", "related_terms": ["REST", "JWT", "CDN"]},
                {"term": "CDN", "acronym_expansion": "Content Delivery Network", "category": "Network", "appears_in_node_ids": ["n2"], "plain_explanation": "A global network of nearby servers that deliver images, web pages, and cached content super fast.", "technical_definition": "Geographically distributed edge PoPs (Points of Presence) that terminate client TLS, cache static/dynamic responses, and reduce origin load.", "role_in_this_diagram": "AWS CloudFront (`n2`) sits at the outer edge shielding the VPC and speeding up Web/Mobile (`n1`) delivery.", "tradeoffs_and_pitfalls": "Aggressive caching can serve stale prices or leak private responses if cache-control headers are misconfigured.", "related_terms": ["TLS", "WAF"]},
                {"term": "VPC", "acronym_expansion": "Virtual Private Cloud", "category": "Network", "appears_in_node_ids": ["n3", "n4", "n5", "n6", "n7", "n8", "n9", "n10"], "plain_explanation": "Your own fenced-off private network inside the cloud where only allowed traffic can enter or leave.", "technical_definition": "A logically isolated virtual network within a public cloud offering configurable IP CIDR ranges, route tables, subnets, and security groups.", "role_in_this_diagram": "Boundary `b1` isolates all backend compute, queues, caches, and databases inside `us-east-1`.", "tradeoffs_and_pitfalls": "Single-region VPC provides no protection against regional cloud outages; requires careful egress (NAT) planning.", "related_terms": ["Private Subnet", "Single-AZ"]},
                {"term": "Private Subnet", "acronym_expansion": "", "category": "Security", "appears_in_node_ids": ["n5", "n6", "n7", "n8", "n9", "n10"], "plain_explanation": "An inner room inside the private network that cannot be reached directly from the public internet.", "technical_definition": "A subnet whose route table has no direct route to an Internet Gateway; outbound calls require a NAT Gateway or VPC endpoint.", "role_in_this_diagram": "Boundary `b2` protects Order/Catalog services, RabbitMQ, Redis, PostgreSQL, and Fulfillment Worker from direct internet exposure.", "tradeoffs_and_pitfalls": "NAT Gateways needed for outbound internet calls (e.g., Stripe `n11`) add fixed hourly and per-GB data processing costs.", "related_terms": ["VPC"]},
                {"term": "JWT", "acronym_expansion": "JSON Web Token", "category": "Security", "appears_in_node_ids": ["n3", "n4"], "plain_explanation": "A digitally signed digital wristband proving who a user is and what they are allowed to do.", "technical_definition": "A compact, URL-safe, signed token (RFC 7519) carrying header, claims payload, and cryptographic signature (HMAC/RSA/ECDSA).", "role_in_this_diagram": "API Gateway (`n3`) validates incoming user JWTs via Auth Service (`n4`) before forwarding requests.", "tradeoffs_and_pitfalls": "Stateless JWTs are hard to revoke instantly before expiration — use short TTLs plus refresh tokens and local JWKS caching.", "related_terms": ["OAuth2", "OIDC"]},
                {"term": "OAuth2 / OIDC", "acronym_expansion": "Open Authorization 2.0 / OpenID Connect", "category": "Security", "appears_in_node_ids": ["n4"], "plain_explanation": "The industry-standard login and permission system letting apps verify identity safely without handling raw passwords everywhere.", "technical_definition": "OAuth2 is a delegated authorization framework issuing access tokens; OIDC adds an identity layer with ID tokens and standardized user claims.", "role_in_this_diagram": "Implemented by Auth Service (`n4`) to issue and verify user identity/permissions.", "tradeoffs_and_pitfalls": "Misconfigured redirect URIs, missing PKCE on mobile/SPA, or overly broad scopes create serious account-takeover vulnerabilities.", "related_terms": ["JWT"]},
                {"term": "TLS", "acronym_expansion": "Transport Layer Security", "category": "Security", "appears_in_node_ids": ["n2"], "plain_explanation": "The encryption lock that scrambles data traveling over the internet so eavesdroppers cannot read or tamper with it.", "technical_definition": "A cryptographic protocol (successor to SSL) guaranteeing confidentiality, integrity, and server/client authentication over TCP.", "role_in_this_diagram": "Terminated at CloudFront (`n2`) for HTTPS connections from Web/Mobile (`n1`). Internal service-to-service TLS is not explicitly shown.", "tradeoffs_and_pitfalls": "Terminating TLS only at the edge leaves internal hops unencrypted unless mTLS or VPC TLS is enforced.", "related_terms": ["CDN"]},
                {"term": "AMQP", "acronym_expansion": "Advanced Message Queuing Protocol", "category": "Protocol", "appears_in_node_ids": ["n7", "n10"], "plain_explanation": "The standard language services use to drop work tickets into a queue and pick them up reliably later.", "technical_definition": "An open binary messaging protocol supporting exchanges, routing keys, queues, acknowledgements, and durable message delivery.", "role_in_this_diagram": "Carries `OrderCreated` events from Order Service (`n5`) through RabbitMQ (`n7`) to Fulfillment Worker (`n10`).", "tradeoffs_and_pitfalls": "Requires explicit consumer ACKs, idempotency, and a Dead-Letter Queue (DLQ) to prevent silent drops or retry loops.", "related_terms": ["RabbitMQ", "Async Event"]},
                {"term": "RESP", "acronym_expansion": "REdis Serialization Protocol", "category": "Protocol", "appears_in_node_ids": ["n6", "n9"], "plain_explanation": "The lightweight fast wire format Redis uses to answer cache lookups in less than a millisecond.", "technical_definition": "A human-readable, binary-safe TCP request-response protocol used natively by Redis clients and servers.", "role_in_this_diagram": "Edge `e7` connects Catalog Service (`n6`) to Redis Cache (`n9`) for ultra-fast product lookups.", "tradeoffs_and_pitfalls": "Not encrypted by default on plain TCP port 6379; always enable TLS in production.", "related_terms": ["Redis", "Cache-Aside"]},
                {"term": "Cache-Aside", "acronym_expansion": "", "category": "Pattern", "appears_in_node_ids": ["n6", "n9", "n8"], "plain_explanation": "Check the fast notepad (cache) first; only walk to the filing cabinet (database) if the answer isn't there, then write it on the notepad.", "technical_definition": "An application-managed caching strategy where reads check the cache first, fall back to the DB on misses, and populate the cache with a TTL.", "role_in_this_diagram": "Catalog Service (`n6`) checks Redis (`n9`) first (`e7`) and only queries PostgreSQL (`n8`) on a cache miss (`e8`).", "tradeoffs_and_pitfalls": "Prone to stale reads during writes and 'cache stampede' outages when hot keys expire under heavy load.", "related_terms": ["Redis", "RESP"]},
                {"term": "Single-AZ", "acronym_expansion": "Single Availability Zone", "category": "Infrastructure", "appears_in_node_ids": ["n8"], "plain_explanation": "Keeping your only database inside one physical building — if that building loses power or breaks, everything stops.", "technical_definition": "Deploying a database instance in only one isolated data center zone without synchronous standby replication in another AZ.", "role_in_this_diagram": "PostgreSQL RDS (`n8`) is explicitly labeled `Single-AZ`, making it the diagram's highest-impact single point of failure.", "tradeoffs_and_pitfalls": "Saves ~50% on RDS instance cost, but turns routine maintenance windows and AZ outages into full platform downtime.", "related_terms": ["SPOF", "RDS"]},
                {"term": "RDS", "acronym_expansion": "Amazon Relational Database Service", "category": "Service", "appears_in_node_ids": ["n8"], "plain_explanation": "AWS's managed service that runs PostgreSQL for you — handling installation, patching, and backups.", "technical_definition": "A managed PaaS database offering automated provisioning, backups, scaling, and optional Multi-AZ synchronous failover.", "role_in_this_diagram": "Hosts the primary PostgreSQL database (`n8`) storing both orders and product catalog records.", "tradeoffs_and_pitfalls": "Shared database between Order and Catalog couples schemas; Multi-AZ must be explicitly enabled for HA.", "related_terms": ["Single-AZ", "SQL"]},
                {"term": "Circuit Breaker", "acronym_expansion": "", "category": "Pattern", "appears_in_node_ids": ["n5", "n11"], "plain_explanation": "An automatic safety switch that stops calling a broken external service so it doesn't drag your whole app down with it.", "technical_definition": "A resilience pattern tracking downstream failure rates and temporarily failing fast (open state) before probing recovery (half-open state).", "role_in_this_diagram": "Explicitly noted as MISSING on edge `e11` between Order Service (`n5`) and Stripe API (`n11`).", "tradeoffs_and_pitfalls": "Requires well-tuned thresholds and fallback UX (e.g., 'Payment temporarily unavailable, retry safely').", "related_terms": ["Idempotency", "Stripe API"]},
                {"term": "SPA", "acronym_expansion": "Single-Page Application", "category": "Concept", "appears_in_node_ids": ["n1"], "plain_explanation": "A web app that loads once in the browser and dynamically swaps screens smoothly without full page reloads.", "technical_definition": "A client-side rendered web application fetching structured data over APIs (REST/GraphQL) and updating the DOM in place.", "role_in_this_diagram": "Part of the Web/Mobile client layer (`n1`) calling CloudFront (`n2`) over HTTPS.", "tradeoffs_and_pitfalls": "Requires careful token storage (avoid localStorage for sensitive JWTs) and CORS configuration.", "related_terms": ["REST", "JWT"]},
                {"term": "REST", "acronym_expansion": "Representational State Transfer", "category": "Protocol", "appears_in_node_ids": ["n3", "n5", "n6"], "plain_explanation": "A standard way apps talk over HTTP using clear resource URLs (like `/orders`) and verbs (`GET`, `POST`).", "technical_definition": "An architectural style for stateless networked APIs built over HTTP semantics, uniform resource URIs, and standard status codes.", "role_in_this_diagram": "Used by API Gateway (`n3`) to communicate with Order (`n5`) and Catalog (`n6`) services.", "tradeoffs_and_pitfalls": "Can suffer over-fetching/under-fetching compared to GraphQL or higher serialization overhead than gRPC for internal hops.", "related_terms": ["API Gateway"]},
                {"term": "SMTP / SES", "acronym_expansion": "Simple Mail Transfer Protocol / Amazon Simple Email Service", "category": "Protocol", "appears_in_node_ids": ["n12"], "plain_explanation": "The classic mail-delivery protocol (`SMTP`) and AWS's scalable cloud email sender (`SES`).", "technical_definition": "SMTP is a TCP protocol for transmitting email messages; SES is a managed cloud service supporting both SMTP and REST API delivery with bounce tracking.", "role_in_this_diagram": "Fulfillment Worker (`n10`) sends customer order confirmations through SES/SMTP (`n12`).", "tradeoffs_and_pitfalls": "Raw SMTP lacks rich structured error responses compared to SES HTTPS API; ensure SPF/DKIM/DMARC are configured.", "related_terms": ["Fulfillment Worker"]},
            ],
            "analysis": {
                "security": {
                    "summary": "Good baseline edge and subnet isolation, but missing WAF protection, internal encryption guarantees, secrets management, and local JWT verification.",
                    "findings": [
                        {"title": "No WAF or DDoS rule layer shown", "severity": "High", "status": "Missing (Not Shown)", "affected_ids": ["n2", "n3"], "description": "CloudFront and API Gateway accept public traffic with no Web Application Firewall (AWS WAF) or rate-limiting policy labeled.", "recommendation": "Attach AWS WAF managed rules and per-IP/per-user throttling to CloudFront/API Gateway."},
                        {"title": "Internal service-to-service encryption unstated", "severity": "Medium", "status": "Missing (Not Shown)", "affected_ids": ["n3", "n5", "n6", "n8", "n9"], "description": "TLS is labeled at CloudFront (`n2`), but encryption in transit for REST, SQL, RESP, and AMQP inside the VPC is not indicated.", "recommendation": "Enable TLS on RDS, Redis, and RabbitMQ, and consider mTLS inside the service mesh."},
                        {"title": "Per-request Auth Service hop exposes latency/DoS surface", "severity": "Medium", "status": "Risk", "affected_ids": ["n3", "n4"], "description": "API Gateway calling Auth Service synchronously on every API request turns identity checks into an amplification bottleneck.", "recommendation": "Verify RS256/ES256 JWTs locally at the gateway using cached JWKS public keys."},
                    ],
                },
                "reliability": {
                    "summary": "Critical single points of failure exist in data storage (`n8`), messaging (`n7`), and regional deployment (`b1`).",
                    "single_points_of_failure": [
                        {"node_id": "n8", "impact": "All order creation and uncached catalog reads stop immediately.", "blast_radius": "Total outage", "mitigation": "Enable RDS Multi-AZ with automated failover and add a read replica for Catalog."},
                        {"node_id": "n7", "impact": "Order fulfillment emails and inventory updates stop; published events risk loss.", "blast_radius": "Delayed processing", "mitigation": "Deploy a 3-node RabbitMQ Quorum cluster or migrate to managed AWS SQS/SNS."},
                        {"node_id": "n4", "impact": "Every authenticated API call fails if JWT verification cannot reach Auth Service.", "blast_radius": "Total outage", "mitigation": "Cache JWKS keys inside API Gateway and deploy Auth Service across multiple AZs."},
                    ],
                    "findings": [
                        {"title": "Synchronous Stripe call lacks timeout and circuit breaker", "severity": "Critical", "status": "Risk", "affected_ids": ["n5", "n11"], "description": "Slow Stripe responses can tie up all 3 Order Service pods and cascade into a total checkout outage.", "recommendation": "Enforce strict timeouts, exponential backoff, idempotency keys, and a circuit breaker."},
                        {"title": "No Dead-Letter Queue (DLQ) shown for RabbitMQ", "severity": "High", "status": "Missing (Not Shown)", "affected_ids": ["n7", "n10"], "description": "A malformed or permanently failing event can cause infinite retry loops blocking fulfillment.", "recommendation": "Attach a DLQ with alerting after N failed attempts."},
                    ],
                },
                "scalability": {
                    "summary": "Reads scale efficiently through Redis (`n9`), but shared PostgreSQL (`n8`) and single-broker RabbitMQ (`n7`) cap write throughput.",
                    "bottlenecks": [
                        {"node_id": "n8", "reason": "Shared single primary handles both transactional writes and catalog miss reads.", "trigger_condition": "Flash sales or cache eviction storms", "mitigation": "Add read replicas for Catalog and split Order vs. Catalog databases."},
                        {"node_id": "n4", "reason": "Synchronous JWT verification on every request scales linearly with total RPS.", "trigger_condition": "Traffic spikes across both Catalog and Order APIs", "mitigation": "Move to stateless gateway JWKS validation."},
                    ],
                    "findings": [
                        {"title": "Connection pooling not shown for Node.js pods", "severity": "Medium", "status": "Missing (Not Shown)", "affected_ids": ["n5", "n8"], "description": "Autoscaling Order Service pods without RDS Proxy or PgBouncer can exhaust PostgreSQL connections.", "recommendation": "Place RDS Proxy or PgBouncer in front of PostgreSQL."},
                    ],
                },
                "data_consistency": {
                    "summary": "Dual-write hazard between PostgreSQL and RabbitMQ plus partial-failure risk with Stripe charges.",
                    "findings": [
                        {"title": "Dual-write inconsistency between DB (`e6`) and RabbitMQ (`e9`)", "severity": "Critical", "status": "Risk", "affected_ids": ["n5", "n7", "n8"], "description": "If Order Service commits to PostgreSQL and crashes before publishing to RabbitMQ, fulfillment silently never occurs.", "recommendation": "Implement the Transactional Outbox pattern using a relay worker or Debezium CDC."},
                        {"title": "Shared database breaks microservice ownership", "severity": "Medium", "status": "Risk", "affected_ids": ["n5", "n6", "n8"], "description": "Both Order and Catalog share one RDS instance, risking schema coupling and noisy-neighbor queries.", "recommendation": "Separate logical databases/schemas with distinct DB users now, and split instances as scale grows."},
                    ],
                },
                "performance": {
                    "summary": "Catalog read path is well optimized; checkout path pays sequential network latency across 4 synchronous hops.",
                    "findings": [
                        {"title": "Auth round-trip adds unnecessary tail latency", "severity": "Medium", "status": "Risk", "affected_ids": ["n3", "n4"], "description": "Every request executes an extra RPC to Auth Service before reaching business services.", "recommendation": "Validate JWT signatures locally at the edge/gateway."},
                    ],
                },
                "observability": {
                    "summary": "Major blind spot: no telemetry, logging, distributed tracing, or alerting components are depicted.",
                    "findings": [
                        {"title": "No distributed tracing across sync + async hops", "severity": "High", "status": "Missing (Not Shown)", "affected_ids": ["n3", "n5", "n7", "n10"], "description": "Tracing a failed order from client click through RabbitMQ to email delivery is impossible without correlation IDs.", "recommendation": "Instrument OpenTelemetry propagating `traceparent` headers over HTTP and AMQP headers."},
                        {"title": "No metrics/alerting stack shown", "severity": "High", "status": "Missing (Not Shown)", "affected_ids": [], "description": "Queue depth, RDS saturation, and checkout failure spikes require active SLO alerts.", "recommendation": "Add CloudWatch/Prometheus + Grafana dashboards with SLO burn-rate alerts."},
                    ],
                },
                "cost": {
                    "summary": "Pragmatic single-region cost footprint; watch NAT Gateway egress and over-provisioning during quiet hours.",
                    "cost_drivers": ["RDS instance tier (doubles with Multi-AZ)", "NAT Gateway per-GB egress to Stripe/SES", "Always-on RabbitMQ broker EC2/MQ instance"],
                    "findings": [
                        {"title": "Consider SQS to eliminate idle RabbitMQ management cost", "severity": "Low", "status": "Risk", "affected_ids": ["n7"], "description": "Pay-per-request SQS often costs less than running a redundant 3-node RabbitMQ cluster for moderate workloads.", "recommendation": "Benchmark monthly event volume against managed SQS/SNS pricing."},
                    ],
                },
            },
            "questions_to_ask": [
                {"id": "q1", "category": "Data Consistency", "priority": "Critical", "question": "What happens if Stripe charges the customer (`e11`) successfully, but the PostgreSQL INSERT (`e6`) fails or times out?", "why_it_matters": "Creates silent double-charges or paid-but-missing orders with direct financial and trust impact.", "what_good_looks_like": "Order is created in `PENDING` state first with an idempotency key, Stripe webhook confirms settlement asynchronously, and a reconciliation job resolves stuck states.", "related_ids": ["n5", "n8", "n11", "e11", "e6"]},
                {"id": "q2", "category": "Data Consistency", "priority": "Critical", "question": "How do you prevent Order Service (`n5`) from committing to PostgreSQL (`e6`) while failing to publish `OrderCreated` to RabbitMQ (`e9`)?", "why_it_matters": "Dual-writes fail intermittently during restarts and network blips, silently dropping emails and inventory updates.", "what_good_looks_like": "Transactional Outbox table committed inside the same SQL transaction with a relay/CDC publisher and idempotent worker consumption.", "related_ids": ["n5", "n7", "n8"]},
                {"id": "q3", "category": "Reliability", "priority": "Critical", "question": "What are your target RTO and RPO given that PostgreSQL RDS (`n8`) is Single-AZ and RabbitMQ (`n7`) is a single broker?", "why_it_matters": "Single-AZ RDS maintenance or AZ loss produces full downtime, and a single broker risks losing queued fulfillment events.", "what_good_looks_like": "Explicit SLA (e.g., 99.95%), Multi-AZ RDS failover (<60s), automated PITR backups, and HA broker clustering or SQS.", "related_ids": ["n7", "n8"]},
                {"id": "q4", "category": "Security", "priority": "High", "question": "Why does API Gateway (`n3`) call Auth Service (`n4`) synchronously instead of verifying JWT signatures locally via JWKS?", "why_it_matters": "Adds latency to every request and turns Auth Service into a single point of failure for the entire API.", "what_good_looks_like": "Asymmetric JWT signing (RS256/ES256) with cached public keys at the gateway and short token TTLs (5-15 min).", "related_ids": ["n3", "n4", "e3"]},
                {"id": "q5", "category": "Reliability", "priority": "High", "question": "Where are Stripe payment webhooks (`n11` -> `n5`) handled for 3DS, async confirmations, refunds, and chargebacks?", "why_it_matters": "Relying purely on the synchronous charge response misses delayed authorizations and dispute states.", "what_good_looks_like": "Dedicated signed webhook endpoint verifying Stripe signature headers with idempotent event-ID deduplication.", "related_ids": ["n5", "n11"]},
                {"id": "q6", "category": "Scalability", "priority": "High", "question": "How is Redis Cache (`n9`) invalidated when catalog prices or inventory change, and how do you avoid a cache stampede?", "why_it_matters": "Wrong prices break checkout trust; sudden expiry of hot keys can overwhelm PostgreSQL.", "what_good_looks_like": "Explicit TTL jitter, write-through/event-driven invalidation on updates, and single-flight request coalescing.", "related_ids": ["n6", "n9", "n8"]},
                {"id": "q7", "category": "Observability", "priority": "High", "question": "If a customer says 'my order charged me but I got no email', how do you trace that exact order across `n3`, `n5`, `n7`, `n10`, and `n12`?", "why_it_matters": "Without correlated traces across HTTP and AMQP, incident debugging takes hours instead of minutes.", "what_good_looks_like": "OpenTelemetry trace context propagated end-to-end plus structured logs indexed by `order_id` and `trace_id`.", "related_ids": ["n3", "n5", "n7", "n10", "n12"]},
                {"id": "q8", "category": "Security", "priority": "Medium", "question": "Are internal credentials (DB password, Stripe key, SMTP/SES auth) rotated automatically via a secrets manager?", "why_it_matters": "Hardcoded or long-lived environment secrets increase breach blast radius and audit failures.", "what_good_looks_like": "AWS Secrets Manager or IAM role-based auth (IRSA / RDS IAM auth) with zero static credentials in images.", "related_ids": ["n5", "n6", "n8", "n11", "n12"]},
                {"id": "q9", "category": "Cost", "priority": "Medium", "question": "Why run and patch a self-managed RabbitMQ broker (`n7`) instead of managed serverless SQS + SNS?", "why_it_matters": "Self-managed brokers carry hidden ops burden and HA overhead unless AMQP routing semantics are strictly needed.", "what_good_looks_like": "Clear justification (e.g., low latency topic routing, cloud portability) or plan to migrate to managed SQS.", "related_ids": ["n7"]},
            ],
            "improvements": {
                "summary": "Eliminate single points of failure and dual-write data loss risks first (P0), then harden security/observability (P1), and decouple data ownership as traffic grows (P2/P3).",
                "quick_wins": ["imp2", "imp3"],
                "medium_term": ["imp1", "imp4", "imp5"],
                "long_term": ["imp6"],
                "items": [
                    {"id": "imp1", "title": "Enable RDS Multi-AZ + Read Replica", "priority": "P0 Critical", "horizon": "Medium-Term (Weeks)", "category": "Reliability", "effort": 2, "impact": 5, "problem": "Single-AZ PostgreSQL (`n8`) causes total outage on maintenance or AZ failure.", "recommendation": "Upgrade RDS to Multi-AZ synchronous standby and route Catalog cache-misses (`e8`) to a Read Replica behind RDS Proxy.", "before_state": "Single-AZ primary handling all reads and writes.", "after_state": "Multi-AZ failover (<60s) + Read Replica shielding writes + pooled connections.", "expected_benefits": ["Eliminates primary DB SPOF", "Protects checkout writes during catalog bursts", "Prevents connection exhaustion"], "tradeoffs": "~2x database instance cost.", "implementation_steps": ["Enable Multi-AZ in maintenance window", "Create Read Replica & update Catalog DB URL", "Add RDS Proxy"], "affected_ids": ["n6", "n8"]},
                    {"id": "imp2", "title": "Implement Transactional Outbox + Stripe Idempotency", "priority": "P0 Critical", "horizon": "Quick Win (Days)", "category": "Data", "effort": 3, "impact": 5, "problem": "Dual-write between PostgreSQL (`e6`) and RabbitMQ (`e9`) plus unguarded Stripe charges can silently lose orders/emails.", "recommendation": "Insert order + outbox event in one SQL transaction, relay asynchronously to the broker, and send idempotency keys + circuit breaker to Stripe.", "before_state": "Direct sequential Stripe -> DB -> RabbitMQ calls.", "after_state": "Atomic DB commit + guaranteed at-least-once event delivery + Stripe webhooks.", "expected_benefits": ["Zero lost fulfillment events", "Zero duplicate charges on retry"], "tradeoffs": "Small relay process and idempotent worker logic required.", "implementation_steps": ["Add `outbox_events` table", "Add Stripe idempotency keys & webhook handler", "Wrap Stripe client in timeout + circuit breaker"], "affected_ids": ["n5", "n7", "n8", "n11"]},
                    {"id": "imp3", "title": "Attach AWS WAF & Local JWKS Validation", "priority": "P1 High", "horizon": "Quick Win (Days)", "category": "Security", "effort": 2, "impact": 4, "problem": "Public edge lacks WAF filtering and API Gateway hits Auth Service (`n4`) on every request.", "recommendation": "Attach AWS WAF managed rules + rate limiting at CloudFront/API Gateway, and validate JWTs locally using cached JWKS keys.", "before_state": "Unfiltered public ingress + synchronous auth hop per request.", "after_state": "Blocked bot/injection traffic at edge + sub-millisecond local JWT verification.", "expected_benefits": ["Lower p95 API latency", "Removes Auth Service from hot path", "Stronger edge protection"], "tradeoffs": "Need short token TTLs + key rotation caching.", "implementation_steps": ["Enable AWS WAF Web ACL on CloudFront", "Configure rate limits on API Gateway", "Switch Gateway to JWKS local authorizer"], "affected_ids": ["n2", "n3", "n4"]},
                    {"id": "imp4", "title": "Replace Single RabbitMQ with HA Cluster or SQS + DLQ", "priority": "P1 High", "horizon": "Medium-Term (Weeks)", "category": "Reliability", "effort": 3, "impact": 4, "problem": "Single RabbitMQ broker (`n7`) is a SPOF with no Dead-Letter Queue shown.", "recommendation": "Adopt managed AWS SQS (with SNS fan-out and DLQ) or deploy a 3-node RabbitMQ Quorum cluster across AZs.", "before_state": "Single broker with unguarded retries.", "after_state": "Zone-redundant messaging with Dead-Letter Queue and retry alerting.", "expected_benefits": ["Zero message loss on broker failure", "Easier poison-message triage"], "tradeoffs": "SQS requires adapting AMQP client library.", "implementation_steps": ["Provision main queue + DLQ", "Add max-receive-count = 5", "Set CloudWatch alarm on DLQ depth > 0"], "affected_ids": ["n7", "n10"]},
                    {"id": "imp5", "title": "Add OpenTelemetry Observability Stack", "priority": "P1 High", "horizon": "Medium-Term (Weeks)", "category": "Observability", "effort": 3, "impact": 4, "problem": "No logs, metrics, or distributed traces exist anywhere in the diagram.", "recommendation": "Add OpenTelemetry Collector shipping traces, structured JSON logs, and RED metrics to Grafana/CloudWatch/Datadog.", "before_state": "Blind across sync + async hops.", "after_state": "End-to-end trace view with SLO burn-rate alerts.", "expected_benefits": ["Minutes instead of hours to debug failed orders", "Proactive bottleneck detection"], "tradeoffs": "Moderate ingestion/storage spend; use tail-based sampling.", "implementation_steps": ["Instrument Node.js, Go, and Worker with OTel SDK", "Propagate trace ID through AMQP headers", "Create Checkout SLO dashboard"], "affected_ids": ["n3", "n5", "n6", "n10"]},
                    {"id": "imp6", "title": "Split Order & Catalog Databases + Multi-Region DR Plan", "priority": "P3 Strategic", "horizon": "Long-Term (Months)", "category": "Structure", "effort": 5, "impact": 4, "problem": "Shared DB couples domains; single region exposes full regional outage risk.", "recommendation": "Give Catalog its own read-optimized store/search index and document active-passive DR backups across a secondary region.", "before_state": "Coupled single-region shared PostgreSQL.", "after_state": "Autonomous bounded contexts with tested cross-region recovery.", "expected_benefits": ["Independent deployments and scaling", "Enterprise DR compliance"], "tradeoffs": "Higher architecture complexity and cross-region replication cost.", "implementation_steps": ["Separate DB schemas & users", "Stand up Catalog DB/OpenSearch", "Automate cross-region RDS snapshot copy + quarterly DR game day"], "affected_ids": ["n5", "n6", "n8"]},
                ],
                "improved_diagram_mermaid": "flowchart LR\n  n1[\"Web / Mobile\"] -->|HTTPS| n2[\"CloudFront + AWS WAF\"]\n  n2 -->|HTTPS| n3[\"API Gateway (Local JWKS + Rate Limit)\"]\n  n3 -.->|JWKS Sync| n4[\"Auth Service (OAuth2/OIDC)\"]\n  n3 -->|REST| n5[\"Order Service (x3 + Outbox + Circuit Breaker)\"]\n  n3 -->|REST| n6[\"Catalog Service (Go)\"]\n  n5 -->|SQL| n8p[\"RDS PostgreSQL Primary (Multi-AZ)\"]\n  n5 -->|HTTPS + Idempotency| n11[\"Stripe API + Webhooks\"]\n  n8p -->|CDC / Outbox Relay| n7[\"SQS / HA RabbitMQ + DLQ\"]\n  n6 -->|RESP + TLS| n9[\"Redis Multi-AZ\"]\n  n6 -.->|Miss| n8r[\"RDS Read Replica\"]\n  n8p --> n8r\n  n7 -->|Consume| n10[\"Fulfillment Worker (Idempotent)\"]\n  n10 -->|HTTPS API| n12[\"Amazon SES\"]\n  n5 -.->|OTel| obs[\"Observability (Traces, Logs, Metrics)\"]\n  n6 -.->|OTel| obs\n  n10 -.->|OTel| obs",
                "improved_graph": {
                    "boundaries": [
                        {"id": "ib1", "name": "AWS VPC (Multi-AZ: us-east-1a / 1b)", "type": "vpc", "parent_id": None, "node_ids": ["in3", "in4", "in5", "in6", "in7", "in8p", "in8r", "in9", "in10", "inobs"]},
                    ],
                    "nodes": [
                        {"id": "in1", "label": "Web / Mobile", "sublabel": "Client Apps", "category": "client", "layer": "Presentation", "technology_hint": "SPA / Mobile", "boundary_id": None, "status": "unchanged"},
                        {"id": "in2", "label": "CloudFront + WAF", "sublabel": "UPGRADED: WAF + TLS", "category": "security", "layer": "Edge & Ingress", "technology_hint": "CloudFront + AWS WAF", "boundary_id": None, "status": "modified"},
                        {"id": "in3", "label": "API Gateway", "sublabel": "UPGRADED: Local JWKS", "category": "gateway", "layer": "Edge & Ingress", "technology_hint": "API Gateway + Rate Limit", "boundary_id": "ib1", "status": "modified"},
                        {"id": "in4", "label": "Auth Service", "sublabel": "OAuth2 / OIDC", "category": "identity", "layer": "Security & Identity", "technology_hint": "Identity Provider", "boundary_id": "ib1", "status": "unchanged"},
                        {"id": "in5", "label": "Order Service", "sublabel": "UPGRADED: Outbox + CB", "category": "service", "layer": "Application & Compute", "technology_hint": "Node.js (x3)", "boundary_id": "ib1", "status": "modified"},
                        {"id": "in6", "label": "Catalog Service", "sublabel": "Go REST API", "category": "service", "layer": "Application & Compute", "technology_hint": "Go", "boundary_id": "ib1", "status": "unchanged"},
                        {"id": "in8p", "label": "PostgreSQL Primary", "sublabel": "UPGRADED: Multi-AZ", "category": "database", "layer": "Data & Storage", "technology_hint": "RDS Multi-AZ + Proxy", "boundary_id": "ib1", "status": "modified"},
                        {"id": "in8r", "label": "Read Replica", "sublabel": "NEW: Catalog Reads", "category": "database", "layer": "Data & Storage", "technology_hint": "RDS Read Replica", "boundary_id": "ib1", "status": "added"},
                        {"id": "in9", "label": "Redis Multi-AZ", "sublabel": "UPGRADED: TLS + HA", "category": "cache", "layer": "Data & Storage", "technology_hint": "ElastiCache Redis", "boundary_id": "ib1", "status": "modified"},
                        {"id": "in7", "label": "HA Queue + DLQ", "sublabel": "UPGRADED: SQS/Quorum", "category": "queue", "layer": "Messaging & Events", "technology_hint": "SQS + SNS + DLQ", "boundary_id": "ib1", "status": "modified"},
                        {"id": "in10", "label": "Fulfillment Worker", "sublabel": "Idempotent Consumer", "category": "compute", "layer": "Application & Compute", "technology_hint": "Worker", "boundary_id": "ib1", "status": "modified"},
                        {"id": "inobs", "label": "Observability", "sublabel": "NEW: OTel + Alerts", "category": "observability", "layer": "Observability & Ops", "technology_hint": "OpenTelemetry / Grafana", "boundary_id": "ib1", "status": "added"},
                        {"id": "in11", "label": "Stripe API", "sublabel": "Charge + Webhooks", "category": "external", "layer": "External", "technology_hint": "Stripe", "boundary_id": None, "status": "modified"},
                        {"id": "in12", "label": "Amazon SES", "sublabel": "HTTPS API", "category": "external", "layer": "External", "technology_hint": "SES", "boundary_id": None, "status": "unchanged"},
                    ],
                    "edges": [
                        {"id": "ie1", "source": "in1", "target": "in2", "label": "HTTPS", "protocol": "HTTPS", "direction": "one-way", "style": "solid", "flow_kind": "sync"},
                        {"id": "ie2", "source": "in2", "target": "in3", "label": "HTTPS", "protocol": "HTTPS", "direction": "one-way", "style": "solid", "flow_kind": "sync"},
                        {"id": "ie3", "source": "in3", "target": "in4", "label": "JWKS Sync", "protocol": "HTTPS", "direction": "one-way", "style": "dashed", "flow_kind": "auth"},
                        {"id": "ie4", "source": "in3", "target": "in5", "label": "REST", "protocol": "HTTP/REST", "direction": "one-way", "style": "solid", "flow_kind": "sync"},
                        {"id": "ie5", "source": "in3", "target": "in6", "label": "REST", "protocol": "HTTP/REST", "direction": "one-way", "style": "solid", "flow_kind": "sync"},
                        {"id": "ie6", "source": "in5", "target": "in8p", "label": "SQL + Outbox", "protocol": "SQL/TLS", "direction": "one-way", "style": "solid", "flow_kind": "data"},
                        {"id": "ie7", "source": "in8p", "target": "in8r", "label": "Sync/Repl", "protocol": "Replication", "direction": "one-way", "style": "dashed", "flow_kind": "replication"},
                        {"id": "ie8", "source": "in8p", "target": "in7", "label": "Outbox Relay", "protocol": "AMQP/SQS", "direction": "one-way", "style": "dashed", "flow_kind": "async"},
                        {"id": "ie9", "source": "in6", "target": "in9", "label": "RESP+TLS", "protocol": "RESP/TLS", "direction": "one-way", "style": "solid", "flow_kind": "data"},
                        {"id": "ie10", "source": "in6", "target": "in8r", "label": "Cache Miss", "protocol": "SQL/TLS", "direction": "one-way", "style": "dashed", "flow_kind": "data"},
                        {"id": "ie11", "source": "in7", "target": "in10", "label": "Consume", "protocol": "SQS/AMQP", "direction": "one-way", "style": "dashed", "flow_kind": "async"},
                        {"id": "ie12", "source": "in5", "target": "in11", "label": "HTTPS + CB", "protocol": "HTTPS", "direction": "bidirectional", "style": "solid", "flow_kind": "sync"},
                        {"id": "ie13", "source": "in10", "target": "in12", "label": "SES API", "protocol": "HTTPS", "direction": "one-way", "style": "solid", "flow_kind": "sync"},
                        {"id": "ie14", "source": "in5", "target": "inobs", "label": "OTel", "protocol": "OTLP", "direction": "one-way", "style": "dotted", "flow_kind": "telemetry"},
                        {"id": "ie15", "source": "in6", "target": "inobs", "label": "OTel", "protocol": "OTLP", "direction": "one-way", "style": "dotted", "flow_kind": "telemetry"},
                        {"id": "ie16", "source": "in10", "target": "inobs", "label": "OTel", "protocol": "OTLP", "direction": "one-way", "style": "dotted", "flow_kind": "telemetry"},
                    ],
                },
            },
            "current_diagram_mermaid": "flowchart LR\n  n1[\"Web / Mobile\"] -->|HTTPS| n2[\"CloudFront CDN + TLS\"]\n  n2 -->|HTTPS| n3[\"API Gateway (REST + JWT)\"]\n  n3 -->|Verify JWT| n4[\"Auth Service (OAuth2/OIDC)\"]\n  n3 -->|REST| n5[\"Order Service (Node.js x3)\"]\n  n3 -->|REST| n6[\"Catalog Service (Go)\"]\n  n5 -->|SQL| n8[\"PostgreSQL RDS (Single-AZ)\"]\n  n6 -->|RESP| n9[\"Redis Cache\"]\n  n6 -.->|Miss| n8\n  n5 -.->|AMQP Event| n7[\"RabbitMQ (Single Broker)\"]\n  n7 -.->|Consume| n10[\"Fulfillment Worker\"]\n  n5 -->|HTTPS Charge| n11[\"Stripe API\"]\n  n10 -->|SMTP| n12[\"SES / SMTP\"]",
        },
        "question_states": {},
        "chat_history": [],
    }

