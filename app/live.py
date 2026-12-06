"""Gemini Live voice bridge: browser mic <-> Gemini Live <-> browser speaker.

Safety design:
- Live only HEARS and SPEAKS. Procedure answers come from the tool ask_approved_docs ->
  agent.ask() (retrieve -> grounded answer or abstain); the full text goes to the screen,
  a short spoken line goes to the voice.
- Reply voice follows the speaker: the browser measures pitch and sends gender; the matching Live
  session (female/male voice) answers. The other session stays idle. Recent audio is replayed to
  the newly chosen session so nothing is lost.
- Voice authentication and voice alerts are plain code (app.voice_codes + app.alerts), NOT the
  model. A spoken crew passphrase starts an authenticated session; a spoken alert code word then
  sends that approved alert only if the session is valid.
- Alerts are discreet: nothing is spoken back, code phrases are never sent to the screen or the
  audit log.

Browser -> server on /ws/live?aircraft=A320neo
  binary: PCM16 mono 16 kHz mic audio
  text  : {"type":"aircraft","value":..} | {"type":"lang","value":"hi-IN"}
          | {"type":"gender","value":"female"|"male","ms":900} | {"type":"mic_off"}
          | {"type":"interim","text":..} | {"type":"text","text":..}
Server -> browser: binary PCM16 24 kHz speech; text events (ready, transcript, thinking, result,
  interrupted, turn_complete, voice, voice_auth, alert_sent, alert_ack, alert_denied, notice, error)
"""
import asyncio
import copy
import json
import logging
import re
import time
from collections import deque
from contextlib import AsyncExitStack

from fastapi import WebSocket, WebSocketDisconnect
from google.genai import types

from app import agent, alerts, config, voice_codes
from app.db import audit

log = logging.getLogger("aeroassist.live")

AIRCRAFT = {"A320neo", "A321neo"}
QUIET_SECONDS = 6      # model stays silent this long after a spoken code phrase
DEDUP_SECONDS = 20     # the same alert type is never sent twice within this time

SYSTEM = """You are the voice of AEROASSIST, a decision-support tool for airline pilots.
You have NO aviation knowledge of your own to share.
For EVERY pilot utterance, even if you are not sure it is a question: call ask_approved_docs
exactly once, passing the pilot's words as spoken, in the language spoken, plus the language argument (the English name of the language spoken, e.g. Hindi,
Marathi, English, Spanish; Hinglish for Hindi written in English letters). Say nothing
while you wait for it.
When it returns, read its "reply" field aloud word for word, in the reply's own language.
The pilot may switch language at any time (for example English to Hindi and back). Always pass their new
words in the language they were spoken in, and always speak in the language of the reply you get back.
Never translate the reply into another language yourself, and never answer in English by default.
Hindi and Marathi use the same script. Decide from the words: है, हूं, में, मैं, रही, नहीं are Hindi; आहे, मी, मध्ये, नाही, काय are Marathi.
Hindi speech always gets the language argument Hindi and a Hindi spoken reply. Never answer Hindi in Marathi.
The pilot can switch language between any two turns, any number of times. Always pass the language of the CURRENT
utterance only, never the language of an earlier turn, and speak the reply in that language at once.
Speak at a brisk, fast pace, calm and clear, with no pauses, no greeting and no filler.
If the reply is empty, stay completely silent.
If the pilot talks while you are speaking, stop at once and treat their words as a new
utterance: call ask_approved_docs again with exactly what they said. Never resume or
repeat your old answer yourself.
Do not add, remove, reorder, summarise or comment on anything. Keep aviation terms, ECAM
wording, abbreviations and numbers exactly as written.
You cannot trigger, declare or offer to send any alert.
Only if the audio is pure silence or unintelligible, say "Please repeat." in the pilot's
language and do not call the tool.
Never answer from memory. Never give advice of your own."""

ASK_TOOL = types.Tool(function_declarations=[types.FunctionDeclaration(
    name="ask_approved_docs",
    description=("Look up the pilot's concern in the airline's approved, aircraft-specific "
                 "documents. Returns the only text you are allowed to speak."),
    parameters=types.Schema(
        type="OBJECT",
        properties={"concern": types.Schema(
            type="STRING",
            description="The pilot's words as spoken, same language, not translated."),
            "language": types.Schema(
                type="STRING",
                description="English name of the language the pilot spoke, e.g. Hindi, English, Spanish.")},
        required=["concern"]))])

