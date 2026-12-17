
import os
import uuid
import requests

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Literal

load_dotenv()

app = FastAPI(title="AI Lahore Day Trip Planner")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

class TripRequest(BaseModel):
    budget: int | None = Field(default=None, gt=0)
    available_hours: float | None = Field(default=None, gt=0, le=24)
    preference: Literal["indoor", "outdoor", "any"] = "any"
    search_web: bool = False
    visit_date: str | None = None
    start_time: str = "09:00"
    user_request: str = ""

@app.get("/")
def home():
    return {"status": "Backend running successfully"}

@app.post("/plan")
def plan_trip(request: TripRequest):
    print("SEARCH WEB CHECKBOX:", request.search_web, flush=True)

    langflow_url = os.getenv(
        "LANGFLOW_URL", "http://localhost:7860"
    ).rstrip("/")

    flow_id = os.getenv("LANGFLOW_FLOW_ID")
    api_key = os.getenv("LANGFLOW_API_KEY", "")

    if not flow_id:
        raise HTTPException(
            status_code=500,
            detail="Langflow Flow ID is not configured."
        ) 

        
    prompt = f"""
You are an expert Lahore Day Trip Planner.

USER INPUT:
Budget: {request.budget} PKR
Available time: {request.available_hours} hours
Preference: {request.preference}
Visit date: {request.visit_date or "Not specified"}
Start time: {request.start_time}
Additional request: {request.user_request or "None"}

Web Search checkbox: {"ENABLED" if request.search_web else "DISABLED"}

IMPORTANT INSTRUCTIONS:

1. Understand the user's complete written request.
   The user may specify venues, dates, weekdays, opening hours,
   closures, interests or other travel requirements.

2. Use Lahore RAG Retriever for saved venue information.
   Use the retrieved information and its source titles.

3. Use Lahore Web Search when the checkbox is enabled.
   Also search when the user's written request explicitly asks
   for current public information or official visiting details.
   Do not search when neither condition applies.

4. Use no more than one web search per submission.
   Search for official visitor information first, especially
   opening hours and closure notices for the requested date.
   Prefer government or official venue websites.
   Never describe a third party source as official.

5. If a visit date is supplied, determine its actual weekday.
   Check whether every proposed venue is open on that date.
   Pay attention to weekly holidays and special closures.

6. If an official source reports a closure, do not include
   that venue in the final valid route.
   Choose a suitable alternative and validate the new route.
   If sources disagree, clearly report the disagreement.
   Never claim uncertain opening hours are confirmed.

7. Select exactly 2 or 3 suitable venues from these IDs:
   1 Lahore Museum
   2 Lahore Fort
   3 Badshahi Mosque
   4 Shalimar Gardens
   5 Minar e Pakistan
   6 Lahore Zoo

8. Consider entry fees, travel costs, visit durations,
   saved opening hours, preferences and available time.

 9. Call Lahore Route Validator using route_request with
   this exact JSON structure:

   {{
       "route_ids": [2, 3],
       "budget": {request.budget},
       "available_hours": {request.available_hours},
       "preference": "{request.preference}",
       "start_time": "{request.start_time}"
   }}

   Replace [2, 3] with the actual venue IDs selected.
   Never use unselected venue IDs.

10. If validation fails, try another suitable route.
    Never claim a route is valid unless the validator confirms it.

11. When Web Search runs, include a separate WEB SOURCES
    section with source title, full URL and a short excerpt.
    Include clickable full URLs.
    If no reliable source is found, say so clearly.
    Never invent sources, excerpts or opening hours.

12. Present the itinerary, schedule, estimated costs,
    total duration and validation status.
    Clearly label saved travel and fee values as demo estimates.

13. If the user requests information that cannot be verified,
    explain the uncertainty instead of guessing.
"""

    headers = {"Content-Type": "application/json"}

    if api_key:
        headers["x-api-key"] = api_key

    payload = {
        "input_value": prompt,
        "input_type": "chat",
        "output_type": "chat",
        "session_id": str(uuid.uuid4())
    }

    try:
        response = requests.post(
            f"{langflow_url}/api/v1/run/{flow_id}",
            headers=headers,
            json=payload,
            timeout=120
        )
        print("LANGFLOW STATUS:", response.status_code, flush=True)

        if response.ok:
            print("LANGFLOW RESPONSE:", response.text[:6000], flush=True)
        else:
            print("LANGFLOW ERROR BODY:", response.text[:4000], flush=True)

        response.raise_for_status()
        data = response.json()

        messages = []

        for item in data.get("outputs", []):
            for output in item.get("outputs", []):
                message = output.get("results", {}).get("message", {})
                if isinstance(message, dict) and message.get("text"):
                    messages.append(message["text"])

        return {
            "status": "success",
            "itinerary": "\n".join(messages) if messages else data
        }

    except requests.RequestException as error:
        raise HTTPException(
            status_code=502,
            detail=f"Langflow request failed: {str(error)}"
        )


# ROUTE_VALIDATION_ENDPOINT

from route_validator import validate_route

class RouteValidationRequest(BaseModel):
    route_ids: list[int] = Field(min_length=2, max_length=3)
    budget: int = Field(gt=0)
    available_hours: float = Field(gt=0, le=24)
    preference: Literal["indoor", "outdoor", "any"] = "any"
    start_time: str = "09:00"

@app.post("/validate-route")
def validate_trip_route(request: RouteValidationRequest):

    result = validate_route(
        route_ids=request.route_ids,
        budget=request.budget,
        available_hours=request.available_hours,
        preference=request.preference,
        start_time=request.start_time
    )

    return result

# RAG_ROUTER_INTEGRATION
from rag_api import router as rag_router
app.include_router(rag_router)
