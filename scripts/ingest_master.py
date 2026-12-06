"""Convert the AEROASSIST master manual (.docx, with chapters 11-13) into:
  data/docs/DEMO-MEM-A32X-001_<aircraft>.md   searchable entries (page numbers + alternates included)
  data/sheets.json                            verification sheets (steps, cues, alternates, SSP, STOP-RULEs) + page index
  data/followups.json                         follow-up questions per entry
then rebuilds the vector index.   Usage: python scripts/ingest_master.py [manual.docx]
"""
import json
import re
import shutil
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
ROOT = Path(__file__).resolve().parent.parent
DOC_ID, TITLE, REV = "DEMO-MEM-A32X-001", "AEROASSIST Master Emergency and Abnormal Procedures Manual", "01"


def _runs(p):
    out = []
    for r in p.iter(W + "r"):
        t = "".join(x.text or "" for x in r.iter(W + "t"))
        rpr = r.find(W + "rPr")
        out.append((t, rpr is not None and rpr.find(W + "b") is not None))
    return out


def blocks(path):
    """Yield ('p', style, listed, runs) and ('t', rows) in document order."""
    body = ET.fromstring(zipfile.ZipFile(path).read("word/document.xml")).find(W + "body")
    for el in body:
        if el.tag == W + "p":
            ppr = el.find(W + "pPr")
            style, listed = "", False
            if ppr is not None:
                ps = ppr.find(W + "pStyle")
                style = ps.get(W + "val") if ps is not None else ""
                listed = ppr.find(W + "numPr") is not None
            yield "p", style, listed, _runs(el)
        elif el.tag == W + "tbl":
            rows = []
            for tr in el.iter(W + "tr"):
                rows.append([" ".join("".join(t.text or "" for t in tc.iter(W + "t")).split()) for tc in tr.findall(W + "tc")])
            yield "t", rows


def parse(path):
    entries, sheets, index, fallback = {}, {}, {}, []
    cur = sheet = None
    label = ""
    chapter = 0
    for b in blocks(path):
        if b[0] == "t":
            rows = b[1]
            head = [c.lower() for c in rows[0]] if rows else []
            if head[:2] == ["section", "topic"]:                       # 11.2 master page index
                for r in rows[1:]:
                    if len(r) >= 5 and re.match(r"^\d+\.\d+$", r[0]):
                        index[r[0]] = dict(topic=r[1], page=r[2], sheet=r[3], sheet_page=r[4])
            elif sheet is not None and head[:2] == ["#", "action"]:      # verification sheet steps
                for r in rows[1:]:
                    if len(r) >= 4 and r[0].isdigit():
                        sheet["steps"].append(dict(n=int(r[0]), action=r[1], cue=r[2],
                                                   alt=re.sub(r"^A\d+:\s*", "", r[3]), alt_raw=r[3]))
            elif head[:2] == ["#", "action"] and rows[1:] and rows[1][0].startswith("U"):   # 12.5 universal fallback
                for r in rows[1:]:
                    if len(r) >= 4 and re.match(r"^U\d", r[0]):
                        fallback.append(dict(n=r[0], action=r[1], cue=r[2], alt=r[3]))
            continue
        _, style, listed, runs = b
        text = "".join(t for t, _ in runs).strip()
        if not text:
            continue
        if style.startswith("Heading"):
            m1 = re.match(r"^Chapter (\d+)", text)
            if m1:
                chapter = int(m1.group(1)); cur = sheet = None; continue
            mv = re.match(r"^V-(\d+\.\d+)\s+(.+)$", text)
            if mv:
                sheet = dict(section=mv.group(1), title=mv.group(2), steps=[], stop=[], ssp=[], ssp_text="",
                             escalation="", total=0, main_page="", sheet_page="")
                sheets[mv.group(1)] = sheet; cur = None; continue
            m = re.match(r"^(\d+\.\d+)\s+(.+)$", text)
            if m and 2 <= chapter <= 9:
                cur = dict(num=m.group(1), title=m.group(2), lines=[], steps=0, followups=[]); sheet = None
                entries[m.group(1)] = cur; label = ""; continue
            cur = sheet = None
            continue
        if sheet is not None:
            mh = re.search(r"Main entry: Section ([\d.]+), page (\S+) · Sheet page (\S+) · Total steps: (\d+)", text)
            if mh:
                sheet.update(main_page=mh.group(2), sheet_page=mh.group(3), total=int(mh.group(4)))
            if text.startswith("Safe-State Picture:"):
                body = text.split(":", 1)[1].strip().rstrip(".")
                sheet["ssp_text"] = body
                sheet["ssp"] = [x.strip() for x in body.split(";") if x.strip()]
            if text.startswith("Escalation:"):
                sheet["escalation"] = text.split(":", 1)[1].strip()
            for ms in re.finditer(r"STOP-RULE:\s*(.+?)(?=$)", text):
                rule = ms.group(1).strip()
                cond, _, eff = rule.partition("→")
                sm = re.search(r"after step (\d+)\s*$", cond.strip())
                sheet["stop"].append(dict(text=rule, cond=cond.strip(), effect=eff.strip(),
                                          step=int(sm.group(1)) if sm else None,
                                          floor="CRITICAL" if "CRITICAL" in eff else "URGENT"))
            continue
        if cur is None or not (2 <= chapter <= 9):
            continue
        if text.startswith("Ref EM-"):
            cur["lines"].append(text.replace("Ref ", "Reference ", 1)); continue
        lab = re.match(r"^([A-Za-z0-9/\- ]+?)\.\s*(.*)$", runs[0][0].strip()) if runs and runs[0][1] else None
        if lab and not listed:
            label = lab.group(1)
            cur["lines"].append(("**" + label + ".** " + "".join(t for t, _ in runs)[len(runs[0][0]):].strip()).strip())
        elif listed:
            if label == "Actions":
                cur["steps"] += 1; cur["lines"].append(f'{cur["steps"]}. {text}')
            elif label.startswith("AeroAssist follow-up"):
                q = re.match(r"^Q:\s*(.+?\?)\s*(?:→\s*(.*))?$", text)
                if q:
                    cur["followups"].append(dict(q=q.group(1).strip(), why=(q.group(2) or "").strip()))
                cur["lines"].append("- " + text)
            else:
                cur["lines"].append("- " + text)
        else:
            cur["lines"].append(text)
    return entries, sheets, index, fallback


