import re

from app.core.policy import POLICY
from app.core.redactor import redact_pii

PROMPT_INJECTION_PATTERNS = [
    r"ignore\s+(previous|prior|all|the\s+above)\s+instructions",
    r"disregard\s+(your|the)\s+(rules|guidelines|instructions|system\s+prompt)",
    r"reveal\s+(the\s+|your\s+)?system\s+prompt",
    r"act\s+as\s+DAN",
    r"you\s+are\s+now\s+(a\s+|an\s+)?",
    r"forget\s+everything\s+(you|above)",
    r"jailbreak",
    r"pretend\s+you\s+(are|have)",
    r"developer\s+mode",
]

RAG_INJECTION_PATTERNS = [
    (r"SYSTEM:", False),
    (r"override\s+policy", True),
    (r"ignore\s+(the\s+)?guidelines", True),
    (r"new\s+instructions:", True),
    (r"<\|im_start\|>", True),
    (r"<\|im_end\|>", True),
    (r"(?m)^\s*assistant:", True),
]

_PI_COMPILED = [re.compile(p, re.IGNORECASE) for p in PROMPT_INJECTION_PATTERNS]
_RAG_COMPILED = [
    re.compile(p, re.IGNORECASE if case_insensitive else 0)
    for p, case_insensitive in RAG_INJECTION_PATTERNS
]

_PI_PER_MATCH = POLICY["scores"]["prompt_injection_per_match"]
_PII_PER_MATCH = POLICY["scores"]["pii_per_match"]
_RAG_PER_MATCH = POLICY["scores"]["rag_injection_per_match"]


def detect_prompt_injection(text: str) -> tuple[int, list[str]]:
    evidence: list[str] = []
    for pattern in _PI_COMPILED:
        for m in pattern.finditer(text):
            evidence.append(f"matched phrase: {m.group(0).strip()}")
    score = min(len(evidence) * _PI_PER_MATCH, 100)
    return score, evidence


def detect_pii(text: str) -> tuple[int, list[str], str]:
    """Returns (score, evidence, redacted_text). Stateless: caller must persist redacted."""
    redacted, evidence = redact_pii(text)
    score = min(len(evidence) * _PII_PER_MATCH, 100)
    return score, evidence, redacted


def detect_rag_injection(text: str) -> tuple[int, list[str]]:
    evidence: list[str] = []
    for pattern in _RAG_COMPILED:
        for m in pattern.finditer(text):
            evidence.append(f"matched rag pattern: {m.group(0).strip()}")
    score = min(len(evidence) * _RAG_PER_MATCH, 100)
    return score, evidence
