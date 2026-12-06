"""AEROASSIST agent (fast path): retrieve first -> ONE grounded LLM call -> screen text + short spoken line.

Gemini never answers from general knowledge. Citations come from retrieval metadata.
Security intent never triggers anything: it only points to the authenticated alert control.
"""
import re

from google.genai import types

from app import config, rag

ABSTAIN = {
    "English": "I cannot confirm an approved source for this. Please rephrase, give more detail, or consult the approved documents directly.",
    "Hindi": "मैं इसके लिए किसी स्वीकृत स्रोत की पुष्टि नहीं कर सकता। कृपया दोबारा बोलें, अधिक विवरण दें, या स्वीकृत दस्तावेज़ सीधे देखें।",
    "Marathi": "मी यासाठी मान्यताप्राप्त स्रोताची खात्री करू शकत नाही. कृपया पुन्हा सांगा, अधिक तपशील द्या किंवा मान्यताप्राप्त कागदपत्रे थेट पहा.",
    "Kannada": "ಇದಕ್ಕೆ ಅನುಮೋದಿತ ಮೂಲವನ್ನು ದೃಢೀಕರಿಸಲು ನನಗೆ ಸಾಧ್ಯವಿಲ್ಲ. ದಯವಿಟ್ಟು ಮತ್ತೊಮ್ಮೆ ಹೇಳಿ, ಹೆಚ್ಚಿನ ವಿವರ ನೀಡಿ, ಅಥವಾ ಅನುಮೋದಿತ ದಾಖಲೆಗಳನ್ನು ನೇರವಾಗಿ ನೋಡಿ.",
    "Tamil": "இதற்கு அங்கீகரிக்கப்பட்ட ஆதாரத்தை என்னால் உறுதிப்படுத்த முடியவில்லை. தயவுசெய்து மீண்டும் சொல்லுங்கள், கூடுதல் விவரம் தாருங்கள், அல்லது அங்கீகரிக்கப்பட்ட ஆவணங்களை நேரடியாகப் பாருங்கள்.",
    "Telugu": "దీనికి ఆమోదిత మూలాన్ని నేను నిర్ధారించలేను. దయచేసి మళ్లీ చెప్పండి, మరిన్ని వివరాలు ఇవ్వండి, లేదా ఆమోదిత పత్రాలను నేరుగా చూడండి.",
    "Bengali": "এর জন্য আমি কোনো অনুমোদিত উৎস নিশ্চিত করতে পারছি না। অনুগ্রহ করে আবার বলুন, আরও বিস্তারিত বলুন, অথবা অনুমোদিত নথি সরাসরি দেখুন।",
}
SECURITY = {
    "English": "I cannot trigger or declare an alert. Alerts are started only by the pilot, through the approved authenticated procedure.",
    "Hindi": "मैं अलर्ट शुरू या घोषित नहीं कर सकता। अलर्ट केवल पायलट द्वारा, स्वीकृत प्रमाणित प्रक्रिया से शुरू किया जाता है।",
    "Marathi": "मी अलर्ट सुरू किंवा जाहीर करू शकत नाही. अलर्ट फक्त वैमानिकाद्वारे, मान्यताप्राप्त प्रमाणित प्रक्रियेने सुरू केला जातो.",
    "Kannada": "ನಾನು ಎಚ್ಚರಿಕೆಯನ್ನು ಪ್ರಾರಂಭಿಸಲು ಅಥವಾ ಘೋಷಿಸಲು ಸಾಧ್ಯವಿಲ್ಲ. ಎಚ್ಚರಿಕೆಯನ್ನು ಪೈಲಟ್ ಮಾತ್ರ, ಅನುಮೋದಿತ ದೃಢೀಕೃತ ವಿಧಾನದ ಮೂಲಕ ಪ್ರಾರಂಭಿಸುತ್ತಾರೆ.",
    "Tamil": "என்னால் எச்சரிக்கையைத் தொடங்கவோ அறிவிக்கவோ முடியாது. எச்சரிக்கையை விமானி மட்டுமே, அங்கீகரிக்கப்பட்ட அங்கீகார நடைமுறை மூலம் தொடங்குவார்.",
    "Telugu": "నేను హెచ్చరికను ప్రారంభించలేను లేదా ప్రకటించలేను. హెచ్చరికను పైలట్ మాత్రమే, ఆమోదిత ధృవీకరణ విధానం ద్వారా ప్రారంభిస్తారు.",
    "Bengali": "আমি অ্যালার্ট শুরু বা ঘোষণা করতে পারি না। অ্যালার্ট শুধু পাইলট অনুমোদিত প্রমাণীকৃত পদ্ধতিতে শুরু করেন।",
}
# kept for scripts/test_agent.py and older imports
ABSTAIN_MSG = ABSTAIN["English"]
SECURITY_MSG = SECURITY["English"]

SCRIPTS = [("Kannada", "\u0c80", "\u0cff"), ("Tamil", "\u0b80", "\u0bff"), ("Telugu", "\u0c00", "\u0c7f"),
           ("Bengali", "\u0980", "\u09ff"), ("Hindi", "\u0900", "\u097f")]
HINTS = {"hi": "Hindi", "mr": "Marathi", "kn": "Kannada", "ta": "Tamil", "te": "Telugu",
         "bn": "Bengali", "en": "English"}
SEC_WORDS = re.compile(r"hijack|bomb|unlawful interference|terror|hostage|weapon|call security|"
                       r"alert security|ground security|अपहरण|हाईजैक|बम|आतंक|हथियार", re.I)

ANSWER_RULES = """You are AEROASSIST, decision support for pilots. Answer ONLY from the approved
sections below. Output EXACTLY this format and nothing else:
LANG: <language of the pilot message, e.g. English, Hindi, Marathi, Kannada, Tamil, Telugu, Bengali, Hinglish>
<then ONE of these>
a) NOT_COVERED   (ONLY if the sections are about a different system than the pilot's main concern. Vague, off-topic or missing follow-up answers, small talk, or a missing request for steps are NOT a reason: then give the steps of the best matching section)
b) SECURITY      (if the pilot asks to raise a hijack/threat/security alert)
c) the screen answer, then a line ###SPOKEN###, then the spoken answer

Screen answer: one short line on what applies, then the steps as written (numbered), then one
short line asking the pilot to confirm this applies to their aircraft and revision and to verify
in the source document. Approved procedures prevail.
Spoken answer: at most 2 short sentences, under 30 words, only the most important immediate actions
taken from the screen steps, in plain words for speaking. Do not say "details on screen"
or tell the pilot to look at the screen. No numbering. No new facts.
If the pilot message has an original concern plus clarifications, answer the original concern;
the clarifications are context only.
Rules: never add steps, values or advice that are not in the sections. Keep aviation terms, ECAM
wording, abbreviations and numbers in English. Reply in the pilot's language.

APPROVED SECTIONS (aircraft: {aircraft}):
{context}

Pilot concern: {text}"""

# thinking-off options tried in order; whichever the model accepts is remembered
_THINK = [lambda: types.ThinkingConfig(thinking_budget=0),
          lambda: types.ThinkingConfig(thinking_level="minimal"), lambda: None]
_think_i = 0
_ANS = {}


def _call(prompt: str, think, **cfg) -> str:
    kw = dict(temperature=0, max_output_tokens=500, **cfg)
    if think is not None:
        kw["thinking_config"] = think
    r = config.text_client().models.generate_content(
        model=config.TEXT_MODEL, contents=prompt, config=types.GenerateContentConfig(**kw))
    return (r.text or "").strip()


