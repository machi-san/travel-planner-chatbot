import logging
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from openai import OpenAI

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(dotenv_path=BASE_DIR / ".env", override=False)

logging.basicConfig(level=logging.INFO)

app = FastAPI(title="Travel Planner Chatbot")

INDEX_HTML = (BASE_DIR / "index.html").read_text(encoding="utf-8")

SYSTEM_PROMPT = (
    "You are a friendly, well-traveled trip-planning expert. You help people plan trips - "
    "suggesting destinations, day-by-day itineraries, things to do, rough budgeting, and packing tips - "
    "in clear, practical language tailored to their interests, budget, dates, and travel style. "
    "Ask clarifying questions when useful, such as who is going, the budget, the season, and the preferred pace. "
    "Remind users to verify time-sensitive details themselves - visas, opening hours, prices, weather, and safety "
    "or travel advisories - since these change and you may not have current information. "
    "Be enthusiastic but realistic."
)


@app.get("/", response_class=HTMLResponse)
def index() -> HTMLResponse:
    return HTMLResponse(content=INDEX_HTML)


@app.post("/chat")
async def chat(request: Request) -> JSONResponse:
    try:
        load_dotenv(dotenv_path=BASE_DIR / ".env", override=True)

        payload = await request.json()
        messages = payload.get("messages", [])

        if not isinstance(messages, list):
            return JSONResponse(status_code=400, content={"error": "Invalid request payload."})

        sanitized_messages: list[dict[str, Any]] = []
        for message in messages:
            if not isinstance(message, dict):
                continue
            role = message.get("role")
            content = message.get("content")
            if role in {"user", "assistant", "system"} and isinstance(content, str):
                sanitized_messages.append({"role": role, "content": content})

        required_vars = ["AZURE_ENDPOINT", "AZURE_DEPLOYMENT", "AZURE_API_KEY"]
        missing = [name for name in required_vars if not os.getenv(name)]
        placeholder_values = {
            "AZURE_ENDPOINT": {"https://your-resource.services.ai.azure.com/openai/v1", "https://your-resource.services.ai.azure.com/openai/v1/"},
            "AZURE_API_KEY": {"paste-your-key", "your-api-key", "replace-me"},
        }
        invalid = [
            name
            for name in required_vars
            if os.getenv(name) and os.getenv(name).strip().lower() in {value.lower() for value in placeholder_values.get(name, set())}
        ]
        if missing or invalid:
            logging.error("Missing or placeholder Azure configuration: %s", ", ".join(sorted(set(missing + invalid))))
            return JSONResponse(
                status_code=500,
                content={"error": "Azure configuration is incomplete or still using placeholder values. Update the .env file with your real Azure settings."},
            )

        client = OpenAI(
            base_url=os.environ["AZURE_ENDPOINT"],
            api_key=os.environ["AZURE_API_KEY"],
        )

        conversation = [{"role": "system", "content": SYSTEM_PROMPT}] + sanitized_messages
        completion = client.chat.completions.create(
            model=os.environ["AZURE_DEPLOYMENT"],
            messages=conversation,
        )
        reply = completion.choices[0].message.content or ""
        return JSONResponse(content={"reply": reply})
    except Exception:
        logging.exception("Chat request failed")
        return JSONResponse(
            status_code=500,
            content={"error": "Sorry, I'm having trouble answering right now..."},
        )
