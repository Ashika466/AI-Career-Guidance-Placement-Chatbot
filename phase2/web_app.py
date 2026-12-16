
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from pathlib import Path

from phase2.dialogue_manager import DialogueManager

app = FastAPI(
    title="AI Career Guidance Chatbot - Phase 2"
)

# One dialogue manager maintains conversation context
chatbot = DialogueManager()

# Phase 2 static files only
BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static"
)


class ChatRequest(BaseModel):
    message: str


@app.get("/")
def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/chat")
def chat(request: ChatRequest):
    response = chatbot.process_message(request.message)

    return {
        "response": response
    }
