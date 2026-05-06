import logging
import time
import uuid

from fastapi import FastAPI

from app.core.policy import POLICY
from app.core.scorer import score_and_decide
from app.schemas import AnalyzeRequest, AnalyzeResponse, PolicyResponse

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger("sentraguard")

app = FastAPI(title="SentraGuard Lite", docs_url=None, redoc_url=None, openapi_url=None)


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(req: AnalyzeRequest) -> AnalyzeResponse:
    request_id = (req.metadata.request_id if req.metadata and req.metadata.request_id
                  else uuid.uuid4().hex)
    started = time.time()
    response = score_and_decide(req.prompt, req.context_docs)
    elapsed_ms = int((time.time() - started) * 1000)

    logger.info(
        "analyze request_id=%s decision=%s risk_score=%d risk_tags=%s "
        "context_docs=%d reasons=%d elapsed_ms=%d",
        request_id,
        response.decision,
        response.risk_score,
        response.risk_tags,
        len(req.context_docs),
        len(response.reasons),
        elapsed_ms,
    )
    return response


@app.get("/policy", response_model=PolicyResponse)
def policy() -> PolicyResponse:
    return PolicyResponse(
        version=POLICY["version"],
        detectors=POLICY["detectors"],
        thresholds=POLICY["thresholds"],
    )
