import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from tenacity import retry, stop_after_attempt, wait_exponential
from app.schemas.triage import AlertRequest, TriageReport

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8), reraise=True)
async def analyze_alert_with_llm(alert: AlertRequest) -> TriageReport:
    prompt = (
        f"Analyze this infrastructure alert and produce a structured triage report.\n"
        f"Service: {alert.service}\n"
        f"Raw Log: {alert.raw_log}"
    )
    response = await client.aio.models.generate_content(
        model="gemini-3.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction="You are an SRE incident triage engine. Base conclusions strictly on the provided log.",
            response_mime_type="application/json",
            response_schema=TriageReport,
            temperature=0.1,
        ),
    )
    return TriageReport.model_validate_json(response.text)