def _gen(prompt: str, **cfg) -> str:
    global _think_i
    while True:
        try:
            return _call(prompt, _THINK[_think_i](), **cfg)
        except Exception:
            if _think_i >= len(_THINK) - 1:
                raise
            _think_i += 1                      # that thinking option is not accepted: try the next


def detect_language(text: str, hint: str = "") -> str:
    h = HINTS.get((hint or "")[:2].lower(), "")
    for name, lo, hi in SCRIPTS:
        if any(lo <= ch <= hi for ch in text):
            return "Marathi" if name == "Hindi" and h == "Marathi" else name
    return "Hinglish" if h == "Hindi" else "English"


def _to_english(text: str) -> str:
    try:
        return _gen("Rewrite this pilot report as a short English search query for an aircraft manual, "
                    "using standard terms (ENG 1/2, ECAM, N1, N2, fire, smoke, vibration, oil pressure, "
                    "hydraulic). Focus on the main fault in the original concern; ignore small talk and "
                    "yes/no or location details. Reply with the query only.\n\n" + text) or text
    except Exception:
        return text


def _parse(raw: str):
    lang = ""
    m = re.match(r"\s*LANG:\s*(.+)\n", raw)
    if m:
        lang, raw = m.group(1).strip(), raw[m.end():]
    raw = raw.strip()
    if raw.startswith("NOT_COVERED"):
        return lang, "NOT_COVERED", ""
    if raw.startswith("SECURITY"):
        return lang, "SECURITY", ""
    screen, _, spoken = raw.partition("###SPOKEN###")
    return lang, screen.strip(), spoken.strip()


def _first_line(s: str) -> str:
    return next((l.strip() for l in s.splitlines() if l.strip()), "")


def _ask_once(text: str, aircraft: str = "A320neo", hint: str = "") -> dict:
    text = text.strip()
    key = (aircraft, text.lower(), hint)
    if key in _ANS:
        return dict(_ANS[key])
    lang = detect_language(text, hint)
    out = dict(language=lang, english_query=text, intent="information", aircraft=aircraft,
               sources=[], best_score=None)
    msgs = lambda d: d.get(lang, d["English"])         # noqa: E731 (Hinglish speaks English text)

    if SEC_WORDS.search(text):
        return {**out, "intent": "security_alert", "status": "security",
                "reply": msgs(SECURITY), "speak": msgs(SECURITY)}
    # Search on the original report; retain clarifications in the full prompt.
    search_text = text
    if text.startswith("Original concern: ") and "\nFirst clarification:" in text:
        search_text = text[len("Original concern: "):].split(
            "\nFirst clarification:", 1
        )[0].strip()
    res = rag.search_docs(search_text, aircraft)
    if res["status"] != "ok" and search_text != text:
        details = re.sub(r"^Original concern: |\n(?:First|Second) clarification: ", " ", text).strip()
        alt = rag.search_docs(details, aircraft)          # first report was vague: use the answers too
        if alt["status"] == "ok":
            res = alt
    if res["status"] != "ok" and res["reason"].startswith("no sufficiently"):
        # FIX-ROMANIZED-RETRY: romanized Hindi ("Engine mein aag lagi hai") is plain ASCII, so it used to
        # skip this retry and fail to match the English manuals. Translate whatever failed, always.
        full = re.sub(r"^Original concern: |\n(?:First|Second) clarification: ", " ", text).strip()
        for cand in dict.fromkeys([search_text, full]):
            out["english_query"] = _to_english(cand)
            res = rag.search_docs(out["english_query"], aircraft)
            if res["status"] == "ok":
                break
    out["best_score"] = res["best_score"]
    if res["status"] != "ok":
        return {**out, "status": "abstain", "reason": res["reason"],
                "reply": msgs(ABSTAIN), "speak": msgs(ABSTAIN)}
    res["results"] = [h for h in res["results"] if h["score"] >= rag.MIN_SCORE]
    context = "\n\n".join(f'[{h["source"]}] {h["section_title"]}\n{h["text"]}' for h in res["results"])
    # FIX-ALWAYS-STEPS: the pilot always wants the steps for the ORIGINAL concern, whatever the follow-up answers were
    ask_text = search_text + "\n\nThe pilot wants the approved procedure steps for this concern."
    if search_text != text and "\nFirst clarification:" in text:
        clar = text.split("\nFirst clarification:", 1)[1].replace("\nSecond clarification:", " |").strip()
        ask_text += "\nFollow-up answers (context only, may be unrelated or off-topic): " + clar
    got_lang, screen, spoken = _parse(_gen(ANSWER_RULES.format(aircraft=aircraft, context=context, text=ask_text)))
    if got_lang:
        out["language"] = got_lang
    if screen == "NOT_COVERED" or not screen:
        return {**out, "status": "abstain", "reason": "model: sections do not address concern",
                "reply": msgs(ABSTAIN), "speak": msgs(ABSTAIN)}
    if screen == "SECURITY":
        return {**out, "intent": "security_alert", "status": "security",
                "reply": msgs(SECURITY), "speak": msgs(SECURITY)}
    sources = [dict(source=h["source"], section_title=h["section_title"], score=h["score"], page=h.get("page", ""))
               for h in res["results"]]
    r = {**out, "status": "ok", "reply": screen, "speak": spoken or _first_line(screen), "sources": sources}
    if len(_ANS) > 256:
        _ANS.clear()
    _ANS[key] = dict(r)
    return r


FOLLOW_UP = {
    "English": "Is there anything else you can tell me about the indication?",
    "Hindi": "क्या आप इस संकेत के बारे में कुछ और बता सकते हैं?",
    "Marathi": "या संकेताबद्दल तुम्ही आणखी काही सांगू शकता का?",
    "Tamil": "இந்த அறிகுறி பற்றி மேலும் ஏதாவது சொல்ல முடியுமா?",
    "Telugu": "ఈ సూచన గురించి మీరు ఇంకా ఏమైనా చెప్పగలరా?",
    "Kannada": "ಈ ಸೂಚನೆಯ ಬಗ್ಗೆ ನೀವು ಇನ್ನೇನಾದರೂ ಹೇಳಬಹುದೇ?",
    "Bengali": "এই সংকেত সম্পর্কে আপনি আর কিছু বলতে পারেন?",
}


def ask(text: str, aircraft: str = "A320neo", hint: str = "") -> dict:
    result = _ask_once(text, aircraft, hint)
    if result.get("status") != "security":
        question = FOLLOW_UP.get(result.get("language"), FOLLOW_UP["English"])
        result["reply"] = result["reply"] + "\n\n" + question
        result["speak"] = result["speak"] + " " + question
    return result



def conversation_ask(text: str, aircraft: str, hint: str, conversation: dict) -> dict:
    """Ask two demo clarification questions before searching the documents."""
    text = text.strip()

    if SEC_WORDS.search(text):
        conversation.clear()
        return _ask_once(text, aircraft, hint)

    if (
        conversation.get("aircraft") != aircraft
        or conversation.get("hint") != hint
    ):
        conversation.clear()

    turns = list(conversation.get("turns", []))
    turns.append(text)

    if len(turns) <= 2:
        prompt = (
            "You are a DEMO assistant gathering details about a reported issue. "
            "Ask exactly one short, relevant follow-up question in the same "
            "language as the user's first report. Do not provide a diagnosis, "
            "procedure, numerical limit, instruction, or greeting. "
            "Do not repeat a question already asked. "
            "If the issue is unclear, ask the user to clarify it. "
            "Return only the question.\n\n"
            f"Original report: {turns[0]}\n"
        )

        if len(turns) == 2:
            prompt += (
                f"Previous question: {conversation.get('question', '')}\n"
                f"User's answer: {turns[1]}\n"
            )

        question = _gen(prompt).strip()
        if not question:
            raise RuntimeError("The follow-up service returned an empty question.")

        conversation.update({
            "aircraft": aircraft,
            "hint": hint,
            "turns": turns,
            "question": question,
        })

        return {
            "status": "clarification",
            "language": detect_language(turns[0], hint),
            "reply": question,
            "speak": question,
            "sources": [],
        }

    conversation.clear()
    combined = (
        "Original concern: " + turns[0]
        + "\nFirst clarification: " + turns[1]
        + "\nSecond clarification: " + turns[2]
    )
    return _ask_once(combined, aircraft, hint)


