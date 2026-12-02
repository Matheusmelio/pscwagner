from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from ai_service import AIConfigurationError, AIServiceError, analyze_answers
from scenarios import RISK_LEVELS, SCENARIOS
from schemas import AnalyzeRequest, FeedbackRequest

load_dotenv(Path(__file__).with_name(".env"))

app = FastAPI(
    title="RiskMind API",
    description="API educativa para análise de percepção de risco.",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.get("/")
async def status():
    return {"status": "online", "application": "RiskMind"}


@app.get("/scenarios")
async def get_scenarios():
    return {"scenarios": SCENARIOS, "risk_levels": RISK_LEVELS}


@app.post("/analyze")
async def analyze(request: AnalyzeRequest):
    try:
        return await analyze_answers(request)
    except AIConfigurationError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except AIServiceError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@app.post("/feedback")
async def feedback(request: FeedbackRequest):
    return {"received": True, "helpful": request.helpful}
