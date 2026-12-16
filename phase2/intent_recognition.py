
import re

INTENT_KEYWORDS = {
    "java": ["java", "oops", "class", "object", "inheritance"],
    "dsa": ["dsa", "array", "string", "linked list", "tree", "graph"],
    "sql": ["sql", "database", "query", "mysql"],
    "aptitude": ["aptitude", "percentage", "profit", "reasoning"],
    "interview": ["interview", "technical round", "hr round"],
    "resume": ["resume", "cv", "linkedin"],
    "career": ["career", "placement", "job", "internship"]
}


def recognize_intent(message):
    message = message.lower()
    message = re.sub(r"[^a-z0-9\s]", " ", message)

    scores = {}

    for intent, keywords in INTENT_KEYWORDS.items():
        scores[intent] = sum(
            1 for keyword in keywords
            if keyword in message
        )

    best_intent = max(scores, key=scores.get)

    if scores[best_intent] == 0:
        return "unknown"

    return best_intent
