"""Verification-sheet checklist engine (manual chapters 11-13). Plain code, no model decides a step.

Flow per entry: announce step -> pilot confirms the verify cue (V) / not seen (NV: one retry, then the alternate)
/ cancels (CXL: alternate at once). An alternate that also fails marks the step FAILED and the checklist CONTINUES.
At the end: score, level, STOP-RULEs, open items with their alternates, Safe-State Picture check, universal
fallback, MAYDAY template and the page citation. Failed steps >= 5/6 of the total raise an automatic ground alert.
"""
import json
import logging
import re
from pathlib import Path

from app import alerts, rag

log = logging.getLogger("uvicorn.error")
DATA = Path(__file__).resolve().parent.parent / "data" / "sheets.json"

AUTO_ALERT = True                 # False = never raise the automatic ground alert
AUTO_ALERT_RATIO = (5, 6)         # alert when failed steps / total steps >= 5/6
PICK_MARGIN = 0.02                # two entries this close in score: ask the pilot which indication is on the display
LEVELS = ["SAFE", "CAUTION", "URGENT", "CRITICAL"]
LEVEL_TEXT = {                    # manual 12.4, wording unchanged
    "SAFE": "All steps verified. Check the Safe-State Picture on the display. Continue as the entry directs.",
    "CAUTION": "One step could not be verified. PAN PAN recommended. Inform ATC. Land at the nearest suitable airport.",
    "URGENT": "MAYDAY recommended. Inform ATC now. Land at the nearest suitable airport.",
    "CRITICAL": "MAYDAY MAYDAY MAYDAY recommended. Connect to ATC now on the current frequency or 121.5. "
                "Land at the nearest airport immediately. Prepare for evacuation.",
}
SSP_CAUTION = ("All steps are verified but the Safe-State Picture is not complete. PAN PAN recommended. Inform ATC. "
               "Land at the nearest suitable airport.")

_env = dict(gen=None, to_english=None)
_cache = {}


def configure(gen, to_english):
    _env["gen"], _env["to_english"] = gen, to_english


def _data() -> dict:
    if "d" not in _cache:
        try:
            _cache["d"] = json.loads(DATA.read_text(encoding="utf-8"))
        except Exception:
            _cache["d"] = {}
    return _cache["d"]


def available() -> bool:
    return bool(_data().get("sheets"))


def citation(sec: str) -> str:
    d = _data()
    ix = d.get("index", {}).get(sec)
    if not ix:
        return ""
    return (f"For in-depth details, check {d['doc_id']}, Section {sec}, page {ix['page']}, topic {ix['topic']}, "
            f"Revision {d['rev']}. The verification sheet is {ix['sheet']}, page {ix['sheet_page']}.")


# ------------------------------------------------------------------ understanding the pilot's words
_CXL = re.compile(r"\b(cancel(?:led|ed)?|cannot|can't|cant|can not|unable|broken|stuck|jammed|not working|"
                  r"doesn'?t work|does not work|won'?t|skip|fail(?:ed|s)?)\b|टूट|काम नहीं|नहीं हो पा|नहीं कर सक|खराब|रद्द", re.I)
_NO = re.compile(r"^\W*(?:no|nope|nah|negative|not verified|not seen|not shown|not yet|nahi|nahin)\b|"
                 r"^\W*(?:नहीं|नही|नाही|ಇಲ್ಲ|இல்லை|కాదు|না)", re.I)
_YES = re.compile(r"^\W*(?:yes|yeah|yep|yup|ok|okay|verified|confirmed?|done|roger|affirm\w*|seen|shown|correct|"
                  r"checked|good)\b|^\W*(?:हाँ|हां|जी|ठीक|होय|ಹೌದು|ஆம்|అవును|হ্যাঁ)", re.I)
_REPEAT = re.compile(r"\b(repeat|say again|again|once more)\b|दोहर|फिर से|दुबारा", re.I)
_REF = re.compile(r"\b(page|reference|which section|where (?:do|can) i (?:read|find|check)|manual)\b", re.I)
_SSP = re.compile(r"shown:\s*([\d,\s]*);\s*not shown:\s*([\d,\s]*)", re.I)
_ENG = re.compile(r"(?:\beng(?:ine)?|इंजन|इंजिन)\s*(?:no\.?|number)?\s*([12१२])", re.I)


