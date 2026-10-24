"""
File: db.py
Purpose: SQLite access for InvoiceAPI: schema + seed setup and run_query, the one helper all SQL goes through.
Author: Anand (anand@vigilnz.com)
Date: 2026-10-24
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

DB_FILE_NAME = "invoiceapi.db"
SEED_FILE_NAME = "seed.json"

Row = dict[str, Any]

SCHEMA = (
    "CREATE TABLE users (id TEXT PRIMARY KEY, org_id TEXT NOT NULL, role TEXT NOT NULL, token_sha256 TEXT NOT NULL UNIQUE)",
    "CREATE TABLE invoices (id INTEGER PRIMARY KEY AUTOINCREMENT, org_id TEXT NOT NULL, "
    "customer_email TEXT NOT NULL, amount_cents INTEGER NOT NULL)",
)


class Database:
    """Owns the SQLite file under data_dir."""

    def __init__(self, data_dir: Path) -> None:
        self._db_path = data_dir / DB_FILE_NAME
        self._seed_path = data_dir / SEED_FILE_NAME

    def initialize(self) -> None:
        """(Re)create the tables from the JSON seed file."""
        seed = json.loads(self._seed_path.read_text(encoding="utf-8"))
        with sqlite3.connect(self._db_path) as conn:
            conn.execute("DROP TABLE IF EXISTS users")
            conn.execute("DROP TABLE IF EXISTS invoices")
            for statement in SCHEMA:
                conn.execute(statement)
            conn.executemany(
                "INSERT INTO users (id, org_id, role, token_sha256) VALUES (:id, :org_id, :role, :token_sha256)",
                seed["users"],
            )
            conn.executemany(
                "INSERT INTO invoices (org_id, customer_email, amount_cents) VALUES (:org_id, :customer_email, :amount_cents)",
                seed["invoices"],
            )

    def run_query(self, sql: str, params: tuple[Any, ...] = ()) -> list[Row]:
        """Run one statement and return its rows as dicts (writes are committed)."""
        with sqlite3.connect(self._db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(sql, params).fetchall()
        return [dict(row) for row in rows]
