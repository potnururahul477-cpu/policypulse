import re


# Keywords used for initial rule-based impact classification.
CATEGORY_KEYWORDS = {
    "eligibility": [
        "eligibility", "eligible", "attendance",
        "qualification", "minimum marks", "criteria",
        "scholarship", "admission"
    ],

    "financial": [
        "fee", "fees", "payment", "cost",
        "amount", "charges", "refund", "fine",
        "penalty", "salary"
    ],

    "deadline": [
        "deadline", "due date", "within",
        "days", "months", "years", "submission",
        "last date", "expiry"
    ],

    "responsibility": [
        "responsibility", "responsibilities",
        "duties", "must submit", "shall submit",
        "administrator", "faculty", "department"
    ],

    "procedure": [
        "procedure", "process", "application",
        "approval", "verification", "documentation",
        "submit", "registration"
    ],

    "compliance": [
        "compliance", "regulation", "mandatory",
        "prohibited", "permitted", "violation",
        "restriction", "policy"
    ]
}


CATEGORY_STAKEHOLDERS = {
    "eligibility": ["Students", "Admissions Office"],
    "financial": ["Students", "Finance Department"],
    "deadline": ["Applicants", "Students", "Administration"],
    "responsibility": ["Faculty", "Department Heads"],
    "procedure": ["Students", "Faculty", "Administration"],
    "compliance": ["Administration", "Department Heads"]
}


CATEGORY_ACTIONS = {
    "eligibility": [
        "Review the revised eligibility requirements.",
        "Identify potentially affected applicants or students.",
        "Communicate the revised criteria."
    ],

    "financial": [
        "Verify the revised financial requirement.",
        "Update relevant fee or payment information.",
        "Communicate the financial change to affected stakeholders."
    ],

    "deadline": [
        "Verify the revised deadline.",
        "Update calendars and submission schedules.",
        "Notify affected applicants or departments."
    ],

    "responsibility": [
        "Review the revised responsibilities.",
        "Confirm the responsible role or department.",
        "Update internal procedures if necessary."
    ],

    "procedure": [
        "Review the revised procedure.",
        "Update relevant operational documentation.",
        "Communicate the procedural changes."
    ],

    "compliance": [
        "Review the revised policy requirement.",
        "Verify compliance implications with the policy owner.",
        "Update internal guidance if approved."
    ],

    "general": [
        "Review the changed clause.",
        "Verify its practical implications.",
        "Obtain approval from the responsible policy owner."
    ]
}


def normalize_text(text):
    """Normalize text for keyword analysis."""

    text = (text or "").lower()

    text = re.sub(r"[^\w\s]", " ", text)

    return re.sub(r"\s+", " ", text).strip()


def classify_impact_category(old_text, new_text, heading=""):
    """
    Identify the most relevant impact category.

    Uses keyword matching as an initial classification method.
    """

    combined_text = normalize_text(
        f"{heading} {old_text} {new_text}"
    )

    category_scores = {}

    for category, keywords in CATEGORY_KEYWORDS.items():

        score = 0

        for keyword in keywords:

            keyword = normalize_text(keyword)

            if re.search(
                r"\b" + re.escape(keyword) + r"\b",
                combined_text
            ):
                score += 1

        category_scores[category] = score

    best_category = max(
        category_scores,
        key=category_scores.get
    )

    if category_scores[best_category] == 0:
        return "general"

    return best_category


def assess_severity(
    change_type,
    critical_changes,
    category
):
    """
    Estimate impact severity using transparent rules.

    Severity is a preliminary review priority,
    not a confirmed real-world impact.
    """

    critical_categories = {
        item["category"]
        for item in critical_changes
    }

    if "permission_or_restriction" in critical_categories:
        return "high"

    if "numeric_or_financial" in critical_categories:
        return "high"

    if category == "eligibility":
        return "high"

    if change_type == "deleted":
        return "high"

    if "responsibility_or_stakeholder" in critical_categories:
        return "medium"

    if category in {"deadline", "financial", "compliance"}:
        return "medium"

    if change_type == "added":
        return "medium"

    return "low"


def identify_stakeholders(category, critical_changes):
    """
    Suggest stakeholders using the category
    and explicitly detected role changes.
    """

    stakeholders = set(
        CATEGORY_STAKEHOLDERS.get(
            category,
            ["Policy Administrator"]
        )
    )

    for change in critical_changes:

        if change["category"] == "responsibility_or_stakeholder":

            stakeholders.update(
                value.title()
                for value in change.get("new_values", [])
            )

    return sorted(stakeholders)


def generate_recommendations(category, severity):
    """Generate initial rule-based recommendations."""

    recommendations = CATEGORY_ACTIONS.get(
        category,
        CATEGORY_ACTIONS["general"]
    )

    result = list(recommendations)

    if severity == "high":
        result.insert(
            0,
            "Prioritize human review of this policy change."
        )

    return result


def analyze_single_change(change):
    """
    Analyse one matched, added or deleted clause change.

    Returns an evidence-linked impact analysis.
    """

    change_type = change.get("change_type", "modified")

    old_clause = change.get("old_clause") or {}
    new_clause = change.get("new_clause") or {}

    old_text = old_clause.get("text", "")
    new_text = new_clause.get("text", "")

    heading = (
        new_clause.get("heading")
        or old_clause.get("heading")
        or "Unspecified clause"
    )

    critical_changes = change.get(
        "critical_changes",
        []
    )

    category = classify_impact_category(
        old_text,
        new_text,
        heading
    )

    severity = assess_severity(
        change_type,
        critical_changes,
        category
    )

    stakeholders = identify_stakeholders(
        category,
        critical_changes
    )

    recommendations = generate_recommendations(
        category,
        severity
    )

    # Keep original page references for traceability.
    old_page = old_clause.get("page_number")
    new_page = new_clause.get("page_number")

    return {
        "change_type": change_type,

        "heading": heading,

        "category": category,

        "severity": severity,

        "stakeholders": stakeholders,

        "old_text": old_text,

        "new_text": new_text,

        "evidence": {
            "old_page": old_page,
            "new_page": new_page,
            "old_clause_id": old_clause.get("clause_id"),
            "new_clause_id": new_clause.get("clause_id")
        },

        "critical_changes": critical_changes,

        "recommendations": recommendations,

        "review_status": "pending",

        "is_ai_generated": False
    }


def analyze_impacts(comparison_result):
    """
    Analyse all matched, added and deleted clauses.

    Input:
        Output of match_clauses()

    Output:
        List of impact analysis results.
    """

    impacts = []

    for matched_change in comparison_result.get(
        "matched", []
    ):

        if matched_change["change_type"] == "unchanged":
            continue

        impacts.append(
            analyze_single_change(matched_change)
        )

    for clause in comparison_result.get("added", []):

        impacts.append(
            analyze_single_change({
                "change_type": "added",
                "old_clause": None,
                "new_clause": clause
            })
        )

    for clause in comparison_result.get("deleted", []):

        impacts.append(
            analyze_single_change({
                "change_type": "deleted",
                "old_clause": clause,
                "new_clause": None
            })
        )

    return impacts