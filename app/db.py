"""SQLite setup: audit log + alerts + persisted login sessions (all demo data)."""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "aeroassist.db"


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_conn()
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL DEFAULT (datetime('now')),
            actor TEXT,
            action TEXT,
            details TEXT
        );
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL DEFAULT (datetime('now')),
            crew_id TEXT,
            alert_type TEXT,
            status TEXT,
            acknowledged_by TEXT,
            acknowledged_at TEXT
        );
        -- login sessions survive a server restart; only a hash of the token is stored
        CREATE TABLE IF NOT EXISTS sessions (
            token_hash TEXT PRIMARY KEY,
            crew_id TEXT NOT NULL,
            expires_at REAL NOT NULL
        );
        -- PIN lockout state survives a restart too
        CREATE TABLE IF NOT EXISTS login_fails (
            crew_id TEXT PRIMARY KEY,
            fail_count INTEGER NOT NULL,
            locked_until REAL NOT NULL
        );
        """
    )
    cols = {r[1] for r in conn.execute("PRAGMA table_info(alerts)")}
    for c, decl in (("flight_name", "TEXT"), ("flight_id", "TEXT"), ("details", "TEXT"),
                    ("escalation_level", "INTEGER NOT NULL DEFAULT 0"), ("escalated_at", "TEXT"), ("cleared", "INTEGER NOT NULL DEFAULT 0")):
        if c not in cols:
            conn.execute(f"ALTER TABLE alerts ADD COLUMN {c} {decl}")
    conn.execute("CREATE TABLE IF NOT EXISTS kv (k TEXT PRIMARY KEY, v TEXT)")
    conn.commit()
    conn.close()


def audit(actor: str, action: str, details: str = "") -> None:
    conn = get_conn()
    conn.execute("INSERT INTO audit_log (actor, action, details) VALUES (?, ?, ?)",
                 (actor, action, details))
    conn.commit()
    conn.close()