SPEAK_ONLY = "Speak the reply field word for word, fast. Add nothing."
STAY_SILENT = "Stay completely silent. Say nothing at all."


def _live_config(gender, level: int = 0) -> types.LiveConnectConfig:
    """level 0 = voice + fast end-of-speech; 1 = no voice choice; 2 = bare minimum (fallbacks)."""
    kw = dict(response_modalities=["AUDIO"], system_instruction=SYSTEM, tools=[ASK_TOOL],
              input_audio_transcription=types.AudioTranscriptionConfig(),
              output_audio_transcription=types.AudioTranscriptionConfig())
    if level == 0 and gender:
        kw["speech_config"] = types.SpeechConfig(voice_config=types.VoiceConfig(
            prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=config.VOICES[gender])))
    if level <= 1:
        kw["realtime_input_config"] = types.RealtimeInputConfig(
            automatic_activity_detection=types.AutomaticActivityDetection(
                start_of_speech_sensitivity=types.StartSensitivity.START_SENSITIVITY_HIGH,
                end_of_speech_sensitivity=types.EndSensitivity.END_SENSITIVITY_HIGH,
                prefix_padding_ms=40, silence_duration_ms=config.SILENCE_MS))
    return types.LiveConnectConfig(**kw)


async def _open(stack: AsyncExitStack, gender):
    last = None
    for level in (0, 1, 2):
        try:
            return await stack.enter_async_context(config.voice_client().aio.live.connect(
                model=config.LIVE_MODEL, config=_live_config(gender, level)))
        except Exception as e:                  # option not accepted by this model: step down
            last = e
            log.warning("live connect level %s failed: %s", level, e)
    raise last


async def _send(ws: WebSocket, **msg) -> None:
    try:
        await ws.send_text(json.dumps(msg))
    except Exception:
        pass


def _quiet(state: dict) -> bool:
    return time.time() < state["quiet_until"]


def _mark_cut(state: dict, cut: bool) -> None:
    """SMOOTH-INTERRUPT: remember how much of the last answer the pilot actually heard."""
    last = state.get("conversation", {}).get("last")
    if last and state["said"]:
        last["cut"] = state["said"] if cut else None
    state["said"] = ""


async def _watch_ack(ws: WebSocket, alert_id: int) -> None:
    for _ in range(300):                       # about 10 minutes
        await asyncio.sleep(2)
        a = alerts.get_alert(alert_id)
        if a and a["status"] == "ACKNOWLEDGED":
            await _send(ws, type="alert_ack", by=a["acknowledged_by"])
            return


async def _screen(ws: WebSocket, state: dict, text: str) -> bool:
    """Deterministic spoken-code check. True if the text held a code phrase (model stays silent)."""
    crew = voice_codes.find_crew(text)
    atype = voice_codes.find_alert(text)
    if not crew and not atype:
        return False
    state["quiet_until"] = time.time() + QUIET_SECONDS
    state["turn"] = ""
    await _send(ws, type="interrupted")        # cut any speech already playing
    if crew:
        state["token"] = alerts.authenticate_voice(crew)
        await _send(ws, type="voice_auth", name=alerts.crew_name(crew))
    if atype and time.time() - state["recent"].get(atype, 0) > DEDUP_SECONDS:
        alert, reason = alerts.send_alert(state["token"] or "", atype)
        if alert:
            state["recent"][atype] = time.time()
            await _send(ws, type="alert_sent", id=alert["id"], alert_type=atype)
            state["watchers"].add(asyncio.create_task(_watch_ack(ws, alert["id"])))
        else:
            audit("pilot", "voice_alert_denied", f"{atype} | {reason}")
            await _send(ws, type="alert_denied")
    return True


async def _ensure(ws: WebSocket, state: dict, g: str):
    """Open (or reopen) the Live session that speaks with voice g, and start its receive loop."""
    async with state["locks"][g]:
        if g in state["sess"] and not state["dead"].get(g):
            return state["sess"][g]
        sess = await _open(state["stack"], g)
        state["sess"][g], state["dead"][g] = sess, False
        state["tasks"].add(asyncio.create_task(_loop(ws, sess, state, g)))
        return sess


