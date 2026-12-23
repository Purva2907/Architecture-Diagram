"""ArchLens v2 local server — hardened backend, universal diagram ingestion, and real 2-pass Vision AI."""

from __future__ import annotations

import base64
import ipaddress
import json
import mimetypes
import os
import re
import socket
import sqlite3
import ssl
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from ai_providers import PROVIDERS, ProviderError, call_model, extract_json_object, test_connection
from auth import (
    check_rate_limit,
    create_password_reset,
    get_user_by_token,
    login_user,
    logout_session,
    register_user,
    reset_password_with_token,
)
from db import DATA_DIR, DB_LOCK, add_notification, connect_db, init_db, log_audit, now_iso
from parsers import (
    analyze_text_input,
    build_preparse_context,
    detect_mime_from_bytes,
    extract_text_from_data_url,
    normalize_pass1,
    normalize_pass2,
)
from prompts import (
    PASS1_SYSTEM_PROMPT,
    PASS1_USER_PROMPT,
    PASS2_SYSTEM_PROMPT,
    PASS2_USER_PROMPT_TEMPLATE,
    QA_SYSTEM_PROMPT,
)
from report_builder import ALL_SECTIONS, build_csv_export, build_html_report, build_markdown_report
from sample_data import get_sample_record

ROOT = Path(__file__).resolve().parent
STATIC_DIR = ROOT / "static"
CONFIG_PATH = DATA_DIR / "config.json"

JOBS_LOCK = threading.Lock()
JOBS: dict[str, dict[str, Any]] = {}
MAX_JOBS_KEPT = 50
START_TIME = time.time()


def _now_iso() -> str:
    return now_iso()


def _connect_db() -> sqlite3.Connection:
    return connect_db()


def _load_config() -> dict[str, Any]:
    default = {
        "active_provider": "gemini",
        "providers": {
            pid: {
                "api_key": "",
                "model": meta["default_model"],
                "base_url": meta["base_url"],
            }
            for pid, meta in PROVIDERS.items()
        },
        "detail_level": "thorough",
        "temperature": 0.15,
    }
    if CONFIG_PATH.exists():
        try:
            stored = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            if isinstance(stored, dict):
                default["active_provider"] = stored.get("active_provider", default["active_provider"])
                default["detail_level"] = stored.get("detail_level", default["detail_level"])
                default["temperature"] = float(stored.get("temperature", default["temperature"]))
                for pid, pcfg in (stored.get("providers") or {}).items():
                    if pid in default["providers"] and isinstance(pcfg, dict):
                        default["providers"][pid].update(pcfg)
        except Exception:
            pass

    env_map = {
        "gemini": ("GEMINI_API_KEY", "GOOGLE_API_KEY"),
        "openai": ("OPENAI_API_KEY",),
        "anthropic": ("ANTHROPIC_API_KEY",),
        "openrouter": ("OPENROUTER_API_KEY",),
    }
    for pid, env_names in env_map.items():
        if not default["providers"][pid].get("api_key"):
            for ename in env_names:
                val = os.environ.get(ename, "").strip()
                if val:
                    default["providers"][pid]["api_key"] = val
                    break
    return default


def _save_config(cfg: dict[str, Any]) -> None:
    tmp = CONFIG_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    tmp.replace(CONFIG_PATH)


def _mask_config(cfg: dict[str, Any]) -> dict[str, Any]:
    masked = {
        "active_provider": cfg.get("active_provider", "gemini"),
        "detail_level": cfg.get("detail_level", "thorough"),
        "temperature": cfg.get("temperature", 0.15),
        "providers": {},
        "provider_meta": PROVIDERS,
    }
    for pid, meta in PROVIDERS.items():
        pcfg = (cfg.get("providers") or {}).get(pid, {})
        key = str(pcfg.get("api_key") or "")
        masked["providers"][pid] = {
            "has_key": bool(key),
            "key_preview": (key[:4] + "…" + key[-4:]) if len(key) > 10 else ("••••" if key else ""),
            "model": pcfg.get("model") or meta["default_model"],
            "base_url": pcfg.get("base_url") or meta["base_url"],
        }
    return masked


def _parse_data_url(data_url: str, filename: str = "") -> tuple[bytes, str]:
    match = re.match(r"^data:([^;,]*);base64,(.+)$", data_url, re.DOTALL)
    if not match:
        raise ValueError("Invalid data URL format for uploaded file.")
    declared = match.group(1).strip().lower()
    raw = base64.b64decode(match.group(2))
    mime = detect_mime_from_bytes(raw, filename=filename, declared=declared)
    return raw, mime


def _validate_public_url(url: str) -> str:
    """Block SSRF against loopback, private, link-local, and non-HTTP(S) schemes."""
    parsed = urllib.parse.urlparse(url.strip())
    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only http:// and https:// URLs are supported.")
    host = parsed.hostname
    if not host:
        raise ValueError("Invalid URL hostname.")
    if host.lower() in ("localhost", "localhost.localdomain"):
        raise ValueError("Private/local hostnames are not allowed.")
    try:
        infos = socket.getaddrinfo(host, None)
    except socket.gaierror as exc:
        raise ValueError(f"Could not resolve hostname: {exc}") from exc
    for info in infos:
        ip_str = info[4][0]
        ip = ipaddress.ip_address(ip_str)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved or ip.is_unspecified:
            raise ValueError(f"Access to private/internal IP ({ip_str}) is blocked for security.")
    return url.strip()