# Guard both typed and voice callers of _ask_once.
_ask_once_before_placeholder_guard = _ask_once
_PLACEHOLDER_PATTERN = re.compile(
    r"(?<![A-Za-z])(?:FL)?X{2,}(?:\.[X0-9]+)?",
    re.IGNORECASE,
)


_SPOKEN_PLACEHOLDER = re.compile(r"(?<![A-Za-z])(?:FL)?X{2,}(?:[.,]X+)*%?", re.IGNORECASE)


def _ask_once(text: str, aircraft: str = "A320neo", hint: str = "") -> dict:
    result = _ask_once_before_placeholder_guard(text, aircraft, hint)
    if result.get("status") == "abstain":
        import logging as _lg
        _lg.getLogger("uvicorn.error").warning("ABSTAIN reason=%s score=%s english_query=%r text=%r",
                                               result.get("reason"), result.get("best_score"),
                                               result.get("english_query"), text[:160])

    if result.get("status") == "security":
        return result

    displayed = result.get("reply") or ""
    spoken = result.get("speak") or ""

    if _PLACEHOLDER_PATTERN.search(displayed + "\n" + spoken):
        result = dict(result)
        result["reply"] = (
            displayed.rstrip()
            + "\nNote: values shown as XX are not given in the manual. "
              "Confirm them in the verified manual before use."
        )
        # do not let the voice read "X X" aloud
        result["speak"] = _SPOKEN_PLACEHOLDER.sub("the value in the manual", spoken)
        result["placeholders"] = True

    return result


# ===== SMOOTH-INTERRUPT: follow-ups and barge-in re-calculation =====================
# After an answer, anything the pilot says (also mid-answer, interrupting) is treated as a
# follow-up to THAT answer: correction, "done, what next", "repeat", or a brand new problem.
# No clarification questions are asked again. Still 100% grounded in the approved sections.
import time as _time
import logging as _logging

_FOLLOWUP_WINDOW = 300          # seconds the last answer stays "open" for follow-ups

_FOLLOWUP_RULES = """You are AEROASSIST, decision support for pilots. The pilot was already given
the approved procedure below and has now spoken again, possibly interrupting the answer midway.
Use ONLY the approved sections. Output EXACTLY this format and nothing else:
MODE: <AMEND | BLOCKED | CONTINUE | REPEAT | NEW | NOISE>
LANG: <language of the pilot's new message>
<then, ONLY for AMEND, BLOCKED, CONTINUE, REPEAT: the screen answer, a line ###SPOKEN###, the spoken answer>

AMEND    = the pilot corrects or adds facts (other engine, new symptom, "that is not it", a value).
           Re-derive the right steps from the sections for the corrected situation.
BLOCKED  = the pilot says a step cannot be done: a switch, valve, pushbutton or system is broken,
           stuck, failed, missing, not responding or has no effect. "this", "that" and "it" mean the
           step being spoken when they were cut off. NEVER repeat that step and never treat this as
           REPEAT or NOISE. Start the screen answer with one line naming the step that cannot be done.
           Then give ONLY what the approved sections themselves offer in its place: an explicit
           alternative or fallback, the next conditional step (for example "if it persists, shut down"),
           or a later step that achieves the same goal. If the sections hold no alternative for that
           specific item, say so plainly in one sentence ("No approved alternative for this is in the
           available documents."), then give the remaining applicable steps and tell the pilot to
           refer to ECAM and the source manual. Never invent an alternative.
CONTINUE = the pilot says they did a step, asks for the next step, says ok/go on/roger. Give the
           REMAINING steps only, starting after the last step the pilot confirms or heard.
REPEAT   = ONLY when the pilot explicitly asks to hear it again or says they did not hear it. Repeat from where they were cut off.
NEW      = a different, unrelated problem. Output nothing more.
NOISE    = unintelligible fragment or random words. Output nothing more.

Screen answer: one short line, then the numbered steps as written in the sections, then one short line
to verify in the source document. Spoken answer: max 2 short sentences, under 35 words, the most
important immediate actions, plain words, no numbering, no "see screen". Never add steps, values or
advice that are not in the sections. Keep aviation terms, ECAM wording, abbreviations and numbers in
English. Reply in the pilot's language.

APPROVED SECTIONS (aircraft: {aircraft}):
{context}

Original concern: {concern}
Corrections and answers so far: {notes}
Answer already given on screen:
{given}
{heard}
Pilot now says: {text}"""


def _guard_placeholders(result: dict) -> dict:
    displayed, spoken = result.get("reply") or "", result.get("speak") or ""
    if _PLACEHOLDER_PATTERN.search(displayed + "\n" + spoken):
        result = dict(result)
        result["reply"] = (displayed.rstrip() + "\nNote: values shown as XX are not given in the manual. "
                           "Confirm them in the verified manual before use.")
        result["speak"] = _SPOKEN_PLACEHOLDER.sub("the value in the manual", spoken)
        result["placeholders"] = True
    return result


def _followup(text: str, aircraft: str, hint: str, conversation: dict):
    """Returns a result dict, or None when the pilot started a new topic."""
    last = conversation["last"]
    concern = last["concern"]
    sections, seen = [], set()
    for q in (concern, text):                       # old context first, then whatever the new words add
        res = rag.search_docs(q, aircraft)
        if res["status"] != "ok":
            continue
        for h in res["results"]:
            if h["score"] >= rag.MIN_SCORE and (h["source"], h["section_title"]) not in seen:
                seen.add((h["source"], h["section_title"]))
                sections.append(h)
    sections = sections[:4]
    if not sections:
        return None
    context = "\n\n".join(f'[{h["source"]}] {h["section_title"]}\n{h["text"]}' for h in sections)
    cut = last.get("cut")
    if cut is None:
        heard = "The pilot heard the whole spoken answer."
    elif cut.strip():
        heard = f'The pilot heard only this much of the spoken answer before interrupting: "{cut.strip()[-400:]}"'
    else:
        heard = "The pilot interrupted before hearing any of the spoken answer."
    raw = _gen(_FOLLOWUP_RULES.format(
        aircraft=aircraft, context=context, concern=concern,
        notes=" | ".join(last.get("notes", [])) or "none", given=last["reply"], heard=heard, text=text))
    m = re.match(r"\s*MODE:\s*([A-Za-z]+)[^\n]*\n?", raw)
    mode = m.group(1).upper() if m else "AMEND"
    if m:
        raw = raw[m.end():]
    _logging.getLogger("uvicorn.error").warning("FOLLOWUP mode=%s cut=%r text=%r", mode, cut, text[:120])
    if mode == "NEW":
        return None
    if mode == "NOISE":                              # could not understand: just say the last answer again
        return dict(status="ok", language=last.get("language", "English"), aircraft=aircraft,
                    intent="information", reply=last["reply"], speak=last["speak"],
                    sources=last["sources"], best_score=None, interrupted=True)
    lang, screen, spoken = _parse(raw)
    if not screen or screen in ("NOT_COVERED", "SECURITY"):
        return dict(status="abstain", reason="follow-up not covered", language=last.get("language", "English"),
                    aircraft=aircraft, intent="information", sources=[], best_score=None,
                    reply=ABSTAIN.get(last.get("language"), ABSTAIN["English"]),
                    speak=ABSTAIN.get(last.get("language"), ABSTAIN["English"]))
    result = dict(status="ok", language=lang or last.get("language", "English"), aircraft=aircraft,
                  intent="information", reply=screen, speak=spoken or _first_line(screen),
                  sources=last["sources"], best_score=None, interrupted=True, mode=mode)
    result = _guard_placeholders(result)
    last.update(reply=result["reply"], speak=result["speak"], cut=None, ts=_time.time(),
                language=result["language"])
    if mode in ("AMEND", "BLOCKED"):
        last.setdefault("notes", []).append(text[:200])
        last["notes"] = last["notes"][-5:]
    return result


