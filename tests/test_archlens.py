"""Comprehensive unit and API integration tests for ArchLens v2 (stdlib unittest)."""

from __future__ import annotations

import json
import os
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Use isolated temp data dir so tests never touch user data
_TMP_DIR = tempfile.TemporaryDirectory()
os.environ["ARCHLENS_DATA_DIR"] = _TMP_DIR.name

import ai_providers  # noqa: E402
import parsers  # noqa: E402
import report_builder  # noqa: E402
import sample_data  # noqa: E402
import server  # noqa: E402


class TestUniversalParsers(unittest.TestCase):
    def test_detect_mime_magic_bytes(self):
        self.assertEqual(parsers.detect_mime_from_bytes(b"\x89PNG\r\n\x1a\nrest"), "image/png")
        self.assertEqual(parsers.detect_mime_from_bytes(b"\xff\xd8\xff\xe0"), "image/jpeg")
        self.assertEqual(parsers.detect_mime_from_bytes(b"%PDF-1.7"), "application/pdf")
        self.assertEqual(parsers.detect_mime_from_bytes(b"RIFF\x00\x00\x00\x00WEBP"), "image/webp")
        self.assertEqual(parsers.detect_mime_from_bytes(b"<svg xmlns='x'></svg>"), "image/svg+xml")

    def test_parse_mermaid(self):
        res = parsers.analyze_text_input('flowchart LR\n  A["Client"] -->|HTTPS| B["API Gateway"]\n  B -.-> C["Queue"]')
        self.assertEqual(res["format"], "mermaid")
        self.assertGreaterEqual(len(res["nodes"]), 3)
        self.assertEqual(len(res["edges"]), 2)

    def test_parse_graph_json(self):
        raw = json.dumps({
            "nodes": [{"id": "n1", "label": "Web"}, {"id": "n2", "label": "DB"}],
            "edges": [{"source": "n1", "target": "n2", "protocol": "SQL"}],
        })
        res = parsers.analyze_text_input(raw, filename="arch.json")
        self.assertEqual(res["format"], "graph_json")
        self.assertEqual(len(res["nodes"]), 2)
        self.assertEqual(len(res["edges"]), 1)

    def test_parse_excalidraw_json(self):
        raw = json.dumps({
            "type": "excalidraw",
            "elements": [
                {"type": "rectangle", "id": "r1"},
                {"type": "text", "text": "API Gateway"},
                {"type": "arrow", "id": "a1"},
            ],
        })
        res = parsers.analyze_text_input(raw, filename="board.excalidraw.json")
        self.assertEqual(res["format"], "excalidraw_json")
        self.assertEqual(len(res["nodes"]), 1)

    def test_parse_openapi_json(self):
        raw = json.dumps({
            "openapi": "3.0.0",
            "info": {"title": "Orders API"},
            "servers": [{"url": "https://api.example.com"}],
            "paths": {"/orders": {}, "/health": {}},
        })
        res = parsers.analyze_text_input(raw)
        self.assertEqual(res["format"], "openapi_json")
        self.assertEqual(len(res["nodes"]), 2)

    def test_parse_drawio_xml(self):
        xml = """<mxfile><diagram><mxGraphModel><root>
          <mxCell id="0"/><mxCell id="1" parent="0"/>
          <mxCell id="2" value="Frontend" vertex="1"/>
          <mxCell id="3" value="Backend" vertex="1"/>
          <mxCell id="4" value="REST" edge="1" source="2" target="3"/>
        </root></mxGraphModel></diagram></mxfile>"""
        res = parsers.analyze_text_input(xml, filename="diagram.drawio")
        self.assertEqual(res["format"], "drawio_xml")
        self.assertEqual(len(res["nodes"]), 2)
        self.assertEqual(len(res["edges"]), 1)

    def test_parse_plantuml_and_dot_and_compose_and_k8s_and_tf(self):
        self.assertEqual(parsers.analyze_text_input("@startuml\ncomponent API\ndatabase DB\nAPI --> DB : SQL\n@enduml")["format"], "plantuml")
        self.assertEqual(parsers.analyze_text_input('digraph G { A -> B [label="gRPC"]; }')["format"], "graphviz_dot")
        self.assertEqual(parsers.analyze_text_input("services:\n  web:\n    image: nginx\n  db:\n    image: postgres")["format"], "docker_compose")
        self.assertEqual(parsers.analyze_text_input("apiVersion: v1\nkind: Service\nmetadata:\n  name: api")["format"], "kubernetes_yaml")
        self.assertEqual(parsers.analyze_text_input('resource "aws_s3_bucket" "data" {}')["format"], "terraform_hcl")

    def test_normalizers_handle_sparse_data(self):
        p1 = parsers.normalize_pass1({"nodes": [{"id": "n1"}, {"id": "n2"}], "edges": [{"source": "n1", "target": "n2"}, {"source": "n1", "target": "ghost"}]})
        self.assertEqual(len(p1["nodes"]), 2)
        self.assertEqual(len(p1["edges"]), 1)
        p2 = parsers.normalize_pass2({}, p1)
        self.assertIn("security", p2["analysis"])
        self.assertIn("overall_score", p2["overview"])


