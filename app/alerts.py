"""Authenticated, pilot-initiated alerts (demo). The AI model never triggers alerts.

Secrets (crew PIN hashes + salt) are NOT in this file. They come from environment variables or
Google Secret Manager through app.secrets_store:
    AEROASSIST_SALT   random string used when hashing PINs
    AEROASSIST_CREW   JSON: {"CAPT-001": {"name": "Capt. One", "pin_hash": "<hash>"}, ...}
Create them with:  python scripts/make_crew_env.py
Logins (sessions) and PIN lockouts are stored in SQLite, so they survive a restart.
"""
import hashlib
import hmac
import json
import logging
import os
import secrets
import time

from app.db import get_conn
from app.secrets_store import get_secret

log = logging.getLogger("aeroassist.alerts")

APPROVED_ALERTS = {
    "ASSIST_SECURITY": "Request security assistance",
    "ASSIST_MEDICAL": "Request medical assistance",
    "ASSIST_TECHNICAL": "Request technical ground support",
}
TOKEN_TTL = 300                      # seconds a login stays valid
MAX_FAILS, LOCK_SECONDS = 3, 60      # lockout after 3 wrong PINs
PBKDF2_ROUNDS = 200_000

# Escalation: an alert nobody acknowledges within this many seconds turns red and goes to the second desk.
ESCALATION_SECONDS = int(os.environ.get("AEROASSIST_ESCALATE_SECONDS", "60"))
ESCALATION_DESK = "Duty Supervisor Desk"
MAX_ESCALATION_LEVEL = 5