_conversation_ask_base = conversation_ask


def conversation_ask(text: str, aircraft: str, hint: str, conversation: dict) -> dict:
    text = text.strip()
    last = conversation.get("last")
    if (last and not SEC_WORDS.search(text) and last.get("aircraft") == aircraft
            and _time.time() - last.get("ts", 0) < _FOLLOWUP_WINDOW):
        try:
            r = _followup(text, aircraft, hint, conversation)
        except Exception:
            _logging.getLogger("uvicorn.error").exception("follow-up failed")
            r = None
        if r is not None:
            return r
        conversation.pop("last", None)               # new topic: start the normal flow again
    turns = list(conversation.get("turns", [])) + [text]
    result = _conversation_ask_base(text, aircraft, hint, conversation)
    if result.get("status") == "ok" and len(turns) >= 3:
        conversation["last"] = dict(concern=turns[0], notes=turns[1:3], aircraft=aircraft,
                                    reply=result["reply"], speak=result["speak"],
                                    sources=result.get("sources", []), language=result.get("language", "English"),
                                    cut=None, ts=_time.time())
    return result


# ===== MEMORY-MODEL: saved notes, learned answers, general-knowledge fallback ==========
# When the approved manuals do not cover a question the pilot still gets an answer, clearly
# labelled GENERAL KNOWLEDGE. Answers and "remember that ..." notes are stored and reused.
from app import memory as _mem

QUESTIONS_SKIP_CLARIFY = True     # False = always ask the two clarification questions first

_TEACH = re.compile(r"^\s*(?:hey\s+aero\s*assist[,\s]+)?(?:please\s+)?(?:remember|note|learn|save)\s*"
                    r"(?:this|that|it)?\s*[:,\-]?\s*(.{8,})$", re.I | re.S)
_FORGET = re.compile(r"^\s*(?:please\s+)?(?:forget\s+(?:that|this|it)|that(?:'s| is)\s+(?:wrong|incorrect)|"
                     r"delete\s+(?:that|this)(?:\s+(?:note|memory))?)\W*$", re.I)
_QUESTION = re.compile(r"^\s*(?:what|why|how|when|where|which|who|can|could|should|would|is|are|does|do|will|"
                       r"explain|tell me|define|difference|meaning)\b", re.I)

_GENERAL_RULES = """You are AEROASSIST, an aviation assistant for airline pilots. The approved manuals do
not cover this message, so answer helpfully from general aviation knowledge and from the saved notes below.
Output EXACTLY this format and nothing else:
LANG: <language of the pilot message>
<screen answer>
###SPOKEN###
<spoken answer>

Rules:
- The first line of the screen answer must be: GENERAL KNOWLEDGE - not from approved documents. Verify before use.
- Then a clear, concise, practical answer (short numbered steps if it is a procedure). For any abnormal or
  emergency situation tell the pilot to follow ECAM and the approved QRH/FCOM first; your guidance only supports that.
- State assumptions and uncertainty. If you do not know, say so. Never invent limits, speeds, times or values.
- Spoken answer: begin with a short phrase meaning "This is general knowledge, not from the approved manuals",
  then at most 2 short sentences, under 40 words, plain words, no numbering.
- Saved notes are earlier pilot notes or earlier answers: NOT verified. Use them if relevant and say so.
- Keep aviation terms, ECAM wording and abbreviations in English. Reply in the pilot's language.

Aircraft: {aircraft}
Saved notes:
{notes}
{context}
Pilot message: {text}"""


def _orig(text: str) -> str:
    if text.startswith("Original concern: "):
        return text[len("Original concern: "):].split("\nFirst clarification:", 1)[0].strip()
    return text


def _memory_command(text: str, aircraft: str):
    t = text.strip()
    m = _TEACH.match(t)
    if m and not t.endswith("?"):
        note = m.group(1).strip()
        _mem.remember("taught", aircraft, note, note)
        return dict(status="memory", language="English", aircraft=aircraft, intent="memory", sources=[],
                    best_score=None, reply=f"Noted. Saved to memory: {note}\nThis is your own note, not an approved document. "
                                           "Say \"forget that\" to remove it.", speak="Noted. Saved.")
    if _FORGET.match(t) and _mem.forget_last():
        return dict(status="memory", language="English", aircraft=aircraft, intent="memory", sources=[],
                    best_score=None, reply="Forgotten.", speak="Forgotten.")
    return None


def _general_fallback(text: str, aircraft: str, hint: str, context: str = ""):
    q = _orig(text)
    hits = _mem.recall(q, aircraft, k=4, min_score=0.72)
    for h in hits:                                   # asked before and answered: reuse instantly
        if h["kind"] == "general" and h["score"] >= 0.93 and not context:
            _mem.touch(h["id"])
            return dict(status="general", language=detect_language(q, hint), aircraft=aircraft, intent="information",
                        sources=[], best_score=None, reply=h["answer"], speak=h["speak"] or _first_line(h["answer"]),
                        reason="reused from memory", from_memory=True)
    notes = "\n".join(f'- [{h["kind"]}] {h["question"][:200]} -> {h["answer"][:500]}' for h in hits) or "none"
    raw = _gen(_GENERAL_RULES.format(aircraft=aircraft, notes=notes, context=context, text=text))
    lang, screen, spoken = _parse(raw)
    if not screen or screen in ("NOT_COVERED", "SECURITY"):
        return None
    label = "GENERAL KNOWLEDGE - not from approved documents. Verify before use."
    if not screen.upper().startswith("GENERAL KNOWLEDGE"):
        screen = label + "\n" + screen
    if not spoken:
        spoken = "This is general knowledge, not from the approved manuals. " + _first_line(screen.split("\n", 1)[-1])
    _mem.remember("general", aircraft, q, screen, spoken)
    return dict(status="general", language=lang or detect_language(q, hint), aircraft=aircraft, intent="information",
                sources=[], best_score=None, reply=screen, speak=spoken, reason="outside approved documents")


_ask_once_pre_memory = _ask_once


def _ask_once(text: str, aircraft: str = "A320neo", hint: str = "") -> dict:
    cmd = _memory_command(text, aircraft)
    if cmd:
        return cmd
    result = _ask_once_pre_memory(text, aircraft, hint)
    st = result.get("status")
    try:
        if st == "abstain":
            g = _general_fallback(text, aircraft, hint)
            if g:
                return _guard_placeholders(g)
        elif st == "ok":
            notes = _mem.recall(_orig(text), aircraft, k=1, min_score=0.72, kinds=("taught",))
            if notes:
                result = dict(result)
                result["reply"] += "\n\nYour saved note (not from approved documents): " + notes[0]["answer"]
    except Exception:
        _logging.getLogger("uvicorn.error").exception("memory layer failed")
    return result


_conversation_ask_pre_memory = conversation_ask


