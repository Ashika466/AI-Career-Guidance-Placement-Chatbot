# AI Career Guidance and Placement Chatbot

## Project Overview
The AI Career Guidance and Placement Chatbot is designed to help students assess their technical skills, identify placement preparation gaps, and receive career guidance.

The project is developed in two phases using different approaches to chatbot development.

## Phase 1: AI-Based Career Guidance Chatbot
Phase 1 is an API-based chatbot that uses the faculty-approved Gemini API to generate interactive career guidance and placement preparation responses.

### Technologies Used
- Python
- FastAPI
- Google Gemini API
- HTML
- CSS
- JavaScript

### Features
- Interactive AI-based career guidance
- Placement preparation assistance
- Technical skill and interview guidance
- Student-friendly chatbot interface

## Phase 2: Rule-Based Career Guidance Chatbot
Phase 2 implements a rule-based chatbot using knowledge representation and inference techniques to provide structured career and placement readiness guidance.

### Technologies Used
- Python
- HTML
- CSS
- JavaScript

### Features
- Knowledge base containing career and placement rules
- Intent recognition
- Inference engine
- Dialogue management
- Placement readiness assessment
- Structured responses based on student skills

## Project Structure

```text
AI-Career-Guidance-Placement-Chatbot/
│
├── Phase1/
│   ├── main.py
│   ├── main_backup.py
│   ├── check_database.py
│   ├── test_gemini.py
│   ├── knowledge.txt
│   ├── requirements.txt
│   └── static/
│       ├── index.html
│       ├── style.css
│       └── script.js
│
├── phase2/
│   ├── web_app.py
│   ├── knowledge_base.py
│   ├── inference_engine.py
│   ├── intent_recognition.py
│   ├── dialogue_manager.py
│   ├── test_dialogue.py
│   ├── TESTING_RESULTS.md
│   └── static/
│
└── README.md
```

## Execution

### Phase 1
1. Navigate to the `Phase1` directory.
2. Install the required dependencies:
   `pip install -r requirements.txt`
3. Configure the Gemini API key using an environment variable or `.env` file.
4. Start the FastAPI application using the appropriate Uvicorn command.

### Phase 2
1. Navigate to the `phase2` directory.
2. Run the chatbot application using Python:
   `python web_app.py`
3. Open the local web address provided by the application.

## Project Purpose
This project demonstrates two approaches to developing a career guidance and placement chatbot: API-based generative AI and rule-based inference.

## Authors
- Ashika — 1RF24IS024
- Chaitanya M T — 1RF24IS028