def _safe_fetch_url(url: str, max_bytes: int = 12 * 1024 * 1024) -> dict[str, Any]:
    safe_url = _validate_public_url(url)
    req = urllib.request.Request(
        safe_url,
        headers={"User-Agent": "ArchLens/2.0 (Architecture Diagram Importer)"},
    )
    ctx = ssl.create_default_context()
    with urllib.request.urlopen(req, timeout=20, context=ctx) as resp:
        raw = resp.read(max_bytes + 1)
        if len(raw) > max_bytes:
            raise ValueError("Remote file exceeds 12 MB size limit.")
        ct = (resp.headers.get("Content-Type") or "").split(";")[0].strip().lower()
    fname = urllib.parse.urlparse(safe_url).path.rsplit("/", 1)[-1] or "imported-diagram"
    mime = detect_mime_from_bytes(raw, filename=fname, declared=ct)
    if mime.startswith("image/") or mime == "application/pdf":
        data_url = f"data:{mime};base64,{base64.b64encode(raw).decode('ascii')}"
        return {
            "kind": "binary",
            "name": fname,
            "mime": mime,
            "size": len(raw),
            "data_url": data_url,
            "text": raw.decode("utf-8", errors="replace") if mime == "image/svg+xml" else "",
        }
    text = raw.decode("utf-8", errors="replace")
    parsed = analyze_text_input(text, filename=fname)
    return {
        "kind": "text",
        "name": fname,
        "mime": mime,
        "size": len(raw),
        "text": text,
        "preview": parsed,
    }


def _db_row_to_record(row: sqlite3.Row) -> dict[str, Any]:
    keys = row.keys()
    return {
        "id": row["id"],
        "user_id": row["user_id"] if "user_id" in keys else None,
        "title": row["title"],
        "is_sample": bool(row["is_sample"]),
        "provider": row["provider"],
        "model": row["model"],
        "detail_level": row["detail_level"],
        "mime_type": row["mime_type"],
        "image_data_url": row["image_data_url"],
        "user_context": row["user_context"] or "",
        "diagram_text": row["diagram_text"] or "",
        "pass1": json.loads(row["pass1_json"]),
        "pass2": json.loads(row["pass2_json"]),
        "question_states": json.loads(row["question_states_json"] or "{}"),
        "custom_questions": json.loads(row["custom_questions_json"] or "[]"),
        "chat_history": json.loads(row["chat_history_json"] or "[]"),
        "created_at": row["created_at"],
        "source_type": row["source_type"] if "source_type" in keys else "image",
        "source_filename": row["source_filename"] if "source_filename" in keys else "",
        "attachments_meta": json.loads(row["attachments_meta_json"] or "[]") if "attachments_meta_json" in keys else [],
        "duration_ms": row["duration_ms"] if "duration_ms" in keys else 0,
    }


def _get_analysis(analysis_id: str) -> dict[str, Any] | None:
    with DB_LOCK:
        conn = _connect_db()
        try:
            row = conn.execute("SELECT * FROM analyses WHERE id = ?", (analysis_id,)).fetchone()
            if row:
                return _db_row_to_record(row)
        finally:
            conn.close()
    if analysis_id == "sample-ecommerce-v1":
        return get_sample_record()
    return None


