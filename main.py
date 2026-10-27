
import logging
import sqlite3
import re
from pathlib import Path
from time import time
from typing import Dict, List
from uuid import uuid4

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
    title="AI Career Guidance and Placement Chatbot",
    description=(
        "A career and placement guidance chatbot "
        "with local responses, knowledge retrieval, "
        "session memory, and SQLite logging."
    ),
    version="2.1.0"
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


# --------------------------------------------------
# 5. SESSION MEMORY
# --------------------------------------------------

conversation_memory: Dict[str, List[dict]] = {}


# --------------------------------------------------
# 6. SQLITE DATABASE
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
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    response_time_seconds REAL
                )
            """)
            connection.commit()

        logger.info("SQLite database initialized.")

    except sqlite3.Error:
        logger.exception("Could not initialize the database.")
        raise


def save_chat(
    session_id: str,
    user_message: str,
    bot_reply: str,
    response_time: float
):
    with sqlite3.connect(DATABASE_FILE) as connection:
        connection.execute("""
            INSERT INTO chat_logs (
                session_id,
                user_message,
                bot_reply,
                response_time_seconds
            )
            VALUES (?, ?, ?, ?)
        """, (
            session_id,
            user_message,
            bot_reply,
            response_time
        ))
        connection.commit()


@app.on_event("startup")
def startup_event():
    initialize_database()


# --------------------------------------------------
# 7. LOAD KNOWLEDGE FILE
# --------------------------------------------------

def load_knowledge() -> str:
    try:
        if KNOWLEDGE_FILE.exists():
            return KNOWLEDGE_FILE.read_text(encoding="utf-8")

        logger.warning("knowledge.txt was not found.")
        return ""

    except OSError:
        logger.exception("Could not read knowledge.txt.")
        return ""


# --------------------------------------------------
# 8. HELPER FUNCTIONS
# --------------------------------------------------

def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def get_knowledge_matches(message: str) -> List[str]:
    text = normalize_text(message)

    if "java backend" in text or "backend development" in text:
        knowledge = load_knowledge()
        match = re.search(
            r"7\.\s*BACKEND DEVELOPMENT ROADMAP\s*\n(.*?)(?=\n\s*\d+\.\s+[A-Z]|\Z)",
            knowledge,
            re.IGNORECASE | re.DOTALL
        )
        if match:
            return [
                "7. BACKEND DEVELOPMENT ROADMAP\n"
                + match.group(1).strip()
            ]
    """Retrieve relevant lines from knowledge.txt."""

    knowledge = load_knowledge()

    if not knowledge:
        return []

    stop_words = {
        "the", "and", "for", "are", "you", "your",
        "what", "how", "why", "when", "where", "who",
        "can", "could", "would", "should", "with",
        "from", "this", "that", "have", "has", "had",
        "was", "were", "will", "about", "please", "tell",
        "me", "explain", "give", "want", "need", "does",
        "did", "into", "its", "not", "but", "all",
        "learn", "learning", "student", "students",
        "application", "applications", "connect",
        "connecting", "after", "build", "building",
        "basic", "concept", "concepts", "daily",
        "practise", "practice", "using", "use",
        "store", "data", "help"
    }

    words = re.findall(
        r"[a-zA-Z0-9+#.]+",
        normalize_text(message)
    )

    query_words = {
        word for word in words
        if len(word) > 2 and word not in stop_words
    }

    if not query_words:
        return []

    scored_lines = []

    for line in knowledge.splitlines():
        clean_line = line.strip()

        if not clean_line:
            continue

        normalized_line = normalize_text(clean_line)

        line_words = set(
            re.findall(r"[a-zA-Z0-9+#.]+", normalized_line)
        )

        matched_words = query_words.intersection(line_words)

        if matched_words:
            score = len(matched_words) / len(query_words)
            scored_lines.append(
                (score, len(matched_words), clean_line)
            )

    scored_lines.sort(
        key=lambda item: (item[0], item[1]),
        reverse=True
    )

    results = []
    seen = set()

    for score, matched_count, line in scored_lines:
        if line not in seen:
            results.append(line)
            seen.add(line)

        if len(results) == 6:
            break

    return results


# --------------------------------------------------
# 9. LOCAL CAREER AND PLACEMENT RESPONSES
# --------------------------------------------------

def get_local_reply(message: str, history: List[dict]) -> str:
    text = normalize_text(message)

    # Greeting
    if text in {
        "hi", "hello", "hey", "hello there",
        "good morning", "good afternoon", "good evening"
    }:
        return (
            "Hello! Welcome to your AI Career Guidance "
            "and Placement Chatbot.\n\n"
            "I can help you with Java, DSA, SQL, aptitude, "
            "interview preparation, resumes and projects.\n\n"
            "What would you like help with today?"
        )

    # Previous-message memory
    if any(phrase in text for phrase in [
        "what did i tell you",
        "what did i say",
        "what was my previous message",
        "what was my last message"
    ]):
        previous_user_messages = [
            item["content"]
            for item in history
            if item["role"] == "user"
        ]

        if previous_user_messages:
            return (
                "Your previous message was: "
                f'"{previous_user_messages[-1]}"'
            )

        return (
            "I don't have an earlier message from you "
            "in this conversation yet."
        )

    # Name memory
    if any(phrase in text for phrase in [
        "what is my name", "do you know my name"
    ]):
        for item in reversed(history):
            if item["role"] == "user":
                match = re.search(
                    r"\bmy name is ([a-zA-Z ]+)",
                    item["content"],
                    re.IGNORECASE
                )

                if match:
                    return (
                        "You told me your name is "
                        f"{match.group(1).strip()}."
                    )

        return (
            "You haven't told me your name in the "
            "messages I can currently access."
        )

    # Backend-specific questions: check before Java rule
    if any(phrase in text for phrase in [
        "java backend",
        "backend development",
        "backend roadmap",
        "spring boot roadmap",
        "according to the knowledge file"
    ]):
        matches = get_knowledge_matches(message)

        backend_terms = (
            "backend", "spring boot", "rest api", "http",
            "jpa/hibernate", "validation",
            "exception handling", "deployment", "cloud",
            "git and github", "relational database"
        )

        relevant_matches = [
            line for line in matches
            if any(term in line.lower() for term in backend_terms)
        ]

        if relevant_matches:
            return (
                "Relevant information from the placement "
                "knowledge file:\n\n"
                + "\n".join(
                    f"- {line}" for line in relevant_matches
                )
                + "\n\nNote: These results use keyword-based matching."
            )

        return (
            "Java Backend Roadmap\n\n"
            "1. Learn Java fundamentals and OOP.\n"
            "2. Learn SQL and relational databases.\n"
            "3. Understand HTTP, REST APIs and JSON.\n"
            "4. Learn Spring Boot and dependency injection.\n"
            "5. Practise database integration using JPA/Hibernate.\n"
            "6. Learn validation, exception handling and testing.\n"
            "7. Use Git and GitHub for version control.\n"
            "8. Learn basic deployment and cloud concepts.\n\n"
            "Build small applications before attempting complex systems."
        )

    # Java
    if any(word in text for word in [
        "java", "oops", "object oriented",
        "class", "inheritance", "polymorphism"
    ]):
        return (
            "Java Learning Guidance\n\n"
            "1. Start with variables and data types.\n"
            "2. Learn if-else conditions and loops.\n"
            "3. Practise arrays and strings.\n"
            "4. Learn methods, classes and objects.\n"
            "5. Study inheritance, polymorphism, encapsulation "
            "and abstraction.\n"
            "6. Solve beginner coding problems daily.\n\n"
            "Would you like to practise a Java topic?"
        )

    # DSA
    if any(word in text for word in [
        "dsa", "data structure", "algorithm",
        "array", "linked list", "stack", "queue",
        "binary search", "sorting", "recursion"
    ]):
        return (
            "DSA Preparation Guidance\n\n"
            "1. Begin with arrays and strings.\n"
            "2. Learn time and space complexity.\n"
            "3. Practise searching and sorting.\n"
            "4. Study linked lists, stacks and queues.\n"
            "5. Continue with recursion, trees and graphs.\n"
            "6. Solve problems regularly and review mistakes.\n\n"
            "Start with one easy problem and understand "
            "the logic before looking at its solution."
        )

    # SQL and databases
    if any(word in text for word in [
        "sql", "database", "mysql", "query",
        "group by", "having", "join"
    ]):
        return (
            "SQL Learning Guidance\n\n"
            "1. Learn SELECT, WHERE and ORDER BY.\n"
            "2. Practise INSERT, UPDATE and DELETE.\n"
            "3. Learn COUNT, SUM, AVG, MIN and MAX.\n"
            "4. Study GROUP BY and HAVING.\n"
            "5. Practise INNER JOIN and LEFT JOIN.\n"
            "6. Learn primary keys and foreign keys.\n\n"
            "Practise queries on a sample student or employee database."
        )

    # Aptitude
    if any(word in text for word in [
        "aptitude", "percentage", "profit and loss",
        "reasoning", "time and work", "placement maths"
    ]):
        return (
            "Placement Aptitude Guidance\n\n"
            "Start with percentages, ratios, averages, profit and loss, "
            "time and work, and logical reasoning.\n\n"
            "Study one topic at a time. Understand the formula, "
            "solve examples, and then practise timed questions."
        )

    # Interview preparation
    if any(word in text for word in [
        "interview", "technical round",
        "hr round", "mock interview"
    ]):
        return (
            "Interview Preparation Guidance\n\n"
            "1. Prepare your self-introduction.\n"
            "2. Revise Java and OOP concepts.\n"
            "3. Practise DSA coding questions.\n"
            "4. Revise DBMS, OS, CN and SQL.\n"
            "5. Prepare to explain your projects.\n"
            "6. Practise clear, structured answers.\n\n"
            "Try explaining each answer aloud in simple words."
        )

    # Resume
    if any(word in text for word in [
        "resume", "cv", "curriculum vitae"
    ]):
        return (
            "Resume Guidance\n\n"
            "Include your contact information, education, technical "
            "skills, projects, certifications and relevant achievements.\n\n"
            "For each project, explain the problem, technology used, "
            "your contribution and result. Keep details truthful."
        )

    # Projects
    if any(word in text for word in [
        "project", "portfolio", "github"
    ]):
        return (
            "Project Guidance\n\n"
            "Choose a problem you can explain clearly. Define the "
            "requirements, design the database, build the backend "
            "and frontend, test the application, and document results.\n\n"
            "A completed, well-explained project is more useful "
            "than many unfinished projects."
        )

    # Backend development
    if any(word in text for word in [
        "backend", "spring boot", "fastapi",
        "rest api", "api development"
    ]):
        return (
            "Backend Development Roadmap\n\n"
            "1. Learn a programming language well.\n"
            "2. Understand HTTP and REST APIs.\n"
            "3. Learn database design and SQL.\n"
            "4. Build APIs using Spring Boot or FastAPI.\n"
            "5. Add validation and error handling.\n"
            "6. Test endpoints and use Git for version control."
        )

    # Study plan
    if any(phrase in text for phrase in [
        "study plan", "timetable", "daily plan",
        "roadmap", "where should i start", "beginner"
    ]):
        return (
            "Beginner-Friendly Daily Plan\n\n"
            "1. Java: 45 minutes.\n"
            "2. DSA practice: 30 minutes.\n"
            "3. Aptitude: 20 minutes.\n"
            "4. CS fundamentals or SQL: 20 minutes.\n"
            "5. Revision: 10 minutes.\n\n"
            "Adjust the timings to fit your college schedule."
        )

    # General knowledge-file retrieval
    matches = get_knowledge_matches(message)

    if matches:
        return (
            "Here is relevant information I found in my "
            "placement knowledge file:\n\n"
            + "\n".join(f"- {line}" for line in matches)
            + "\n\nNote: This is keyword-based retrieval, "
            "not an AI-generated interpretation."
        )

    # Unknown question
    return (
        "I couldn't find a reliable answer to that question "
        "in my current local rules or knowledge file.\n\n"
        "I can currently help with Java, DSA, SQL, aptitude, "
        "interviews, resumes, projects and backend development. "
        "Please try asking about one of these topics."
    )


# --------------------------------------------------
# 10. HOME PAGE
# --------------------------------------------------

@app.get("/")
def home():
    if INDEX_FILE.exists():
        return FileResponse(INDEX_FILE)

    return {
        "message": (
            "AI Career Guidance and Placement Chatbot "
            "backend is running."
        ),
        "docs": "/docs",
        "health": "/health"
    }


# --------------------------------------------------
# 11. HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health():
    knowledge = load_knowledge()

    return {
        "status": "running",
        "knowledge_file_found": KNOWLEDGE_FILE.exists(),
        "knowledge_file_characters": len(knowledge),
        "database_exists": DATABASE_FILE.exists(),
        "mode": "local - no Gemini API calls"
    }


# --------------------------------------------------
# 12. CHAT ENDPOINT
# --------------------------------------------------

@app.post("/chat")
def chat(request: ChatRequest):
    start_time = time()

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

    try:
        history = conversation_memory.setdefault(session_id, [])

        reply = get_local_reply(message, history)

        history.append({
            "role": "user",
            "content": message
        })

        history.append({
            "role": "assistant",
            "content": reply
        })

        # Keep the latest 20 messages per session.
        conversation_memory[session_id] = history[-20:]

        response_time = round(time() - start_time, 4)

        save_chat(
            session_id,
            message,
            reply,
            response_time
        )

        return {
            "status": "success",
            "reply": reply,
            "session_id": session_id,
            "response_time_seconds": response_time,
            "mode": "local - no Gemini API calls"
        }

    except HTTPException:
        raise

    except sqlite3.Error:
        logger.exception("Database error during chat.")
        raise HTTPException(
            status_code=500,
            detail=(
                "The response was generated, but the chat "
                "could not be saved to the database."
            )
        )

    except Exception:
        logger.exception("Unexpected error during chat.")
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred. Please try again."
        )


# --------------------------------------------------
# 13. NEW CHAT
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
# RUN SERVER
# --------------------------------------------------
# Run in the project folder:
# python -m uvicorn main:app --host 127.0.0.1 --port 8001
