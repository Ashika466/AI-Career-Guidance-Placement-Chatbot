
# Phase 2 - Career Guidance Chatbot
# Inference Engine

# Phase 2 - AI Career Guidance and Placement Chatbot
# Inference Engine

# --------------------------------------------------
# 1. Check whether a term is a variable
# --------------------------------------------------

def is_variable(term):
    return isinstance(term, str) and term.startswith("?")


# --------------------------------------------------
# 2. Unification
# --------------------------------------------------

def unify(pattern, fact, substitutions=None):

    if substitutions is None:
        substitutions = {}
    else:
        substitutions = substitutions.copy()

    def resolve(term):
        while is_variable(term) and term in substitutions:
            term = substitutions[term]
        return term

    pattern = resolve(pattern)
    fact = resolve(fact)

    # If both terms are equal
    if pattern == fact:
        return substitutions

    # Variable on the left
    if is_variable(pattern):
        substitutions[pattern] = fact
        return substitutions

    # Variable on the right
    if is_variable(fact):
        substitutions[fact] = pattern
        return substitutions

    # Match tuples or lists
    if isinstance(pattern, (tuple, list)) and isinstance(fact, (tuple, list)):

        if len(pattern) != len(fact):
            return None

        for p, f in zip(pattern, fact):

            result = unify(p, f, substitutions)

            if result is None:
                return None

            substitutions = result

        return substitutions

    return None


# --------------------------------------------------
# 3. Substitute variables
# --------------------------------------------------

def substitute(expression, substitutions):

    if is_variable(expression):
        value = substitutions.get(expression, expression)

        if value == expression:
            return expression

        return substitute(value, substitutions)

    if isinstance(expression, (tuple, list)):
        return tuple(
            substitute(item, substitutions)
            for item in expression
        )

    return expression


# --------------------------------------------------
# 4. Forward Chaining
# --------------------------------------------------

def forward_chain(facts, rules):

    known_facts = list(facts)

    changed = True

    while changed:

        changed = False

        for rule in rules:

            conditions = rule["body"]
            conclusion = rule["head"]

            substitutions_list = [{}]

            for condition in conditions:

                new_substitutions_list = []

                for substitutions in substitutions_list:

                    for fact in known_facts:

                        result = unify(
                            substitute(condition, substitutions),
                            fact
                        )

                        if result is not None:

                            combined = substitutions.copy()
                            combined.update(result)

                            new_substitutions_list.append(combined)

                substitutions_list = new_substitutions_list

                if not substitutions_list:
                    break

            for substitutions in substitutions_list:

                new_fact = substitute(conclusion, substitutions)

                if new_fact not in known_facts:

                    known_facts.append(new_fact)
                    changed = True

    return known_facts


# --------------------------------------------------
# 5. Backward Chaining
# --------------------------------------------------

def backward_chain(
    goal,
    facts,
    rules,
    substitutions=None,
    depth=0
):

    if substitutions is None:
        substitutions = {}

    if depth > 20:
        return False

    goal = substitute(goal, substitutions)

    # Check whether the goal is already a known fact
    for fact in facts:

        result = unify(goal, fact, substitutions)

        if result is not None:
            return True

    # Try to prove the goal using available rules
    for rule in rules:

        result = unify(goal, rule["head"], substitutions)

        if result is None:
            continue

        all_conditions_proved = True

        for condition in rule["body"]:

            condition = substitute(condition, result)

            if not backward_chain(
                condition,
                facts,
                rules,
                result,
                depth + 1
            ):

                all_conditions_proved = False
                break

        if all_conditions_proved:
            return True

    return False
# --------------------------------------------------
# 6. Explanation / Proof Trace
# --------------------------------------------------

def explain_goal(goal, facts, rules, depth=0):

    indent = "  " * depth

    # Check whether the goal is already a known fact
    for fact in facts:
        substitutions = unify(goal, fact)

        if substitutions is not None:
            return indent + f"Fact found: {fact}"

    # Try to prove the goal using rules
    for rule in rules:

        substitutions = unify(goal, rule["head"])

        if substitutions is None:
            continue

        explanation = [
            indent + f"To prove: {goal}",
            indent + f"Using rule: {rule['head']}"
        ]

        all_proved = True

        for condition in rule["body"]:

            condition = substitute(condition, substitutions)

            result = explain_goal(
                condition,
                facts,
                rules,
                depth + 1
            )

            if result is None:
                all_proved = False
                break

            explanation.append(result)

        if all_proved:
            return "\n".join(explanation)

    return None


# --------------------------------------------------
# 6. Testing the Inference Engine
# --------------------------------------------------


if __name__ == "__main__":

    from phase2.knowledge_base import RULES

    student_facts = [

        # Java
        ("knows", "Rahul", "java_oops"),
        ("knows", "Rahul", "collections"),
        ("knows", "Rahul", "variables"),
        ("knows", "Rahul", "loops"),
        ("knows", "Rahul", "methods"),
        ("knows", "Rahul", "exception_handling"),

        # DSA
        ("knows", "Rahul", "arrays"),
        ("knows", "Rahul", "strings"),
        ("knows", "Rahul", "linked_lists"),
        ("knows", "Rahul", "stacks"),
        ("knows", "Rahul", "queues"),
        ("knows", "Rahul", "trees"),
        ("knows", "Rahul", "graphs"),

        # SQL
        ("knows", "Rahul", "select_queries"),
        ("knows", "Rahul", "joins"),
        ("knows", "Rahul", "subqueries"),
        ("knows", "Rahul", "group_by"),

        # Aptitude
        ("knows", "Rahul", "percentages"),
        ("knows", "Rahul", "profit_loss"),
        ("knows", "Rahul", "time_work"),
        ("knows", "Rahul", "logical_reasoning"),
        ("knows", "Rahul", "verbal_reasoning"),

        # Interview
        ("knows", "Rahul", "communication"),
        ("knows", "Rahul", "self_introduction"),

        # Resume and placement
        ("knows", "Rahul", "projects"),
        ("knows", "Rahul", "technical_skills"),
        ("knows", "Rahul", "education_details"),
        ("knows", "Rahul", "problem_solving")
    ]

    # Explanation Test
    print("\nExplanation Test:")

    goal = ("technical_interview_ready", "Rahul")

    explanation = explain_goal(goal, student_facts, RULES)

    if explanation:
        print(explanation)
    else:
        print("No explanation found.")

    # Forward Chaining Test
    print("\nForward Chaining Results:")

    results = forward_chain(student_facts, RULES)

    for fact in results:
        print(fact)

    # Backward Chaining Test
    print("\nBackward Chaining Results:")

    test_goals = [
        ("java_ready", "Rahul"),
        ("advanced_dsa_ready", "Rahul"),
        ("technical_interview_ready", "Rahul"),
        ("resume_ready", "Rahul")
    ]

    for goal in test_goals:
        result = backward_chain(goal, student_facts, RULES)
        print(goal, ":", result)

    # Negative Test
    print("\nNegative Test:")

    goal = ("java_ready", "Priya")
    result = backward_chain(goal, student_facts, RULES)

    print("Is Priya Java-ready?", result)
