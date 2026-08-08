"""Lightweight SQLite persistence layer (stdlib only, no external DB deps).

get_conn() ensures the schema exists before handing back a connection, so
this module works correctly whether or not init_db()/the FastAPI startup
hook ran first (e.g. when agents are exercised directly/standalone, in
tests, or via a script) - previously a query issued before the startup
event had fired against a fresh DB file crashed with
'sqlite3.OperationalError: no such table'.
"""
import json
import os
import sqlite3
from contextlib import contextmanager
from typing import Optional

from dotenv import load_dotenv

load_dotenv()

DB_PATH = os.getenv("DATABASE_PATH", "database/medintel.db")

_schema_ready = False


def _ensure_parent_dir(path: str) -> None:
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)


def _create_schema(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS reports (
            id TEXT PRIMARY KEY,
            created_at TEXT NOT NULL,
            patient_name TEXT,
            triage_level TEXT,
            summary TEXT,
            payload TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS uploads (
            id TEXT PRIMARY KEY,
            created_at TEXT NOT NULL,
            original_name TEXT,
            stored_path TEXT,
            category TEXT
        )
        """
    )


@contextmanager
def get_conn():
    global _schema_ready
    _ensure_parent_dir(DB_PATH)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        if not _schema_ready:
            _create_schema(conn)
            conn.commit()
            _schema_ready = True
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    """Create tables if they do not already exist. Kept as an explicit,
    public entry point (called from main.py's startup hook) - but no
    longer the *only* path that creates the schema; see get_conn()."""
    with get_conn():
        pass


def save_report(report_id: str, created_at: str, patient_name: str,
                 triage_level: str, summary: str, payload: dict) -> None:
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO reports (id, created_at, patient_name, triage_level, summary, payload)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (report_id, created_at, patient_name, triage_level, summary, json.dumps(payload)),
        )


def list_reports(limit: int = 50) -> list:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, created_at, patient_name, triage_level, summary FROM reports "
            "ORDER BY created_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(row) for row in rows]


def get_report(report_id: str) -> Optional[dict]:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM reports WHERE id = ?", (report_id,)
        ).fetchone()
        if not row:
            return None
        data = dict(row)
        data["payload"] = json.loads(data["payload"])
        return data


def save_upload(upload_id: str, created_at: str, original_name: str,
                 stored_path: str, category: str) -> None:
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO uploads (id, created_at, original_name, stored_path, category)
            VALUES (?, ?, ?, ?, ?)
            """,
            (upload_id, created_at, original_name, stored_path, category),
        )


def get_upload(upload_id: str) -> Optional[dict]:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM uploads WHERE id = ?", (upload_id,)
        ).fetchone()
        return dict(row) if row else None
