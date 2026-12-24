import sqlite3
from pathlib import Path
from .config import settings

def connect():
    Path(settings.database_path).parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(settings.database_path)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kind TEXT NOT NULL,
            content TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'recorded',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")

def add_record(kind: str, content: str, status: str = "recorded"):
    with connect() as db:
        cur = db.execute("INSERT INTO records(kind,content,status) VALUES(?,?,?)",
                         (kind, content, status))
        return cur.lastrowid

def get_records(limit: int = 50):
    with connect() as db:
        rows = db.execute("SELECT * FROM records ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(row) for row in rows]