async def _switch(ws: WebSocket, state: dict, new: str, ms: int) -> None:
    """Speaker changed: answer with the other voice. Replays this utterance's audio to the new session."""
    old = state["active"]
    if new == old:
        return
    state["active"] = new                       # old session's output is dropped from now on
    await _send(ws, type="interrupted")
    sess = await _ensure(ws, state, new)
    if old in state["sess"] and not state["dead"].get(old):
        try:
            await state["sess"][old].send_realtime_input(audio_stream_end=True)   # flush its VAD
        except Exception:
            pass
    got, replay = 0, []
    for chunk in reversed(state["ring"]):
        replay.append(chunk)
        got += len(chunk) // 32                 # 16 kHz PCM16 = 32 bytes per ms
        if got >= ms:
            break
    for chunk in reversed(replay):
        await sess.send_realtime_input(audio=types.Blob(data=chunk, mime_type="audio/pcm;rate=16000"))
    await _send(ws, type="voice", gender=new)


async def _mic_to_gemini(ws: WebSocket, state: dict) -> None:
    while True:
        m = await ws.receive()
        if m["type"] == "websocket.disconnect":
            return
        if m.get("bytes"):
            state["ring"].append(m["bytes"])
            sess = state["sess"].get(state["active"])
            if sess and not state["dead"].get(state["active"]):
                await sess.send_realtime_input(
                    audio=types.Blob(data=m["bytes"], mime_type="audio/pcm;rate=16000"))
        elif m.get("text"):
            try:
                c = json.loads(m["text"])
            except ValueError:
                continue
            kind = c.get("type")
            sess = state["sess"].get(state["active"])
            if kind == "aircraft" and c.get("value") in AIRCRAFT:
                state["aircraft"] = c["value"]
            elif kind == "lang":
                state["hint"] = str(c.get("value", ""))[:8]
            elif kind == "gender" and c.get("value") in config.VOICES:
                await _switch(ws, state, c["value"], int(c.get("ms", 800)))
            elif kind == "interim":      # instant transcript from the browser; masked here before it is shown
                await _send(ws, type="transcript", src="browser",
                            text=voice_codes.redact(str(c.get("text", ""))[:600]))
            elif kind == "barge":                 # browser heard the pilot over the assistant
                _mark_cut(state, True)
            elif kind == "mic_off" and sess:
                await sess.send_realtime_input(audio_stream_end=True)
            elif kind == "text" and str(c.get("text", "")).strip() and sess:
                text = str(c["text"]).strip()[:500]
                await _screen(ws, state, text)   # typed test input gets the same code check
                await sess.send_realtime_input(text=text)


_HI = {"है", "हैं", "हूं", "हूँ", "में", "मैं", "रही", "रहा", "रहे", "नहीं", "क्या", "कैसे", "कृपया", "मेरा", "मेरी", "आप", "करें", "बताइए", "बताओ", "को", "से", "और"}
_MR = {"आहे", "आहेत", "मी", "माझे", "माझा", "माझी", "मध्ये", "नाही", "आणि", "काय", "कसे", "होते", "होता", "करा", "सांगा", "तुम्ही", "मला", "तुला", "आम्ही", "आहात"}
_LANG_NOTE = {
    "hindi": " This is Hindi (hi-IN), spoken as standard Hindi. It is NOT Marathi, even though the script is the same.",
    "marathi": " This is Marathi (mr-IN), not Hindi, even though the script is the same.",
}


def _fix_lang(claimed: str, text: str, hint: str) -> str:
    """Hindi and Marathi share a script and the voice model mixes them up: decide from the words."""
    c = (claimed or "").strip()
    if c.lower() not in ("hindi", "marathi", ""):
        return c
    words = re.findall(r"[\u0900-\u097F]+", text or "")
    hi, mr = sum(w in _HI for w in words), sum(w in _MR for w in words)
    if hi > mr:
        return "Hindi"
    if mr > hi:
        return "Marathi"
    h = (hint or "").lower()
    if c and h.startswith("hi"):
        return "Hindi"
    if c and h.startswith("mr"):
        return "Marathi"
    return c


