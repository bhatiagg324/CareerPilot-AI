"""SQLite persistence. Re-discovery updates the listing, not its application state."""
import sqlite3
from dataclasses import asdict
from pathlib import Path
from careerpilot.discovery import Job


def connect(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS jobs (
        id TEXT PRIMARY KEY, company TEXT NOT NULL, title TEXT NOT NULL,
        location TEXT NOT NULL, description TEXT NOT NULL, url TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'discovered', seen_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )""")
    return db


def save(db, jobs):
    with db:
        db.executemany("""INSERT INTO jobs(id,company,title,location,description,url)
        VALUES(:id,:company,:title,:location,:description,:url)
        ON CONFLICT(id) DO UPDATE SET company=excluded.company, title=excluded.title,
        location=excluded.location, description=excluded.description, url=excluded.url,
        seen_at=CURRENT_TIMESTAMP""", [asdict(j) for j in jobs])


def all_jobs(db):
    return db.execute("SELECT * FROM jobs ORDER BY seen_at DESC, id").fetchall()


def get(db, job_id):
    row = db.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
    if row is None:
        raise ValueError(f"Unknown job: {job_id}")
    return row


def mark(db, job_id, status):
    get(db, job_id)
    with db:
        db.execute("UPDATE jobs SET status=? WHERE id=?", (status, job_id))
