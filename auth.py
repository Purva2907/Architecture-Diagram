"""Authentication, PBKDF2-HMAC-SHA256 password hashing, sessions, and rate limiting."""

from __future__ import annotations

import hashlib
import hmac
import re
import secrets
import threading
import time
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

from db import DB_LOCK, connect_db, log_audit, now_iso

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
SESSION_TTL_DAYS = 14
RATE_LOCK = threading.Lock()
RATE_BUCKETS: dict[str, list[float]] = {}


def check_rate_limit(key: str, limit: int = 20, window_sec: int = 60) -> bool:
    """Sliding-window in-memory rate limiter."""
    now = time.time()
    with RATE_LOCK:
        arr = [t for t in RATE_BUCKETS.get(key, []) if now - t < window_sec]
        if len(arr) >= limit:
            RATE_BUCKETS[key] = arr
            return False
        arr.append(now)
        RATE_BUCKETS[key] = arr
        return True


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 200_000)
    return f"pbkdf2_sha256$200000${salt}${dk.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        alg, iters_s, salt, digest_hex = stored.split("$", 3)
        if alg != "pbkdf2_sha256":
            return False
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), int(iters_s))
        return hmac.compare_digest(dk.hex(), digest_hex)
    except Exception:
        return False


def register_user(email: str, name: str, password: str, ip: str = "") -> dict[str, Any]:
    email_clean = email.strip().lower()
    name_clean = name.strip()
    if not EMAIL_RE.match(email_clean):
        raise ValueError("Please enter a valid email address.")
    if len(name_clean) < 2:
        raise ValueError("Name must be at least 2 characters.")
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters.")

    uid = f"usr-{uuid.uuid4().hex[:12]}"
    pw_hash = hash_password(password)
    ts = now_iso()

    with DB_LOCK:
        conn = connect_db()
        try:
            existing = conn.execute("SELECT id FROM users WHERE email = ?", (email_clean,)).fetchone()
            if existing:
                raise ValueError("An account with this email already exists.")
            # First user becomes admin
            count_row = conn.execute("SELECT COUNT(*) AS c FROM users").fetchone()
            role = "admin" if (count_row and count_row["c"] == 0) else "user"
            conn.execute(
                "INSERT INTO users (id, email, name, password_hash, role, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (uid, email_clean, name_clean, pw_hash, role, ts, ts),
            )
            conn.commit()
        finally:
            conn.close()

    token = create_session(uid)
    log_audit(uid, "auth.register", uid, ip)
    return {"user": {"id": uid, "email": email_clean, "name": name_clean, "role": role}, "token": token}


def login_user(email: str, password: str, ip: str = "") -> dict[str, Any]:
    email_clean = email.strip().lower()
    with DB_LOCK:
        conn = connect_db()
        try:
            row = conn.execute("SELECT * FROM users WHERE email = ?", (email_clean,)).fetchone()
        finally:
            conn.close()
    if not row or not verify_password(password, row["password_hash"]):
        log_audit(None, "auth.login_failed", email_clean, ip)
        raise ValueError("Invalid email or password.")

    token = create_session(row["id"])
    log_audit(row["id"], "auth.login", row["id"], ip)
    return {
        "user": {"id": row["id"], "email": row["email"], "name": row["name"], "role": row["role"]},
        "token": token,
    }


def create_session(user_id: str) -> str:
    token = secrets.token_urlsafe(32)
    expires = (datetime.now(timezone.utc) + timedelta(days=SESSION_TTL_DAYS)).isoformat()
    with DB_LOCK:
        conn = connect_db()
        try:
            conn.execute(
                "INSERT INTO sessions (token, user_id, expires_at, created_at) VALUES (?, ?, ?, ?)",
                (token, user_id, expires, now_iso()),
            )
            conn.commit()
        finally:
            conn.close()
    return token


def get_user_by_token(token: str) -> dict[str, Any] | None:
    if not token:
        return None
    with DB_LOCK:
        conn = connect_db()
        try:
            row = conn.execute(
                """
                SELECT u.id, u.email, u.name, u.role, s.expires_at
                FROM sessions s
                JOIN users u ON u.id = s.user_id
                WHERE s.token = ?
                """,
                (token,),
            ).fetchone()
            if not row:
                return None
            if row["expires_at"] < now_iso():
                conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
                conn.commit()
                return None
            return {"id": row["id"], "email": row["email"], "name": row["name"], "role": row["role"]}
        finally:
            conn.close()


def logout_session(token: str) -> None:
    if not token:
        return
    with DB_LOCK:
        conn = connect_db()
        try:
            conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
            conn.commit()
        finally:
            conn.close()


def create_password_reset(email: str) -> str | None:
    email_clean = email.strip().lower()
    with DB_LOCK:
        conn = connect_db()
        try:
            row = conn.execute("SELECT id FROM users WHERE email = ?", (email_clean,)).fetchone()
            if not row:
                return None
            token = secrets.token_urlsafe(24)
            expires = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
            conn.execute(
                "INSERT INTO password_resets (token, user_id, expires_at, used, created_at) VALUES (?, ?, ?, 0, ?)",
                (token, row["id"], expires, now_iso()),
            )
            conn.commit()
            return token
        finally:
            conn.close()


def reset_password_with_token(token: str, new_password: str) -> None:
    if len(new_password) < 8:
        raise ValueError("Password must be at least 8 characters.")
    with DB_LOCK:
        conn = connect_db()
        try:
            row = conn.execute("SELECT * FROM password_resets WHERE token = ? AND used = 0", (token,)).fetchone()
            if not row or row["expires_at"] < now_iso():
                raise ValueError("Invalid or expired password reset token.")
            conn.execute("UPDATE users SET password_hash = ?, updated_at = ? WHERE id = ?", (hash_password(new_password), now_iso(), row["user_id"]))
            conn.execute("UPDATE password_resets SET used = 1 WHERE token = ?", (token,))
            conn.execute("DELETE FROM sessions WHERE user_id = ?", (row["user_id"],))
            conn.commit()
        finally:
            conn.close()

