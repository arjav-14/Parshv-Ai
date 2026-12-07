"""
Parshv AI - Enterprise Database Layer
Connects to Neon Serverless PostgreSQL with automatic schema provisioning,
data migration from local JSON, connection recovery, and fallback.
"""

import os
import json
import time
import threading
from contextlib import contextmanager
import psycopg2
from psycopg2 import pool as pg_pool
from psycopg2.extras import RealDictCursor
from datetime import datetime

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql://neondb_owner:npg_yHYIa6BK0wvs@ep-silent-frost-biq3rljg-pooler.c-5.ap-southeast-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"
)

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
USERS_FILE = os.path.join(CURRENT_DIR, "users.json")
API_KEYS_FILE = os.path.join(CURRENT_DIR, "api_keys.json")
QUOTA_REQUESTS_FILE = os.path.join(CURRENT_DIR, "quota_requests.json")

_DB_POOL = None
_POOL_LOCK = threading.Lock()


def _get_pool():
    global _DB_POOL
    if _DB_POOL is None:
        with _POOL_LOCK:
            if _DB_POOL is None:
                _DB_POOL = pg_pool.ThreadedConnectionPool(
                    minconn=1,
                    maxconn=10,
                    dsn=DATABASE_URL,
                    connect_timeout=8
                )
    return _DB_POOL


def get_connection():
    """Obtains a live connection from the pool without redundant ping round-trips."""
    p = _get_pool()
    conn = p.getconn()
    if conn.closed:
        try:
            p.putconn(conn, close=True)
        except Exception:
            pass
        conn = p.getconn()
    return conn


def release_connection(conn, close: bool = False):
    if conn is None:
        return
    try:
        _get_pool().putconn(conn, close=close)
    except Exception:
        try:
            conn.close()
        except Exception:
            pass


@contextmanager
def db_conn():
    """Context manager that checks out a pooled Postgres connection and safely returns it."""
    conn = get_connection()
    broken = False
    try:
        yield conn
    except (psycopg2.OperationalError, psycopg2.InterfaceError):
        broken = True
        raise
    finally:
        release_connection(conn, close=broken)