def classify(text: str) -> str:
    if _SSP.search(text):
        return "SSP"
    for kind, rx in (("CXL", _CXL), ("NV", _NO), ("V", _YES), ("REPEAT", _REPEAT), ("REF", _REF)):
        if rx.search(text):
            return kind
    gen = _env["gen"]
    if gen:
        try:
            out = gen("The pilot is working through a checklist. Classify the pilot's message with ONE word: "
                      "V (done / confirmed / seen), NV (not seen / no), CXL (cannot do it, broken, cancel), "
                      "REPEAT (say again), REF (asks where to read more), NEW (reports a different problem), "
                      f"NOISE (unclear).\n\nMessage: {text}").strip().upper()
            for k in ("NV", "CXL", "REPEAT", "REF", "NEW", "NOISE", "V"):
                if out.startswith(k):
                    return k
        except Exception:
            pass
    return "NOISE"


def _eng(text: str) -> str:
    m = _ENG.search(text)
    return {"१": "1", "२": "2"}.get(m.group(1), m.group(1)) if m else ""


def _say(cl: dict, text: str) -> str:
    """Spoken line in the pilot's language (aviation terms, numbers and sections stay English)."""
    if cl.get("lang") in (None, "English", "Hinglish") or not _env["gen"]:
        return text
    try:
        return _env["gen"](f"Translate into {cl['lang']} for speaking to a pilot. Keep aviation terms, abbreviations, "
                           f"numbers, section and page numbers in English. Reply with the translation only.\n\n{text}") or text
    except Exception:
        return text


# ------------------------------------------------------------------ state helpers
def _sheet(cl): return _data()["sheets"][cl["section"]]
def _ix(cl): return _data()["index"].get(cl["section"], {})


def _topic(cl: dict) -> str:
    t = _ix(cl).get("topic", _sheet(cl)["title"])
    return t.replace("1(2)", cl["eng"]) if cl.get("eng") else t


def _counts(cl):
    st = cl["status"]
    return sum(s in ("V", "ALT-V") for s in st), sum(s == "FAILED" for s in st)


def _level(cl: dict):
    sh = _sheet(cl)
    ver, failed = _counts(cl)
    total = sh["total"]
    pct = ver / total if total else 0
    lvl = "SAFE" if ver == total else "CAUTION" if pct >= .75 else "URGENT" if pct >= .5 else "CRITICAL"
    notes = []
    for hit in cl.get("stop_hits", []):
        if LEVELS.index(hit["floor"]) > LEVELS.index(lvl):
            lvl = hit["floor"]
        notes.append(hit["text"])
    ssp_missing = cl.get("ssp_missing") or []
    text = LEVEL_TEXT[lvl]
    if lvl == "SAFE" and ssp_missing:
        lvl, text = "CAUTION", SSP_CAUTION
    return lvl, text, notes


def _flight():
    try:
        return alerts.get_flight()
    except Exception:
        return {"name": "", "id": ""}


# ------------------------------------------------------------------ automatic ground alert
def _maybe_alert(cl: dict, out: dict) -> None:
    sh = _sheet(cl)
    _, failed = _counts(cl)
    a, b = AUTO_ALERT_RATIO
    if not AUTO_ALERT or cl.get("alert") or not failed or failed * b < sh["total"] * a:
        return
    fl = _flight()
    bad = "; ".join(f"step {i + 1} {sh['steps'][i]['action']}" for i, s in enumerate(cl["status"]) if s == "FAILED")
    details = (f"AUTOMATIC ALERT: {failed} of {sh['total']} checklist steps failed in {_topic(cl)} "
               f"(Section {cl['section']}, sheet {_ix(cl).get('sheet', '')}). Failed: {bad}.")[:600]
    try:
        al = alerts.send_auto_alert("AUTO_CHECKLIST_FAIL", details)
    except Exception:
        log.exception("automatic alert failed")
        return
    cl["alert"] = dict(id=al["id"], flight_name=fl.get("name", ""), flight_id=fl.get("id", ""))
    out["new_alert_id"] = al["id"]