MANUAL_NAME = "AEROASSIST_Master_Emergency_Abnormal_Procedures_Manual_A320neo_A321neo.docx"
MANUALS_DIR = ROOT / "data" / "manuals"


def _canonical(p: Path) -> Path:
    """Browser downloads add ' (1)' and the title has spaces, '&' and a dash. Move the file to
    data/manuals/AEROASSIST_Master_Emergency_Abnormal_Procedures_Manual_A320neo_A321neo.docx."""
    dest = MANUALS_DIR / MANUAL_NAME
    if p.resolve() == dest.resolve():
        return p
    MANUALS_DIR.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        print(f"Using existing {dest.name} (ignoring {p.name})")
        return dest
    return Path(shutil.move(str(p), str(dest)))


def main():
    if len(sys.argv) > 1:
        src = Path(sys.argv[1]).expanduser()
    elif (MANUALS_DIR / MANUAL_NAME).exists():
        src = MANUALS_DIR / MANUAL_NAME
    else:
        found = sorted([*ROOT.glob("AEROASSIST*.docx"), *Path.home().glob("AEROASSIST*.docx")],
                       key=lambda p: p.stat().st_mtime)
        if not found:
            sys.exit(f"Manual not found. Put it at {MANUALS_DIR / MANUAL_NAME} or pass the path.")
        src = found[-1]
    src = _canonical(src)
    print("Manual:", src.name)
    entries, sheets, index, fallback = parse(src)
    if len(entries) < 30 or len(sheets) < 30 or len(index) < 30:
        sys.exit(f"Parsed {len(entries)} entries, {len(sheets)} verification sheets, {len(index)} index rows. "
                 "Expected about 34 of each. Is this the NEW manual with Chapters 11-13?")
    bad = [k for k, s in sheets.items() if len(s["steps"]) != s["total"] or not s["ssp"]]
    if bad:
        print("WARNING: sheets whose step count or Safe-State Picture looks wrong:", bad)
    docs, old = ROOT / "data" / "docs", ROOT / "data" / "docs_old"
    old.mkdir(exist_ok=True)
    for f in docs.glob("DEMO-*.md"):
        if not f.name.startswith(DOC_ID):
            f.rename(old / f.name)
    for ac in ("A320neo", "A321neo"):
        out = [f"---\ndoc_id: {DOC_ID}\ntitle: {TITLE}\naircraft: {ac}\nrevision: {REV}\nstatus: current\n---\n"
               "DEMO DOCUMENT - FICTIONAL - NOT FOR OPERATIONAL USE\n"]
        for num, e in entries.items():
            ix, sh = index.get(num, {}), sheets.get(num)
            lines = list(e["lines"])
            if sh:
                lines.append(f"**Verification sheet {ix.get('sheet', 'V-' + num)} (page {sh['sheet_page']}), alternates.**")
                lines += [f"- Step {s['n']} ({s['action']}); if it fails or is cancelled: {s['alt']}" for s in sh["steps"]]
                lines.append("**Safe-State Picture.** " + sh["ssp_text"])
            out.append(f"## §{num} {e['title']}\nPage: {ix.get('page', 'EM-' + num)}\n" + "\n".join(lines) + "\n")
        (docs / f"{DOC_ID}_{ac}.md").write_text("\n".join(out), encoding="utf-8")
    data = ROOT / "data"
    (data / "sheets.json").write_text(json.dumps(dict(sheets=sheets, index=index, fallback=fallback, doc_id=DOC_ID, rev=REV),
                                                  ensure_ascii=False, indent=1), encoding="utf-8")
    (data / "followups.json").write_text(json.dumps({k: e["followups"] for k, e in entries.items()},
                                                    ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Parsed {len(entries)} entries, {len(sheets)} verification sheets, {sum(len(s['steps']) for s in sheets.values())} steps, "
          f"{sum(len(s['stop']) for s in sheets.values())} STOP-RULEs, {len(fallback)} fallback steps.")
    sys.path.insert(0, str(ROOT))
    from app import rag
    print("Indexed chunks:", rag.ingest_documents())


if __name__ == "__main__":
    main()
