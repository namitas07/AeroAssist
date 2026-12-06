"""Generate FICTIONAL demo aviation documents with Gemini. Run from project root."""
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import config  # noqa: E402

OUT = Path("data/docs")
OUT.mkdir(parents=True, exist_ok=True)

DOCS = [
    dict(id="DEMO-FCOM-A", title="Flight Crew Operating Manual (Demo)", aircraft="A320neo",
         rev="07", status="current",
         sections=[("2.1", "Engine Vibration Indication"), ("2.2", "Engine Oil Pressure Low"),
                   ("2.3", "Engine Fire Warning"), ("2.4", "Single-Engine Operation")]),
    dict(id="DEMO-QRH-B", title="Quick Reference Handbook (Demo)", aircraft="A320neo",
         rev="03", status="current",
         sections=[("4", "Engine Vibration (Abnormal)"), ("5", "Smoke or Fumes"),
                   ("6", "Hydraulic Low Pressure")]),
    dict(id="DEMO-QRH-B", title="Quick Reference Handbook (Demo)", aircraft="A320neo",
         rev="02", status="superseded",
         sections=[("4", "Engine Vibration (Abnormal)")]),
    dict(id="DEMO-FCOM-C", title="Flight Crew Operating Manual (Demo)", aircraft="A321neo",
         rev="04", status="current",
         sections=[("2.1", "Engine Vibration Indication")]),
]

PROMPT = """Write section {num} "{sec}" of a FICTIONAL demo aviation manual for the fictional airline
Meridian Airways. Aircraft: {ac}. Document: {id} Rev {rev} ({status}).
Rules: invented content for a software demo, NOT real procedures. Use placeholders like "XX" instead of
real limits. Give one line "Applicability: ...", then 5-8 numbered steps, then one line "Notes: ...".
Plain text only, no markdown headings, under 170 words, English. Use standard terms (ENG 2, N1, N2, ECAM).
{extra}"""

client = config.text_client()
for d in DOCS:
    extra = ("This is an OLDER superseded revision: use a different step order and mention a "
             "check that was later removed.") if d["status"] == "superseded" else ""
    lines = ["---", f"doc_id: {d['id']}", f"title: {d['title']}", f"aircraft: {d['aircraft']}",
             f"revision: {d['rev']}", f"status: {d['status']}", "---",
             "DEMO DOCUMENT - FICTIONAL - NOT FOR OPERATIONAL USE", ""]
    for num, sec in d["sections"]:
        r = client.models.generate_content(
            model=config.TEXT_MODEL,
            contents=PROMPT.format(num=num, sec=sec, ac=d["aircraft"], id=d["id"],
                                   rev=d["rev"], status=d["status"], extra=extra),
            config={"temperature": 0.3})
        lines += [f"## §{num} {sec}", r.text.strip(), ""]
        print("done", d["id"], d["rev"], num)
    (OUT / f"{d['id']}_rev{d['rev']}.md").write_text("\n".join(lines), encoding="utf-8")
print("ALL DONE")