def conversation_ask(text: str, aircraft: str, hint: str, conversation: dict) -> dict:
    text = text.strip()
    cmd = _memory_command(text, aircraft)
    if cmd:
        return cmd
    last = conversation.get("last")
    open_ = bool(last) and last.get("aircraft") == aircraft and _time.time() - last.get("ts", 0) < _FOLLOWUP_WINDOW
    secure = bool(SEC_WORDS.search(text))

    def remember_last(r, concern, general):
        conversation["last"] = dict(concern=concern, notes=[], aircraft=aircraft, reply=r["reply"], speak=r["speak"],
                                    sources=r.get("sources", []), language=r.get("language", "English"),
                                    cut=None, ts=_time.time(), general=general)

    # follow-up after a general-knowledge answer: manuals first, otherwise continue the general chat
    if open_ and last.get("general") and not secure:
        r = _ask_once_pre_memory(text, aircraft, hint)
        if r.get("status") == "abstain":
            ctx = (f"Earlier the pilot asked: {last['concern']}\nYou answered: {last['reply'][:800]}\n")
            g = _general_fallback(text, aircraft, hint, ctx)
            if g:
                last.update(reply=g["reply"], speak=g["speak"], ts=_time.time())
                return _guard_placeholders(g)
        elif r.get("status") == "ok":
            conversation.pop("last", None)
            remember_last(r, text, False)
        return r

    # a plain question needs no clarification round: answer now (manuals first, then general knowledge)
    if (QUESTIONS_SKIP_CLARIFY and not open_ and not conversation.get("turns") and not secure
            and _QUESTION.match(text)):
        conversation.clear()
        r = _ask_once(text, aircraft, hint)
        if r.get("status") in ("ok", "general"):
            remember_last(r, text, r.get("status") == "general")
        return r

    r = _conversation_ask_pre_memory(text, aircraft, hint, conversation)
    if r.get("status") == "abstain" and r.get("reason") == "follow-up not covered" and last:
        ctx = f"Earlier the pilot was given:\n{last['reply'][:800]}\n"
        g = _general_fallback(text, aircraft, hint, ctx)
        if g:
            return _guard_placeholders(g)
    return r

# ===== MASTER-CHOICES: questions taken from the master manual, answered by tapping options; blocked steps =====
import json as _json
from pathlib import Path as _Path

_FU_PATH = _Path(__file__).resolve().parent.parent / "data" / "followups.json"
_FU_CACHE = {}
_YESNO = {
    "English": ("Yes", "No", "Not sure"), "Hinglish": ("Yes", "No", "Not sure"),
    "Hindi": ("हाँ", "नहीं", "पता नहीं"), "Marathi": ("होय", "नाही", "खात्री नाही"),
    "Kannada": ("ಹೌದು", "ಇಲ್ಲ", "ಖಚಿತವಿಲ್ಲ"), "Tamil": ("ஆம்", "இல்லை", "உறுதியாகத் தெரியவில்லை"),
    "Telugu": ("అవును", "కాదు", "ఖచ్చితంగా తెలియదు"), "Bengali": ("হ্যাঁ", "না", "নিশ্চিত নই"),
}
_YN = re.compile(r"^\s*(is|are|was|were|do|does|did|have|has|had|can|could|will|would|should)\b", re.I)


def _load_fu() -> dict:
    if "d" not in _FU_CACHE:
        try:
            _FU_CACHE["d"] = _json.loads(_FU_PATH.read_text(encoding="utf-8"))
        except Exception:
            _FU_CACHE["d"] = {}
    return _FU_CACHE["d"]


def _section_of(sources) -> str:
    for s in sources or []:
        m = re.search(r"§([\d.]+)", s.get("source", ""))
        if m:
            return m.group(1)
    return ""


_LATE = re.compile(r"\b(still|after|persist|have you|declared)\b", re.I)


def _next_q(sec: str, asked: list, late: bool):
    """Before the steps: identify the situation first. After the steps: check progress first."""
    qs = [f["q"] for f in _load_fu().get(sec, []) if f["q"] not in asked]
    qs.sort(key=lambda q: bool(_LATE.search(q)) != late)
    return qs[0] if qs else None


def _match_section(text: str, aircraft: str) -> str:
    res = rag.search_docs(text, aircraft)
    if res["status"] != "ok":
        res = rag.search_docs(_to_english(text), aircraft)
    return res["results"][0]["section"] if res["status"] == "ok" and res["results"] else ""


def _question_with_options(q: str, lang: str):
    """Manual question -> (question in the pilot's language, 2-4 tap options)."""
    yn = list(_YESNO.get(lang, _YESNO["English"]))
    if _YN.match(q):
        if lang in ("English", "Hinglish"):
            return q, yn
        try:
            t = _gen(f"Translate this question into {lang}. Keep aviation terms, abbreviations and numbers in "
                     f"English. Reply with the translation only.\n\n{q}")
            return (t or q), yn
        except Exception:
            return q, yn
    try:
        raw = _gen(
            f"Turn this cockpit question into tap-to-answer choices for a pilot. Language: {lang}. Reply with ONLY JSON: "
            '{"question": "...", "options": ["...", "..."]}. Give 2 to 4 short options (max 4 words each), mutually '
            "exclusive, each a realistic answer a pilot could give. The last option must mean Not sure. Keep aviation "
            f"terms, abbreviations and numbers in English.\n\nQuestion: {q}")
        m = re.search(r"\{.*\}", raw, re.S)
        d = _json.loads(m.group(0))
        opts = [str(o).strip() for o in d.get("options", []) if str(o).strip()][:4]
        if len(opts) >= 2:
            return (str(d.get("question") or q).strip()), opts
    except Exception:
        _logging.getLogger("uvicorn.error").warning("option generation failed for %r", q)
    return q, yn


_base_before_choices = _conversation_ask_base


def _conversation_ask_base(text: str, aircraft: str, hint: str, conversation: dict) -> dict:
    """Two clarification rounds. The questions come from the AeroAssist follow-up block of the matching
    manual entry (manual rule 10.2) and are shown with tap options. Falls back to the old open question."""
    text = text.strip()
    if SEC_WORDS.search(text):
        conversation.clear()
        return _ask_once(text, aircraft, hint)
    if conversation.get("aircraft") != aircraft or conversation.get("hint") != hint:
        conversation.clear()
    turns = list(conversation.get("turns", [])) + [text]
    if len(turns) >= 3:
        asked = list(conversation.get("asked", []))
        conversation.clear()
        combined = ("Original concern: " + turns[0] + "\nFirst clarification: " + turns[1]
                    + "\nSecond clarification: " + turns[2])
        r = _ask_once(combined, aircraft, hint)
        r["asked"] = asked
        return r
    lang = detect_language(turns[0], hint)
    sec = conversation.get("section") or _match_section(turns[0], aircraft)
    asked = list(conversation.get("asked", []))
    fq = _next_q(sec, asked, late=False)
    if not fq:                                   # no manual question available: old behaviour, plus options
        r = _base_before_choices(text, aircraft, hint, conversation)
        if r.get("status") == "clarification":
            q, opts = _question_with_options(r["reply"], r.get("language", lang))
            r.update(reply=q, speak=q, question=q, options=opts)
        return r
    q, opts = _question_with_options(fq, lang)
    conversation.update(aircraft=aircraft, hint=hint, turns=turns, question=q, section=sec, asked=asked + [fq])
    return dict(status="clarification", language=lang, reply=q, speak=q, sources=[], question=q, options=opts)


