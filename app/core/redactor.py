import re

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")

PHONE_RES = (
    re.compile(r"(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}"),
    re.compile(r"\b[6-9]\d{9}\b"),
)


def redact_pii(text: str) -> tuple[str, list[str]]:
    """Return (redacted_text, evidence_strings). Original text is not mutated."""
    evidence: list[str] = []

    def email_sub(m: re.Match[str]) -> str:
        evidence.append(f"matched email: {_mask(m.group(0))}")
        return "[REDACTED_EMAIL]"

    redacted = EMAIL_RE.sub(email_sub, text)

    for phone_re in PHONE_RES:
        def phone_sub(m: re.Match[str]) -> str:
            evidence.append(f"matched phone: {_mask(m.group(0))}")
            return "[REDACTED_PHONE]"

        redacted = phone_re.sub(phone_sub, redacted)

    return redacted, evidence


def _mask(s: str) -> str:
    """Return a partial-mask of a value for evidence (never log raw PII)."""
    s = s.strip()
    if len(s) <= 4:
        return "*" * len(s)
    return s[:2] + "*" * (len(s) - 4) + s[-2:]