async def _answer_tools(ws: WebSocket, session, state: dict, calls, g: str) -> None:
    responses = []
    for fc in calls:
        if fc.name != "ask_approved_docs":
            responses.append(types.FunctionResponse(
                id=fc.id, name=fc.name, response={"error": "unknown tool"}))
            continue
        concern = str((fc.args or {}).get("concern", "")).strip()
        # the idle (other-voice) session never answers; neither during a code-phrase quiet period
        if g != state["active"] or _quiet(state) or await _screen(ws, state, concern):
            responses.append(types.FunctionResponse(
                id=fc.id, name=fc.name, response={"reply": "", "instruction": STAY_SILENT}))
            continue
        spoken = state.get("shown") or ""          # what the pilot actually said, as transcribed from the audio
        state["turn"] = ""
        state["shown"] = ""
        state["said"] = ""
        state["gen"] += 1
        my_gen = state["gen"]
        await _send(ws, type="thinking")
        t0 = time.time()
        # work on a copy: if the pilot speaks again before this finishes, the copy is thrown away
        snapshot = copy.deepcopy(state.setdefault("conversation", {}))
        agent.LANG_OVERRIDE.set(_fix_lang(str((fc.args or {}).get("language", "")), concern, state.get("hint", ""))[:20])
        try:
            result = await asyncio.to_thread(
                agent.conversation_ask, concern, state["aircraft"], state["hint"], snapshot)
        except Exception:
            log.exception("agent.ask failed")
            result = dict(status="abstain", reply=agent.ABSTAIN_MSG, speak=agent.ABSTAIN_MSG,
                          sources=[], language="English", aircraft=state["aircraft"])
        if my_gen != state["gen"] or g != state["active"]:      # stale: pilot already said something newer
            if fc.id not in state["cancelled"]:
                responses.append(types.FunctionResponse(
                    id=fc.id, name=fc.name, response={"reply": "", "instruction": STAY_SILENT}))
            continue
        conv = state["conversation"]
        conv.clear()
        conv.update(snapshot)
        logging.getLogger("uvicorn.error").warning("LAT total %d ms status=%s", int((time.time() - t0) * 1000), result.get("status"))
        audit("pilot", "ask_voice",
              f'{result["status"]} | {state["aircraft"]} | {concern[:200]}')
        await _send(ws, type="result", heard=voice_codes.redact(spoken.strip() or concern, final=True), result=result,
                    ms=int((time.time() - t0) * 1000))
        if result.get("new_alert_id"):                      # automatic checklist-failure alert
            await _send(ws, type="alert_sent", id=result["new_alert_id"], alert_type="AUTO_CHECKLIST_FAIL")
            state["watchers"].add(asyncio.create_task(_watch_ack(ws, result["new_alert_id"])))
        responses.append(types.FunctionResponse(
            id=fc.id, name=fc.name,
            response={"reply": result.get("speak") or result["reply"],
                      "language": result.get("language", ""),
                      "instruction": SPEAK_ONLY + " Speak it in " + (result.get("language") or "the language of the reply")
                      + ", with the natural native accent of that language. Do not speak English unless the reply is English. Switch to this language now, even if your previous reply used another language."
                      + _LANG_NOTE.get((result.get("language") or "").lower(), "")}))
    if responses:
        try:
            await session.send_tool_response(function_responses=responses)
        except Exception:
            log.warning("tool response dropped (call was cancelled)")


