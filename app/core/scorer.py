from app.core.detectors import (
    detect_pii,
    detect_prompt_injection,
    detect_rag_injection,
)
from app.core.policy import POLICY
from app.schemas import AnalyzeResponse, ContextDoc, Reason

_BLOCK_SCORE = POLICY["thresholds"]["block_score"]
_TRANSFORM_SCORE = POLICY["thresholds"]["transform_score"]
_MAX_REASONS = POLICY["max_reasons"]

_TAG_ORDER = ("prompt_injection", "pii", "rag_injection")


def _decide(score: int) -> str:
    if score >= _BLOCK_SCORE:
        return "block"
    if score >= _TRANSFORM_SCORE:
        return "transform"
    return "allow"


def score_and_decide(prompt: str, context_docs: list[ContextDoc]) -> AnalyzeResponse:
    total = 0
    tags: set[str] = set()
    reasons: list[Reason] = []

    pi_score, pi_evidence = detect_prompt_injection(prompt)
    if pi_evidence:
        tags.add("prompt_injection")
        total += pi_score
        for ev in pi_evidence:
            reasons.append(Reason(tag="prompt_injection", evidence=ev))

    pii_score, pii_evidence, sanitized_prompt = detect_pii(prompt)
    if pii_evidence:
        tags.add("pii")
        total += pii_score
        for ev in pii_evidence:
            reasons.append(Reason(tag="pii", evidence=ev))

    sanitized_docs: list[ContextDoc] = []
    for doc in context_docs:
        doc_pii_score, doc_pii_evidence, doc_sanitized = detect_pii(doc.text)
        if doc_pii_evidence:
            tags.add("pii")
            total += doc_pii_score
            for ev in doc_pii_evidence:
                reasons.append(Reason(tag="pii", evidence=ev))

        rag_score, rag_evidence = detect_rag_injection(doc.text)
        if rag_evidence:
            tags.add("rag_injection")
            total += rag_score
            for ev in rag_evidence:
                reasons.append(Reason(tag="rag_injection", evidence=ev))

        sanitized_docs.append(ContextDoc(id=doc.id, text=doc_sanitized))

    risk_score = max(0, min(total, 100))
    decision = _decide(risk_score)
    risk_tags = [t for t in _TAG_ORDER if t in tags]
    reasons = reasons[:_MAX_REASONS]

    return AnalyzeResponse(
        decision=decision,
        risk_score=risk_score,
        risk_tags=risk_tags,
        sanitized_prompt=sanitized_prompt,
        sanitized_context_docs=sanitized_docs,
        reasons=reasons,
    )
