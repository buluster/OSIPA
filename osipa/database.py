import sqlite3
from pathlib import Path
from .config import DB_PATH

SCHEMA = '''
CREATE TABLE IF NOT EXISTS repositories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL UNIQUE,
    html_url TEXT NOT NULL,
    description TEXT DEFAULT '',
    stars INTEGER DEFAULT 0,
    forks INTEGER DEFAULT 0,
    language TEXT DEFAULT '',
    license_name TEXT DEFAULT '',
    pushed_at TEXT DEFAULT '',
    topics TEXT DEFAULT '',
    default_branch TEXT DEFAULT '',
    category TEXT DEFAULT 'Uncategorized',
    status TEXT DEFAULT 'Discovered',
    notes TEXT DEFAULT '',
    relevance INTEGER DEFAULT 0,
    technical_quality INTEGER DEFAULT 0,
    license_commercial INTEGER DEFAULT 0,
    security_posture INTEGER DEFAULT 0,
    maintenance INTEGER DEFAULT 0,
    integration_ease INTEGER DEFAULT 0,
    operating_cost INTEGER DEFAULT 0,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
'''

SCORE_FIELDS = [
    ("relevance", 20), ("technical_quality", 20), ("license_commercial", 15),
    ("security_posture", 15), ("maintenance", 10), ("integration_ease", 10),
    ("operating_cost", 10)
]

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn

def save_repository(repo):
    with connect() as conn:
        conn.execute('''
        INSERT INTO repositories
        (full_name, html_url, description, stars, forks, language, license_name,
         pushed_at, topics, default_branch)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(full_name) DO UPDATE SET
          html_url=excluded.html_url, description=excluded.description,
          stars=excluded.stars, forks=excluded.forks, language=excluded.language,
          license_name=excluded.license_name, pushed_at=excluded.pushed_at,
          topics=excluded.topics, default_branch=excluded.default_branch,
          updated_at=CURRENT_TIMESTAMP
        ''', tuple(repo.get(k, "") for k in [
            "full_name", "html_url", "description", "stars", "forks", "language",
            "license_name", "pushed_at", "topics", "default_branch"
        ]))

def list_repositories():
    with connect() as conn:
        rows = conn.execute("SELECT * FROM repositories ORDER BY updated_at DESC").fetchall()
        return [dict(row) for row in rows]

def update_assessment(repo_id, values):
    allowed = {
        "category", "status", "notes", "relevance", "technical_quality",
        "license_commercial", "security_posture", "maintenance",
        "integration_ease", "operating_cost"
    }
    fields = [(k, v) for k, v in values.items() if k in allowed]
    if not fields:
        return
    assignments = ", ".join(f"{k}=?" for k, _ in fields)
    params = [v for _, v in fields] + [repo_id]
    with connect() as conn:
        conn.execute(f"UPDATE repositories SET {assignments}, updated_at=CURRENT_TIMESTAMP WHERE id=?", params)

def weighted_score(row):
    total = 0.0
    for field, weight in SCORE_FIELDS:
        total += (int(row.get(field, 0)) / 5.0) * weight
    return round(total, 1)