# ------------------------------------------------------------------ building the answer
def _ui(cl: dict) -> dict:
    sh, ix = _sheet(cl), _ix(cl)
    ver, failed = _counts(cl)
    steps = []
    for i, s in enumerate(sh["steps"]):
        steps.append(dict(n=s["n"], action=s["action"], cue=s["cue"], alt=s["alt"], status=cl["status"][i],
                          current=(i == cl["i"] and cl["phase"] in ("main", "alt"))))
    ui = dict(section=cl["section"], topic=_topic(cl), page=ix.get("page", ""), sheet=ix.get("sheet", ""),
              sheet_page=ix.get("sheet_page", ""), total=sh["total"], verified=ver, failed=failed, phase=cl["phase"],
              steps=steps, citation=citation(cl["section"]), alert=cl.get("alert"), flight=_flight())
    if cl["phase"] == "stop":
        ui["stop_question"] = sh["stop"][cl["stop_q"][cl["stop_i"]]]["cond"]
    if cl["phase"] == "ssp":
        ui["ssp"] = sh["ssp"]
    if cl["done"]:
        lvl, text, notes = _level(cl)
        ui.update(level=lvl, level_text=text, stop_notes=notes, escalation=sh["escalation"],
                  open_items=[dict(n=s["n"], action=s["action"], alt=s["alt"]) for i, s in enumerate(sh["steps"])
                              if cl["status"][i] == "FAILED"],
                  ssp=sh["ssp"], ssp_missing=cl.get("ssp_missing") or [])
        if lvl != "SAFE":
            ui["fallback"] = _data().get("fallback", [])
        if lvl in ("URGENT", "CRITICAL"):
            fl = _flight()
            ui["mayday"] = (f"MAYDAY, MAYDAY, MAYDAY. (Station called). {fl.get('name') or '(Callsign)'}. {cl['aircraft']}. "
                            f"{_topic(cl)}. (Intentions). (Position, altitude, heading). "
                            "(Fuel endurance and persons on board).")
    return ui


def _result(cl: dict, screen: str, speak: str, extra: dict = None) -> dict:
    d = _data()
    ix = _ix(cl)
    r = dict(status="ok", language=cl.get("lang", "English"), aircraft=cl["aircraft"], intent="information",
             reply=screen, speak=_say(cl, speak),
             sources=[dict(source=f"{d['doc_id']} §{cl['section']} Rev {d['rev']}", section_title=_topic(cl),
                           score=cl.get("score", 1.0), page=ix.get("page", ""))],
             best_score=cl.get("score"), checklist=_ui(cl), interrupted=False)
    if extra:
        r.update(extra)
    return r


def _step_block(cl: dict, prefix: str = ""):
    sh = _sheet(cl)
    i, s = cl["i"], _sheet(cl)["steps"][cl["i"]]
    head = f"{_topic(cl)} · Section {cl['section']} · page {_ix(cl).get('page', '')}"
    if cl["phase"] == "alt":
        why = "cancelled" if cl["status"][i] == "CXL" else "not verified"
        body = f"Step {s['n']} {why}. Do this instead (alternate A{s['n']}): {s['alt']}\nConfirm: {s['cue']}"
        spoken = f"Step {s['n']} {why}. Alternate: {s['alt']}. Confirm: {s['cue']}"
    else:
        body = f"Step {s['n']} of {sh['total']}: {s['action']}\nConfirm: {s['cue']}"
        spoken = f"Step {s['n']}: {s['action']}. Confirm: {s['cue']}"
    return (head + "\n" + (prefix + "\n" if prefix else "") + body, (prefix + " " if prefix else "") + spoken)


def _render(cl: dict, prefix: str = "", extra: dict = None) -> dict:
    sh = _sheet(cl)
    if cl["phase"] in ("main", "alt"):
        screen, spoken = _step_block(cl, prefix)
        return _result(cl, screen, spoken, extra)
    if cl["phase"] == "stop":
        q = sh["stop"][cl["stop_q"][cl["stop_i"]]]["cond"]
        return _result(cl, f"STOP-RULE check\n{q}?", f"Stop rule check: {q}?", extra)
    if cl["phase"] == "ssp":
        items = "; ".join(sh["ssp"])
        return _result(cl, "Safe-State Picture. Confirm each item on the display:\n- " + "\n- ".join(sh["ssp"]),
                       "Check the Safe-State Picture on the display: " + items, extra)
    return _final(cl, extra)


