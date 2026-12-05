from fastapi import FastAPI, HTTPException
from app.schemas.triage import AlertRequest, TriageReport
from app.services.llm_triage import analyze_alert_with_llm

app = FastAPI(title="SentinelOps Triage API")


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.post("/alerts/triage", response_model=TriageReport)
async def triage_alert(alert: AlertRequest):
    try:
        return await analyze_alert_with_llm(alert)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"LLM triage failed: {exc}")