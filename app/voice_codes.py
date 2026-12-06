"""Spoken-code matching for voice authentication and alerts. DEMO ONLY: fictional phrases.

Plain deterministic code that runs OUTSIDE the AI model. The Live model has no alert tool and
never decides whether an alert is sent. Never show these phrases in any screen, log or README.
Production: airline/authority-approved phrases, stored hashed, plus real speaker verification.
"""
import difflib
import re

CREW_PHRASES = {                      # speaking this identifies and authenticates the crew member
    "CAPT-001": "silver harbor four seven",
    "FO-002": "copper ridge five eight",
}
ALERT_PHRASES = {                     # speaking this (while authenticated) sends that approved alert
    "ASSIST_SECURITY": "amber lantern",
    "ASSIST_MEDICAL": "white cedar",
    "ASSIST_TECHNICAL": "iron anchor",
}
FUZZY = 0.85                          # per-word similarity for words of 5+ letters; shorter = exact
_DIGITS = "zero one two three four five six seven eight nine".split()


def _tokens(text: str) -> list:
    text = re.sub(r"\d", lambda m: f" {_DIGITS[int(m.group())]} ", text.lower())
    return re.findall(r"[a-z]+", text)


def _word_ok(heard: str, want: str) -> bool:
    if len(want) <= 4:                # number words and short words must match exactly
        return heard == want
    return difflib.SequenceMatcher(None, heard, want).ratio() >= FUZZY


def hears(text: str, phrase: str) -> bool:
    t, p = _tokens(text), _tokens(phrase)
    return any(all(_word_ok(t[i + j], p[j]) for j in range(len(p)))
               for i in range(len(t) - len(p) + 1))


def find_crew(text: str):
    return next((c for c, ph in CREW_PHRASES.items() if hears(text, ph)), None)


def find_alert(text: str):
    return next((a for a, ph in ALERT_PHRASES.items() if hears(text, ph)), None)


# ---- Live-transcript masking: the screen may show what was heard, but never a code phrase ----
MASK = "•••"
_PHRASES = [p.split() for p in list(CREW_PHRASES.values()) + list(ALERT_PHRASES.values())]
_PHRASE_WORDS = {w for p in _PHRASES for w in p if w not in _DIGITS}


def _words(text: str) -> list:
    out = []
    for m in re.finditer(r"\w+", text):
        w = m.group().lower()
        toks = [_DIGITS[int(d)] for d in w] if w.isdecimal() else [w]
        out.append((m.start(), m.end(), toks))
    return out


def redact(text: str, final: bool = False) -> str:
    """Copy of `text` that is safe to show: any run of 2+ consecutive words of a code phrase
    (a near-miss counts too) becomes a mask. While the turn is still live (final=False) a last
    word that could be the start of a phrase is held back until the next word arrives."""
    words = _words(text)
    if not words:
        return text
    if not final:                      # hold back trailing words that could be a phrase in progress
        while words:
            s, e, toks = words[-1]
            if text[e:].strip() or len(toks) != 1 or not any(_word_ok(toks[0], w) for w in _PHRASE_WORDS):
                break
            text = text[:s].rstrip()
            words = _words(text)
        if not words:
            return text
    flat = [(t, i) for i, (_, _, toks) in enumerate(words) for t in toks]
    masked = set()
    for p in _PHRASES:
        for i in range(len(flat)):
            for k in range(len(p)):
                n = 0
                while i + n < len(flat) and k + n < len(p) and _word_ok(flat[i + n][0], p[k + n]):
                    n += 1
                if n >= 2 and any(p[k + x] not in _DIGITS for x in range(n)):
                    masked.update(flat[i + x][1] for x in range(n))
    if not masked:
        return text
    out, pos, prev = [], 0, False
    for idx, (s, e, _) in enumerate(words):
        gap = text[pos:s]
        if idx in masked:
            out.append("" if prev and not gap.strip() else gap + MASK)
            prev = True
        else:
            out.append(gap + text[s:e])
            prev = False
        pos = e
    out.append(text[pos:])
    return "".join(out)
