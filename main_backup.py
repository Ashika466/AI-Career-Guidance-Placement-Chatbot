
from pathlib import Path
from time import time
from typing import Dict, List
from uuid import uuid4
import logging
import sqlite3

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
INDEX_FILE = STATIC_DIR / "index.html"
KNOWLEDGE_FILE = BASE_DIR / "knowledge.txt"
DATABASE_FILE = BASE_DIR / "chat_history.db"

# --------------------------------------------------
# 2. LOGGING
# --------------------------------------------------

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --------------------------------------------------
# 3. FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="AI Career Guidance and Placement Assistant",
    description="A career guidance chatbot for placement preparation.",
    version="2.0.0"
)

if STATIC_DIR.exists():
    app.mount(
        "/static",
        StaticFiles(directory=str(STATIC_DIR)),
        name="static"
    )

# --------------------------------------------------
# 4. REQUEST MODEL
# --------------------------------------------------

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    session_id: str = Field(min_length=1, max_length=100)


# Temporary memory for conversations during this server run
conversation_memory: Dict[str, List[dict]] = {}

# --------------------------------------------------
# 5. SQLITE DATABASE
# --------------------------------------------------

def initialize_database():
    try:
        with sqlite3.connect(DATABASE_FILE) as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS chat_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    user_message TEXT NOT NULL,
                    bot_reply TEXT NOT NULL,
                    timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
                    response_time_seconds REAL
                )
            """)
    except sqlite3.Error:
        logger.exception("Could not initialize chat database")


@app.on_event("startup")
def startup():
    initialize_database()


def save_chat(session_id, user_message, bot_reply, response_time):
    try:
        with sqlite3.connect(DATABASE_FILE) as connection:
            connection.execute("""
                INSERT INTO chat_logs
                (session_id, user_message, bot_reply, response_time_seconds)
                VALUES (?, ?, ?, ?)
            """, (session_id, user_message, bot_reply, response_time))
    except sqlite3.Error:
        logger.exception("Could not save chat to database")


# --------------------------------------------------
# 6. LOAD KNOWLEDGE FILE
# --------------------------------------------------

def load_knowledge():
    try:
        if KNOWLEDGE_FILE.exists():
            return KNOWLEDGE_FILE.read_text(encoding="utf-8")
        return ""
    except OSError:
        logger.exception("Could not read knowledge.txt")
        return ""


# --------------------------------------------------
# 7. HOME PAGE
# --------------------------------------------------

@app.get("/")
def home():
    if not INDEX_FILE.exists():
        return {
            "status": "success",
            "message": "Backend is running, but static/index.html was not found."
        }

    return FileResponse(INDEX_FILE)


# --------------------------------------------------
# 8. HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health():
    knowledge = load_knowledge()

    return {
        "status": "success",
        "message": "FastAPI backend is running.",
        "mode": "local testing - no Gemini API calls",
        "knowledge_file_found": KNOWLEDGE_FILE.exists(),
        "knowledge_file_characters": len(knowledge),
        "database_file": DATABASE_FILE.name
    }


# --------------------------------------------------
# 9. LOCAL CHATBOT RESPONSE LOGIC
# --------------------------------------------------

def get_local_reply(message: str, history: List[dict]) -> str:
    text = message.lower().strip()

    if not text:
        return "Please enter a question so I can help you."

    # Demonstrate conversation memory
    if any(phrase in text for phrase in [
        "what is my name",
        "what did i tell you",
        "what is my favourite language",
        "what is my favorite language",
        "what did i say"
    ]):
        if history:
            recent_user_messages = [
                item["content"]
                for item in history
                if item["role"] == "user"
            ]

            if recent_user_messages:
                previous = recent_user_messages[-1]
                return (
                    "I can refer to our recent conversation. "
                    "Your previous message was: "
                    f'"{previous}"\n\n'
                    "Note: This local testing version remembers messages, "
                    "but does not yet understand every follow-up question."
                )

        return (
            "I don't have an earlier message in this conversation yet. "
            "Tell me something first, and then ask me about it."
        )

    if any(word in text for word in [
        "hello", "hi", "hey", "good morning", "good evening"
    ]):
        return (
            "Hello! Welcome to your AI Career Guidance and Placement "
            "Assistant. 😊\n\n"
            "I can help you with Java, DSA, aptitude, interviews, "
            "resumes, projects, SQL and placement preparation.\n\n"
            "What would you like to learn today?"
        )

    if any(word in text for word in [
        "java", "oop", "object oriented", "loops", "array", "string"
    ]):
        return (
            "Java Preparation Plan:\n\n"
            "1. Learn variables, data types and operators.\n"
            "2. Practise if-else conditions and loops.\n"
            "3. Learn arrays and strings.\n"
            "4. Study OOP: classes, objects, inheritance, polymorphism, "
            "abstraction and encapsulation.\n"
            "5. Practise exception handling and collections.\n"
            "6. Solve beginner coding problems every day.\n\n"
            "Begin with one topic at a time and write small programs."
        )

    if any(word in text for word in [
        "dsa", "data structure", "algorithm", "coding problem",
        "leetcode", "striver"
    ]):
        return (
            "DSA Preparation Plan:\n\n"
            "1. Learn time and space complexity.\n"
            "2. Practise arrays and strings.\n"
            "3. Learn searching and sorting.\n"
            "4. Study hashing and recursion.\n"
            "5. Continue with linked lists, stacks and queues.\n"
            "6. Learn trees, graphs and dynamic programming gradually.\n\n"
            "Start with easy problems. Understand the approach, write "
            "the code, and analyse its complexity."
        )

    if any(word in text for word in [
        "aptitude", "percentage", "profit", "ratio",
        "reasoning", "quantitative"
    ]):
        return (
            "Aptitude Preparation Plan:\n\n"
            "1. Start with percentages, ratios and averages.\n"
            "2. Practise profit and loss.\n"
            "3. Learn time and work, speed and distance.\n"
            "4. Practise number series and logical reasoning.\n"
            "5. Solve timed questions daily."
        )

    if any(word in text for word in [
        "placement", "interview", "company", "job",
        "technical round", "hr round"
    ]):
        return (
            "Placement Preparation Plan:\n\n"
            "1. Build strong Java fundamentals.\n"
            "2. Practise DSA regularly.\n"
            "3. Learn SQL and DBMS.\n"
            "4. Revise OOP, OS and computer networks.\n"
            "5. Build and explain useful projects.\n"
            "6. Practise aptitude and mock interviews.\n"
            "7. Prepare a clear resume."
        )

    if any(word in text for word in [
        "resume", "cv", "github", "project", "portfolio"
    ]):
        return (
            "Resume and Project Guidance:\n\n"
            "1. Keep your resume clear and concise.\n"
            "2. List skills you can explain confidently.\n"
            "3. Describe projects, technologies and your contributions.\n"
            "4. Add your GitHub link when your code is ready.\n"
            "5. Practise explaining your design decisions."
        )

    if any(word in text for word in [
        "spring boot", "backend", "sql", "database",
        "api", "fastapi", "mysql", "rest api"
    ]):
        return (
            "Backend Development Roadmap:\n\n"
            "1. Strengthen Java and OOP.\n"
            "2. Learn SQL and database design.\n"
            "3. Understand HTTP and REST APIs.\n"
            "4. Learn Spring Boot.\n"
            "5. Connect applications to MySQL.\n"
            "6. Learn validation, exception handling and testing.\n"
            "7. Use Git and GitHub."
        )

    if any(word in text for word in [
        "study plan", "timetable", "daily plan", "roadmap",
        "where should i start", "beginner"
    ]):
        return (
            "Beginner-Friendly Daily Plan:\n\n"
            "1. Java: 45 minutes.\n"
            "2. DSA practice: 30 minutes.\n"
            "3. Aptitude: 20 minutes.\n"
            "4. CS fundamentals or SQL: 20 minutes.\n"
            "5. Revision: 10 minutes.\n\n"
            "Adjust the timings to fit your college schedule."
        )

    knowledge = load_knowledge()

    if knowledge:
        return (
            "I couldn't find a suitable answer in my current local "
            "response rules. Please ask about Java, DSA, aptitude, "
            "interviews, resumes, projects, SQL or backend development.\n\n"
            "This version does not yet use an AI model to interpret "
            "the full knowledge.txt file."
        )

    return (
        "I can help with Java, DSA, aptitude, interviews, resumes, "
        "projects, SQL and backend development. Please ask about one "
        "of these topics."
    )


# --------------------------------------------------
# 10. CHAT ENDPOINT WITH MEMORY AND LOGGING
# --------------------------------------------------

@app.post("/chat")
def chat(request: ChatRequest):
    start_time = time()

    try:
        session_id = request.session_id.strip()
        message = request.message.strip()

        if not session_id:
            raise HTTPException(
                status_code=400,
                detail="Session ID cannot be empty."
            )

        if not message:
            raise HTTPException(
                status_code=400,
                detail="Please enter a message."
            )

        history = conversation_memory.setdefault(session_id, [])

        reply = get_local_reply(message, history)

        # Save both sides of the conversation in temporary memory
        history.append({"role": "user", "content": message})
        history.append({"role": "assistant", "content": reply})

        # Keep only the latest 20 messages per session
        conversation_memory[session_id] = history[-20:]

        response_time = round(time() - start_time, 3)

        # Save the exchange in SQLite
        save_chat(session_id, message, reply, response_time)

        return {
            "status": "success",
            "reply": reply,
            "session_id": session_id,
            "response_time_seconds": response_time,
            "mode": "local - no Gemini API calls"
        }

    except HTTPException:
        raise

    except Exception:
        logger.exception("Error while generating local response")
        raise HTTPException(
            status_code=500,
            detail="An error occurred while generating the response."
        )


# --------------------------------------------------
# 11. CLEAR SESSION MEMORY
# --------------------------------------------------

@app.post("/new-chat")
def new_chat():
    session_id = str(uuid4())
    conversation_memory[session_id] = []

    return {
        "status": "success",
        "session_id": session_id,
        "message": "A new conversation session was created."
    }


# --------------------------------------------------
# 12. RUNNING NOTE
# --------------------------------------------------
# Start the server from the terminal using:
# python -m uvicorn main:app --host 127.0.0.1 --port 8001
