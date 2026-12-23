# ArchLens v2 — Architecture Diagram Intelligence

A production-ready web application that reads **any** architecture diagram format accurately using **real multimodal Vision AI models** (two-pass extraction + deep architectural analysis), explains **every single term** neatly and accurately, generates a **complete downloadable report** with sharp **review questions to ask**, and proposes **concrete structural improvements** — with every section cleanly separated.

## Universal Diagram Inputs

Accepts diagrams in **virtually any format**:
- **Images & Vectors:** `PNG`, `JPG`, `JPEG`, `WEBP`, `GIF`, `BMP`, `TIFF`, `AVIF`, `SVG` (auto-rasterized to crisp PNG), plus clipboard `Ctrl+V` paste
- **Multi-Page PDFs:** Native PDF vision on **Google Gemini** & **Anthropic Claude**, plus automatic high-res PNG page rendering via PDF.js for OpenAI / OpenRouter / Ollama
- **JSON Formats:** Structured graph JSON (`nodes`/`edges`), **Excalidraw JSON**, **OpenAPI / Swagger JSON**, **Terraform plan/state JSON**, generic JSON, and **ArchLens report JSON re-import**
- **Diagrams-as-Code & IaC:** **Mermaid**, **PlantUML**, **Draw.io / diagrams.net XML**, **Graphviz DOT**, **Docker Compose YAML**, **Kubernetes manifests**, **Terraform HCL**, **Markdown**, and plain English
- **Remote URL:** Server-side fetch with **SSRF protection** (blocks private, loopback, and link-local IPs)
- **Supporting Attachments:** Attach extra JSON/YAML/specs/notes alongside your primary diagram

## 12 Separate Sections

1. **Upload & Analyze** — Tabbed universal hub with live format auto-detection, supporting files, depth selector (`Concise` / `Thorough` / `Exhaustive`), 4-stage pipeline stepper, and a clearly labeled **Sample Demo**
2. **Overview** — Circular score gauge, read confidence, 6-pillar health radar, zoomable fullscreen original diagram, interactive reconstructed SVG/Mermaid graph (downloadable as `.svg`), strengths/gaps, assumptions & extraction uncertainties
3. **Components & Layers** — Filterable/searchable catalog with SPOF filter, sticky inspector panel (role, scaling, failure mode, security, upstream/downstream links, metrics, alternatives), boundaries table, edge table & CSV export
4. **Data & Control Flows** — Numbered step-by-step traces with path chips, protocols, sync/async badges, payloads & risk notes
5. **Term Glossary** — Complete dictionary explaining **every single term, acronym, protocol, pattern & service** with *Plain Explanation*, *Technical Definition*, *Role in This Diagram*, *Trade-offs & Pitfalls*, copy button, A–Z sort & CSV export
6. **Risk & Deep Analysis** — Pillar summary cards + severity filter across **Security**, **Reliability & SPOFs**, **Scalability**, **Data Consistency**, **Performance**, **Observability**, and **Cost & Efficiency**
7. **Questions to Ask** — Design-review checklist with *Why Ask This*, *What a Strong Answer Looks Like*, persistent reviewed checkboxes, meeting notes, custom question creation/deletion, Markdown copy & CSV export
8. **Structure Improvements** — Prioritized `P0–P3` roadmap, clickable **Effort vs. Impact Matrix** (jumps to card), Before/After comparison, trade-offs, implementation steps & side-by-side **Current vs. Proposed Improved Architecture Diagram**
9. **Ask the Diagram** — Live contextual follow-up Q&A chat grounded in the diagram & analysis
10. **Full Report & Export** — Toggle sections, live preview, **Print / Save PDF**, or download **HTML**, **Markdown (`.md`)**, **JSON**, and **CSV**
11. **History** — Local SQLite library (WAL mode) with search, rename, delete & **JSON report import**
12. **Model Settings** — Real provider setup for **Google Gemini**, **OpenAI**, **Anthropic Claude**, **OpenRouter**, and **Local Ollama** (with auto-detection) + live connection testing

## Real AI Providers

- **Google Gemini** (`gemini-2.5-flash`, `gemini-2.5-pro`, native PDF + image vision)
- **OpenAI** (`gpt-4o`, `gpt-4.1`, `gpt-4.1-mini`, `o4-mini`)
- **Anthropic Claude** (`claude-sonnet-4-20250514`, native PDF + image vision)
- **OpenRouter** (single key for Gemini, Claude, GPT-4o, Qwen-VL, etc.)
- **Local Ollama / OpenAI-Compatible** (`qwen2.5vl:7b`, `llama3.2-vision:11b`, `gemma3:12b` — zero API key required)

Zero fake/mock output is ever generated for uploaded diagrams — the backend strictly enforces a real API key or local endpoint and includes automatic retry/backoff and JSON repair.

## Run Locally

Zero third-party Python packages required (Python 3.10+ stdlib only):

```powershell
# Windows one-click launcher
.\start.bat

# Or directly with Python
python server.py
```

Open **http://127.0.0.1:8765**.

## Deploy to Cloud

### Docker
```bash
docker build -t archlens .
docker run -p 8765:8765 -e GEMINI_API_KEY="your-key" -v archlens_data:/data archlens
```

### Render (Blueprint Ready)
Push this repo to GitHub, open **Render → New → Blueprint**, select the repository (`render.yaml` is pre-configured), add your `GEMINI_API_KEY` (or OpenAI/Anthropic/OpenRouter key), and deploy!

### Railway (Blueprint Ready)
Connect the GitHub repository in **Railway** (`railway.json` + `Dockerfile` + health check on `/api/health` are pre-configured), set your API key env var, and deploy!

### Environment Variables
See [`.env.example`](.env.example): `GEMINI_API_KEY`, `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `OPENROUTER_API_KEY`, `PORT`, `ARCHLENS_HOST`, `ARCHLENS_DATA_DIR`.

## Run Tests

```bash
python -m py_compile ai_providers.py parsers.py prompts.py report_builder.py sample_data.py server.py
python -m unittest discover -s tests -v
```

## Security & Privacy
- API keys are stored strictly in `data/config.json` (git-ignored) or environment variables — never returned unmasked and never included in exported reports.
- Server adds `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, and `Permissions-Policy` headers, blocks SSRF on URL imports, and binds `127.0.0.1` by default locally (`0.0.0.0:$PORT` when deployed).

## License
MIT
