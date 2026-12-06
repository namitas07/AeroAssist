"""Extras: offline sheets, audit CSV export, service worker, offline page. DEMO ONLY."""
import csv
import io
from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse, Response

from app.db import audit, get_conn

ROOT = Path(__file__).resolve().parent.parent
router = APIRouter()


def _cell(v) -> str:
    """Spreadsheet-safe cell: a leading = + - @ would run as a formula in Excel."""
    s = "" if v is None else str(v)
    return "'" + s if s[:1] in ("=", "+", "-", "@", "\t", "\r") else s


@router.get("/api/sheets")
def sheets():
    return FileResponse(ROOT / "data" / "sheets.json", media_type="application/json",
                        headers={"Cache-Control": "no-cache"})


@router.get("/api/audit.csv")
def audit_csv():
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT id, timestamp, actor, action, details FROM audit_log ORDER BY id").fetchall()
    finally:
        conn.close()
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["id", "timestamp_utc", "actor", "action", "details"])
    for r in rows:
        w.writerow([r["id"], _cell(r["timestamp"]), _cell(r["actor"]), _cell(r["action"]), _cell(r["details"])])
    return Response(buf.getvalue(), media_type="text/csv",
                    headers={"Content-Disposition": 'attachment; filename="aeroassist-audit-log.csv"'})


@router.post("/api/ground/alerts/clear-acknowledged")
def clear_acknowledged():
    """Clear acknowledged alerts and restart the numbering. The rows move to alerts_archive and the audit
    log keeps every record. With nothing left open the next alert is #1; open alerts keep their numbers."""
    conn = get_conn()
    try:
        conn.execute("""CREATE TABLE IF NOT EXISTS alerts_archive (
            orig_id INTEGER, timestamp TEXT, crew_id TEXT, alert_type TEXT, status TEXT, acknowledged_by TEXT,
            acknowledged_at TEXT, flight_name TEXT, flight_id TEXT, details TEXT, escalation_level INTEGER,
            escalated_at TEXT, archived_at TEXT DEFAULT (datetime('now')))""")
        conn.execute("""INSERT INTO alerts_archive (orig_id, timestamp, crew_id, alert_type, status, acknowledged_by,
            acknowledged_at, flight_name, flight_id, details, escalation_level, escalated_at)
            SELECT id, timestamp, crew_id, alert_type, status, acknowledged_by, acknowledged_at, flight_name,
                   flight_id, details, escalation_level, escalated_at FROM alerts WHERE status='ACKNOWLEDGED'""")
        n = conn.execute("DELETE FROM alerts WHERE status='ACKNOWLEDGED'").rowcount
        conn.execute("UPDATE sqlite_sequence SET seq=(SELECT COALESCE(MAX(id), 0) FROM alerts) WHERE name='alerts'")
        nxt = conn.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM alerts").fetchone()[0]
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    if n:
        audit("ground", "alerts_cleared", f"count={n} next_alert_number={nxt}")
    return {"cleared": n, "next_number": nxt}


@router.get("/sw.js")
def service_worker():
    return FileResponse(ROOT / "static" / "sw.js", media_type="application/javascript",
                        headers={"Service-Worker-Allowed": "/", "Cache-Control": "no-cache"})


@router.get("/offline")
def offline_page():
    return FileResponse(ROOT / "static" / "offline.html")
