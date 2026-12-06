"""AEROASSIST memory: learns from what the pilot teaches and asks (stored in aeroassist.db).

Three kinds of entries, always kept apart from the approved manuals:
  taught  = "remember that ..."  (pilot's own notes)
  general = an answer that came from general knowledge because the manuals did not cover it
Recall is by embedding similarity. Nothing here is ever shown as approved-manual content.
"""
import json
import time

import numpy as np

from app import rag
from app.db import get_conn

_READY = False
_last = {"id": None, "ts": 0.0}


def _init() -> None:
    global _READY
    if _READY:
        return
    c = get_conn()
    c.execute("""CREATE TABLE IF NOT EXISTS memory (
        id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, kind TEXT, aircraft TEXT,
        question TEXT, answer TEXT, speak TEXT, emb TEXT, hits INTEGER DEFAULT 1, active INTEGER DEFAULT 1)""")
    c.commit()
    c.close()
    _READY = True


def _vec(text: str):
    v = np.array(rag._embed_q(text.strip()[:500]), dtype=np.float32)
    return v / (np.linalg.norm(v) or 1.0)


def recall(query: str, aircraft: str, k: int = 4, min_score: float = 0.72, kinds=None) -> list:
    _init()
    q = _vec(query)
    c = get_conn()
    rows = c.execute("SELECT * FROM memory WHERE active=1 AND (aircraft=? OR aircraft='any') "
                     "ORDER BY id DESC LIMIT 1500", (aircraft,)).fetchall()
    c.close()
    out = []
    for r in rows:
        if kinds and r["kind"] not in kinds:
            continue
        score = float(np.dot(q, np.array(json.loads(r["emb"]), dtype=np.float32)))
        if score >= min_score:
            out.append(dict(id=r["id"], kind=r["kind"], question=r["question"], answer=r["answer"],
                            speak=r["speak"] or "", hits=r["hits"], score=round(score, 3)))
    out.sort(key=lambda h: h["score"] + (0.04 if h["kind"] == "taught" else 0), reverse=True)
    return out[:k]


def remember(kind: str, aircraft: str, question: str, answer: str, speak: str = "") -> int:
    _init()
    dup = recall(question, aircraft, k=1, min_score=0.95, kinds=(kind,))
    c = get_conn()
    if dup:
        c.execute("UPDATE memory SET answer=?, speak=?, ts=?, hits=hits+1 WHERE id=?",
                  (answer, speak, time.time(), dup[0]["id"]))
        mid = dup[0]["id"]
    else:
        cur = c.execute("INSERT INTO memory (ts, kind, aircraft, question, answer, speak, emb) VALUES (?,?,?,?,?,?,?)",
                        (time.time(), kind, aircraft, question[:500], answer, speak,
                         json.dumps([round(float(x), 5) for x in _vec(question)])))
        mid = cur.lastrowid
    c.commit()
    c.close()
    _last.update(id=mid, ts=time.time())
    return mid


def touch(mid: int) -> None:
    _init()
    c = get_conn()
    c.execute("UPDATE memory SET hits=hits+1 WHERE id=?", (mid,))
    c.commit()
    c.close()
    _last.update(id=mid, ts=time.time())


def forget_last(max_age: float = 600.0) -> bool:
    """Forget the entry that was just saved or reused (only within a few minutes of it)."""
    _init()
    if not _last["id"] or time.time() - _last["ts"] > max_age:
        return False
    c = get_conn()
    c.execute("DELETE FROM memory WHERE id=?", (_last["id"],))
    c.commit()
    c.close()
    _last.update(id=None)
    return True


def all_items(limit: int = 200) -> list:
    _init()
    c = get_conn()
    rows = c.execute("SELECT id, ts, kind, aircraft, question, answer, hits FROM memory WHERE active=1 "
                     "ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    c.close()
    return [dict(r) for r in rows]


def delete(mid: int) -> None:
    _init()
    c = get_conn()
    c.execute("DELETE FROM memory WHERE id=?", (mid,))
    c.commit()
    c.close()


def clear() -> None:
    _init()
    c = get_conn()
    c.execute("DELETE FROM memory")
    c.commit()
    c.close()
