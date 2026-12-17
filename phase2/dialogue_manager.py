import re

from phase2.intent_recognition import recognize_intent
from phase2.knowledge_base import RULES
from phase2.inference_engine import forward_chain, backward_chain


class DialogueManager:
    """Rule-based career guidance chatbot dialogue manager."""

    AREA_NAMES = {
        "java": "Java",
        "dsa": "DSA",
        "sql": "SQL",
        "aptitude": "Aptitude",
        "interview": "Interview",
        "resume": "Resume",
        "career": "Placement Guidance",
    }

    def __init__(self):
        self.context = {}
        self.pending_question = None
        self.student = "student"
        self.student_facts = []

        # Skill recognition keywords
        self.skill_keywords = {
            "java_oops": [
                "oop",
                "oops",
                "java oops",
                "object oriented programming",
                "object-oriented programming",
                "inheritance",
                "polymorphism",
                "encapsulation",
                "abstraction",
            ],

            "collections": [
                "collections",
                "collection framework",
                "arraylist",
                "hashmap",
                "hash map",
            ],

            "variables": [
                "variables",
                "variable",
            ],

            "loops": [
                "loops",
                "loop",
                "for loop",
                "while loop",
                "do while",
            ],

            "methods": [
                "methods",
                "method",
                "functions",
                "function",
            ],

            "exception_handling": [
                "exception handling",
                "exceptions",
                "exception",
            ],

            "arrays": [
                "arrays",
                "array",
            ],

            "strings": [
                "strings",
                "string",
            ],

            "linked_lists": [
                "linked lists",
                "linked list",
            ],

            "stacks": [
                "stacks",
                "stack",
            ],

            "queues": [
                "queues",
                "queue",
            ],

            "trees": [
                "trees",
                "tree",
            ],

            "graphs": [
                "graphs",
                "graph",
            ],

            "select_queries": [
                "select queries",
                "select query",
                "sql select",
                "select",
            ],

            "joins": [
                "joins",
                "join",
                "sql joins",
                "sql join",
            ],

            "subqueries": [
                "subqueries",
                "subquery",
            ],

            "group_by": [
                "group by",
            ],

            "percentages": [
                "percentages",
                "percentage",
            ],

            "profit_loss": [
                "profit and loss",
                "profit loss",
            ],

            "time_work": [
                "time and work",
            ],

            "logical_reasoning": [
                "logical reasoning",
            ],

            "verbal_reasoning": [
                "verbal reasoning",
            ],

            "communication": [
                "communication",
                "communication skills",
            ],

            "self_introduction": [
                "self introduction",
                "self-introduction",
                "self intro",
            ],

            "projects": [
                "projects",
                "project",
            ],

            "technical_skills": [
                "technical skills",
                "technical skill",
            ],

            "education_details": [
                "education details",
                "educational details",
                "education",
            ],

            "problem_solving": [
                "problem solving",
                "problem-solving",
            ],
        }

        # Readiness goals
        self.goals = {
            "java": "java_ready",
            "dsa": "dsa_ready",
            "sql": "sql_ready",
            "aptitude": "aptitude_ready",
            "interview": "technical_interview_ready",
            "resume": "resume_ready",
        }

        # Human-readable skill names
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
            "problem_solving": "Problem Solving",
        }

        # Skills belonging to each assessment area
        self.skill_areas = {
            "java": [
                "java_oops",
                "collections",
                "variables",
                "loops",
                "methods",
                "exception_handling",
            ],

            "dsa": [
                "arrays",
                "strings",
                "linked_lists",
                "stacks",
                "queues",
                "trees",
                "graphs",
            ],

            "sql": [
                "select_queries",
                "joins",
                "subqueries",
                "group_by",
            ],

            "aptitude": [
                "percentages",
                "profit_loss",
                "time_work",
                "logical_reasoning",
                "verbal_reasoning",
            ],

            "interview": [
                "communication",
                "self_introduction",
                "problem_solving",
                "java_oops",
                "collections",
                "arrays",
                "strings",
                "linked_lists",
                "select_queries",
                "joins",
            ],

            "resume": [
                "projects",
                "technical_skills",
                "education_details",
            ],
        }

        # Assessment-area keywords
        self.area_keywords = {
            "java": [
                "java",
                "core java",
            ],

            "dsa": [
                "dsa",
                "data structures",
                "data structure",
                "algorithms",
            ],

            "sql": [
                "sql",
                "database",
                "databases",
            ],

            "aptitude": [
                "aptitude",
                "quantitative aptitude",
                "quant",
            ],

            "interview": [
                "interview",
                "technical interview",
                "hr interview",
            ],

            "resume": [
                "resume",
                "cv",
                "curriculum vitae",
            ],

            "career": [
                "placement guidance",
                "placement",
                "career guidance",
                "career advice",
            ],
        }

    # --------------------------------------------------
    # WORD / PHRASE MATCHING
    # --------------------------------------------------

    @staticmethod
    def contains_phrase(message, phrase):
        phrase = phrase.lower().strip()

        pattern = (
            r"(?<!\w)"
            + re.escape(phrase)
            + r"(?!\w)"
        )

        return re.search(pattern, message) is not None

    # --------------------------------------------------
    # DETECT ASSESSMENT AREA
    # --------------------------------------------------

    def detect_area(self, message):

        message = message.lower()

        matches = []

        for area, phrases in self.area_keywords.items():

            for phrase in phrases:

                if self.contains_phrase(message, phrase):

                    matches.append(
                        (len(phrase), area)
                    )

        if matches:

            matches.sort(reverse=True)

            return matches[0][1]

        intent = recognize_intent(message)

        if intent in self.goals:

            return intent

        if intent == "career":

            return "career"

        return None

    # --------------------------------------------------
    # IDENTIFY STUDENT SKILLS
    # --------------------------------------------------

    def add_student_facts(self, message):

        message = message.lower()

        detected_skills = []

        for skill, keywords in self.skill_keywords.items():

            for keyword in keywords:

                if self.contains_phrase(message, keyword):

                    detected_skills.append(skill)

                    fact = (
                        "knows",
                        self.student,
                        skill,
                    )

                    if fact not in self.student_facts:

                        self.student_facts.append(fact)

                    break

        return detected_skills

    # --------------------------------------------------
    # IDENTIFY AREA FROM SKILLS
    # --------------------------------------------------

    def detect_skill_area(self, skills):

        areas_found = []

        for area, area_skills in self.skill_areas.items():

            if any(
                skill in area_skills
                for skill in skills
            ):

                areas_found.append(area)

        if len(areas_found) == 1:

            return areas_found[0]

        selected_area = self.context.get(
            "last_intent"
        )

        if selected_area in self.goals:

            return selected_area

        return None

    # --------------------------------------------------
    # DISPLAY AREA NAME
    # --------------------------------------------------

    def get_area_name(self, area):

        return self.AREA_NAMES.get(
            area,
            area.title() if area else "Unknown"
        )

    # --------------------------------------------------
    # WHY QUESTION DETECTION
    # --------------------------------------------------

    def is_why_question(self, message):

        return (
            "why" in message
            or "explain reasoning" in message
            or "explain why" in message
        )

    # --------------------------------------------------
    # NEGATIVE READINESS QUESTION
    # --------------------------------------------------

    def is_negative_readiness_question(self, message):

        return bool(
            re.search(
                r"\bnot\b|\bnever\b",
                message
            )
        )

    # --------------------------------------------------
    # MAIN DIALOGUE PROCESSING
    # --------------------------------------------------

    def process_message(self, message):

        original_message = (
            message or ""
        ).strip()

        if not original_message:

            return (
                "Please enter a question "
                "or tell me which topic you have learned."
            )

        message = original_message.lower()

        intent = recognize_intent(message)

        detected_area = self.detect_area(
            message
        )

        # ----------------------------------------------
        # HANDLE WHY / EXPLANATION QUESTIONS
        # ----------------------------------------------

        if self.is_why_question(message):

            area = (
                detected_area
                if detected_area in self.goals
                else self.context.get("last_intent")
            )

            if area in self.goals:

                return self.explain_readiness(
                    area,
                    negative=self.is_negative_readiness_question(
                        message
                    ),
                )

            return (
                "Please specify the area you want me to explain: "
                "Java, DSA, SQL, Aptitude, Interview or Resume."
            )

        # ----------------------------------------------
        # PLACEMENT GUIDANCE
        # ----------------------------------------------

        if (
            intent == "career"
            or detected_area == "career"
        ):

            self.pending_question = "placement_area"

            return (
                "Which area would you like to focus on? "
                "Java, DSA, SQL, Aptitude, Interview or Resume?"
            )

        # ----------------------------------------------
        # USER SELECTS AREA AFTER PLACEMENT PROMPT
        # ----------------------------------------------

        if self.pending_question == "placement_area":

            selected_area = detected_area

            if selected_area not in self.goals:

                return (
                    "Please choose Java, DSA, SQL, Aptitude, "
                    "Interview or Resume."
                )

            self.context["last_intent"] = (
                selected_area
            )

            self.pending_question = "skills"

            return (
                f"Let's assess your "
                f"{self.get_area_name(selected_area)} preparation. "
                "Tell me the topics you have learned so far."
            )

        # ----------------------------------------------
        # DETECT SKILLS
        # ----------------------------------------------

        detected_skills = self.add_student_facts(
            message
        )

        # ----------------------------------------------
        # DIRECT AREA SELECTION
        # ----------------------------------------------

        if (
            detected_area in self.goals
            and not detected_skills
        ):

            self.context["last_intent"] = (
                detected_area
            )

            self.pending_question = "skills"

            return (
                f"Let's assess your "
                f"{self.get_area_name(detected_area)} preparation. "
                "Tell me the topics you have learned so far."
            )

        # ----------------------------------------------
        # PROCESS SKILL INPUT
        # ----------------------------------------------

        if detected_skills:

            area = self.detect_skill_area(
                detected_skills
            )

            if area:

                self.context["last_intent"] = area

                self.pending_question = None

                return self.assess_readiness(
                    area
                )

            return (
                "I recognized those skills, but I'm not sure "
                "which readiness area to assess. "
                "Please choose Java, DSA, SQL, Aptitude, "
                "Interview or Resume."
            )

        # ----------------------------------------------
        # HANDLE AREA WHILE EXPECTING SKILLS
        # ----------------------------------------------

        if (
            self.pending_question == "skills"
            and detected_area in self.goals
        ):

            self.context["last_intent"] = (
                detected_area
            )

            return (
                f"Please tell me the topics you have learned "
                f"in {self.get_area_name(detected_area)}."
            )

        # ----------------------------------------------
        # OTHER RECOGNIZED INTENTS
        # ----------------------------------------------

        if intent != "unknown":

            self.context["last_intent"] = intent

            return (
                f"I understand you want help with "
                f"{self.get_area_name(intent)}. "
                "What would you like to know?"
            )

        # ----------------------------------------------
        # CONTEXT-BASED FOLLOW-UP
        # ----------------------------------------------

        last_intent = self.context.get(
            "last_intent"
        )

        follow_up_words = [
            "next",
            "more",
            "continue",
            "that",
            "it",
        ]

        if (
            last_intent
            and any(
                word in message
                for word in follow_up_words
            )
        ):

            return (
                f"We were discussing "
                f"{self.get_area_name(last_intent)}. "
                "What would you like to know next?"
            )

        # ----------------------------------------------
        # UNKNOWN QUERY
        # ----------------------------------------------

        return (
            "Could you please explain your question "
            "in more detail?"
        )

    # --------------------------------------------------
    # READINESS ASSESSMENT
    # --------------------------------------------------

    def assess_readiness(self, area):

        goal_name = self.goals.get(
            area
        )

        if not goal_name:

            return (
                "I cannot assess that area yet."
            )

        goal = (
            goal_name,
            self.student,
        )

        inferred_facts = forward_chain(
            self.student_facts,
            RULES,
        )

        is_ready = backward_chain(
            goal,
            inferred_facts,
            RULES,
        )

        area_name = self.get_area_name(
            area
        )

        if is_ready:

            return (
                "Based on the skills you provided, "
                f"you meet the defined {area_name} "
                "readiness rules."
            )

        missing_skills = self.get_missing_skills(
            area
        )

        if missing_skills:

            missing_text = ", ".join(
                self.skill_names.get(
                    skill,
                    skill,
                )
                for skill in missing_skills
            )

            return (
                f"You do not yet meet all the defined "
                f"{area_name} readiness rules. "
                f"Missing or not-yet-reported topics: "
                f"{missing_text}."
            )

        return (
            f"You do not yet meet all the defined "
            f"{area_name} readiness rules. "
            "Let's identify the missing skills."
        )

    # --------------------------------------------------
    # GET REQUIRED SKILLS FROM RULES
    # --------------------------------------------------

    def get_required_skills(self, area):

        goal_name = self.goals.get(
            area
        )

        if not goal_name:

            return []

        required_skills = []

        def collect_skills(
            current_goal,
            visited=None,
        ):

            if visited is None:

                visited = set()

            if current_goal in visited:

                return

            visited.add(
                current_goal
            )

            matching_rule = None

            for rule in RULES:

                head = tuple(
                    self.student
                    if item == "?student"
                    else item
                    for item in rule["head"]
                )

                if head == current_goal:

                    matching_rule = rule

                    break

            if matching_rule:

                for condition in matching_rule["body"]:

                    actual_condition = tuple(
                        self.student
                        if item == "?student"
                        else item
                        for item in condition
                    )

                    collect_skills(
                        actual_condition,
                        visited.copy(),
                    )

            elif (
                current_goal
                and current_goal[0] == "knows"
            ):

                skill = current_goal[2]

                if skill not in required_skills:

                    required_skills.append(
                        skill
                    )

        collect_skills(
            (
                goal_name,
                self.student,
            )
        )

        return required_skills

    # --------------------------------------------------
    # GET MISSING SKILLS
    # --------------------------------------------------

    def get_missing_skills(self, area):

        required_skills = self.get_required_skills(
            area
        )

        missing_skills = []

        for skill in required_skills:

            fact = (
                "knows",
                self.student,
                skill,
            )

            if fact not in self.student_facts:

                missing_skills.append(
                    skill
                )

        return missing_skills

    # --------------------------------------------------
    # READINESS EXPLANATION
    # --------------------------------------------------

    def explain_readiness(
        self,
        area,
        negative=False,
    ):

        goal_name = self.goals.get(
            area
        )

        if not goal_name:

            return (
                "No explanation is available."
            )

        area_name = self.get_area_name(
            area
        )

        required_skills = self.get_required_skills(
            area
        )

        learned_skills = []

        missing_skills = []

        for skill in required_skills:

            fact = (
                "knows",
                self.student,
                skill,
            )

            if fact in self.student_facts:

                learned_skills.append(
                    skill
                )

            else:

                missing_skills.append(
                    skill
                )

        inferred_facts = forward_chain(
            self.student_facts,
            RULES,
        )

        is_ready = backward_chain(
            (
                goal_name,
                self.student,
            ),
            inferred_facts,
            RULES,
        )

        # ----------------------------------------------
        # STUDENT IS READY
        # ----------------------------------------------

        if is_ready and not negative:

            response = (
                f"Why are you {area_name} ready?\n\n"
                "Based on the topics you provided, "
                "you meet our defined readiness criteria.\n\n"
                "Here's why:\n"
            )

            for skill in learned_skills:

                response += (
                    f"✓ You have learned "
                    f"{self.skill_names.get(skill, skill)}.\n"
                )

            response += (
                "\nConclusion: You satisfy all the "
                f"requirements defined for "
                f"{area_name} readiness. Keep practising!"
            )

            return response

        # ----------------------------------------------
        # STUDENT IS NOT READY OR ASKS NEGATIVE QUESTION
        # ----------------------------------------------

        response = (
            f"You do not meet all the defined "
            f"{area_name} readiness rules yet.\n\n"
            "Here is your skill assessment:\n"
        )

        for skill in learned_skills:

            response += (
                f"✓ {self.skill_names.get(skill, skill)} "
                "- Completed\n"
            )

        for skill in missing_skills:

            response += (
                f"✗ {self.skill_names.get(skill, skill)} "
                "- Not yet reported\n"
            )

        if negative and is_ready:

            response += (
                "\nThe knowledge base currently considers "
                "you ready based on the facts stored. "
                "If you meant to test missing skills, "
                "start a fresh session or clear the stored facts."
            )

        else:

            response += (
                "\nFocus on the missing topics and tell me "
                "when you have completed them."
            )

        return response