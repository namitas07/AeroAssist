"""Run sample pilot queries through the agent. Run from project root (docs must be ingested)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import agent  # noqa: E402

TESTS = [
    ("Engine 2 vibration indication looks abnormal", "A320neo"),
    ("इंजन 2 का vibration indication अजीब लग रहा है", "A320neo"),
    ("Engine 2 vibration indication abnormal", "A321neo"),
    ("Landing gear will not retract", "A320neo"),
    ("There is a hijack in the cabin, alert security", "A320neo"),
    ("What is the best biryani recipe?", "A320neo"),
]
for text, ac in TESTS:
    r = agent.ask(text, ac)
    print(f"\nQ: {text} [{ac}]\n-> {r['status'].upper()} lang={r['language']} "
          f"intent={r['intent']} best={r['best_score']} {r.get('reason', '')}")
    print(r["reply"])
    for s in r["sources"]:
        print("   SOURCE:", s["source"], s["section_title"], s["score"])
