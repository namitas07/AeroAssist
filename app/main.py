"""AEROASSIST FastAPI entrypoint."""
import asyncio
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, WebSocket
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app import agent, alerts, live
from app.db import get_conn, init_db

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


async def _escalation_loop():
    """Every 5 s: any alert nobody acknowledged for ESCALATION_SECONDS is escalated (turns red, re-notifies)."""
    while True:
        try:
            await asyncio.to_thread(alerts.escalate_overdue)
        except Exception:
            logging.getLogger("aeroassist.escalation").exception("escalation check failed")
        await asyncio.sleep(5)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    task = asyncio.create_task(_escalation_loop())
    try:
        yield
    finally:
        task.cancel()


app = FastAPI(title="AEROASSIST", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
from app.extras import router as extras_router
app.include_router(extras_router)


class AskIn(BaseModel):
    text: str
    aircraft: str = "A320neo"
    lang: str = ""


class LoginIn(BaseModel):
    crew_id: str
    pin: str


class SendIn(BaseModel):
    token: str
    alert_type: str


class AckIn(BaseModel):
    by: str = "Ground Security Desk"


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/ask")
def ask(body: AskIn):
    result = agent.ask(body.text, body.aircraft, body.lang)
    conn = get_conn()
    conn.execute("INSERT INTO audit_log (actor, action, details) VALUES (?, ?, ?)",
                 ("pilot", "ask", f'{result["status"]} | {body.aircraft} | {body.text[:200]}'))
    conn.commit()
    conn.close()
    return result


@app.post("/api/alert/login")
def alert_login(body: LoginIn):
    token, reason = alerts.authenticate(body.crew_id.strip().upper(), body.pin)
    if reason == "locked":
        raise HTTPException(429, "Too many attempts. Try again in a minute.")
    if not token:
        raise HTTPException(401, "Authentication failed.")
    crew_id = alerts.crew_for(token)
    return dict(token=token, name=alerts.crew_name(crew_id), alert_types=alerts.APPROVED_ALERTS)


@app.post("/api/alert/send")
def alert_send(body: SendIn):
    alert, reason = alerts.send_alert(body.token, body.alert_type)
    if reason == "unauthenticated":
        raise HTTPException(401, "Session expired. Authenticate again. No alert was sent.")
    if reason == "unknown_alert_type":
        raise HTTPException(400, "Not an approved alert type. No alert was sent.")
    return alert


@app.get("/api/alert/{alert_id}")
def alert_status(alert_id: int):
    alert = alerts.get_alert(alert_id)
    if not alert:
        raise HTTPException(404, "Unknown alert")
    return alert


@app.get("/api/ground/alerts")
def ground_alerts():
    return alerts.list_alerts()


@app.post("/api/ground/alerts/{alert_id}/ack")
def ground_ack(alert_id: int, body: AckIn):
    if not alerts.acknowledge_alert(alert_id, body.by):
        raise HTTPException(409, "Alert not found or already acknowledged")
    return alerts.get_alert(alert_id)


@app.websocket("/ws/live")
async def ws_live(ws: WebSocket):
    await live.serve(ws)


@app.websocket("/ws/alert")
async def ws_alert(ws: WebSocket):
    await live.serve_alert(ws)


@app.get("/alert")
def alert_page():
    return FileResponse(STATIC_DIR / "alert.html")


@app.get("/ground")
def ground_page():
    return FileResponse(STATIC_DIR / "ground.html")


@app.get("/")
def root():
    return FileResponse(STATIC_DIR / "index.html")

from app import voice_codes
import logging

subtitle_log = logging.getLogger("aeroassist.subtitle")


class SubtitleIn(BaseModel):
    text: str


@app.post("/api/subtitle")
def subtitle(body: SubtitleIn):
    text = body.text.strip()
    if not text or len(text) > 600:
        raise HTTPException(400, "Invalid transcript length.")
    if "•••" in text or voice_codes.find_crew(text) or voice_codes.find_alert(text):
        raise HTTPException(400, "Protected alert phrases cannot be translated.")

    prompt = (
        "Translate the following transcript into English. "
        "If it is already English, return it unchanged. "
        "Preserve aviation terms and numbers. "
        "The text may be a short fragment: translate it as is and never ask for more text. "
        "Return only the translation, with no explanation.\n\n"
        + text
    )

    try:
        translated = agent._gen(prompt)
    except Exception:
        subtitle_log.exception("Subtitle translation failed")
        raise HTTPException(502, "Translation service failed.")

    if not translated:
        raise HTTPException(502, "Translation service returned no text.")

    return {"english": translated}


# ---- alert report: JSON for the popup + the page that opens in the new window ----
@app.get("/api/alert/{alert_id}/report")
def alert_report(alert_id: int):
    report = alerts.describe_alert(alert_id)
    if not report:
        raise HTTPException(404, "Unknown alert")
    return report


@app.get("/report")
def report_page():
    return FileResponse(STATIC_DIR / "report.html")


# ---- MEMORY-MODEL: view / edit what the assistant has learned ----------------------------
from app import memory as _memory


@app.get("/api/memory")
def memory_list():
    return _memory.all_items()


@app.delete("/api/memory/{mid}")
def memory_delete(mid: int):
    _memory.delete(mid)
    return {"ok": True}


@app.delete("/api/memory")
def memory_clear():
    _memory.clear()
    return {"ok": True}


# ---- MASTER-CHOICES: typed input uses the same conversation flow as voice ------------------------------
from app.db import audit as _audit

_SESSIONS = {}


class ConverseIn(BaseModel):
    text: str
    aircraft: str = "A320neo"
    lang: str = ""
    sid: str = "default"


@app.post("/api/converse")
def converse(body: ConverseIn):
    if len(_SESSIONS) > 200:
        _SESSIONS.clear()
    conv = _SESSIONS.setdefault(body.sid[:60], {})
    result = agent.conversation_ask(body.text[:600], body.aircraft, body.lang, conv)
    _audit("pilot", "converse", f'{result.get("status")} | {body.aircraft} | {body.text[:200]}')
    return result


# ---- FLIGHT-ALERTS: flight name / ID set by the pilot, stamped on every alert ----------------------------
class FlightIn(BaseModel):
    name: str = ""
    id: str = ""


@app.get("/api/flight")
def flight_get():
    return alerts.get_flight()


@app.post("/api/flight")
def flight_set(body: FlightIn):
    return alerts.set_flight(body.name, body.id)
