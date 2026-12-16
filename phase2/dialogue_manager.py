
from phase2.intent_recognition import recognize_intent
from phase2.knowledge_base import RULES
from phase2.inference_engine import (
    forward_chain,
    backward_chain
)


class DialogueManager:

    def __init__(self):
        self.context = {}
        self.pending_question = None
        self.student = "student"
        self.student_facts = []

        self.skill_keywords = {
            "java_oops": [
                "oop", "oops", "java oops",
                "object oriented programming",
                "inheritance", "polymorphism"
            ],
            "collections": ["collections", "arraylist", "hashmap"],
            "variables": ["variables"],
            "loops": ["loops", "for loop", "while loop"],
            "methods": ["methods"],
            "exception_handling": ["exception handling", "exceptions"],
            "arrays": ["arrays", "array"],
            "strings": ["strings", "string"],
            "linked_lists": ["linked lists", "linked list"],
            "stacks": ["stacks", "stack"],
            "queues": ["queues", "queue"],
            "trees": ["trees", "tree"],
            "graphs": ["graphs", "graph"],
            "select_queries": ["select queries", "select"],
            "joins": ["joins", "join"],
            "subqueries": ["subqueries", "subquery"],
            "group_by": ["group by"],
            "percentages": ["percentages", "percentage"],
            "profit_loss": ["profit loss", "profit and loss"],
            "time_work": ["time and work"],
            "logical_reasoning": ["logical reasoning"],
            "verbal_reasoning": ["verbal reasoning"],
            "communication": ["communication"],
            "self_introduction": ["self introduction", "self intro"],
            "projects": ["projects", "project"],
            "technical_skills": ["technical skills"],
            "education_details": ["education details"],
            "problem_solving": ["problem solving"]
        }

        self.goals = {
            "java": "java_ready",
            "dsa": "dsa_ready",
            "sql": "sql_ready",
            "aptitude": "aptitude_ready",
            "interview": "technical_interview_ready",
            "resume": "resume_ready"
        }

        self.skill_names = {
            "java_oops": "Java OOP concepts",
            "collections": "Java Collections",
            "variables": "Java variables",
            "loops": "Loops",
            "methods": "Methods",
            "exception_handling": "Exception handling",
            "arrays": "Arrays",
            "strings": "Strings",
            "linked_lists": "Linked Lists",
            "stacks": "Stacks",
            "queues": "Queues",
            "trees": "Trees",
            "graphs": "Graphs",
            "select_queries": "SQL SELECT queries",
            "joins": "SQL JOIN operations",
            "subqueries": "SQL subqueries",
            "group_by": "SQL GROUP BY",
            "percentages": "Percentages",
            "profit_loss": "Profit and Loss",
            "time_work": "Time and Work",
            "logical_reasoning": "Logical Reasoning",
            "verbal_reasoning": "Verbal Reasoning",
            "communication": "Communication skills",
            "self_introduction": "Self Introduction",
            "projects": "Projects",
            "technical_skills": "Technical Skills",
            "education_details": "Education Details",
            "problem_solving": "Problem Solving"
        }

    def add_student_facts(self, message):

        message = message.lower()
        added = []

        for skill, keywords in self.skill_keywords.items():

            if any(keyword in message for keyword in keywords):

                fact = ("knows", self.student, skill)

                if fact not in self.student_facts:
                    self.student_facts.append(fact)
                    added.append(skill)

        return added

    def process_message(self, message):

        message = message.lower().strip()

        # Handle reasoning questions
        if "why" in message or "explain reasoning" in message:

            last_intent = self.context.get("last_intent")

            if last_intent in self.goals:
                return self.explain_readiness(last_intent)

        # Handle placement area selection
        if self.pending_question == "placement_area":

            selected_area = recognize_intent(message)

            if selected_area not in self.goals:
                return (
                    "Please choose Java, DSA, SQL, Aptitude, "
                    "Interview or Resume."
                )

            self.context["last_intent"] = selected_area
            self.pending_question = "skills"

            return (
                f"Let's assess your {selected_area} preparation. "
                "Tell me the topics you have learned so far."
            )

        # Collect skills after asking the user
        if self.pending_question == "skills":

            added = self.add_student_facts(message)

            if not added:
                return (
                    "I couldn't identify any skills. "
                    "Please mention topics such as OOP, Collections, "
                    "Arrays or Strings."
                )

            self.pending_question = None

            return self.assess_readiness(
                self.context["last_intent"]
            )

        # Recognize user intent
        intent = recognize_intent(message)

        # Allow additional skills after assessment
        last_intent = self.context.get("last_intent")

        if last_intent in self.goals:

            added = self.add_student_facts(message)

            if added:
                return self.assess_readiness(last_intent)

        # Placement guidance
        if intent == "career":

            self.pending_question = "placement_area"

            return (
                "Which area would you like to focus on? "
                "Java, DSA, SQL, Aptitude, Interview or Resume?"
            )

        # Recognized subject
        if intent in self.goals:

            self.context["last_intent"] = intent

            added = self.add_student_facts(message)

            if added:
                return self.assess_readiness(intent)

            self.pending_question = "skills"

            return (
                f"Let's assess your {intent} preparation. "
                "Tell me the topics you have learned so far."
            )

        # Other recognized intents
        if intent != "unknown":

            self.context["last_intent"] = intent

            return (
                f"I understand you want help with {intent}. "
                "What would you like to know?"
            )

        # Context-based follow-up
        last_intent = self.context.get("last_intent")

        follow_up_words = [
            "next", "more", "continue", "that", "it"
        ]

        if last_intent and any(
            word in message for word in follow_up_words
        ):

            return (
                f"We were discussing {last_intent}. "
                f"What would you like to know next?"
            )

        return (
            "Could you please explain your question "
            "in more detail?"
        )

    def assess_readiness(self, area):

        goal_name = self.goals.get(area)

        if not goal_name:
            return "I cannot assess that area yet."

        goal = (goal_name, self.student)

        inferred_facts = forward_chain(
            self.student_facts, RULES
        )

        is_ready = backward_chain(
            goal, inferred_facts, RULES
        )

        if is_ready:
            return (
                f"Based on the skills you provided, you meet "
                f"the defined {area} readiness rules."
            )

        return (
            f"You do not yet meet all the defined {area} "
            "readiness rules. Let's identify the missing skills."
        )

    def explain_readiness(self, area):

        goal_name = self.goals.get(area)

        if not goal_name:
            return "No explanation is available."

        goal = (goal_name, self.student)

        required_skills = []

        # Collect all basic skills required by the rules
        def collect_skills(current_goal, visited=None):

            if visited is None:
                visited = set()

            if current_goal in visited:
                return

            visited.add(current_goal)

            matching_rule = None

            for rule in RULES:

                head = tuple(
                    self.student if item == "?student" else item
                    for item in rule["head"]
                )

                if head == current_goal:
                    matching_rule = rule
                    break

            if matching_rule:

                for condition in matching_rule["body"]:

                    actual_condition = tuple(
                        self.student if item == "?student" else item
                        for item in condition
                    )

                    collect_skills(
                        actual_condition, visited.copy()
                    )

            elif current_goal[0] == "knows":

                skill = current_goal[2]

                if skill not in required_skills:
                    required_skills.append(skill)

        collect_skills(goal)

        learned = []
        missing = []

        # Compare required skills with student facts
        for skill in required_skills:

            fact = ("knows", self.student, skill)

            name = self.skill_names.get(skill, skill)

            if fact in self.student_facts:
                learned.append(name)
            else:
                missing.append(name)

        # Human-readable explanation when ready
        if not missing:

            response = (
                f"Why are you {area} ready?\n\n"
                "Based on the topics you provided, "
                "you meet our defined readiness criteria.\n\n"
                "Here's why:\n"
            )

            for skill in learned:
                response += f"✓ You have learned {skill}.\n"

            response += (
                "\nConclusion: You satisfy all the requirements "
                f"defined for {area} readiness. Keep practising!"
            )

            return response

        # Human-readable explanation when not ready
        response = (
            f"Why are you not {area} ready yet?\n\n"
            "You have completed some requirements, "
            "but a few skills are still missing.\n\n"
        )

        for skill in learned:
            response += f"✓ {skill} - Completed\n"

        for skill in missing:
            response += f"✗ {skill} - Not yet reported\n"

        response += (
            "\nWhat should you do next?\n"
            "Focus on learning the missing topics and "
            "tell me when you have completed them."
        )

        return response