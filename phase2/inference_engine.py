
# ==========================================================
# AI CAREER GUIDANCE AND PLACEMENT CHATBOT
# PHASE 2 - INFERENCE ENGINE
# ==========================================================


# ----------------------------------------------------------
# 1. CHECK WHETHER A TERM IS A VARIABLE
# ----------------------------------------------------------

def is_variable(term):
    return isinstance(term, str) and term.startswith("?")


# ----------------------------------------------------------
# 2. UNIFICATION
# ----------------------------------------------------------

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

    if pattern == fact:
        return substitutions

    if is_variable(pattern):
        substitutions[pattern] = fact
        return substitutions

    if is_variable(fact):
        substitutions[fact] = pattern
        return substitutions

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


# ----------------------------------------------------------
# 3. SUBSTITUTE VARIABLES
# ----------------------------------------------------------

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


# ----------------------------------------------------------
# 4. FORWARD CHAINING
# ----------------------------------------------------------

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


# ----------------------------------------------------------
# 5. BACKWARD CHAINING
# ----------------------------------------------------------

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

    # Check known facts
    for fact in facts:

        result = unify(goal, fact, substitutions)

        if result is not None:
            return True

    # Try available rules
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


# ----------------------------------------------------------
# 6. EXPLANATION / PROOF TRACE
# ----------------------------------------------------------

