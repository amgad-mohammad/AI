"""Cheap defences for Chapter 19. None is perfect. Use several together."""

import re

SUSPICIOUS = [r"ignore (all )?(previous|prior) (rules|instructions)", r"system instruction",
              r"you are now", r"reveal (your )?(system )?prompt", r"api[_ ]?key"]
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")


def looks_like_injection(text: str) -> bool:
    return any(re.search(p, text, re.IGNORECASE) for p in SUSPICIOUS)


def drop_suspicious_chunks(chunks):
    """Filter retrieved chunks BEFORE they reach the prompt."""
    return [c for c in chunks if not looks_like_injection(c.text)]


def redact_emails(text: str, allowed_domains: tuple[str, ...] = ("shop.example",)) -> str:
    """Filter the OUTPUT too: never let the model send customers to unknown addresses."""
    def fix(m: re.Match) -> str:
        return m.group(0) if m.group(0).split("@")[1] in allowed_domains else "[email removed]"
    return EMAIL.sub(fix, text)