def _save_analysis(record: dict[str, Any]) -> None:
    with DB_LOCK:
        conn = _connect_db()
        try:
            conn.execute(
                """
                INSERT OR REPLACE INTO analyses (
                    id, user_id, title, is_sample, provider, model, detail_level,
                    mime_type, image_data_url, user_context, diagram_text,
                    pass1_json, pass2_json, question_states_json,
                    custom_questions_json, chat_history_json, created_at,
                    source_type, source_filename, attachments_meta_json, duration_ms
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record["id"],
                    record.get("user_id"),
                    record["title"],
                    1 if record.get("is_sample") else 0,
                    record.get("provider", ""),
                    record.get("model", ""),
                    record.get("detail_level", "thorough"),
                    record.get("mime_type", ""),
                    record.get("image_data_url", ""),
                    record.get("user_context", ""),
                    record.get("diagram_text", ""),
                    json.dumps(record["pass1"]),
                    json.dumps(record["pass2"]),
                    json.dumps(record.get("question_states") or {}),
                    json.dumps(record.get("custom_questions") or []),
                    json.dumps(record.get("chat_history") or []),
                    record.get("created_at") or _now_iso(),
                    record.get("source_type", "image"),
                    record.get("source_filename", ""),
                    json.dumps(record.get("attachments_meta") or []),
                    int(record.get("duration_ms") or 0),
                ),
            )
            conn.commit()
        finally:
            conn.close()


def _prune_jobs() -> None:
    """Prevent unbounded memory growth in long-running deployments."""
    with JOBS_LOCK:
        if len(JOBS) <= MAX_JOBS_KEPT:
            return
        finished = [
            (jid, j.get("completed_at") or j.get("started_at") or "")
            for jid, j in JOBS.items()
            if j.get("status") in ("completed", "failed")
        ]
        finished.sort(key=lambda x: x[1])
        excess = len(JOBS) - MAX_JOBS_KEPT
        for jid, _ in finished[:excess]:
            JOBS.pop(jid, None)


def _update_job(job_id: str, **fields: Any) -> None:
    with JOBS_LOCK:
        if job_id in JOBS:
            JOBS[job_id].update(fields)
    if fields.get("status") in ("completed", "failed"):
        _prune_jobs()


def _extract_or_repair_json(
    raw_text: str,
    *,
    provider: str,
    model: str,
    api_key: str,
    base_url: str,
) -> dict[str, Any]:
    """Parse JSON object from LLM output, with one automatic repair pass if needed."""
    try:
        return extract_json_object(raw_text)
    except ProviderError:
        repaired = call_model(
            provider=provider,
            model=model,
            api_key=api_key,
            base_url=base_url,
            system_prompt="You repair malformed JSON. Return ONLY the single valid repaired JSON object with no prose or markdown fences.",
            user_prompt=f"Fix this JSON so it parses cleanly without losing any content:\n\n{raw_text[:28000]}",
            expect_json=True,
            temperature=0.0,
            max_tokens=16384,
        )
        return extract_json_object(repaired)


def _run_analysis_job(
    job_id: str,
    *,
    image_data_url: str,
    source_filename: str,
    source_type: str,
    diagram_text: str,
    attachments: list[dict[str, Any]],
    user_context: str,
    provider: str,
    model: str,
    api_key: str,
    base_url: str,
    detail_level: str,
    temperature: float,
    user_id: str | None = None,
) -> None:
    started = time.time()
    try:
        image_bytes: bytes | None = None
        mime_type = ""
        combined_text_parts: list[str] = []
        attachments_meta: list[dict[str, Any]] = []

        if diagram_text.strip():
            combined_text_parts.append(diagram_text.strip())

        if image_data_url:
            raw, detected_mime = _parse_data_url(image_data_url, filename=source_filename)
            if detected_mime.startswith("image/") and detected_mime != "image/svg+xml":
                image_bytes = raw
                mime_type = detected_mime
            elif detected_mime == "application/pdf":
                if PROVIDERS[provider]["supports_pdf"]:
                    image_bytes = raw
                    mime_type = detected_mime
                else:
                    raise ProviderError(
                        f"{PROVIDERS[provider]['name']} does not accept raw PDF binaries. In the PDF tab, let ArchLens render the PDF page to PNG automatically (or switch to Google Gemini / Anthropic Claude for native PDF reading)."
                    )
            else:
                # SVG / JSON / XML / YAML / Mermaid / Text uploaded as file!
                decoded = raw.decode("utf-8", errors="replace")
                combined_text_parts.append(f"--- FILE: {source_filename or 'uploaded-source'} ({detected_mime}) ---\n{decoded}")
                mime_type = detected_mime

        # Process any extra supporting attachments (text, JSON, YAML, XML, code)
        for att in attachments:
            aname = str(att.get("name") or "attachment")
            aurl = str(att.get("data_url") or "")
            atext = str(att.get("text") or "")
            if aurl:
                txt, amime = extract_text_from_data_url(aurl)
                if not amime.startswith("image/") and amime != "application/pdf" and txt:
                    combined_text_parts.append(f"--- ATTACHMENT: {aname} ({amime}) ---\n{txt[:40000]}")
                    attachments_meta.append({"name": aname, "mime": amime, "size": len(txt)})
            elif atext:
                combined_text_parts.append(f"--- ATTACHMENT: {aname} ---\n{atext[:40000]}")
                attachments_meta.append({"name": aname, "mime": "text/plain", "size": len(atext)})

        full_text = "\n\n".join(combined_text_parts).strip()

        # Pre-parse structured inputs (Mermaid, Draw.io XML, Graph JSON, Excalidraw, OpenAPI, K8s, Compose, Terraform)
        preparsed = analyze_text_input(full_text, filename=source_filename) if full_text else {}
        preparse_hints = build_preparse_context(preparsed)

        _update_job(
            job_id,
            status="running",
            stage="pass1",
            progress=18,
            detected_format=preparsed.get("label") or mime_type or source_type,
            message=f"Pass 1/2: Reading {preparsed.get('label') or 'diagram'} with {model}...",
        )

        p1_prompt = PASS1_USER_PROMPT
        if preparse_hints:
            p1_prompt += f"\n\n{preparse_hints}"
        if full_text:
            p1_prompt += f"\n\nDIAGRAM SOURCE / TEXT / JSON / CODE:\n```\n{full_text[:60000]}\n```"
        if user_context.strip():
            p1_prompt += f"\n\nUSER CONTEXT:\n{user_context.strip()}"

        pass1_raw = call_model(
            provider=provider,
            model=model,
            api_key=api_key,
            base_url=base_url,
            system_prompt=PASS1_SYSTEM_PROMPT,
            user_prompt=p1_prompt,
            image_bytes=image_bytes,
            mime_type=mime_type if image_bytes else None,
            expect_json=True,
            temperature=min(temperature, 0.15),
            max_tokens=16384,
        )
        pass1 = normalize_pass1(
            _extract_or_repair_json(pass1_raw, provider=provider, model=model, api_key=api_key, base_url=base_url)
        )

        node_count = len(pass1["nodes"])
        edge_count = len(pass1["edges"])
        _update_job(
            job_id,
            stage="pass2",
            progress=56,
            message=f"Pass 2/2: Extracted {node_count} components & {edge_count} connections. Building glossary, analysis, questions & roadmap...",
            pass1_preview={
                "diagram_title": pass1.get("diagram_title", ""),
                "nodes": node_count,
                "edges": edge_count,
                "confidence": pass1.get("extraction_confidence", 0),
                "format": preparsed.get("label") or mime_type or source_type,
            },
        )

        pass2_prompt = PASS2_USER_PROMPT_TEMPLATE.format(
            detail_level=detail_level,
            user_context=user_context.strip() or "None provided.",
            pass1_json=json.dumps(pass1, indent=2),
        )
        if full_text:
            pass2_prompt += f"\n\nORIGINAL DIAGRAM TEXT/JSON/CODE:\n```\n{full_text[:45000]}\n```"

        pass2_raw = call_model(
            provider=provider,
            model=model,
            api_key=api_key,
            base_url=base_url,
            system_prompt=PASS2_SYSTEM_PROMPT,
            user_prompt=pass2_prompt,
            image_bytes=image_bytes,
            mime_type=mime_type if image_bytes else None,
            expect_json=True,
            temperature=temperature,
            max_tokens=16384,
        )
        pass2 = normalize_pass2(
            _extract_or_repair_json(pass2_raw, provider=provider, model=model, api_key=api_key, base_url=base_url),
            pass1,
        )

        _update_job(job_id, stage="saving", progress=92, message="Saving structured report & diagram history...")

        duration_ms = int((time.time() - started) * 1000)
        title = pass2["overview"].get("title") or pass1.get("diagram_title") or source_filename or "Analyzed Architecture"
        analysis_id = f"arch-{uuid.uuid4().hex[:12]}"
        record = {
            "id": analysis_id,
            "user_id": user_id,
            "title": title,
            "is_sample": False,
            "provider": provider,
            "model": model,
            "detail_level": detail_level,
            "mime_type": mime_type or (preparsed.get("format") or "text/plain"),
            "source_type": source_type or preparsed.get("format") or "image",
            "source_filename": source_filename,
            "image_data_url": image_data_url if (image_data_url and (mime_type.startswith("image/") or mime_type == "application/pdf")) else "",
            "user_context": user_context,
            "diagram_text": full_text[:80000],
            "attachments_meta": attachments_meta,
            "pass1": pass1,
            "pass2": pass2,
            "question_states": {},
            "custom_questions": [],
            "chat_history": [],
            "duration_ms": duration_ms,
            "created_at": _now_iso(),
        }
        _save_analysis(record)
        add_notification(user_id, "Analysis Complete", f"Finished analyzing '{title}' ({node_count} components).", "success")
        log_audit(user_id, "analysis.complete", analysis_id, details={"provider": provider, "model": model, "nodes": node_count})

        _update_job(
            job_id,
            status="completed",
            stage="done",
            progress=100,
            message=f"Analysis complete in {duration_ms / 1000:.1f}s!",
            analysis_id=analysis_id,
            duration_ms=duration_ms,
            completed_at=_now_iso(),
        )
    except Exception as exc:
        _update_job(
            job_id,
            status="failed",
            stage="error",
            progress=100,
            error=str(exc),
            message=f"Analysis failed: {exc}",
        )


class ArchLensHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        pass

    def _client_ip(self) -> str:
        return self.client_address[0] if self.client_address else ""

    def _session_token(self) -> str:
        auth_hdr = self.headers.get("Authorization") or ""
        if auth_hdr.lower().startswith("bearer "):
            return auth_hdr[7:].strip()
        cookie_hdr = self.headers.get("Cookie") or ""
        for part in cookie_hdr.split(";"):
            k, _, v = part.strip().partition("=")
            if k == "archlens_session":
                return v.strip()
        return ""

    def _current_user(self) -> dict[str, Any] | None:
        return get_user_by_token(self._session_token())

    def _can_access_record(self, rec: dict[str, Any], user: dict[str, Any] | None) -> bool:
        if rec.get("is_sample"):
            return True
        owner = rec.get("user_id")
        if owner is None:
            return user is None
        if not user:
            return False
        return owner == user["id"] or user.get("role") == "admin"

    def _add_security_headers(self) -> None:
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "SAMEORIGIN")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        self.send_header("Cache-Control", "no-store")

    def do_HEAD(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/health":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self._add_security_headers()
            self.end_headers()
            return
        self.send_response(200)
        self._add_security_headers()
        self.end_headers()

    def _send_json(self, data: Any, status: int = 200) -> None:
        raw = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self._add_security_headers()
        self.end_headers()
        self.wfile.write(raw)

    def _send_bytes(self, data: bytes, content_type: str, filename: str | None = None, status: int = 200) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        if filename:
            safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", filename)
            self.send_header("Content-Disposition", f'attachment; filename="{safe_name}"')
        self._add_security_headers()
        self.end_headers()
        self.wfile.write(data)

    def _read_json_body(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length") or "0")
        if length <= 0:
            return {}
        if length > 45 * 1024 * 1024:
            raise ValueError("Request payload exceeds 45 MB limit.")
        raw = self.rfile.read(length)
        obj = json.loads(raw.decode("utf-8"))
        return obj if isinstance(obj, dict) else {}

    def _serve_static(self, rel_path: str) -> None:
        if not rel_path or rel_path == "/":
            rel_path = "index.html"
        target = (STATIC_DIR / rel_path.lstrip("/")).resolve()
        if not str(target).startswith(str(STATIC_DIR.resolve())) or not target.is_file():
            target = STATIC_DIR / "index.html"
        mime, _ = mimetypes.guess_type(str(target))
        data = target.read_bytes()
        ct = mime or "application/octet-stream"
        if ct.startswith("text/") or str(target).endswith((".js", ".css", ".html")):
            ct = f"{ct}; charset=utf-8"
        self._send_bytes(data, ct)

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)

        try:
            if path == "/favicon.ico":
                target = STATIC_DIR / "favicon.svg"
                if target.is_file():
                    self._send_bytes(target.read_bytes(), "image/svg+xml")
                    return
                self.send_response(204)
                self.end_headers()
                return

            if path == "/api/health":
                db_ok = True
                try:
                    with DB_LOCK:
                        conn = _connect_db()
                        conn.execute("SELECT 1").fetchone()
                        conn.close()
                except Exception:
                    db_ok = False
                cfg = _load_config()
                active = cfg.get("active_provider", "gemini")
                has_key = bool((cfg.get("providers") or {}).get(active, {}).get("api_key"))
                self._send_json(
                    {
                        "ok": db_ok,
                        "app": "ArchLens",
                        "version": "2.0",
                        "db_ok": db_ok,
                        "active_provider": active,
                        "model_configured": has_key or not PROVIDERS.get(active, {}).get("requires_key", True),
                        "uptime_seconds": int(time.time() - START_TIME),
                        "time": _now_iso(),
                    },
                    200 if db_ok else 503,
                )
                return

            if path == "/api/auth/me":
                user = self._current_user()
                self._send_json({"authenticated": bool(user), "user": user})
                return

            if path == "/api/notifications":
                user = self._current_user()
                uid = user["id"] if user else None
                with DB_LOCK:
                    conn = _connect_db()
                    try:
                        if uid:
                            rows = conn.execute("SELECT * FROM notifications WHERE user_id = ? ORDER BY created_at DESC LIMIT 30", (uid,)).fetchall()
                        else:
                            rows = conn.execute("SELECT * FROM notifications WHERE user_id IS NULL ORDER BY created_at DESC LIMIT 30").fetchall()
                    finally:
                        conn.close()
                items = [dict(r) for r in rows]
                unread = sum(1 for x in items if not x.get("is_read"))
                self._send_json({"items": items, "unread": unread})
                return

            if path == "/api/audit-logs":
                user = self._current_user()
                if not user:
                    self._send_json({"error": "Authentication required."}, 401)
                    return
                with DB_LOCK:
                    conn = _connect_db()
                    try:
                        if user.get("role") == "admin":
                            rows = conn.execute("SELECT * FROM audit_logs ORDER BY created_at DESC LIMIT 50").fetchall()
                        else:
                            rows = conn.execute("SELECT * FROM audit_logs WHERE user_id = ? ORDER BY created_at DESC LIMIT 50", (user["id"],)).fetchall()
                    finally:
                        conn.close()
                self._send_json({"items": [dict(r) for r in rows]})
                return

            if path == "/api/config":
                self._send_json(_mask_config(_load_config()))
                return

            if path == "/api/ollama/models":
                cfg = _load_config()
                base = (query.get("base_url") or [cfg["providers"]["ollama"]["base_url"]])[0].rstrip("/")
                tags_url = re.sub(r"/v1/?$", "", base) + "/api/tags"
                try:
                    with urllib.request.urlopen(tags_url, timeout=4) as r:
                        data = json.loads(r.read().decode("utf-8"))
                    models = [m.get("name") for m in (data.get("models") or []) if m.get("name")]
                    self._send_json({"ok": True, "models": models})
                except Exception as exc:
                    self._send_json({"ok": False, "models": [], "error": f"Ollama not reachable at {tags_url}: {exc}"})
                return

            if path == "/api/sample":
                self._send_json(_get_analysis("sample-ecommerce-v1"))
                return

            if path == "/api/analyses":
                user = self._current_user()
                with DB_LOCK:
                    conn = _connect_db()
                    try:
                        if user:
                            rows = conn.execute(
                                "SELECT id, title, is_sample, provider, model, detail_level, mime_type, source_type, source_filename, image_data_url, pass1_json, pass2_json, duration_ms, created_at FROM analyses WHERE user_id = ? ORDER BY created_at DESC",
                                (user["id"],),
                            ).fetchall()
                        else:
                            rows = conn.execute(
                                "SELECT id, title, is_sample, provider, model, detail_level, mime_type, source_type, source_filename, image_data_url, pass1_json, pass2_json, duration_ms, created_at FROM analyses WHERE user_id IS NULL ORDER BY created_at DESC"
                            ).fetchall()
                    finally:
                        conn.close()
                items = []
                for r in rows:
                    p1 = json.loads(r["pass1_json"] or "{}")
                    p2 = json.loads(r["pass2_json"] or "{}")
                    items.append(
                        {
                            "id": r["id"],
                            "title": r["title"],
                            "is_sample": bool(r["is_sample"]),
                            "provider": r["provider"],
                            "model": r["model"],
                            "detail_level": r["detail_level"],
                            "mime_type": r["mime_type"],
                            "source_type": r["source_type"] or "image",
                            "source_filename": r["source_filename"] or "",
                            "duration_ms": r["duration_ms"] or 0,
                            "thumbnail_url": r["image_data_url"] if len(r["image_data_url"] or "") < 4_500_000 else "",
                            "created_at": r["created_at"],
                            "nodes_count": len(p1.get("nodes") or []),
                            "edges_count": len(p1.get("edges") or []),
                            "glossary_count": len(p2.get("glossary") or []),
                            "questions_count": len(p2.get("questions_to_ask") or []),
                            "improvements_count": len(((p2.get("improvements") or {}).get("items")) or []),
                            "score": (p2.get("overview") or {}).get("overall_score"),
                        }
                    )
                self._send_json({"items": items})
                return

            m_job = re.match(r"^/api/jobs/([^/]+)$", path)
            if m_job:
                job_id = m_job.group(1)
                with JOBS_LOCK:
                    job = JOBS.get(job_id)
                if not job:
                    self._send_json({"error": "Job not found."}, 404)
                    return
                self._send_json(job)
                return

            m_export = re.match(r"^/api/analyses/([^/]+)/export$", path)
            if m_export:
                aid = m_export.group(1)
                fmt = (query.get("format") or ["md"])[0].lower()
                kind = (query.get("kind") or ["components"])[0].lower()
                raw_sections = (query.get("sections") or [",".join(ALL_SECTIONS)])[0]
                include_sections = [s.strip() for s in raw_sections.split(",") if s.strip() in ALL_SECTIONS]
                rec = _get_analysis(aid)
                if not rec:
                    self._send_json({"error": "Analysis not found."}, 404)
                    return
                all_qs = list((rec.get("pass2") or {}).get("questions_to_ask") or []) + list(rec.get("custom_questions") or [])
                rec_copy = dict(rec)
                rec_copy["pass2"] = dict(rec.get("pass2") or {})
                rec_copy["pass2"]["questions_to_ask"] = all_qs
                slug = re.sub(r"[^a-zA-Z0-9]+", "-", rec.get("title") or "architecture").strip("-").lower() or "architecture"

                if fmt == "json":
                    self._send_bytes(json.dumps(rec_copy, indent=2).encode("utf-8"), "application/json; charset=utf-8", f"{slug}-report.json")
                elif fmt == "html":
                    html_doc = build_html_report(rec_copy, include_sections, rec.get("question_states") or {})
                    self._send_bytes(html_doc.encode("utf-8"), "text/html; charset=utf-8", f"{slug}-report.html")
                elif fmt == "csv":
                    csv_doc = build_csv_export(rec_copy, kind=kind, question_states=rec.get("question_states") or {})
                    self._send_bytes(csv_doc.encode("utf-8-sig"), "text/csv; charset=utf-8", f"{slug}-{kind}.csv")
                else:
                    md_doc = build_markdown_report(rec_copy, include_sections, rec.get("question_states") or {})
                    self._send_bytes(md_doc.encode("utf-8"), "text/markdown; charset=utf-8", f"{slug}-report.md")
                return

            m_get = re.match(r"^/api/analyses/([^/]+)$", path)
            if m_get:
                rec = _get_analysis(m_get.group(1))
                if not rec:
                    self._send_json({"error": "Analysis not found."}, 404)
                    return
                if not self._can_access_record(rec, self._current_user()):
                    self._send_json({"error": "Forbidden"}, 403)
                    return
                self._send_json(rec)
                return

            if path.startswith("/api/"):
                self._send_json({"error": f"Unknown API endpoint: {path}"}, 404)
                return

            self._serve_static(path)
        except Exception as exc:
            self._send_json({"error": str(exc)}, 500)

    def do_POST(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        try:
            body = self._read_json_body()

            if path == "/api/auth/register":
                if not check_rate_limit(f"reg:{self._client_ip()}", limit=10, window_sec=60):
                    self._send_json({"error": "Too many registration attempts. Please wait a minute."}, 429)
                    return
                res = register_user(str(body.get("email") or ""), str(body.get("name") or ""), str(body.get("password") or ""), self._client_ip())
                raw = json.dumps(res).encode("utf-8")
                self.send_response(201)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.send_header("Set-Cookie", f"archlens_session={res['token']}; Path=/; HttpOnly; SameSite=Lax; Max-Age=1209600")
                self._add_security_headers()
                self.end_headers()
                self.wfile.write(raw)
                return

            if path == "/api/auth/login":
                if not check_rate_limit(f"login:{self._client_ip()}", limit=15, window_sec=60):
                    self._send_json({"error": "Too many login attempts. Please wait a minute."}, 429)
                    return
                res = login_user(str(body.get("email") or ""), str(body.get("password") or ""), self._client_ip())
                raw = json.dumps(res).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.send_header("Set-Cookie", f"archlens_session={res['token']}; Path=/; HttpOnly; SameSite=Lax; Max-Age=1209600")
                self._add_security_headers()
                self.end_headers()
                self.wfile.write(raw)
                return

            if path == "/api/auth/logout":
                logout_session(self._session_token())
                raw = json.dumps({"ok": True}).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.send_header("Set-Cookie", "archlens_session=; Path=/; HttpOnly; Max-Age=0")
                self._add_security_headers()
                self.end_headers()
                self.wfile.write(raw)
                return

            if path == "/api/auth/forgot-password":
                email = str(body.get("email") or "")
                token = create_password_reset(email)
                # Never expose reset token in production if email is configured; for local dev return notice
                self._send_json({"ok": True, "message": "If an account exists for that email, a password reset token has been generated.", "dev_reset_token": token if os.environ.get("ARCHLENS_DEV_RESET") == "1" else None})
                return

            if path == "/api/auth/reset-password":
                reset_password_with_token(str(body.get("token") or ""), str(body.get("new_password") or ""))
                self._send_json({"ok": True, "message": "Password updated. You can now sign in."})
                return

            if path == "/api/notifications/read":
                user = self._current_user()
                uid = user["id"] if user else None
                with DB_LOCK:
                    conn = _connect_db()
                    try:
                        if uid:
                            conn.execute("UPDATE notifications SET is_read = 1 WHERE user_id = ?", (uid,))
                        else:
                            conn.execute("UPDATE notifications SET is_read = 1 WHERE user_id IS NULL")
                        conn.commit()
                    finally:
                        conn.close()
                self._send_json({"ok": True})
                return

            if path == "/api/parse-preview":
                text = str(body.get("text") or "")
                filename = str(body.get("filename") or "")
                self._send_json(analyze_text_input(text, filename=filename))
                return

            if path == "/api/fetch-url":
                url = str(body.get("url") or "").strip()
                if not url:
                    self._send_json({"error": "Please provide a URL."}, 400)
                    return
                result = _safe_fetch_url(url)
                self._send_json(result)
                return

            if path == "/api/analyses/import-json":
                payload = body.get("record") or body
                if not isinstance(payload, dict) or "pass1" not in payload or "pass2" not in payload:
                    self._send_json({"error": "Invalid ArchLens report JSON (expected pass1 and pass2 keys)."}, 400)
                    return
                p1 = normalize_pass1(payload["pass1"])
                p2 = normalize_pass2(payload["pass2"], p1)
                new_id = f"imp-{uuid.uuid4().hex[:10]}"
                user = self._current_user()
                rec = {
                    "id": new_id,
                    "user_id": user["id"] if user else None,
                    "title": str(payload.get("title") or p2["overview"].get("title") or "Imported Architecture"),
                    "is_sample": False,
                    "provider": str(payload.get("provider") or "imported"),
                    "model": str(payload.get("model") or "json-report"),
                    "detail_level": str(payload.get("detail_level") or "thorough"),
                    "mime_type": str(payload.get("mime_type") or "application/json"),
                    "source_type": "imported_json",
                    "source_filename": str(body.get("filename") or "imported-report.json"),
                    "image_data_url": str(payload.get("image_data_url") or ""),
                    "user_context": str(payload.get("user_context") or ""),
                    "diagram_text": str(payload.get("diagram_text") or ""),
                    "attachments_meta": payload.get("attachments_meta") or [],
                    "pass1": p1,
                    "pass2": p2,
                    "question_states": payload.get("question_states") or {},
                    "custom_questions": payload.get("custom_questions") or [],
                    "chat_history": payload.get("chat_history") or [],
                    "duration_ms": int(payload.get("duration_ms") or 0),
                    "created_at": _now_iso(),
                }
                _save_analysis(rec)
                self._send_json(rec, 201)
                return

            if path == "/api/auth/me":
                user = self._current_user()
                self._send_json({"authenticated": bool(user), "user": user})
                return

            if path == "/api/notifications":
                user = self._current_user()
                uid = user["id"] if user else None
                with DB_LOCK:
                    conn = _connect_db()
                    try:
                        if uid:
                            rows = conn.execute("SELECT * FROM notifications WHERE user_id = ? ORDER BY created_at DESC LIMIT 30", (uid,)).fetchall()
                        else:
                            rows = conn.execute("SELECT * FROM notifications WHERE user_id IS NULL ORDER BY created_at DESC LIMIT 30").fetchall()
                    finally:
                        conn.close()
                items = [dict(r) for r in rows]
                unread = sum(1 for x in items if not x.get("is_read"))
                self._send_json({"items": items, "unread": unread})
                return

            if path == "/api/audit-logs":
                user = self._current_user()
                if not user:
                    self._send_json({"error": "Authentication required."}, 401)
                    return
                with DB_LOCK:
                    conn = _connect_db()
                    try:
                        if user.get("role") == "admin":
                            rows = conn.execute("SELECT * FROM audit_logs ORDER BY created_at DESC LIMIT 50").fetchall()
                        else:
                            rows = conn.execute("SELECT * FROM audit_logs WHERE user_id = ? ORDER BY created_at DESC LIMIT 50", (user["id"],)).fetchall()
                    finally:
                        conn.close()
                self._send_json({"items": [dict(r) for r in rows]})
                return

            if path == "/api/config":
                cfg = _load_config()
                if "active_provider" in body and body["active_provider"] in PROVIDERS:
                    cfg["active_provider"] = body["active_provider"]
                if body.get("detail_level") in ("concise", "thorough", "exhaustive"):
                    cfg["detail_level"] = body["detail_level"]
                if "temperature" in body:
                    try:
                        cfg["temperature"] = max(0.0, min(1.0, float(body["temperature"])))
                    except (TypeError, ValueError):
                        pass
                for pid, pcfg in (body.get("providers") or {}).items():
                    if pid in cfg["providers"] and isinstance(pcfg, dict):
                        if "model" in pcfg and str(pcfg["model"]).strip():
                            cfg["providers"][pid]["model"] = str(pcfg["model"]).strip()
                        if "base_url" in pcfg:
                            cfg["providers"][pid]["base_url"] = str(pcfg["base_url"]).strip() or PROVIDERS[pid]["base_url"]
                        if pcfg.get("clear_key"):
                            cfg["providers"][pid]["api_key"] = ""
                        elif "api_key" in pcfg and str(pcfg["api_key"]).strip():
                            cfg["providers"][pid]["api_key"] = str(pcfg["api_key"]).strip()
                _save_config(cfg)
                self._send_json(_mask_config(cfg))
                return

            if path == "/api/test-connection":
                cfg = _load_config()
                provider = str(body.get("provider") or cfg["active_provider"])
                pcfg = cfg["providers"].get(provider, {})
                api_key = str(body.get("api_key") or pcfg.get("api_key") or "").strip()
                model = str(body.get("model") or pcfg.get("model") or PROVIDERS.get(provider, {}).get("default_model", "")).strip()
                base_url = str(body.get("base_url") or pcfg.get("base_url") or PROVIDERS.get(provider, {}).get("base_url", "")).strip()
                result = test_connection(provider, model, api_key, base_url)
                self._send_json(result)
                return

            if path == "/api/analyze":
                cfg = _load_config()
                provider = str(body.get("provider") or cfg["active_provider"])
                if provider not in PROVIDERS:
                    self._send_json({"error": f"Unsupported provider: {provider}"}, 400)
                    return
                pcfg = cfg["providers"].get(provider, {})
                api_key = str(body.get("api_key") or pcfg.get("api_key") or "").strip()
                model = str(body.get("model") or pcfg.get("model") or PROVIDERS[provider]["default_model"]).strip()
                base_url = str(body.get("base_url") or pcfg.get("base_url") or PROVIDERS[provider]["base_url"]).strip()
                detail_level = str(body.get("detail_level") or cfg.get("detail_level") or "thorough")
                temperature = float(body.get("temperature", cfg.get("temperature", 0.15)))

                image_data_url = str(body.get("image_data_url") or "").strip()
                source_filename = str(body.get("source_filename") or "").strip()
                source_type = str(body.get("source_type") or "image").strip()
                diagram_text = str(body.get("diagram_text") or "").strip()
                attachments = body.get("attachments") if isinstance(body.get("attachments"), list) else []
                user_context = str(body.get("user_context") or "").strip()

                if not image_data_url and not diagram_text and not attachments:
                    self._send_json(
                        {"error": "Please upload a diagram (image, PDF, SVG, JSON, XML, YAML, Mermaid, PlantUML, DOT, Terraform) or paste text/code."},
                        400,
                    )
                    return

                if PROVIDERS[provider]["requires_key"] and not api_key:
                    self._send_json(
                        {
                            "error": f"No API key configured for {PROVIDERS[provider]['name']}. Open Model Settings to add your key (or switch to Local Ollama)."
                        },
                        400,
                    )
                    return

                job_id = f"job-{uuid.uuid4().hex[:10]}"
                with JOBS_LOCK:
                    JOBS[job_id] = {
                        "id": job_id,
                        "status": "queued",
                        "stage": "starting",
                        "progress": 6,
                        "message": f"Preparing input for {PROVIDERS[provider]['name']} ({model})...",
                        "provider": provider,
                        "model": model,
                        "started_at": _now_iso(),
                    }

                user = self._current_user()
                t = threading.Thread(
                    target=_run_analysis_job,
                    kwargs={
                        "job_id": job_id,
                        "image_data_url": image_data_url,
                        "source_filename": source_filename,
                        "source_type": source_type,
                        "diagram_text": diagram_text,
                        "attachments": attachments,
                        "user_context": user_context,
                        "provider": provider,
                        "model": model,
                        "api_key": api_key,
                        "base_url": base_url,
                        "detail_level": detail_level,
                        "temperature": temperature,
                        "user_id": user["id"] if user else None,
                    },
                    daemon=True,
                )
                t.start()
                self._send_json({"job_id": job_id}, 202)
                return

            m_clear = re.match(r"^/api/analyses/([^/]+)/chat/clear$", path)
            if m_clear:
                rec = _get_analysis(m_clear.group(1))
                if not rec:
                    self._send_json({"error": "Analysis not found."}, 404)
                    return
                rec["chat_history"] = []
                _save_analysis(rec)
                self._send_json({"ok": True, "chat_history": []})
                return

            m_qstate = re.match(r"^/api/analyses/([^/]+)/questions$", path)
            if m_qstate:
                aid = m_qstate.group(1)
                rec = _get_analysis(aid)
                if not rec:
                    self._send_json({"error": "Analysis not found."}, 404)
                    return
                q_states = rec.get("question_states") or {}
                custom_qs = rec.get("custom_questions") or []
                if "question_id" in body:
                    qid = str(body["question_id"])
                    q_states[qid] = {
                        "reviewed": bool(body.get("reviewed", False)),
                        "note": str(body.get("note", "")),
                        "updated_at": _now_iso(),
                    }
                if body.get("new_question"):
                    nq = body["new_question"]
                    if isinstance(nq, dict) and str(nq.get("question", "")).strip():
                        custom_qs.append(
                            {
                                "id": f"custom-{uuid.uuid4().hex[:6]}",
                                "category": str(nq.get("category") or "Trade-offs"),
                                "priority": str(nq.get("priority") or "Medium"),
                                "question": str(nq["question"]).strip(),
                                "why_it_matters": str(nq.get("why_it_matters") or "Custom team review question."),
                                "what_good_looks_like": str(nq.get("what_good_looks_like") or "Document team decision and rationale."),
                                "related_ids": [],
                                "is_custom": True,
                            }
                        )
                rec["question_states"] = q_states
                rec["custom_questions"] = custom_qs
                _save_analysis(rec)
                self._send_json({"question_states": q_states, "custom_questions": custom_qs})
                return

            m_chat = re.match(r"^/api/analyses/([^/]+)/chat$", path)
            if m_chat:
                aid = m_chat.group(1)
                rec = _get_analysis(aid)
                if not rec:
                    self._send_json({"error": "Analysis not found."}, 404)
                    return
                question = str(body.get("question") or "").strip()
                if not question:
                    self._send_json({"error": "Question cannot be empty."}, 400)
                    return

                cfg = _load_config()
                provider = str(body.get("provider") or cfg["active_provider"])
                pcfg = cfg["providers"].get(provider, {})
                api_key = str(body.get("api_key") or pcfg.get("api_key") or "").strip()
                model = str(body.get("model") or pcfg.get("model") or PROVIDERS[provider]["default_model"]).strip()
                base_url = str(body.get("base_url") or pcfg.get("base_url") or PROVIDERS[provider]["base_url"]).strip()

                if PROVIDERS[provider]["requires_key"] and not api_key:
                    self._send_json(
                        {"error": f"Configure a real API key for {PROVIDERS[provider]['name']} in Model Settings to ask live follow-up questions."},
                        400,
                    )
                    return

                history = list(rec.get("chat_history") or [])
                image_bytes = None
                mime_type = None
                if rec.get("image_data_url") and str(rec.get("mime_type", "")).startswith(("image/", "application/pdf")):
                    if rec.get("mime_type") != "image/svg+xml":
                        if rec.get("mime_type") != "application/pdf" or PROVIDERS[provider]["supports_pdf"]:
                            try:
                                image_bytes, mime_type = _parse_data_url(rec["image_data_url"])
                            except Exception:
                                image_bytes = None

                context_prompt = (
                    f"ARCHITECTURE CONTEXT (Pass 1 Inventory):\n```json\n{json.dumps(rec['pass1'])[:18000]}\n```\n\n"
                    f"PASS 2 SUMMARY & FINDINGS:\n```json\n{json.dumps({'overview': rec['pass2'].get('overview'), 'analysis': rec['pass2'].get('analysis'), 'improvements': rec['pass2'].get('improvements', {}).get('items', [])})[:18000]}\n```\n\n"
                    f"USER QUESTION:\n{question}"
                )

                answer = call_model(
                    provider=provider,
                    model=model,
                    api_key=api_key,
                    base_url=base_url,
                    system_prompt=QA_SYSTEM_PROMPT,
                    user_prompt=context_prompt,
                    image_bytes=image_bytes,
                    mime_type=mime_type,
                    expect_json=False,
                    temperature=0.25,
                    max_tokens=4096,
                    history=history[-8:],
                )

                history.append({"role": "user", "content": question, "ts": _now_iso()})
                history.append({"role": "assistant", "content": answer, "model": f"{provider}/{model}", "ts": _now_iso()})
                rec["chat_history"] = history
                _save_analysis(rec)
                self._send_json({"answer": answer, "model": f"{provider}/{model}", "chat_history": history})
                return

            self._send_json({"error": f"Unknown API endpoint: {path}"}, 404)
        except ProviderError as exc:
            self._send_json({"error": str(exc)}, 502)
        except Exception as exc:
            self._send_json({"error": str(exc)}, 400)

    def do_PATCH(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        m_patch = re.match(r"^/api/analyses/([^/]+)$", parsed.path)
        if not m_patch:
            self._send_json({"error": "Not found"}, 404)
            return
        try:
            body = self._read_json_body()
            rec = _get_analysis(m_patch.group(1))
            if not rec:
                self._send_json({"error": "Analysis not found."}, 404)
                return
            if not self._can_access_record(rec, self._current_user()):
                self._send_json({"error": "Forbidden"}, 403)
                return
            if "title" in body and str(body["title"]).strip():
                new_title = str(body["title"]).strip()[:160]
                rec["title"] = new_title
                rec["pass2"].setdefault("overview", {})["title"] = new_title
            if "user_context" in body:
                rec["user_context"] = str(body["user_context"])
            _save_analysis(rec)
            self._send_json({"id": rec["id"], "title": rec["title"], "user_context": rec["user_context"]})
        except Exception as exc:
            self._send_json({"error": str(exc)}, 400)

    def do_DELETE(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        m_del_q = re.match(r"^/api/analyses/([^/]+)/questions/([^/]+)$", parsed.path)
        if m_del_q:
            aid, qid = m_del_q.group(1), m_del_q.group(2)
            rec = _get_analysis(aid)
            if not rec:
                self._send_json({"error": "Analysis not found."}, 404)
                return
            rec["custom_questions"] = [q for q in (rec.get("custom_questions") or []) if q.get("id") != qid]
            (rec.get("question_states") or {}).pop(qid, None)
            _save_analysis(rec)
            self._send_json({"custom_questions": rec["custom_questions"], "question_states": rec["question_states"]})
            return

        m_del = re.match(r"^/api/analyses/([^/]+)$", parsed.path)
        if not m_del:
            self._send_json({"error": "Not found"}, 404)
            return
        aid = m_del.group(1)
        rec = _get_analysis(aid)
        if rec and not self._can_access_record(rec, self._current_user()):
            self._send_json({"error": "Forbidden"}, 403)
            return
        with DB_LOCK:
            conn = _connect_db()
            try:
                conn.execute("DELETE FROM analyses WHERE id = ?", (aid,))
                conn.commit()
            finally:
                conn.close()
        self._send_json({"deleted": aid})


def run_server(host: str | None = None, port: int | None = None) -> None:
    init_db()
    resolved_port = port if port is not None else int(os.environ.get("PORT") or os.environ.get("ARCHLENS_PORT") or "8765")
    default_host = "0.0.0.0" if os.environ.get("PORT") else "127.0.0.1"
    resolved_host = host or os.environ.get("ARCHLENS_HOST") or default_host
    server = ThreadingHTTPServer((resolved_host, resolved_port), ArchLensHandler)
    print(f"\n  ArchLens v2 is running at http://{resolved_host}:{resolved_port}\n  Data directory: {DATA_DIR}\n  Press Ctrl+C to stop.\n", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down ArchLens...")
        server.server_close()


if __name__ == "__main__":
    run_server()