# ---------------------------------------------------------------- crew / secrets
def hash_pin(pin: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", pin.encode(), salt.encode(), PBKDF2_ROUNDS).hex()


def _salt() -> str:
    return get_secret("AEROASSIST_SALT", "")


_warned = False


def _crew() -> dict:
    global _warned
    raw = get_secret("AEROASSIST_CREW")
    if not raw:
        if not _warned:
            log.warning("AEROASSIST_CREW is not set: nobody can log in with a PIN. Run scripts/make_crew_env.py")
            _warned = True
        return {}
    try:
        return json.loads(raw)
    except ValueError:
        log.error("AEROASSIST_CREW is not valid JSON")
        return {}


def crew_name(crew_id: str) -> str:
    crew = _crew().get(crew_id)
    return crew["name"] if crew else crew_id


# ---------------------------------------------------------------- audit + sessions (SQLite)
def _audit(actor: str, action: str, details: str = "") -> None:
    conn = get_conn()
    conn.execute("INSERT INTO audit_log (actor, action, details) VALUES (?, ?, ?)",
                 (actor, action, details))
    conn.commit()
    conn.close()


def _tok_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def _new_session(crew_id: str) -> str:
    token = secrets.token_urlsafe(16)
    now = time.time()
    conn = get_conn()
    conn.execute("DELETE FROM sessions WHERE expires_at < ?", (now,))
    conn.execute("INSERT INTO sessions (token_hash, crew_id, expires_at) VALUES (?, ?, ?)",
                 (_tok_hash(token), crew_id, now + TOKEN_TTL))
    conn.commit()
    conn.close()
    return token


def crew_for(token: str):
    if not token:
        return None
    conn = get_conn()
    row = conn.execute("SELECT crew_id, expires_at FROM sessions WHERE token_hash=?",
                       (_tok_hash(token),)).fetchone()
    if row and row["expires_at"] < time.time():
        conn.execute("DELETE FROM sessions WHERE token_hash=?", (_tok_hash(token),))
        conn.commit()
        row = None
    conn.close()
    return row["crew_id"] if row else None


def authenticate(crew_id: str, pin: str):
    """Return (token, reason). reason is ok | invalid | locked. PINs are never logged."""
    now = time.time()
    conn = get_conn()
    f = conn.execute("SELECT fail_count, locked_until FROM login_fails WHERE crew_id=?", (crew_id,)).fetchone()
    count, locked_until = (f["fail_count"], f["locked_until"]) if f else (0, 0)
    if locked_until > now:
        conn.close()
        _audit(crew_id, "alert_login_locked")
        return None, "locked"
    crew = _crew().get(crew_id)
    good = crew["pin_hash"] if crew else "0" * 64          # always hash, so unknown IDs take the same time
    if not hmac.compare_digest(good, hash_pin(pin, _salt())) or crew is None:
        count += 1
        locked = now + LOCK_SECONDS if count >= MAX_FAILS else 0
        conn.execute("INSERT OR REPLACE INTO login_fails (crew_id, fail_count, locked_until) VALUES (?, ?, ?)",
                     (crew_id, 0 if locked else count, locked))
        conn.commit()
        conn.close()
        _audit(crew_id, "alert_login_failed")
        return None, "invalid"
    conn.execute("DELETE FROM login_fails WHERE crew_id=?", (crew_id,))
    conn.commit()
    conn.close()
    token = _new_session(crew_id)
    _audit(crew_id, "alert_login_ok")
    return token, "ok"


def authenticate_voice(crew_id: str) -> str:
    """Start a session after the spoken passphrase was matched by app.voice_codes (not by AI)."""
    token = _new_session(crew_id)
    _audit(crew_id, "alert_login_ok", "voice passphrase")
    return token


# ---------------------------------------------------------------- flight (roster, never typed by the pilot)
# DEMO: fixed roster. In production, replace get_flight() with a call to the airline's OFP / ACARS / dispatch system.
ACTIVE_FLIGHT = dict(name="Meridian 214", id="MXA214")
FLIGHT_ROSTER = {
    "CAPT-001": dict(name="Meridian 214", id="MXA214"),
    "FO-002": dict(name="Meridian 214", id="MXA214"),
}


def get_flight(crew_id: str = None) -> dict:
    fl = FLIGHT_ROSTER.get(crew_id) or ACTIVE_FLIGHT
    return dict(name=fl["name"], id=fl["id"])


def set_flight(name: str, flight_id: str) -> dict:
    name, flight_id = (name or "").strip()[:40], (flight_id or "").strip().upper()[:20]
    conn = get_conn()
    conn.execute("INSERT OR REPLACE INTO kv (k, v) VALUES ('flight_name', ?)", (name,))
    conn.execute("INSERT OR REPLACE INTO kv (k, v) VALUES ('flight_id', ?)", (flight_id,))
    conn.commit()
    conn.close()
    _audit("pilot", "flight_set", f"{name} | {flight_id}")
    return dict(name=name, id=flight_id)


# ---------------------------------------------------------------- alerts
_AGE = "CAST((julianday('now') - julianday(timestamp)) * 86400 AS INTEGER) AS age_seconds"


def send_alert(token: str, alert_type: str):
    """Return (alert dict, reason). reason is ok | unauthenticated | unknown_alert_type."""
    crew_id = crew_for(token)
    if not crew_id:
        return None, "unauthenticated"
    if alert_type not in APPROVED_ALERTS:
        return None, "unknown_alert_type"
    fl = get_flight(crew_id)
    conn = get_conn()
    cur = conn.execute("INSERT INTO alerts (crew_id, alert_type, status, flight_name, flight_id) "
                       "VALUES (?, ?, 'SENT', ?, ?)", (crew_id, alert_type, fl["name"], fl["id"]))
    alert_id = cur.lastrowid
    conn.commit()
    conn.close()
    _audit(crew_id, "alert_sent", f"id={alert_id} type={alert_type}")
    return dict(id=alert_id, status="SENT"), "ok"


def send_auto_alert(alert_type: str, details: str, source: str = "AEROASSIST-AUTO") -> dict:
    """Alert raised by the checklist engine (deterministic rule, not by the model). Carries flight name and ID."""
    fl = get_flight()
    conn = get_conn()
    cur = conn.execute("INSERT INTO alerts (crew_id, alert_type, status, flight_name, flight_id, details) "
                       "VALUES (?, ?, 'SENT', ?, ?, ?)", (source, alert_type, fl["name"], fl["id"], details))
    alert_id = cur.lastrowid
    conn.commit()
    conn.close()
    _audit(source, "alert_sent_auto", f"id={alert_id} type={alert_type} flight={fl['name']}/{fl['id']}")
    return dict(id=alert_id, status="SENT", flight_name=fl["name"], flight_id=fl["id"])


def get_alert(alert_id: int):
    conn = get_conn()
    row = conn.execute(f"SELECT *, {_AGE} FROM alerts WHERE id=?", (alert_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def list_alerts(limit: int = 20) -> list:
    conn = get_conn()
    rows = conn.execute(f"SELECT *, {_AGE} FROM alerts WHERE COALESCE(cleared,0)=0 ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    conn.close()
    out = []
    for r in rows:
        d = dict(r)
        d["escalation_seconds"] = ESCALATION_SECONDS
        d["escalation_desk"] = ESCALATION_DESK
        out.append(d)
    return out


def acknowledge_alert(alert_id: int, ack_by: str) -> bool:
    conn = get_conn()
    cur = conn.execute("UPDATE alerts SET status='ACKNOWLEDGED', acknowledged_by=?, "
                       "acknowledged_at=datetime('now') WHERE id=? AND status='SENT'",
                       (ack_by, alert_id))
    conn.commit()
    changed = cur.rowcount
    conn.close()
    if changed:
        _audit(ack_by, "alert_acknowledged", f"id={alert_id}")
    return bool(changed)


def escalate_overdue() -> list:
    """Raise the escalation level of every unacknowledged alert that has waited another
    ESCALATION_SECONDS. Level 1 = sent to the second desk; every further level re-notifies both desks.
    Returns [(alert_id, new_level), ...]."""
    conn = get_conn()
    rows = conn.execute(
        "SELECT id, escalation_level FROM alerts WHERE status='SENT' AND escalation_level < ? AND "
        "(julianday('now') - julianday(COALESCE(escalated_at, timestamp))) * 86400 >= ?",
        (MAX_ESCALATION_LEVEL, ESCALATION_SECONDS)).fetchall()
    done = []
    for r in rows:
        cur = conn.execute("UPDATE alerts SET escalation_level = escalation_level + 1, escalated_at = datetime('now') "
                           "WHERE id=? AND status='SENT' AND escalation_level=?", (r["id"], r["escalation_level"]))
        if cur.rowcount:
            done.append((r["id"], r["escalation_level"] + 1))
    conn.commit()
    conn.close()
    for alert_id, level in done:                     # audit after the commit so the DB is never locked twice
        _audit("AEROASSIST-ESCALATION", "alert_escalated",
               f"id={alert_id} level={level} desk={ESCALATION_DESK} after={ESCALATION_SECONDS}s")
    return done


# ---------------------------------------------------------------- alert report (popup + report window)
ALERT_INFO = {
    "ASSIST_SECURITY": dict(
        label="Security assistance request", priority="CRITICAL", team="Ground Security Desk",
        summary="The flight crew has requested security assistance. Immediate ground response is required.",
        actions=["Ground Security Desk to acknowledge the alert immediately.",
                 "Establish contact with the flight crew on the secure channel.",
                 "Notify airport security and operations control.",
                 "Do not discuss the alert on open frequencies."]),
    "ASSIST_MEDICAL": dict(
        label="Medical assistance request", priority="HIGH", team="Medical Support Desk",
        summary="The flight crew has requested medical assistance for a person on board.",
        actions=["Medical Support Desk to acknowledge the alert.",
                 "Contact the crew to confirm the number of people affected and their condition.",
                 "Arrange medical personnel and an ambulance at the destination or diversion airport.",
                 "Inform operations control of a possible diversion."]),
    "ASSIST_TECHNICAL": dict(
        label="Technical ground support request", priority="MEDIUM", team="Maintenance Control",
        summary="The flight crew has requested technical support from the ground.",
        actions=["Maintenance Control to acknowledge the alert.",
                 "Contact the crew to collect the ECAM messages and fault indications.",
                 "Prepare maintenance personnel and parts at the arrival station.",
                 "Inform operations control of any possible schedule impact."]),
    "AUTO_CHECKLIST_FAIL": dict(
        label="Automatic alert: checklist failure", priority="CRITICAL", team="Ground Operations Team",
        summary="AEROASSIST raised this alert automatically because most checklist steps failed.",
        actions=["Ground Operations Team to acknowledge the alert immediately.",
                 "Contact the flight crew and confirm the situation, using the flight name and ID shown.",
                 "Inform operations control, the nearest suitable airports and emergency services.",
                 "Keep the crew's frequency clear; do not ask for non-essential information."]),
}


def describe_alert(alert_id: int):
    """Full report for one alert (or None). Used by the popup and the report page."""
    row = get_alert(alert_id)
    if not row:
        return None
    info = ALERT_INFO.get(row["alert_type"], dict(
        label=APPROVED_ALERTS.get(row["alert_type"], row["alert_type"]), priority="HIGH",
        team="Ground Desk", summary="The flight crew has raised an alert.", actions=[]))
    crew = _crew().get(row["crew_id"])
    raised_by = crew["name"] if crew else row["crew_id"]
    details = row.get("details") or ""
    summary = details if (row["alert_type"] == "AUTO_CHECKLIST_FAIL" and details) else info["summary"]
    level = row.get("escalation_level") or 0
    timeline = [dict(time=row["timestamp"], event="Alert raised", by=raised_by)]
    if level:
        timeline.append(dict(time=row.get("escalated_at"), by=ESCALATION_DESK,
                             event=f"Not acknowledged within {ESCALATION_SECONDS} s: escalated"
                                   + (f" (reminder {level - 1})" if level > 1 else "")))
    if row["status"] == "ACKNOWLEDGED":
        timeline.append(dict(time=row["acknowledged_at"], event="Acknowledged by ground", by=row["acknowledged_by"]))
    return dict(id=row["id"], alert_type=row["alert_type"], label=info["label"],
                priority=info["priority"], team=info["team"], summary=summary,
                actions=info["actions"], crew_id=row["crew_id"], crew_name=raised_by,
                raised_at=row["timestamp"], status=row["status"],
                acknowledged_by=row["acknowledged_by"], acknowledged_at=row["acknowledged_at"],
                flight_name=row.get("flight_name") or "", flight_id=row.get("flight_id") or "",
                details=details, escalation_level=level, escalated_at=row.get("escalated_at"),
                escalation_desk=ESCALATION_DESK, age_seconds=row.get("age_seconds"),
                timeline=timeline)
