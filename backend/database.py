from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any, Dict, Iterable, List

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "jobs.db"


def get_db_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_db_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                company TEXT NOT NULL,
                location TEXT NOT NULL,
                work_mode TEXT NOT NULL,
                min_experience INTEGER DEFAULT 0,
                max_experience INTEGER DEFAULT 50,
                skills TEXT NOT NULL,
                description TEXT NOT NULL,
                salary_min INTEGER DEFAULT 0,
                salary_max INTEGER DEFAULT 0,
                remote BOOLEAN DEFAULT 0,
                tags TEXT
            )
            """
        )
        conn.commit()


def seed_jobs(jobs: Iterable[Dict[str, Any]]) -> None:
    with get_db_connection() as conn:
        existing = conn.execute("SELECT COUNT(*) as total FROM jobs").fetchone()["total"]
        if existing:
            return
        conn.executemany(
            """
            INSERT INTO jobs (
                title, company, location, work_mode, min_experience, max_experience,
                skills, description, salary_min, salary_max, remote, tags
            )
            VALUES (
                :title, :company, :location, :work_mode, :min_experience, :max_experience,
                :skills, :description, :salary_min, :salary_max, :remote, :tags
            )
            """,
            list(jobs),
        )
        conn.commit()


def list_jobs() -> List[Dict[str, Any]]:
    with get_db_connection() as conn:
        rows = conn.execute("SELECT * FROM jobs ORDER BY id DESC").fetchall()
        return [dict(row) for row in rows]


def insert_job(job: Dict[str, Any]) -> int:
    with get_db_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO jobs (
                title, company, location, work_mode, min_experience, max_experience,
                skills, description, salary_min, salary_max, remote, tags
            )
            VALUES (
                :title, :company, :location, :work_mode, :min_experience, :max_experience,
                :skills, :description, :salary_min, :salary_max, :remote, :tags
            )
            """,
            job,
        )
        conn.commit()
        return cursor.lastrowid


def get_job(job_id: int) -> Dict[str, Any] | None:
    with get_db_connection() as conn:
        row = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
        return dict(row) if row else None