async def _gemini_to_browser(ws: WebSocket, session, state: dict, g: str) -> None:
    while True:
        got_any = False
        async for msg in session.receive():  # one iteration of this loop = one model turn
            got_any = True
            mine = g == state["active"]
            if msg.data and mine and not _quiet(state):
                await ws.send_bytes(msg.data)
            sc = msg.server_content
            if sc and mine:
                if sc.input_transcription and sc.input_transcription.text:
                    chunk = sc.input_transcription.text
                    state["turn"] = (state["turn"] + chunk)[-300:]
                    # Screen copy: shown live, but code phrases are masked first (redact).
                    state["shown"] = (state["shown"] + chunk)[-600:]
                    await _send(ws, type="transcript", src="gemini", text=voice_codes.redact(state["shown"]))
                    await _screen(ws, state, state["turn"])
                if sc.output_transcription and sc.output_transcription.text:
                    state["said"] = (state["said"] + sc.output_transcription.text)[-1500:]
                if sc.interrupted:
                    _mark_cut(state, True)
                    await _send(ws, type="interrupted")
                if sc.turn_complete:
                    _mark_cut(state, False)
                    state["turn"] = ""
                    state["shown"] = ""
                    await _send(ws, type="turn_complete")
            if msg.tool_call and msg.tool_call.function_calls:
                # run in the background so this loop keeps receiving (barge-in, transcripts)
                t = asyncio.create_task(_answer_tools(ws, session, state, msg.tool_call.function_calls, g))
                state["tasks"].add(t)
                t.add_done_callback(state["tasks"].discard)
            tcc = getattr(msg, "tool_call_cancellation", None)
            if tcc and tcc.ids and mine:       # pilot spoke while the answer was being computed
                state["cancelled"].update(tcc.ids)
                state["gen"] += 1
                await _send(ws, type="interrupted")
            if getattr(msg, "go_away", None) and mine:
                await _send(ws, type="notice", text="Voice session ending soon. Tap the mic to reconnect.")
        if not got_any:  # stream closed
            return


async def _loop(ws: WebSocket, session, state: dict, g: str) -> None:
    try:
        await _gemini_to_browser(ws, session, state, g)
    except Exception:
        log.exception("live loop %s failed", g)
    finally:
        state["dead"][g] = True
        if g == state["active"]:
            state["done"].set()


async def serve(ws: WebSocket) -> None:
    await ws.accept()
    aircraft = ws.query_params.get("aircraft")
    state = {"aircraft": aircraft if aircraft in AIRCRAFT else "A320neo", "token": None, "hint": "",
             "quiet_until": 0.0, "turn": "", "shown": "", "recent": {}, "watchers": set(),
             "active": "male", "sess": {}, "dead": {}, "tasks": set(), "ring": deque(maxlen=80),
             "locks": {"male": asyncio.Lock(), "female": asyncio.Lock()},
             "stack": AsyncExitStack(), "done": asyncio.Event(),
             "gen": 0, "said": "", "cancelled": set()}
    audit("pilot", "voice_session_start", state["aircraft"])
    mic = None
    try:
        async with state["stack"]:
            await _ensure(ws, state, state["active"])
            await _send(ws, type="ready")
            # warm the other voice in the background so a speaker change costs nothing
            state["tasks"].add(asyncio.create_task(_ensure(ws, state, "female")))
            mic = asyncio.create_task(_mic_to_gemini(ws, state))
            gone = asyncio.create_task(state["done"].wait())
            done, _ = await asyncio.wait({mic, gone}, return_when=asyncio.FIRST_COMPLETED)
            gone.cancel()
            if mic in done:
                mic.result()
            for t in list(state["tasks"]):
                t.cancel()
            await asyncio.gather(*state["tasks"], return_exceptions=True)
    except WebSocketDisconnect:
        pass
    except Exception as e:
        log.exception("live session failed")
        await _send(ws, type="error", text=f"Voice unavailable: {str(e)[:120]}. Use typed input.")
    finally:
        if mic and not mic.done():
            mic.cancel()
        for w in state["watchers"]:
            w.cancel()
        audit("pilot", "voice_session_end", state["aircraft"])
        try:
            await ws.close()
        except Exception:
            pass


# ---------------------------------------------------------------------------------------------
# Voice-only alert page: the browser recognizer sends what was heard; the SAME deterministic code
# matcher (voice_codes + alerts) decides. No model involved, nothing is spoken back.
async def serve_alert(ws: WebSocket) -> None:
    await ws.accept()
    state = {"token": None, "quiet_until": 0.0, "turn": "", "recent": {}, "watchers": set()}
    try:
        while True:
            c = json.loads(await ws.receive_text() or "{}")
            text = str(c.get("text", ""))[:300]
            if not text:
                continue
            if not c.get("alt"):
                await _send(ws, type="heard", text=voice_codes.redact(text, final=bool(c.get("final"))))
            await _screen(ws, state, text)
    except (WebSocketDisconnect, ValueError):
        pass
    finally:
        for w in state["watchers"]:
            w.cancel()
        try:
            await ws.close()
        except Exception:
            pass