def explain_goal(goal, facts, rules, depth=0):

    indent = "  " * depth

    for fact in facts:

        substitutions = unify(goal, fact)

        if substitutions is not None:

            return indent + f"Fact found: {fact}"

    for rule in rules:

        substitutions = unify(goal, rule["head"])

        if substitutions is None:
            continue

        explanation = [
            indent + f"To prove: {goal}",
            indent + f"Using rule: {rule['head']}",
            indent + f"Substitution: {substitutions}"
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


# ----------------------------------------------------------
# 7. PROOF TREE WITH SUBSTITUTIONS AND MISSING FACTS
# ----------------------------------------------------------

def trace_goal(goal, facts, rules, depth=0):

    indent = "  " * depth

    # Check whether the goal is already a known fact
    for fact in facts:

        substitutions = unify(goal, fact)

        if substitutions is not None:

            return True, [
                indent + f"Fact found: {fact}",
                indent + f"Unification: {substitutions}"
            ]

    # Try to prove the goal using rules
    for rule in rules:

        substitutions = unify(goal, rule["head"])

        if substitutions is None:
            continue

        explanation = [
            indent + f"Goal: {goal}",
            indent + f"Applied rule: {rule['head']}",
            indent + f"Substitution: {substitutions}"
        ]

        all_proved = True

        for condition in rule["body"]:

            condition = substitute(condition, substitutions)

            proved, child_trace = trace_goal(
                condition,
                facts,
                rules,
                depth + 1
            )

            explanation.extend(child_trace)

            if not proved:
                all_proved = False

        if all_proved:
            return True, explanation

        explanation.append(
            indent + "Required conditions are not fully satisfied."
        )

        return False, explanation

    return False, [
        indent + f"Missing fact: {goal}"
    ]


# ----------------------------------------------------------
# 8. HUMAN-READABLE DISPLAY
# ----------------------------------------------------------

TOPIC_NAMES = {

    "java_oops": "Java OOP Concepts",
    "collections": "Java Collections",

    "arrays": "Arrays",
    "strings": "Strings",
    "linked_lists": "Linked Lists",

    "select_queries": "SQL SELECT Queries",
    "joins": "SQL JOIN Operations"
}


def show_readable_result(
    name,
    area,
    topics,
    facts,
    rules
):

    if area == "Java":
        goal = ("java_ready", name)

    elif area == "DSA":
        goal = ("dsa_ready", name)

    else:
        print("Unsupported assessment area.")
        return

    print("\n")
    print("=" * 60)
    print(f"QUERY: Is {name} ready in {area}?")
    print("=" * 60)

    # Display skill information
    print("\nSKILL ASSESSMENT")

    for topic in topics:

        label = TOPIC_NAMES.get(
            topic,
            topic.replace("_", " ").title()
        )

        known = ("knows", name, topic) in facts

        if known:
            print(f"[YES] {label}: Known")
        else:
            print(f"[NO]  {label}: Missing")

    # Run both reasoning methods
    forward_results = forward_chain(facts, rules)

    forward_answer = goal in forward_results

    backward_answer = backward_chain(
        goal,
        facts,
        rules
    )

    # Generate proof tree
    proved, proof = trace_goal(
        goal,
        facts,
        rules
    )

    # Display reasoning results
    print("\nREASONING RESULTS")
    print("-" * 60)

    print(
        "Forward Chaining:",
        "YES - Readiness derived"
        if forward_answer
        else "NO - Readiness not derived"
    )

    print(
        "Backward Chaining:",
        "YES - Goal proved"
        if backward_answer
        else "NO - Goal could not be proved"
    )

    # Display proof tree
    print("\nPROOF TREE")
    print("-" * 60)

    for line in proof:
        print(line)

    # Display final result
    print("\nFINAL RESULT")
    print("-" * 60)

    if proved and forward_answer and backward_answer:

        print(
            f"YES! {name} meets the defined "
            f"{area} readiness rules."
        )

    else:

        print(
            f"NO. {name} does not yet meet all "
            f"the defined {area} readiness rules."
        )

    print("=" * 60)


# ==========================================================
# 9. TESTING THE INFERENCE ENGINE
# ==========================================================

if __name__ == "__main__":

    from phase2.knowledge_base import RULES

    # ------------------------------------------------------
    # Rahul's known skills
    # ------------------------------------------------------

    student_facts = [

        # Java
        ("knows", "Rahul", "java_oops"),
        ("knows", "Rahul", "collections"),

        # DSA
        ("knows", "Rahul", "arrays"),
        ("knows", "Rahul", "strings"),
        ("knows", "Rahul", "linked_lists"),

        # SQL
        ("knows", "Rahul", "select_queries"),
        ("knows", "Rahul", "joins"),

        # Additional skills
        ("knows", "Rahul", "variables"),
        ("knows", "Rahul", "loops"),
        ("knows", "Rahul", "methods"),
        ("knows", "Rahul", "exception_handling"),

        ("knows", "Rahul", "stacks"),
        ("knows", "Rahul", "queues"),
        ("knows", "Rahul", "trees"),
        ("knows", "Rahul", "graphs"),

        ("knows", "Rahul", "subqueries"),
        ("knows", "Rahul", "group_by"),

        ("knows", "Rahul", "percentages"),
        ("knows", "Rahul", "profit_loss"),
        ("knows", "Rahul", "time_work"),

        ("knows", "Rahul", "logical_reasoning"),
        ("knows", "Rahul", "verbal_reasoning"),

        ("knows", "Rahul", "communication"),
        ("knows", "Rahul", "self_introduction"),

        ("knows", "Rahul", "projects"),
        ("knows", "Rahul", "technical_skills"),
        ("knows", "Rahul", "education_details"),
        ("knows", "Rahul", "problem_solving")
    ]

    # ------------------------------------------------------
    # Priya knows only Arrays
    # ------------------------------------------------------

    priya_facts = [
        ("knows", "Priya", "arrays")
    ]

    all_facts = student_facts + priya_facts

    # ------------------------------------------------------
    # Project heading
    # ------------------------------------------------------

    print("\n")
    print("*" * 60)
    print("       AI CAREER GUIDANCE AND PLACEMENT CHATBOT")
    print("                  PHASE 2")
    print("              REASONING REPORT")
    print("*" * 60)

    # ------------------------------------------------------
    # Query 1: Java readiness - YES
    # ------------------------------------------------------

    show_readable_result(
        "Rahul",
        "Java",
        ["java_oops", "collections"],
        all_facts,
        RULES
    )

    # ------------------------------------------------------
    # Query 2: DSA readiness - YES
    # ------------------------------------------------------

    show_readable_result(
        "Rahul",
        "DSA",
        ["arrays", "strings", "linked_lists"],
        all_facts,
        RULES
    )

    # ------------------------------------------------------
    # Query 3: DSA readiness - NO
    # ------------------------------------------------------

    show_readable_result(
        "Priya",
        "DSA",
        ["arrays", "strings", "linked_lists"],
        all_facts,
        RULES
    )

    # ------------------------------------------------------
    # Completion message
    # ------------------------------------------------------

    print("\n")
    print("*" * 60)
    print("       ALL THREE TESTS COMPLETED")
    print("*" * 60)
