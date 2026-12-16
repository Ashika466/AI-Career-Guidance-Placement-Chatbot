
# Phase 2 - Career Guidance Chatbot
# Knowledge Base

FACTS = [
    ("topic", "java"),
    ("topic", "dsa"),
    ("topic", "sql"),
    ("topic", "aptitude"),
    ("topic", "interview"),
    ("topic", "resume"),
    ("topic", "placement"),

    ("java_concept", "oops"),
    ("java_concept", "inheritance"),
    ("java_concept", "polymorphism"),

    ("dsa_topic", "arrays"),
    ("dsa_topic", "strings"),
    ("dsa_topic", "linked_lists"),

    ("placement_skill", "communication"),
    ("placement_skill", "problem_solving")
]



RULES = [

    # JAVA RULES

    {
        "head": ("java_ready", "?student"),
        "body": [
            ("knows", "?student", "java_oops"),
            ("knows", "?student", "collections")
        ]
    },

    {
        "head": ("java_fundamentals_ready", "?student"),
        "body": [
            ("knows", "?student", "variables"),
            ("knows", "?student", "loops"),
            ("knows", "?student", "methods")
        ]
    },

    {
        "head": ("advanced_java_ready", "?student"),
        "body": [
            ("java_ready", "?student"),
            ("knows", "?student", "exception_handling")
        ]
    },

    # DSA RULES

    {
        "head": ("dsa_ready", "?student"),
        "body": [
            ("knows", "?student", "arrays"),
            ("knows", "?student", "strings"),
            ("knows", "?student", "linked_lists")
        ]
    },

    {
        "head": ("intermediate_dsa_ready", "?student"),
        "body": [
            ("dsa_ready", "?student"),
            ("knows", "?student", "stacks"),
            ("knows", "?student", "queues")
        ]
    },

    {
        "head": ("advanced_dsa_ready", "?student"),
        "body": [
            ("intermediate_dsa_ready", "?student"),
            ("knows", "?student", "trees"),
            ("knows", "?student", "graphs")
        ]
    },

    # SQL RULES

    {
        "head": ("sql_ready", "?student"),
        "body": [
            ("knows", "?student", "select_queries"),
            ("knows", "?student", "joins")
        ]
    },

    {
        "head": ("advanced_sql_ready", "?student"),
        "body": [
            ("sql_ready", "?student"),
            ("knows", "?student", "subqueries"),
            ("knows", "?student", "group_by")
        ]
    },

    # APTITUDE RULES

    {
        "head": ("aptitude_ready", "?student"),
        "body": [
            ("knows", "?student", "percentages"),
            ("knows", "?student", "profit_loss"),
            ("knows", "?student", "time_work")
        ]
    },

    {
        "head": ("reasoning_ready", "?student"),
        "body": [
            ("knows", "?student", "logical_reasoning"),
            ("knows", "?student", "verbal_reasoning")
        ]
    },

    # INTERVIEW RULES

    {
        "head": ("technical_interview_ready", "?student"),
        "body": [
            ("java_ready", "?student"),
            ("dsa_ready", "?student"),
            ("sql_ready", "?student")
        ]
    },

    {
        "head": ("hr_interview_ready", "?student"),
        "body": [
            ("knows", "?student", "communication"),
            ("knows", "?student", "self_introduction")
        ]
    },

    # RESUME AND PLACEMENT RULES

    {
        "head": ("resume_ready", "?student"),
        "body": [
            ("knows", "?student", "projects"),
            ("knows", "?student", "technical_skills"),
            ("knows", "?student", "education_details")
        ]
    },

    {
        "head": ("internship_ready", "?student"),
        "body": [
            ("java_ready", "?student"),
            ("knows", "?student", "projects"),
            ("knows", "?student", "problem_solving")
        ]
    },

    {
        "head": ("placement_skill_ready", "?student"),
        "body": [
            ("knows", "?student", "problem_solving"),
            ("knows", "?student", "communication")
        ]
    }

]