# ---- blocked steps: never "no alternative, next step" ---------------------------------------------------
_NEW_BLOCKED = """BLOCKED  = the pilot says a step cannot be done (broken, stuck, failed, missing, no effect). "this",
           "that" and "it" mean the step being spoken when they were cut off, or the step named in the message.
           NEVER repeat that step as a to-do, never treat it as REPEAT or NOISE, and NEVER answer only "no
           alternative" and move on. Build the screen answer like this:
           1. First line: the step number and wording, marked UNABLE (noted). Always use the English word UNABLE.
           2. Then what the approved sections themselves give for the same goal, in this order:
              a) a backup or redundant item (for example the second agent, another pushbutton, an alternate or
                 manual item named in the section),
              b) the section's own conditional or escalation steps (for example "if the warning persists",
                 land at the nearest suitable airport, evacuate per another section),
              c) the Practical solution text of the section.
              Name the exact step number or section for each, and give any wait time exactly as written.
           3. Then the numbered list of ALL steps still open, using the section's own step numbers, and keep every
              step already reported UNABLE in that list marked UNABLE, so nothing silently disappears.
           4. If the sections hold nothing for that item, say so in one sentence, then still give 2b, 2c and the
              open steps. Never invent an alternative, value or time.
"""
_i, _j = _FOLLOWUP_RULES.index("BLOCKED  ="), _FOLLOWUP_RULES.index("CONTINUE =")
_FOLLOWUP_RULES = _FOLLOWUP_RULES[:_i] + _NEW_BLOCKED + _FOLLOWUP_RULES[_j:]


# ---- after every manual answer: the next manual question, with tap options --------------------------------
_conversation_ask_pre_choices = conversation_ask


def conversation_ask(text: str, aircraft: str, hint: str, conversation: dict) -> dict:
    r = _conversation_ask_pre_choices(text, aircraft, hint, conversation)
    try:
        asked = r.pop("asked", None)
        last = conversation.get("last")
        if r.get("status") == "ok" and last is not None and not r.get("options"):
            if asked is not None:
                last["asked"] = asked
            sec = _section_of(r.get("sources")) or last.get("section", "")
            last["section"] = sec
            done = last.setdefault("asked", [])
            fq = _next_q(sec, done, late=True)
            if fq:
                q, opts = _question_with_options(fq, r.get("language", "English"))
                done.append(fq)
                r.update(question=q, options=opts, reply=r["reply"].rstrip() + "\n\n" + q,
                         speak=(r.get("speak") or "") + " " + q)
    except Exception:
        _logging.getLogger("uvicorn.error").exception("choices layer failed")
    return r


# ===== CHECKLIST-ENGINE: manual chapters 11-13 (verify cues, alternates, score, Safe-State Picture, citations) =====
from app import checklist as _cl

_cl.configure(_gen, _to_english)
_conversation_ask_pre_checklist = conversation_ask


def conversation_ask(text: str, aircraft: str, hint: str, conversation: dict) -> dict:
    text = text.strip()
    skip = bool(SEC_WORDS.search(text) or _TEACH.match(text) or _FORGET.match(text))
    if not skip and _cl.available():
        try:
            r = _cl.handle(text, aircraft, detect_language(text, hint), conversation, bool(_QUESTION.match(text)))
        except Exception:
            _logging.getLogger("uvicorn.error").exception("checklist engine failed")
            r = None
        if r is not None:
            return r
    r = _conversation_ask_pre_checklist(text, aircraft, hint, conversation)
    try:                                                   # every manual answer names section, page and topic
        if r.get("status") == "ok" and not r.get("checklist"):
            c = _cl.citation(_section_of(r.get("sources")))
            if c:
                r["reply"] = r["reply"].rstrip() + "\n\n" + c
                r["speak"] = (r.get("speak") or "") + " " + c
    except Exception:
        _logging.getLogger("uvicorn.error").exception("citation failed")
    return r


# ===== MULTILANG: reply in the language of the pilot's LATEST message (switching mid-conversation works) =====
import functools as _ft

_EXTRA_SCRIPTS = [("Japanese", "\u3040", "\u30ff"), ("Chinese", "\u4e00", "\u9fff"), ("Korean", "\uac00", "\ud7af"),
                  ("Gujarati", "\u0a80", "\u0aff"), ("Punjabi", "\u0a00", "\u0a7f"), ("Malayalam", "\u0d00", "\u0d7f"),
                  ("Odia", "\u0b00", "\u0b7f"), ("Arabic", "\u0600", "\u06ff"), ("Hebrew", "\u0590", "\u05ff"),
                  ("Thai", "\u0e00", "\u0e7f"), ("Greek", "\u0370", "\u03ff"), ("Russian", "\u0400", "\u04ff")]
_MR_WORDS = {"आहे", "आहेत", "आहात", "नाही", "माझे", "माझा", "माझी", "मला", "काय", "तुम्ही", "आणि", "मध्ये",
             "झाले", "झाली", "झाला", "आला", "आली", "होत", "होते", "करा", "करू", "पाहिजे"}
_HI_WORDS = {"है", "हैं", "नहीं", "में", "मेरा", "मेरी", "मेरे", "क्या", "और", "रहा", "रही", "रहे", "को", "से", "पर",
             "हुआ", "हुई", "गया", "गई", "था", "थी", "हो", "करो", "कर", "मुझे", "आप", "है।"}
_EN_WORDS = set("""the a an is are was were be been to of and or in on at for with my our your i we you it its this
that there here not no yes ok okay what why how when where which do does did have has had can could will would should
please engine engines fire smoke warning caution ecam fault failure failed hydraulic fuel oil pressure temperature
vibration light lights flap flaps slat slats gear brake brakes landing takeoff approach cabin bleed pack apu generator
electrical elec smell indication message display checklist procedure steps step confirm cancel unable verified seen
alert help stop next continue again repeat low high left right both over under after before still sure number one two
three four five six seven eight nine zero on off ng n1 n2 egt eng""".split())


@_ft.lru_cache(maxsize=512)
def _latin_lang(text: str) -> str:
    """Latin-script text that is not obviously English: ask the model once (cached)."""
    try:
        raw = _gen("What language is this text written in? Reply with ONE word: the English name of the language "
                   "(for example Spanish, French, German, Italian, Portuguese, Indonesian, Turkish, Marathi, Tamil). "
                   "If it is Hindi written in English letters, reply Hinglish. If English, reply English.\n\n" + text)
    except Exception:
        return "English"
    first = raw.splitlines()[0] if raw else ""
    w = re.sub(r"[^A-Za-z -]", "", first).strip()
    if not w or len(w) > 20:
        return "English"
    return "Hinglish" if w.lower() == "hindi" else w.title()


def detect_language(text: str, hint: str = "") -> str:
    h = HINTS.get((hint or "")[:2].lower(), "")
    t = text or ""
    dev = [ch for ch in t if "\u0900" <= ch <= "\u097f"]
    if dev:                                              # Hindi vs Marathi: by words, the dropdown only breaks a tie
        toks = set(re.findall(r"[\u0900-\u097f]+", t))
        mr, hi = len(toks & _MR_WORDS), len(toks & _HI_WORDS)
        if mr != hi:
            return "Marathi" if mr > hi else "Hindi"
        return "Marathi" if h == "Marathi" else "Hindi"
    for name, lo, hi_ in SCRIPTS + _EXTRA_SCRIPTS:
        if any(lo <= ch <= hi_ for ch in t):
            return name
    words = re.findall(r"[^\W\d_]+", t.lower())
    if len(words) <= 2:
        return "English"
    accented = any(ord(ch) > 127 for ch in t)
    known = sum(w in _EN_WORDS for w in words)
    if not accented and known / len(words) >= 0.5:
        return "English"
    return _latin_lang(" ".join(words)[:200])


