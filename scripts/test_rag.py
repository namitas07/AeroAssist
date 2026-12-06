"""Ingest demo docs, then run test queries and print scores. Run from project root."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import rag  # noqa: E402

print("chunks indexed:", rag.ingest_documents())

TESTS = [
    ("Engine 2 vibration indication abnormal", "A320neo"),
    ("Engine 2 vibration indication abnormal", "A321neo"),
    ("इंजन 2 का vibration indication अजीब लग रहा है", "A320neo"),
    ("engine vibration", "B737"),
    ("how to cook pasta", "A320neo"),
    ("landing gear will not retract", "A320neo"),
]
for q, ac in TESTS:
    r = rag.search_docs(q, ac)
    print(f"\nQ: {q} [{ac}] -> {r['status'].upper()} best={r['best_score']} {r['reason']}")
    for h in r["results"]:
        print(f"   {h['score']}  {h['source']}  {h['section_title']}")
    for h in r["superseded"]:
        print(f"   (excluded superseded) {h['score']}  {h['source']}")