class TestSecurityAndAIHelpers(unittest.TestCase):
    def test_extract_json_object_fenced_and_trailing_comma(self):
        raw = 'Result:\n```json\n{"ok": true, "items": [1, 2,],}\n```'
        self.assertEqual(ai_providers.extract_json_object(raw), {"ok": True, "items": [1, 2]})

    def test_ssrf_blocks_localhost_and_private_ips(self):
        for bad in ("http://127.0.0.1:8765/api/config", "http://localhost/secret", "http://169.254.169.254/latest/meta-data/", "file:///etc/passwd"):
            with self.assertRaises(ValueError):
                server._validate_public_url(bad)


class TestReportsAndExports(unittest.TestCase):
    def test_markdown_html_csv_exports(self):
        smp = sample_data.get_sample_record()
        md = report_builder.build_markdown_report(smp)
        html_doc = report_builder.build_html_report(smp)
        csv_comp = report_builder.build_csv_export(smp, "components")
        csv_gloss = report_builder.build_csv_export(smp, "glossary")
        csv_qs = report_builder.build_csv_export(smp, "questions")
        self.assertIn("## 1. Executive Overview", md)
        self.assertIn("Complete Term Glossary", html_doc)
        self.assertNotIn("api_key", html_doc.lower())
        self.assertIn("API Gateway", csv_comp)
        self.assertIn("Plain Explanation", csv_gloss)
        self.assertIn("Question", csv_qs)


class TestLiveAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        server.init_db()
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.ArchLensHandler)
        cls.port = cls.httpd.server_address[1]
        cls.base = f"http://127.0.0.1:{cls.port}"
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def _get(self, path: str):
        with urllib.request.urlopen(f"{self.base}{path}", timeout=5) as r:
            return r.status, dict(r.headers), r.read().decode("utf-8")

    def _req(self, method: str, path: str, body: dict | None = None):
        data = json.dumps(body).encode("utf-8") if body is not None else None
        req = urllib.request.Request(
            f"{self.base}{path}",
            data=data,
            headers={"Content-Type": "application/json"},
            method=method,
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as r:
                return r.status, json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read().decode("utf-8"))

    def test_health_and_security_headers(self):
        st, headers, body = self._get("/api/health")
        self.assertEqual(st, 200)
        data = json.loads(body)
        self.assertTrue(data["ok"])
        self.assertTrue(data["db_ok"])
        self.assertEqual(headers.get("X-Content-Type-Options"), "nosniff")
        self.assertEqual(headers.get("X-Frame-Options"), "SAMEORIGIN")

    def test_static_assets_and_favicon(self):
        for path in ("/", "/styles.css", "/exports.js", "/diagram_renderer.js", "/views.js", "/app.js", "/favicon.svg"):
            st, _, body = self._get(path)
            self.assertEqual(st, 200, f"Failed: {path}")
            self.assertGreater(len(body), 100)

    def test_parse_preview_endpoint(self):
        st, data = self._req("POST", "/api/parse-preview", {"text": "flowchart LR\n  A --> B", "filename": "t.mmd"})
        self.assertEqual(st, 200)
        self.assertEqual(data["format"], "mermaid")

    def test_analyze_requires_real_key(self):
        st, data = self._req("POST", "/api/analyze", {"diagram_text": "A -> B", "provider": "gemini", "api_key": ""})
        self.assertEqual(st, 400)
        self.assertIn("API key", data.get("error", ""))

    def test_import_rename_questions_export_delete_lifecycle(self):
        smp = sample_data.get_sample_record()
        st, imp = self._req("POST", "/api/analyses/import-json", {"record": smp, "filename": "demo.json"})
        self.assertEqual(st, 201)
        aid = imp["id"]

        st, patched = self._req("PATCH", f"/api/analyses/{aid}", {"title": "Renamed Arch"})
        self.assertEqual(st, 200)
        self.assertEqual(patched["title"], "Renamed Arch")

        st, qs = self._req("POST", f"/api/analyses/{aid}/questions", {
            "question_id": "q1",
            "reviewed": True,
            "note": "Verified in design review",
            "new_question": {"question": "What is our DR region?", "category": "Reliability", "priority": "High"},
        })
        self.assertEqual(st, 200)
        self.assertTrue(qs["question_states"]["q1"]["reviewed"])
        custom_id = qs["custom_questions"][0]["id"]

        for fmt in ("md", "html", "json", "csv"):
            st, _, body = self._get(f"/api/analyses/{aid}/export?format={fmt}&kind=glossary")
            self.assertEqual(st, 200)
            self.assertGreater(len(body), 100)

        st, del_q = self._req("DELETE", f"/api/analyses/{aid}/questions/{custom_id}")
        self.assertEqual(st, 200)
        self.assertEqual(len(del_q["custom_questions"]), 0)

        st, _ = self._req("DELETE", f"/api/analyses/{aid}")
        self.assertEqual(st, 200)

    def test_ssrf_endpoint_blocked(self):
        st, data = self._req("POST", "/api/fetch-url", {"url": "http://127.0.0.1:8765/api/config"})
        self.assertEqual(st, 400)
        self.assertIn("blocked", data.get("error", "").lower())

    def test_auth_user_isolation_and_notifications(self):
        # Register User A & User B
        st, reg_a = self._req("POST", "/api/auth/register", {"email": "alice@example.com", "name": "Alice", "password": "Password123!"})
        self.assertEqual(st, 201)
        tok_a = reg_a["token"]

        st, reg_b = self._req("POST", "/api/auth/register", {"email": "bob@example.com", "name": "Bob", "password": "Password123!"})
        self.assertEqual(st, 201)
        tok_b = reg_b["token"]

        # Alice imports a private analysis
        smp = sample_data.get_sample_record()
        req = urllib.request.Request(
            f"{self.base}/api/analyses/import-json",
            data=json.dumps({"record": smp, "filename": "alice.json"}).encode("utf-8"),
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {tok_a}"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=5) as r:
            alice_arch = json.loads(r.read().decode("utf-8"))
        aid = alice_arch["id"]

        # Bob MUST get 403 Forbidden when accessing Alice's private analysis
        req_b = urllib.request.Request(f"{self.base}/api/analyses/{aid}", headers={"Authorization": f"Bearer {tok_b}"})
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req_b, timeout=5)
        self.assertEqual(ctx.exception.code, 403)

        # Notifications & audit logs endpoints work for Alice
        req_n = urllib.request.Request(f"{self.base}/api/notifications", headers={"Authorization": f"Bearer {tok_a}"})
        with urllib.request.urlopen(req_n, timeout=5) as r:
            self.assertEqual(r.status, 200)

        req_aud = urllib.request.Request(f"{self.base}/api/audit-logs", headers={"Authorization": f"Bearer {tok_a}"})
        with urllib.request.urlopen(req_aud, timeout=5) as r:
            self.assertEqual(r.status, 200)


if __name__ == "__main__":
    unittest.main()