def _final(cl: dict, extra: dict = None) -> dict:
    sh = _sheet(cl)
    ui = _ui(cl)
    ver, failed = ui["verified"], ui["failed"]
    lines = [f"Checklist complete · {ui['topic']}", f"Score {ver}/{sh['total']} · Level {ui['level']}", ui["level_text"],
             "Entry escalation: " + sh["escalation"]]
    for n in ui["stop_notes"]:
        lines.append("STOP-RULE applied: " + n)
    if ui["open_items"]:
        lines.append("Open items and solutions:")
        lines += [f"Step {o['n']} FAILED ({o['action']}). Alternate: {o['alt']}" for o in ui["open_items"]]
    if ui["ssp_missing"]:
        lines.append("Safe-State Picture NOT shown: " + "; ".join(ui["ssp_missing"]) + ". Return to the matching step.")
    else:
        lines.append("Safe-State Picture confirmed: " + sh["ssp_text"])
    if ui.get("fallback"):
        lines.append("Universal fallback (manual 12.5):")
        lines += [f"{f['n']} {f['action']}. Confirm: {f['cue']}. If not: {f['alt']}" for f in ui["fallback"]]
    if ui.get("mayday"):
        lines.append("MAYDAY template (the pilot transmits): " + ui["mayday"])
    if cl.get("alert"):
        a = cl["alert"]
        lines.append(f"Ground team alerted automatically: alert #{a['id']} · flight {a['flight_name'] or 'NOT SET'} · "
                     f"ID {a['flight_id'] or 'NOT SET'}")
    lines.append(ui["citation"])
    spoken = (f"Checklist complete. Score {ver} of {sh['total']}. Level {ui['level']}. {ui['level_text']} "
              + (f"Failed steps have alternates on the screen. " if ui["open_items"] else "") + ui["citation"])
    return _result(cl, "\n".join(lines), spoken, extra)


# ------------------------------------------------------------------ the state machine
def _advance(cl: dict, out: dict) -> None:
    sh = _sheet(cl)
    _maybe_alert(cl, out)
    cl["i"] += 1
    cl["phase"], cl["retried"] = "main", False
    if cl["i"] < sh["total"]:
        return
    cl["i"] = sh["total"] - 1
    for hit in sh["stop"]:                      # STOP-RULEs tied to one step are decided by that step's result
        if hit["step"] and cl["status"][hit["step"] - 1] == "FAILED":
            cl["stop_hits"].append(dict(text=hit["text"], floor=hit["floor"]))
    cl["stop_q"] = [k for k, h in enumerate(sh["stop"]) if not h["step"]]
    cl["stop_i"] = 0
    cl["phase"] = "stop" if cl["stop_q"] else "ssp"
    if cl["phase"] == "ssp" and not sh["ssp"]:
        cl["phase"], cl["done"] = "done", True


def _step_input(cl: dict, kind: str) -> dict:
    sh, out = _sheet(cl), {}
    i, ph = cl["i"], cl["phase"]
    s = sh["steps"][i]
    if ph == "main":
        if kind == "V":
            cl["status"][i] = "V"
            _advance(cl, out)
            return _render(cl, "Verified.", out)
        if kind == "NV":
            if not cl["retried"]:
                cl["retried"] = True
                return _render(cl, "Not verified. Try once more.")
            cl["status"][i], cl["phase"] = "ALT", "alt"
            return _render(cl)
        cl["status"][i], cl["phase"] = "CXL", "alt"            # CXL: alternate at once
        return _render(cl)
    # alternate phase
    if kind == "V":
        cl["status"][i] = "ALT-V"
        _advance(cl, out)
        return _render(cl, "Alternate verified.", out)
    cl["status"][i] = "FAILED"
    _advance(cl, out)
    return _render(cl, f"Alternate also failed. Step {s['n']} marked FAILED. Continuing with the remaining steps.", out)


def _stop_input(cl: dict, kind: str) -> dict:
    sh = _sheet(cl)
    h = sh["stop"][cl["stop_q"][cl["stop_i"]]]
    if kind == "V":
        cl["stop_hits"].append(dict(text=h["text"], floor=h["floor"]))
    cl["stop_i"] += 1
    if cl["stop_i"] >= len(cl["stop_q"]):
        cl["phase"] = "ssp" if sh["ssp"] else "done"
        cl["done"] = cl["phase"] == "done"
    return _render(cl)


