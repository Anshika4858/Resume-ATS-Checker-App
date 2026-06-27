from __future__ import annotations

import json
import os
import sqlite3
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


DEFAULT_DB_PATH = os.getenv("DATABASE_PATH", os.path.join(os.getcwd(), "ats_results.db"))


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def get_connection(db_path: Optional[str] = None) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path or DEFAULT_DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    # Better concurrency for multiple readers/writers.
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    return conn


def init_db(db_path: Optional[str] = None) -> None:
    conn = get_connection(db_path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS results (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              score REAL NOT NULL,
              keywords TEXT NOT NULL,
              timestamp TEXT NOT NULL
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def insert_result(score: float, keywords: List[str], db_path: Optional[str] = None) -> int:
    conn = get_connection(db_path)
    try:
        cur = conn.execute(
            "INSERT INTO results (score, keywords, timestamp) VALUES (?, ?, ?)",
            (float(score), json.dumps(keywords, ensure_ascii=False), _utc_now_iso()),
        )
        conn.commit()
        return int(cur.lastrowid)
    finally:
        conn.close()


def fetch_history(limit: int = 50, db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    limit = max(1, min(int(limit), 500))
    conn = get_connection(db_path)
    try:
        rows = conn.execute(
            "SELECT id, score, keywords, timestamp FROM results ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
        out: List[Dict[str, Any]] = []
        for r in rows:
            try:
                kw = json.loads(r["keywords"]) if r["keywords"] else []
            except Exception:
                kw = []
            out.append(
                {
                    "id": r["id"],
                    "score": r["score"],
                    "keywords": kw,
                    "timestamp": r["timestamp"],
                }
            )
        return out
    finally:
        conn.close()