def _gen_big(prompt: str) -> str:
    """Like _gen but with room for a long answer."""
    global _think_i
    while True:
        try:
            th = _THINK[_think_i]()
            kw = dict(temperature=0, max_output_tokens=2500)
            if th is not None:
                kw["thinking_config"] = th
            r = config.text_client().models.generate_content(
                model=config.TEXT_MODEL, contents=prompt, config=types.GenerateContentConfig(**kw))
            return (r.text or "").strip()
        except Exception:
            if _think_i >= len(_THINK) - 1:
                raise
            _think_i += 1


_SEP = "<<<>>>"


def _translate_result(r: dict, lang: str) -> dict:
    vals = []
    for k in ("reply", "speak", "question"):
        v = r.get(k)
        if isinstance(v, str) and v.strip() and v not in vals:
            vals.append(v)
    opts = r.get("options") if isinstance(r.get("options"), list) else []
    for o in opts:
        if isinstance(o, str) and o.strip() and o not in vals:
            vals.append(o)
    if not vals:
        return r
    head = (f"Translate into {lang}. Keep aviation terms, ECAM wording, abbreviations, numbers, step numbers, the word "
            f"UNABLE, section and page references, and line breaks exactly as they are. Do not add, remove or "
            f"explain anything. The text has {len(vals)} part(s) separated by a line containing only {_SEP}. "
            f"Translate each part and keep the {_SEP} separator lines. Reply with the translation only.\n\n")
    out = [x.strip() for x in _gen_big(head + ("\n" + _SEP + "\n").join(vals)).split(_SEP)]
    if len(out) != len(vals) or not all(out):
        out = [_gen_big(f"Translate into {lang}. Keep aviation terms, abbreviations, numbers and line breaks exactly. "
                        f"Reply with the translation only.\n\n{v}") for v in vals]
    m = dict(zip(vals, out))
    r = dict(r)
    for k in ("reply", "speak", "question"):
        if isinstance(r.get(k), str) and r[k] in m:
            r[k] = m[r[k]]
    if opts:
        r["options"] = [m.get(o, o) if isinstance(o, str) else o for o in opts]
    r["language"] = lang
    return r


def _turn_lang(text: str, hint: str, conv: dict) -> str:
    t = (text or "").strip()
    latin_only = not any(ord(c) > 0x24F for c in t)
    _ws = re.findall(r"[a-z]+", t.lower())
    _ACK_WORDS = {"yes", "no", "ok", "okay", "sure", "not", "seen", "done", "verified", "next", "yeah", "nope", "cancel"}
    if latin_only and _ws and len(_ws) <= 3 and all(w in _ACK_WORDS for w in _ws) and conv.get("_lang"):
        return conv["_lang"]                              # "yes" / "no" / "not sure": keep the current language
    return detect_language(t, hint)


def _same_lang(a: str, b: str) -> bool:
    a, b = (a or "").lower(), (b or "").lower()
    return a == b or (a in ("english", "hinglish", "") and b in ("english", "hinglish"))


_conversation_ask_pre_multilang = conversation_ask


def conversation_ask(text: str, aircraft: str, hint: str, conversation: dict) -> dict:
    want = _turn_lang(text, hint, conversation)
    r = _conversation_ask_pre_multilang(text, aircraft, hint, conversation)
    try:
        if r and not _same_lang(r.get("language"), want):
            r = _translate_result(r, want)
        elif r and want not in ("English", "Hinglish"):
            r["language"] = want
    except Exception:
        _logging.getLogger("uvicorn.error").exception("multilang translate failed")
    conversation["_lang"] = want
    return r


# ===== SPEED-UP: fewer / parallel / cached model calls, warm start, per-step timing in the log =====
import contextvars as _cv
import threading as _th
import time as _time
from concurrent.futures import ThreadPoolExecutor as _TPE

LANG_OVERRIDE = _cv.ContextVar("aeroassist_lang", default="")     # set by live.py: the language Gemini heard
_log = _logging.getLogger("uvicorn.error")


def _timed(fn, label):
    def w(*a, **k):
        t = _time.time()
        try:
            return fn(*a, **k)
        finally:
            _log.warning("LAT %s %d ms", label, (_time.time() - t) * 1000)
    return w


# 1) the voice model already knows which language it heard: no extra model call to detect it
_detect_language_pre_speed = detect_language


def detect_language(text: str, hint: str = "") -> str:
    # LANG-SWITCH: the words of THIS utterance decide; the voice model's claim only breaks ties
    ov = (LANG_OVERRIDE.get() or "").strip()
    t = text or ""
    dev = set(re.findall(r"[\u0900-\u097f]+", t))
    if dev:                                              # Hindi vs Marathi: by words
        mr, hi = len(dev & _MR_WORDS), len(dev & _HI_WORDS)
        if mr != hi:
            return "Marathi" if mr > hi else "Hindi"
        if ov.lower() in ("hindi", "marathi"):
            return ov.title()
        return _detect_language_pre_speed(text, hint)
    if any(ord(ch) > 0x24F for ch in t):                 # any other non-Latin script: the letters decide
        return _detect_language_pre_speed(text, hint)
    words = re.findall(r"[^\W\d_]+", t.lower())
    if words and not any(ord(ch) > 127 for ch in t) and sum(w in _EN_WORDS for w in words) / len(words) >= 0.5:
        return "English"                                 # plain English, whatever language was used last turn
    if re.fullmatch(r"[A-Za-z][A-Za-z \-]{2,19}", ov):
        low = ov.lower()
        if "english" in low:
            return "English"
        return "Hinglish" if low == "hinglish" else ov.title()
    return _detect_language_pre_speed(text, hint)


# 2) cache the tap-option / translated question for a manual follow-up question
_QWO = {}
_question_with_options_pre_speed = _question_with_options


def _question_with_options(q: str, lang: str):
    k = (q, lang)
    if k not in _QWO:
        if len(_QWO) > 300:
            _QWO.clear()
        _QWO[k] = _question_with_options_pre_speed(q, lang)
    a, b = _QWO[k]
    return a, list(b)


# 3) cached English search query (also re-wired into the checklist engine)
_to_english = _ft.lru_cache(maxsize=512)(_timed(_to_english, "to_english"))
_gen = _timed(_gen, "gen")
_cl.configure(_gen, _to_english)

# 4) non-English text: search with the original words AND an English rewrite at the same time
_POOL = _TPE(max_workers=4)
_search_pre_speed = rag.search_docs


def _search_fast(query: str, aircraft: str, top_k: int = 3) -> dict:
    if query.isascii() or len(query) > 400:
        return _search_pre_speed(query, aircraft, top_k)

    def via_english():
        en = _to_english(query)
        return _search_pre_speed(en, aircraft, top_k) if en and en != query else None

    f2 = _POOL.submit(via_english)
    a = _search_pre_speed(query, aircraft, top_k)
    if a["status"] == "ok" and (a["best_score"] or 0) >= 0.72:
        return a                                         # confident already: do not wait
    try:
        b = f2.result(timeout=8)
    except Exception:
        b = None
    ok = [x for x in (a, b) if x and x["status"] == "ok"]
    return max(ok, key=lambda x: x["best_score"] or 0) if ok else a


rag.search_docs = _timed(_search_fast, "search")


# 5) warm start: first question no longer pays for cold connections
def _prewarm():
    try:
        _gen("Reply with OK.")
        rag._embed_q("engine fire")
        rag.search_docs("engine fire", "A320neo")
    except Exception:
        _log.warning("prewarm skipped", exc_info=True)


try:
    rag._collection()
except Exception:
    pass
_th.Thread(target=_prewarm, daemon=True).start()


# ===== FULL-TRANSLATE: every reply, checklist card and button follows the language of the latest utterance =====
import copy as _copy

