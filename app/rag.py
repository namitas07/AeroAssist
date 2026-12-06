"""RAG over approved demo documents: chunk by section, embed, search with safety guards."""
import re
from functools import lru_cache
from pathlib import Path

import chromadb
from google.genai import types

from app import config

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "data" / "docs"
CHROMA_DIR = ROOT / "data" / "chroma"
COLLECTION = "approved_docs"
EMBED_DIM = 768
MIN_SCORE = 0.62  # cosine similarity; calibrate with scripts/test_rag.py


@lru_cache(maxsize=512)
def _embed_q(text: str) -> tuple:
    """Query embeddings are cached: a repeated question skips the network call."""
    return tuple(_embed(text, "RETRIEVAL_QUERY"))


def _embed(text: str, task: str) -> list:
    """Embed one text (Vertex gemini-embedding-001 takes one input per request)."""
    r = config.voice_client().models.embed_content(
        model=config.EMBED_MODEL, contents=text,
        config=types.EmbedContentConfig(task_type=task, output_dimensionality=EMBED_DIM))
    return r.embeddings[0].values


def _norm(aircraft: str) -> str:
    return re.sub(r"\s+", "", aircraft).lower()


def _parse(path: Path) -> list:
    """Split one demo document into section chunks with metadata."""
    raw = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n(.*)", raw, re.S)
    meta = dict(line.split(": ", 1) for line in m.group(1).splitlines() if ": " in line)
    chunks = []
    for part in re.split(r"^## §", m.group(2), flags=re.M)[1:]:
        head, _, body = part.partition("\n")
        num, _, sec_title = head.partition(" ")
        body = body.strip()
        pm = re.match(r"Page:\s*(\S+)[ \t]*\n?", body)          # PAGE-SUPPORT: "Page: 2-11" line
        page = pm.group(1) if pm else ""
        if pm:
            body = body[pm.end():].strip()
        first, _, rest = body.partition("\n")
        if first.lower().startswith("section "):  # drop repeated title line
            body = rest.strip()
        chunks.append(dict(meta=meta, section=num, section_title=sec_title.strip(), text=body, page=page))
    return chunks


_CACHE = {}


def _collection(reset: bool = False):
    if not reset and "col" in _CACHE:          # open Chroma once, not on every question
        return _CACHE["col"]
    _CACHE.clear()
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    if reset:
        try:
            client.delete_collection(COLLECTION)
        except Exception:
            pass
    col = client.get_or_create_collection(COLLECTION, metadata={"hnsw:space": "cosine"})
    _CACHE["col"] = col
    return col


def ingest_documents() -> int:
    """Rebuild the index from data/docs/*.md. Returns number of chunks."""
    col = _collection(reset=True)
    _embed_q.cache_clear()
    n = 0
    for path in sorted(DOCS_DIR.glob("*.md")):
        for c in _parse(path):
            m = c["meta"]
            text = f'{m["title"]} | {m["aircraft"]} | §{c["section"]} {c["section_title"]}\n{c["text"]}'
            col.add(
                ids=[f'{m["doc_id"]}_rev{m["revision"]}_{_norm(m["aircraft"])}_s{c["section"]}'],
                embeddings=[_embed(text, "RETRIEVAL_DOCUMENT")],
                documents=[c["text"]],
                metadatas=[dict(doc_id=m["doc_id"], title=m["title"], aircraft=m["aircraft"],
                                aircraft_norm=_norm(m["aircraft"]), revision=m["revision"],
                                status=m["status"], section=c["section"],
                                section_title=c["section_title"], page=c.get("page", ""))])
            n += 1
    return n


def search_docs(query: str, aircraft: str, top_k: int = 3) -> dict:
    """Return approved CURRENT sections for this aircraft, or abstain.

    Result: {status: ok|abstain, reason, best_score, results: [...], superseded: [...]}
    """
    col = _collection()
    if col.count() == 0:
        return dict(status="abstain", reason="index empty, run ingest", best_score=None,
                    results=[], superseded=[])
    if "known" not in _CACHE:
        _CACHE["known"] = {m["aircraft_norm"] for m in col.get(include=["metadatas"])["metadatas"]}
    known = _CACHE["known"]
    an = _norm(aircraft)
    if an not in known:
        return dict(status="abstain", reason=f"no approved documents for aircraft '{aircraft}'",
                    best_score=None, results=[], superseded=[])
    res = col.query(query_embeddings=[list(_embed_q(query))],
                    n_results=min(top_k * 3, col.count()), where={"aircraft_norm": an},
                    include=["documents", "metadatas", "distances"])
    hits = []
    for doc, meta, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0]):
        hits.append(dict(doc_id=meta["doc_id"], title=meta["title"], section=meta["section"],
                         section_title=meta["section_title"], revision=meta["revision"], page=meta.get("page", ""),
                         status=meta["status"], score=round(1 - dist, 3), text=doc,
                         source=f'{meta["doc_id"]} §{meta["section"]} Rev {meta["revision"]}'))
    current = [h for h in hits if h["status"] == "current"][:top_k]
    superseded = [h for h in hits if h["status"] != "current"]
    best = current[0]["score"] if current else None
    if not current:
        return dict(status="abstain", reason="no current approved section found",
                    best_score=best, results=[], superseded=superseded)
    if best < MIN_SCORE:
        return dict(status="abstain", reason="no sufficiently relevant approved section",
                    best_score=best, results=[], superseded=superseded)
    return dict(status="ok", reason="", best_score=best, results=current, superseded=superseded)
