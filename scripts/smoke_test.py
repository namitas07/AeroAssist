"""Smoke test: text model, embedding model, Live API. Run from project root."""
import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import config  # noqa: E402


def test_text():
    r = config.text_client().models.generate_content(
        model=config.TEXT_MODEL, contents="Say hello in Hindi")
    return r.text.strip()[:40]


def test_embed():
    r = config.voice_client().models.embed_content(
        model=config.EMBED_MODEL, contents="engine vibration")
    return f"{len(r.embeddings[0].values)} dims"


async def _live():
    c = config.voice_client()
    async with c.aio.live.connect(
            model=config.LIVE_MODEL, config={"response_modalities": ["AUDIO"]}) as s:
        await s.send_client_content(
            turns={"role": "user", "parts": [{"text": "Say hello"}]}, turn_complete=True)
        async for m in s.receive():
            if m.server_content and m.server_content.model_turn:
                return "audio received"
    return "no audio"


def test_live():
    return asyncio.run(asyncio.wait_for(_live(), 25))


for name, fn in [("TEXT", test_text), ("EMBED", test_embed), ("LIVE", test_live)]:
    try:
        print(f"PASS {name}: {fn()}")
    except Exception as e:
        print(f"FAIL {name}: {str(e)[:150]}")
