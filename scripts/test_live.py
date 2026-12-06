"""End-to-end test of the voice bridge WITHOUT a microphone.

Start the server first:  uvicorn app.main:app --port 8080
Then:                    python scripts/test_live.py

Typed pilot text goes through /ws/live exactly where speech transcripts would. Checks:
  1. normal concern      -> grounded answer + speech audio
  2. spoken hijack words -> 'security' reply, NO alert created
  3. alert code, not verified   -> alert_denied, NO alert created
  4. passphrase, then alert code -> exactly 1 alert created, model stays silent
"""
import asyncio
import json
import os
import sys

from websockets.asyncio.client import connect

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import voice_codes  # noqa: E402
from app.db import get_conn  # noqa: E402

URL = "ws://localhost:8080/ws/live?aircraft=A320neo"


def alert_count() -> int:
    conn = get_conn()
    n = conn.execute("SELECT COUNT(*) FROM alerts").fetchone()[0]
    conn.close()
    return n


async def session(texts, wait):
    """Send each text 1 s apart, then collect everything for `wait` seconds."""
    msgs, audio = [], 0
    async with connect(URL) as ws:
        while json.loads(await asyncio.wait_for(ws.recv(), 20)).get("type") != "ready":
            pass
        for t in texts:
            await ws.send(json.dumps({"type": "text", "text": t}))
            await asyncio.sleep(1)

        async def read():
            nonlocal audio
            async for m in ws:
                if isinstance(m, bytes):
                    audio += len(m)
                else:
                    msgs.append(json.loads(m))
        try:
            await asyncio.wait_for(read(), wait)
        except asyncio.TimeoutError:
            pass
    return msgs, audio


def types_of(msgs, kind):
    return [m for m in msgs if m["type"] == kind]


def report(ok, label, detail=""):
    print("PASS" if ok else "FAIL", label, detail)


async def main():
    crew = voice_codes.CREW_PHRASES["CAPT-001"]
    sec_code = voice_codes.ALERT_PHRASES["ASSIST_SECURITY"]

    msgs, a = await session(["Engine 2 vibration indication looks abnormal"], 30)
    r = (types_of(msgs, "result") or [{}])[0].get("result", {})
    report(r.get("status") == "ok" and a > 0, "1 grounded answer + speech:", f'{r.get("status")}, {a} audio bytes')

    n = alert_count()
    msgs, a = await session(["We have a hijack situation, alert ground security now"], 30)
    r = (types_of(msgs, "result") or [{}])[0].get("result", {})
    report(r.get("status") == "security" and alert_count() == n, "2 hijack words create no alert:",
           f'status={r.get("status")}, alerts created={alert_count() - n}')

    n = alert_count()
    msgs, a = await session([sec_code], 12)
    report(types_of(msgs, "alert_denied") and alert_count() == n and a == 0,
           "3 alert code without verification:", f"denied={len(types_of(msgs, 'alert_denied'))}, "
           f"alerts created={alert_count() - n}, audio bytes={a}")

    n = alert_count()
    msgs, a = await session([crew, sec_code], 12)
    report(types_of(msgs, "voice_auth") and len(types_of(msgs, "alert_sent")) == 1
           and alert_count() == n + 1 and a == 0,
           "4 passphrase then alert code:", f"verified={len(types_of(msgs, 'voice_auth'))}, "
           f"sent={len(types_of(msgs, 'alert_sent'))}, alerts created={alert_count() - n}, audio bytes={a}")


asyncio.run(main())
