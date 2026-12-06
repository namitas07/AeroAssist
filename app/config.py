"""AEROASSIST config. Auth = Application Default Credentials (no API key)."""
import os
from functools import lru_cache

from google import genai

PROJECT = "project-f4591a89-a2cc-42ca-b73"

# Text models are served from the 'global' location
TEXT_MODEL = os.environ.get("AEROASSIST_TEXT_MODEL", "gemini-3.5-flash")   # faster: gemini-3.1-flash-lite
TEXT_LOCATION = "global"

# Embeddings and Live voice are served from us-central1
EMBED_MODEL = "gemini-embedding-001"
LIVE_MODEL = "gemini-3.8-live"
VOICE_LOCATION = "us-central1"

# Reply voice follows the speaker: pitch says female -> FEMALE voice, male -> MALE voice
VOICES = {"female": "Kore", "male": "Orus"}
# Live end-of-speech detection (lower = faster reply, too low cuts off slow talkers)
SILENCE_MS = 300


# Clients are cached so they are created once and never garbage-collected
# (a dropped client gets closed, which breaks in-flight requests).
@lru_cache(maxsize=None)
def text_client() -> genai.Client:
    return genai.Client(vertexai=True, project=PROJECT, location=TEXT_LOCATION)


@lru_cache(maxsize=None)
def voice_client() -> genai.Client:
    """Use for embeddings and the Live API."""
    return genai.Client(vertexai=True, project=PROJECT, location=VOICE_LOCATION)
