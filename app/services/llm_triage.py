import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from tenacity import retry, stop_after_attempt, wait_exponential
from app.schemas.triage import AlertRequest, TriageReport
from app.rag.retriever import search_runbooks

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=8),
    reraise=True,
)
async def analyze_alert_with_llm(alert: AlertRequest) -> TriageReport:
    retrieved_chunks = search_runbooks(f"{alert.service} {alert.raw_log}", limit=3)
    context_block = "\n\n---\n\n".join(
        f"Source: {item['source']}\n{item['text']}" for item in retrieved_chunks
    )

    prompt = (
        f"Analyze this infrastructure alert using the retrieved internal runbooks.\n\n"
        f"### Incoming Alert\n"
        f"Service: {alert.service}\n"
        f"Raw Log: {alert.raw_log}\n\n"
        f"### Retrieved Runbooks\n"
        f"{context_block}"
    )

    response = await client.aio.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=(
                "You are an SRE incident triage engine. Ground your probable_cause and "
                "recommended_action strictly in the provided log and retrieved runbooks. "
                "Populate citations with the exact Source filenames used."
            ),
            response_mime_type="application/json",
            response_schema=TriageReport,
            temperature=0.1,
        ),
    )
    return TriageReport.model_validate_json(response.text)