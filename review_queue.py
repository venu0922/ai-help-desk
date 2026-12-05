"""Store tickets that need human review in a local SQLite database."""

import os
import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path

DEFAULT_DB_PATH = Path(__file__).parent / "review_queue.sqlite3"


@contextmanager
def connect():
    with closing(sqlite3.connect(os.getenv("HELP_DESK_DB", str(DEFAULT_DB_PATH)))) as db, db:
        db.row_factory = sqlite3.Row
        db.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY,
                ticket TEXT NOT NULL UNIQUE,
                reason TEXT NOT NULL,
                reviewed INTEGER NOT NULL DEFAULT 0
            )
        """)
        yield db


def enqueue(ticket: str, reason: str) -> None:
    with connect() as db:
        db.execute("""
            INSERT INTO tickets (ticket, reason) VALUES (?, ?)
            ON CONFLICT(ticket) DO UPDATE SET reason = excluded.reason, reviewed = 0
        """, (ticket, reason))


def open_tickets() -> list[sqlite3.Row]:
    with connect() as db:
        return db.execute("SELECT id, ticket, reason FROM tickets WHERE reviewed = 0 ORDER BY id DESC").fetchall()


def mark_reviewed(ticket_id: int) -> None:
    with connect() as db:
        db.execute("UPDATE tickets SET reviewed = 1 WHERE id = ?", (ticket_id,))