def _ssp_input(cl: dict, text: str, kind: str) -> dict:
    items = _sheet(cl)["ssp"]
    m = _SSP.search(text)
    if m:
        shown = {int(x) for x in re.findall(r"\d+", m.group(1))}
        miss = [it for k, it in enumerate(items, 1) if k not in shown]
    elif kind == "V":
        miss = []
    else:
        miss = list(items)
    cl["ssp_missing"], cl["phase"], cl["done"] = miss, "done", True
    return _render(cl)


def _begin(sec: str, score: float, text: str, aircraft: str, lang: str, conv: dict) -> dict:
    n = _data()["sheets"][sec]["total"]
    cl = dict(section=sec, eng=_eng(text), aircraft=aircraft, lang=lang, score=score, i=0, phase="main", retried=False,
              status=["pending"] * n, stop_q=[], stop_i=0, stop_hits=[], ssp_missing=[], done=False, alert=None)
    conv["cl"] = cl
    for k in ("last", "turns", "question", "section", "asked", "cl_pick"):
        conv.pop(k, None)
    return _render(cl)


def _find(text: str, aircraft: str) -> list:
    sheets = _data()["sheets"]
    res = rag.search_docs(text, aircraft)
    if res["status"] != "ok" and _env["to_english"]:
        res = rag.search_docs(_env["to_english"](text), aircraft)
    if res["status"] != "ok":
        return []
    seen, out = set(), []
    for h in res["results"]:
        if h["score"] >= rag.MIN_SCORE and h["section"] in sheets and h["section"] not in seen:
            seen.add(h["section"])
            out.append((h["section"], h["score"]))
    return out


def handle(text: str, aircraft: str, lang: str, conv: dict, is_question: bool = False):
    """Return a result dict, or None when the old (document / general-knowledge) path should answer."""
    text = re.sub(r"\s*\(Reply in [A-Za-z]+\.\)\s*$", "", text.strip())
    cl, pick = conv.get("cl"), conv.get("cl_pick")
    if cl and cl["aircraft"] != aircraft:
        conv.pop("cl", None); cl = None
    if cl and not cl["done"]:
        kind = classify(text)
        if kind != "NEW":
            ph = cl["phase"]
            if kind in ("REPEAT", "NOISE"):
                return _render(cl)
            if kind == "REF":
                return _result(cl, citation(cl["section"]), citation(cl["section"]))
            if ph in ("main", "alt"):
                return _step_input(cl, kind if kind in ("V", "NV", "CXL") else "NV")
            if ph == "stop":
                return _stop_input(cl, "V" if kind == "V" else "NV")
            if ph == "ssp":
                return _ssp_input(cl, text, kind)
        conv.pop("cl", None)
    elif cl and cl["done"]:
        kind = "REF" if _REF.search(text) else "REPEAT" if _REPEAT.search(text) else "NEW"
        if kind in ("REPEAT", "REF"):
            return _render(cl) if kind == "REPEAT" else _result(cl, citation(cl["section"]), citation(cl["section"]))
        conv.pop("cl", None)
    if pick:
        for sec, topic in pick["cands"]:
            if topic.lower() in text.lower():
                conv.pop("cl_pick", None)
                return _begin(sec, pick["score"], pick["text"], aircraft, pick["lang"], conv)
        conv.pop("cl_pick", None)
    if is_question:
        return None
    hits = _find(text, aircraft)
    if not hits:
        return None
    if len(hits) > 1 and hits[0][1] - hits[1][1] < PICK_MARGIN:
        ix = _data()["index"]
        cands = [(s, ix[s]["topic"]) for s, _ in hits[:3]]
        q = "Which indication is on the display?"
        conv["cl_pick"] = dict(cands=cands, score=hits[0][1], text=text, lang=lang)
        return dict(status="clarification", language=lang, aircraft=aircraft, intent="information", sources=[],
                    best_score=hits[0][1], reply=q, speak=q + " " + ". ".join(t for _, t in cands), question=q,
                    options=[t for _, t in cands])
    return _begin(hits[0][0], hits[0][1], text, aircraft, lang, conv)