def init_db():
    """Initializes tables in PostgreSQL and migrates existing JSON records if empty."""
    print("[*] Initializing Neon PostgreSQL database schema...")
    try:
        conn = get_connection()
        cur = conn.cursor()

        # 1. Users Table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id VARCHAR(64) PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                email VARCHAR(255) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                role VARCHAR(32) DEFAULT 'user',
                credits BIGINT DEFAULT 5000,
                token VARCHAR(255) UNIQUE NOT NULL,
                registered BOOLEAN DEFAULT TRUE,
                created_at VARCHAR(64)
            );
        """)

        # 2. API Keys Table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS api_keys (
                id VARCHAR(64) PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                key VARCHAR(255) UNIQUE NOT NULL,
                key_prefix VARCHAR(64) NOT NULL,
                quota BIGINT DEFAULT 500000,
                used BIGINT DEFAULT 0,
                status VARCHAR(32) DEFAULT 'active',
                user_id VARCHAR(64),
                created_at VARCHAR(64)
            );
        """)
        cur.execute("ALTER TABLE api_keys ADD COLUMN IF NOT EXISTS user_id VARCHAR(64);")

        # 3. Quota Requests Table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS quota_requests (
                id VARCHAR(64) PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                email VARCHAR(255) NOT NULL,
                use_case VARCHAR(255),
                requested_chars BIGINT DEFAULT 50000,
                approved_amount BIGINT,
                note TEXT,
                status VARCHAR(32) DEFAULT 'pending',
                approved_at VARCHAR(64),
                created_at VARCHAR(64)
            );
        """)

        # 4. Audit Logs Table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS audit_logs (
                id SERIAL PRIMARY KEY,
                log_id VARCHAR(64),
                client_key VARCHAR(255),
                key_id VARCHAR(64),
                voice VARCHAR(64),
                char_count INT,
                latency_ms INT,
                rtf VARCHAR(32),
                status VARCHAR(32),
                timestamp VARCHAR(64),
                ip VARCHAR(64)
            );
        """)

        # 5. Contact Inquiries Table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS contact_inquiries (
                id VARCHAR(64) PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                email VARCHAR(255) NOT NULL,
                company VARCHAR(255),
                message TEXT NOT NULL,
                status VARCHAR(32) DEFAULT 'new',
                created_at VARCHAR(64)
            );
        """)

        conn.commit()

        # Seed initial data from local JSON files if database tables are empty
        # A) Users Migration
        cur.execute("SELECT COUNT(*) FROM users;")
        if cur.fetchone()[0] == 0 and os.path.exists(USERS_FILE):
            with open(USERS_FILE, "r", encoding="utf-8") as f:
                local_users = json.load(f)
            for u in local_users:
                cur.execute("""
                    INSERT INTO users (id, name, email, password_hash, role, credits, token, registered, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (email) DO NOTHING;
                """, (
                    u.get("id"),
                    u.get("name"),
                    u.get("email").lower(),
                    u.get("password_hash"),
                    u.get("role", "user"),
                    u.get("credits", 5000),
                    u.get("token"),
                    u.get("registered", True),
                    u.get("created_at", datetime.now().strftime("%Y-%m-%d %H:%M"))
                ))
            conn.commit()
            print(f"[+] Migrated {len(local_users)} users from users.json to Neon DB")

        # B) API Keys Migration
        cur.execute("SELECT COUNT(*) FROM api_keys;")
        if cur.fetchone()[0] == 0 and os.path.exists(API_KEYS_FILE):
            with open(API_KEYS_FILE, "r", encoding="utf-8") as f:
                local_keys = json.load(f)
            for k in local_keys:
                cur.execute("""
                    INSERT INTO api_keys (id, name, key, key_prefix, quota, used, status, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (key) DO NOTHING;
                """, (
                    k.get("id"),
                    k.get("name"),
                    k.get("key"),
                    k.get("key_prefix", k.get("key")[:16] + "..."),
                    k.get("quota", 500000),
                    k.get("used", 0),
                    k.get("status", "active"),
                    k.get("created_at", datetime.now().strftime("%Y-%m-%d"))
                ))
            conn.commit()
            print(f"[+] Migrated {len(local_keys)} API keys from api_keys.json to Neon DB")

        # C) Quota Requests Migration
        cur.execute("SELECT COUNT(*) FROM quota_requests;")
        if cur.fetchone()[0] == 0 and os.path.exists(QUOTA_REQUESTS_FILE):
            with open(QUOTA_REQUESTS_FILE, "r", encoding="utf-8") as f:
                local_reqs = json.load(f)
            for r in local_reqs:
                cur.execute("""
                    INSERT INTO quota_requests (id, name, email, use_case, requested_chars, approved_amount, note, status, approved_at, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (id) DO NOTHING;
                """, (
                    r.get("id"),
                    r.get("name"),
                    r.get("email").lower(),
                    r.get("use_case"),
                    r.get("requested_chars", 50000),
                    r.get("approved_amount"),
                    r.get("note", ""),
                    r.get("status", "pending"),
                    r.get("approved_at"),
                    r.get("created_at", datetime.now().strftime("%Y-%m-%d %H:%M"))
                ))
            conn.commit()
            print(f"[+] Migrated {len(local_reqs)} quota applications from quota_requests.json to Neon DB")

        cur.close()
        release_connection(conn)
        print("[✔] Neon PostgreSQL database ready & synchronized!")
        return True
    except Exception as e:
        print(f"[-] Database initialization warning: {e}")
        return False


# ── USERS API ────────────────────────────────────────────────────────
def db_get_users() -> list:
    try:
        with db_conn() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("SELECT * FROM users ORDER BY created_at DESC;")
                return [dict(r) for r in cur.fetchall()]
    except Exception as e:
        print(f"[db error] db_get_users: {e}")
        return []


def db_get_user_by_email(email: str) -> dict:
    try:
        with db_conn() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("SELECT * FROM users WHERE LOWER(email) = LOWER(%s);", (email.strip(),))
                row = cur.fetchone()
                return dict(row) if row else None
    except Exception as e:
        print(f"[db error] db_get_user_by_email: {e}")
        return None


def db_get_user_by_token(token: str) -> dict:
    try:
        with db_conn() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("SELECT * FROM users WHERE token = %s;", (token.strip(),))
                row = cur.fetchone()
                return dict(row) if row else None
    except Exception as e:
        print(f"[db error] db_get_user_by_token: {e}")
        return None


def db_save_user(user: dict):
    try:
        with db_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO users (id, name, email, password_hash, role, credits, token, registered, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (id) DO UPDATE SET
                        name = EXCLUDED.name,
                        password_hash = EXCLUDED.password_hash,
                        role = EXCLUDED.role,
                        credits = EXCLUDED.credits,
                        token = EXCLUDED.token,
                        registered = EXCLUDED.registered;
                """, (
                    user["id"],
                    user["name"],
                    user["email"].lower(),
                    user["password_hash"],
                    user.get("role", "user"),
                    user.get("credits", 5000),
                    user["token"],
                    user.get("registered", True),
                    user.get("created_at", datetime.now().strftime("%Y-%m-%d %H:%M"))
                ))
            conn.commit()
        return True
    except Exception as e:
        print(f"[db error] db_save_user: {e}")
        return False


def db_deduct_user_credits(user_id: str, amount: int) -> int:
    try:
        with db_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE users 
                    SET credits = GREATEST(0, credits - %s)
                    WHERE id = %s
                    RETURNING credits;
                """, (amount, user_id))
                new_bal = cur.fetchone()[0]
            conn.commit()
            return new_bal
    except Exception as e:
        print(f"[db error] db_deduct_user_credits: {e}")
        return None


def db_verify_and_deduct_user(token: str, char_count: int) -> dict:
    """
    Single round-trip user lookup + balance check + atomic credit deduction.
    Returns {'status': 'ok'|'insufficient'|'not_found', 'user': ...} or None if DB offline.
    """
    for attempt in range(2):
        try:
            with db_conn() as conn:
                with conn.cursor(cursor_factory=RealDictCursor) as cur:
                    cur.execute("""
                        WITH found AS (
                            SELECT id, name, email, role, credits
                            FROM users
                            WHERE token = %s
                        ),
                        upd AS (
                            UPDATE users u
                            SET credits = u.credits - %s
                            FROM found f
                            WHERE u.id = f.id AND u.credits >= %s
                            RETURNING u.id, u.name, u.email, u.role, u.credits AS new_credits
                        )
                        SELECT
                            f.id AS found_id, f.name AS found_name, f.email AS found_email, f.credits AS old_credits,
                            upd.new_credits
                        FROM found f
                        LEFT JOIN upd ON f.id = upd.id;
                    """, (token.strip(), char_count, char_count))
                    row = cur.fetchone()
                conn.commit()
                if not row:
                    return {"status": "not_found"}
                if row["new_credits"] is None:
                    return {
                        "status": "insufficient",
                        "email": row["found_email"],
                        "credits": row["old_credits"]
                    }
                return {
                    "status": "ok",
                    "id": row["found_id"],
                    "name": row["found_name"],
                    "email": row["found_email"],
                    "remaining": row["new_credits"]
                }
        except (psycopg2.OperationalError, psycopg2.InterfaceError) as e:
            if attempt == 0:
                continue
            print(f"[db error] db_verify_and_deduct_user: {e}")
            return None
        except Exception as e:
            print(f"[db error] db_verify_and_deduct_user: {e}")
            return None
    return None


# ── API KEYS API ─────────────────────────────────────────────────────
def db_get_api_keys() -> list:
    try:
        with db_conn() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("SELECT * FROM api_keys ORDER BY created_at DESC;")
                return [dict(r) for r in cur.fetchall()]
    except Exception as e:
        print(f"[db error] db_get_api_keys: {e}")
        return []


def db_get_api_key_by_token(token: str) -> dict:
    try:
        with db_conn() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("SELECT * FROM api_keys WHERE key = %s OR id = %s;", (token.strip(), token.strip()))
                row = cur.fetchone()
                return dict(row) if row else None
    except Exception as e:
        print(f"[db error] db_get_api_key_by_token: {e}")
        return None


def db_save_api_key(key_entry: dict):
    try:
        with db_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO api_keys (id, name, key, key_prefix, quota, used, status, user_id, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (id) DO UPDATE SET
                        name = EXCLUDED.name,
                        quota = EXCLUDED.quota,
                        used = EXCLUDED.used,
                        status = EXCLUDED.status,
                        user_id = COALESCE(EXCLUDED.user_id, api_keys.user_id);
                """, (
                    key_entry["id"],
                    key_entry["name"],
                    key_entry["key"],
                    key_entry.get("key_prefix", key_entry["key"][:16] + "..."),
                    key_entry.get("quota", 500000),
                    key_entry.get("used", 0),
                    key_entry.get("status", "active"),
                    key_entry.get("user_id"),
                    key_entry.get("created_at", datetime.now().strftime("%Y-%m-%d"))
                ))
            conn.commit()
        return True
    except Exception as e:
        print(f"[db error] db_save_api_key: {e}")
        return False


def db_deduct_key_quota(key_id: str, char_count: int) -> dict:
    try:
        with db_conn() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    UPDATE api_keys
                    SET used = used + %s
                    WHERE id = %s
                    RETURNING *;
                """, (char_count, key_id))
                row = cur.fetchone()
            conn.commit()
            return dict(row) if row else None
    except Exception as e:
        print(f"[db error] db_deduct_key_quota: {e}")
        return None


def db_revoke_api_key(key_id: str) -> bool:
    try:
        with db_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("UPDATE api_keys SET status = 'revoked' WHERE id = %s;", (key_id,))
            conn.commit()
        return True
    except Exception as e:
        print(f"[db error] db_revoke_api_key: {e}")
        return False


# ── QUOTA REQUESTS API ───────────────────────────────────────────────
def db_get_quota_requests() -> list:
    try:
        with db_conn() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("SELECT * FROM quota_requests ORDER BY created_at DESC;")
                return [dict(r) for r in cur.fetchall()]
    except Exception as e:
        print(f"[db error] db_get_quota_requests: {e}")
        return []


def db_save_quota_request(req_entry: dict):
    try:
        with db_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO quota_requests (id, name, email, use_case, requested_chars, approved_amount, note, status, approved_at, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (id) DO UPDATE SET
                        status = EXCLUDED.status,
                        approved_amount = EXCLUDED.approved_amount,
                        approved_at = EXCLUDED.approved_at;
                """, (
                    req_entry["id"],
                    req_entry["name"],
                    req_entry["email"].lower(),
                    req_entry.get("use_case", "General"),
                    req_entry.get("requested_chars", 50000),
                    req_entry.get("approved_amount"),
                    req_entry.get("note", ""),
                    req_entry.get("status", "pending"),
                    req_entry.get("approved_at"),
                    req_entry.get("created_at", datetime.now().strftime("%Y-%m-%d %H:%M"))
                ))
            conn.commit()
    except Exception as e:
        print(f"[db error] db_save_quota_request: {e}")


