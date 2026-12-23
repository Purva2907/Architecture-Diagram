"""Centralized SQLite WAL database layer, migrations, notifications, and audit logging."""

from __future__ import annotations

import json
import os
import sqlite3
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
DATA_DIR = Path(os.environ.get("ARCHLENS_DATA_DIR") or (ROOT / "data")).resolve()
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "archlens.db"
DB_LOCK = threading.Lock()


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def connect_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA busy_timeout=5000;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


def init_db() -> None:
    with DB_LOCK:
        conn = connect_db()
        try:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY,
                    email TEXT NOT NULL UNIQUE,
                    name TEXT NOT NULL,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL DEFAULT 'user',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);

                CREATE TABLE IF NOT EXISTS sessions (
                    token TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    expires_at TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions(user_id);

                CREATE TABLE IF NOT EXISTS password_resets (
                    token TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    expires_at TEXT NOT NULL,
                    used INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS analyses (
                    id TEXT PRIMARY KEY,
                    user_id TEXT DEFAULT NULL,
                    title TEXT NOT NULL,
                    is_sample INTEGER NOT NULL DEFAULT 0,
                    provider TEXT,
                    model TEXT,
                    detail_level TEXT,
                    mime_type TEXT,
                    image_data_url TEXT,
                    user_context TEXT,
                    diagram_text TEXT,
                    pass1_json TEXT NOT NULL,
                    pass2_json TEXT NOT NULL,
                    question_states_json TEXT NOT NULL DEFAULT '{}',
                    custom_questions_json TEXT NOT NULL DEFAULT '[]',
                    chat_history_json TEXT NOT NULL DEFAULT '[]',
                    created_at TEXT NOT NULL,
                    source_type TEXT DEFAULT 'image',
                    source_filename TEXT DEFAULT '',
                    attachments_meta_json TEXT DEFAULT '[]',
                    duration_ms INTEGER DEFAULT 0
                );
                CREATE INDEX IF NOT EXISTS idx_analyses_user ON analyses(user_id);
                CREATE INDEX IF NOT EXISTS idx_analyses_created ON analyses(created_at DESC);

                CREATE TABLE IF NOT EXISTS notifications (
                    id TEXT PRIMARY KEY,
                    user_id TEXT DEFAULT NULL,
                    title TEXT NOT NULL,
                    message TEXT NOT NULL,
                    kind TEXT NOT NULL DEFAULT 'info',
                    is_read INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_notif_user ON notifications(user_id, is_read);

                CREATE TABLE IF NOT EXISTS audit_logs (
                    id TEXT PRIMARY KEY,
                    user_id TEXT DEFAULT NULL,
                    action TEXT NOT NULL,
                    resource TEXT DEFAULT '',
                    ip_address TEXT DEFAULT '',
                    details_json TEXT DEFAULT '{}',
                    created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_audit_user ON audit_logs(user_id, created_at DESC);
                """
            )
            # Forward migrations for pre-existing analyses table
            existing_cols = {r["name"] for r in conn.execute("PRAGMA table_info(analyses)").fetchall()}
            for col, col_def in [
                ("user_id", "TEXT DEFAULT NULL"),
                ("source_type", "TEXT DEFAULT 'image'"),
                ("source_filename", "TEXT DEFAULT ''"),
                ("attachments_meta_json", "TEXT DEFAULT '[]'"),
                ("duration_ms", "INTEGER DEFAULT 0"),
            ]:
                if col not in existing_cols:
                    conn.execute(f"ALTER TABLE analyses ADD COLUMN {col} {col_def}")
            conn.commit()
        finally:
            conn.close()


def add_notification(user_id: str | None, title: str, message: str, kind: str = "info") -> None:
    with DB_LOCK:
        conn = connect_db()
        try:
            conn.execute(
                "INSERT INTO notifications (id, user_id, title, message, kind, is_read, created_at) VALUES (?, ?, ?, ?, ?, 0, ?)",
                (f"ntf-{uuid.uuid4().hex[:10]}", user_id, title[:120], message[:400], kind, now_iso()),
            )
            conn.commit()
        finally:
            conn.close()


def log_audit(user_id: str | None, action: str, resource: str = "", ip: str = "", details: dict[str, Any] | None = None) -> None:
    safe_details = {k: v for k, v in (details or {}).items() if "key" not in k.lower() and "password" not in k.lower() and "token" not in k.lower()}
    with DB_LOCK:
        conn = connect_db()
        try:
            conn.execute(
                "INSERT INTO audit_logs (id, user_id, action, resource, ip_address, details_json, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (f"aud-{uuid.uuid4().hex[:10]}", user_id, action, resource, ip, json.dumps(safe_details), now_iso()),
            )
            conn.commit()
        finally:
            conn.close()

