import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Optional

DEFAULT_DB_PATH = Path(__file__).resolve().parents[1] / 'data' / 'aranyaiq_reviews.db'

VALID_REVIEW_STATUSES = [
    'Unreviewed',
    'Under Review',
    'Verified',
    'Escalated for Field Check',
]


def get_db_path() -> Path:
    env_path = os.environ.get('ARANYAIQ_DB_PATH')
    return Path(env_path) if env_path else DEFAULT_DB_PATH


def init_db(db_path: Optional[Path] = None) -> None:
    path = db_path or get_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path) as conn:
        conn.execute(
            '''
            CREATE TABLE IF NOT EXISTS claim_reviews (
                claim_id TEXT PRIMARY KEY,
                review_status TEXT NOT NULL DEFAULT 'Unreviewed',
                reviewer_notes TEXT NOT NULL DEFAULT '',
                reviewer_name TEXT NOT NULL DEFAULT 'System',
                updated_at TEXT NOT NULL
            )
            '''
        )
        conn.commit()


def get_all_reviews(db_path: Optional[Path] = None) -> Dict[str, dict]:
    path = db_path or get_db_path()
    if not path.exists():
        init_db(path)
        return {}
    with sqlite3.connect(path) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute('SELECT * FROM claim_reviews').fetchall()
        return {r['claim_id']: dict(r) for r in rows}


def upsert_review(
    claim_id: str,
    review_status: str,
    reviewer_notes: str,
    reviewer_name: str = 'Officer',
    db_path: Optional[Path] = None,
) -> dict:
    if review_status not in VALID_REVIEW_STATUSES:
        raise ValueError(f'Invalid review_status: {review_status}')
    path = db_path or get_db_path()
    init_db(path)
    now = datetime.now(timezone.utc).isoformat()
    with sqlite3.connect(path) as conn:
        conn.execute(
            '''
            INSERT INTO claim_reviews (claim_id, review_status, reviewer_notes, reviewer_name, updated_at)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(claim_id) DO UPDATE SET
                review_status = excluded.review_status,
                reviewer_notes = excluded.reviewer_notes,
                reviewer_name = excluded.reviewer_name,
                updated_at = excluded.updated_at
            ''',
            (claim_id, review_status, reviewer_notes.strip(), reviewer_name.strip() or 'Officer', now),
        )
        conn.commit()
    return {
        'claim_id': claim_id,
        'review_status': review_status,
        'reviewer_notes': reviewer_notes.strip(),
        'reviewer_name': reviewer_name.strip() or 'Officer',
        'updated_at': now,
    }