# ── AUDIT LOGS API ───────────────────────────────────────────────────
def db_add_audit_log(log_entry: dict):
    try:
        char_val = log_entry.get("char_count", log_entry.get("characters", 0))
        ts_val = log_entry.get("timestamp")
        if not ts_val or ts_val == "Just now":
            ts_val = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with db_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO audit_logs (log_id, client_key, key_id, voice, char_count, latency_ms, rtf, status, timestamp, ip)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s);
                """, (
                    log_entry.get("id"),
                    log_entry.get("client_key"),
                    log_entry.get("key_id"),
                    log_entry.get("voice"),
                    int(char_val or 0),
                    int(log_entry.get("latency_ms", 0) or 0),
                    str(log_entry.get("rtf", "1.0x")),
                    log_entry.get("status", "200 OK"),
                    ts_val,
                    log_entry.get("ip", "127.0.0.1")
                ))
            conn.commit()
    except Exception as e:
        print(f"[db error] db_add_audit_log: {e}")


def db_get_audit_logs(limit: int = 50) -> list:
    try:
        with db_conn() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("SELECT * FROM audit_logs ORDER BY id DESC LIMIT %s;", (limit,))
                rows = []
                for r in cur.fetchall():
                    d = dict(r)
                    d["characters"] = d.get("char_count", 0)
                    d["id"] = d.get("log_id") or f"req_{d.get('id')}"
                    rows.append(d)
                return rows
    except Exception as e:
        print(f"[db error] db_get_audit_logs: {e}")
        return []


# ── CONTACT INQUIRIES API ────────────────────────────────────────────
def db_save_contact_inquiry(entry: dict):
    try:
        with db_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO contact_inquiries (id, name, email, company, message, status, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (id) DO NOTHING;
                """, (
                    entry["id"],
                    entry["name"],
                    entry["email"].lower(),
                    entry.get("company", ""),
                    entry["message"],
                    entry.get("status", "new"),
                    entry.get("created_at", datetime.now().strftime("%Y-%m-%d %H:%M"))
                ))
            conn.commit()
    except Exception as e:
        print(f"[db error] db_save_contact_inquiry: {e}")


def db_get_contact_inquiries(limit: int = 50) -> list:
    try:
        with db_conn() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("SELECT * FROM contact_inquiries ORDER BY created_at DESC LIMIT %s;", (limit,))
                return [dict(r) for r in cur.fetchall()]
    except Exception as e:
        print(f"[db error] db_get_contact_inquiries: {e}")
        return []