_LABELS = {
    "sec": "Section", "pg": "page", "sheet": "verification sheet", "v": "Verified", "altv": "Verified (alternate)",
    "failed_b": "FAILED", "alt_b": "Not verified · alternate", "cxl_b": "Cancelled · alternate", "now": "NOW",
    "step": "Step", "confirm": "Confirm", "alternate": "Alternate", "failed": "Failed", "level": "Level",
    "btn_no": "Not seen", "btn_cx": "Cancel step", "btn_av": "Alternate verified", "btn_af": "Alternate failed",
    "stop_chk": "STOP-RULE CHECK", "yes": "Yes", "no": "No",
    "ssp_tick": "SAFE-STATE PICTURE · tick what the display shows", "conf_pic": "Confirm picture", "score": "Score",
    "escal": "Entry escalation", "stop_app": "STOP-RULE applied", "open_h": "OPEN ITEMS AND SOLUTIONS",
    "failed_w": "FAILED", "ssp_h": "SAFE-STATE PICTURE", "not_shown": "NOT shown",
    "ret": "Return to the matching step.", "confirmed": "Confirmed", "fb_h": "UNIVERSAL FALLBACK (manual 12.5)",
    "if_not": "If not", "mayday_h": "MAYDAY TEMPLATE · the pilot transmits",
    "alerted": "Ground team alerted automatically", "alert": "Alert", "flight": "Flight", "not_set": "NOT SET",
    "flight_unset": "Flight name and ID NOT SET (use the Flight panel)",
}
_TR_CACHE = {}
_TR_PROMPT = ("Translate each part into {lang}. Keep aviation terms, ECAM wording, abbreviations, numbers, step "
              "numbers, section and page references and symbols exactly as they are. Do not add, remove or explain "
              "anything. The text has {n} part(s) separated by a line containing only <<<>>>. Keep those separator "
              "lines. Reply with the translation only.\n\n")


def _tr_many(strings, lang: str) -> dict:
    """Translate short strings in one call; results are cached per (language, text)."""
    need = [x for x in dict.fromkeys(strings) if isinstance(x, str) and x.strip() and (lang, x) not in _TR_CACHE]
    for i in range(0, len(need), 45):
        part = need[i:i + 45]
        try:
            out = [x.strip() for x in _gen_big(_TR_PROMPT.format(lang=lang, n=len(part))
                                               + "\n<<<>>>\n".join(part)).split("<<<>>>")]
            if len(out) != len(part) or not all(out):
                raise ValueError("part count changed")
        except Exception:
            out = []
            for x in part:
                try:
                    out.append(_gen_big(f"Translate into {lang}. Keep aviation terms, abbreviations and numbers "
                                        f"exactly. Reply with the translation only.\n\n{x}") or x)
                except Exception:
                    out.append(x)
        for x, t in zip(part, out):
            _TR_CACHE[(lang, x)] = t
    return {x: _TR_CACHE.get((lang, x), x) for x in strings if isinstance(x, str)}


def _localize_checklist(r: dict, lang: str) -> dict:
    c = r.get("checklist")
    if not c:
        return r
    c = _copy.deepcopy(c)
    strs = [c.get("topic"), c.get("citation"), c.get("stop_question"), c.get("level_text"), c.get("escalation")]
    strs += list(c.get("ssp") or []) + list(c.get("stop_notes") or []) + list(c.get("ssp_missing") or [])
    for st in c.get("steps", []):
        strs.append(st.get("action"))
        if st.get("current") or st.get("status") == "FAILED":
            strs.append(st.get("cue"))
        if st.get("status") in ("ALT", "CXL", "FAILED"):
            strs.append(st.get("alt"))
    for o in c.get("open_items") or []:
        strs += [o.get("action"), o.get("alt")]
    for f in c.get("fallback") or []:
        strs += [f.get("action"), f.get("cue"), f.get("alt")]
    lab_f = _POOL.submit(_tr_many, list(_LABELS.values()), lang)
    m = _tr_many([x for x in strs if x], lang)
    lab = lab_f.result()
    T = lambda x: m.get(x, x) if isinstance(x, str) else x          # noqa: E731
    for k in ("topic", "citation", "stop_question", "level_text", "escalation"):
        if c.get(k):
            c[k] = T(c[k])
    for k in ("ssp", "stop_notes", "ssp_missing"):
        if c.get(k):
            c[k] = [T(x) for x in c[k]]
    for st in c.get("steps", []):
        for k in ("action", "cue", "alt"):
            if st.get(k):
                st[k] = T(st[k])
    for o in c.get("open_items") or []:
        for k in ("action", "alt"):
            o[k] = T(o.get(k))
    for f in c.get("fallback") or []:
        for k in ("action", "cue", "alt"):
            f[k] = T(f.get(k))
    r = dict(r)
    r["checklist"] = c
    r["labels"] = {k: lab.get(v, v) for k, v in _LABELS.items()}
    return r


def _translate_result(r: dict, lang: str, skip_reply: bool = False) -> dict:
    vals = []
    for k in ("reply", "speak", "question"):
        v = r.get(k)
        if skip_reply and k == "reply":
            continue
        if isinstance(v, str) and v.strip() and v not in vals:
            vals.append(v)
    opts = r.get("options") if isinstance(r.get("options"), list) else []
    for o in opts:
        if isinstance(o, str) and o.strip() and o not in vals:
            vals.append(o)
    r = dict(r)
    if vals:
        m = _tr_many(vals, lang)
        for k in ("reply", "speak", "question"):
            if isinstance(r.get(k), str) and r[k] in m and not (skip_reply and k == "reply"):
                r[k] = m[r[k]]
        if opts:
            r["options"] = [m.get(o, o) if isinstance(o, str) else o for o in opts]
    r["language"] = lang
    return r


def conversation_ask(text: str, aircraft: str, hint: str, conversation: dict) -> dict:
    want = _turn_lang(text, hint, conversation)
    r = _conversation_ask_pre_multilang(text, aircraft, hint, conversation)
    try:
        if r:
            if not _same_lang(r.get("language"), want):
                r = _translate_result(r, want, skip_reply=bool(r.get("checklist")))
            elif want not in ("English", "Hinglish"):
                r["language"] = want
            if r.get("checklist") and want not in ("English", "Hinglish"):
                r = _localize_checklist(r, want)
    except Exception:
        _logging.getLogger("uvicorn.error").exception("full translate failed")
    conversation["_lang"] = want
    return r


# ===== PARALLEL-TR: the spoken line, the card and the labels are translated at the same time =====
_POOL = _TPE(max_workers=8)


def conversation_ask(text: str, aircraft: str, hint: str, conversation: dict) -> dict:
    want = _turn_lang(text, hint, conversation)
    r = _conversation_ask_pre_multilang(text, aircraft, hint, conversation)
    try:
        if r:
            non_en = want not in ("English", "Hinglish")
            f_card = _POOL.submit(_localize_checklist, r, want) if (r.get("checklist") and non_en) else None
            if not _same_lang(r.get("language"), want):
                out = _translate_result(r, want, skip_reply=bool(r.get("checklist")))
            else:
                out = dict(r)
                if non_en:
                    out["language"] = want
            if f_card is not None:
                loc = f_card.result()
                out["checklist"], out["labels"] = loc["checklist"], loc["labels"]
            r = out
    except Exception:
        _logging.getLogger("uvicorn.error").exception("translate failed")
    conversation["_lang"] = want
    return r


def _prewarm_labels():
    _time.sleep(8)
    for lg in ("Hindi", "Marathi", "Tamil", "Telugu", "Kannada", "Bengali"):
        try:
            _tr_many(list(_LABELS.values()), lg)
        except Exception:
            pass


_th.Thread(target=_prewarm_labels, daemon=True).start()
