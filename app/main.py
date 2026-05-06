from fastapi import FastAPI

app = FastAPI(title="SentraGuard Lite", docs_url=None, redoc_url=None, openapi_url=None)


@app.post("/analyze")
def analyze() -> dict:
    return {"todo": True}


@app.get("/policy")
def policy() -> dict:
    return {"todo": True}
