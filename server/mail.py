"""Mail: each Create puzzle job waits here for its player, from the moment it starts until they
pick from it, so they can close the pop-up and come back. Not ready while it's being made; ready
once it has its puzzles. At most MAIL_LIMIT per player, ready or not. A job that fails is
dropped, and so is one that was still being made when the server stopped (it isn't resumed).
The photo a job was made from is never kept: only the finished puzzle art.
"""

import json

from db import Database, now_ms

MAIL_LIMIT = 5


def count(db: Database, account_id: int) -> int:
    return db.one("SELECT count(*) AS n FROM mail WHERE account_id = ?", (account_id,))["n"]


def add(db: Database, account_id: int, job: dict) -> bool:
    """A new job {id, prompt, photo, for_chat}, not ready yet; False if the player's mail is already full."""
    with db.transaction() as conn:
        if conn.execute("SELECT count(*) FROM mail WHERE account_id = ?", (account_id,)).fetchone()[0] >= MAIL_LIMIT:
            return False
        conn.execute("INSERT INTO mail (id, account_id, prompt, photo, for_chat, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                     (job["id"], account_id, job["prompt"], int(job["photo"]), int(job["for_chat"]), now_ms()))
    return True


def ready(db: Database, job_id: str, candidates: list[dict]) -> None:
    with db.transaction() as conn:
        conn.execute("UPDATE mail SET candidates = ? WHERE id = ?", (json.dumps(candidates), job_id))


def drop(db: Database, job_id: str) -> None:
    with db.transaction() as conn:
        conn.execute("DELETE FROM mail WHERE id = ?", (job_id,))


def drop_unfinished(db: Database) -> None:
    """At start: jobs that were still being made when the server stopped are gone for good."""
    with db.transaction() as conn:
        conn.execute("DELETE FROM mail WHERE candidates IS NULL")


def listing(db: Database, account_id: int) -> list[dict]:
    """The player's mail, oldest first: {id, prompt, photo, chat, ready}."""
    rows = db.read("SELECT id, prompt, photo, for_chat, candidates IS NOT NULL AS ready FROM mail "
                   "WHERE account_id = ? ORDER BY created_at, id", (account_id,))
    return [{"id": r["id"], "prompt": r["prompt"], "photo": bool(r["photo"]), "chat": bool(r["for_chat"]),
             "ready": bool(r["ready"])} for r in rows]


def one(db: Database, account_id: int, job_id: str) -> dict | None:
    """One of the player's jobs, with its candidates once ready."""
    row = db.one("SELECT id, prompt, photo, for_chat, candidates FROM mail WHERE id = ? AND account_id = ?", (job_id, account_id))
    if row is None:
        return None
    return {"id": row["id"], "prompt": row["prompt"], "photo": bool(row["photo"]), "chat": bool(row["for_chat"]),
            "ready": row["candidates"] is not None, "candidates": json.loads(row["candidates"]) if row["candidates"] else None}


def remove(db: Database, account_id: int, job_id: str) -> bool:
    """The player picked from it (or asked again): it leaves their mail."""
    with db.transaction() as conn:
        return conn.execute("DELETE FROM mail WHERE id = ? AND account_id = ?", (job_id, account_id)).rowcount > 0
