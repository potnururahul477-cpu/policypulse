import re


SUPPORTED_ROLES = {
    "student",
    "faculty",
    "department_head",
    "administrator"
}


ROLE_STAKEHOLDER_TERMS = {
    "student": [
        "student",
        "students",
        "learner",
        "learners"
    ],
    "faculty": [
        "faculty",
        "teacher",
        "teachers",
        "lecturer",
        "lecturers",
        "teaching staff"
    ],
    "department_head": [
        "department head",
        "hod",
        "head of department"
    ],
    "administrator": [
        "administrator",
        "administrators",
        "administration",
        "management",
        "registrar",
        "administrative staff"
    ]
}


def normalize_role(role):
    """Normalize user role input."""

    if not role:
        raise ValueError("User role is required.")

    normalized = role.strip().lower().replace(" ", "_")

    aliases = {
        "students": "student",
        "teachers": "faculty",
        "lecturer": "faculty",
        "lecturers": "faculty",
        "hod": "department_head",
        "head_of_department": "department_head",
        "admin": "administrator"
    }

    normalized = aliases.get(normalized, normalized)

    if normalized not in SUPPORTED_ROLES:
        raise ValueError(
            f"Unsupported role: {role}. "
            f"Choose one of: {', '.join(sorted(SUPPORTED_ROLES))}"
        )

    return normalized


def contains_term(text, term):
    """Check for a whole-word or phrase match."""

    pattern = r"(?<!\w)" + re.escape(term.lower()) + r"(?!\w)"
    return re.search(pattern, text.lower()) is not None


def find_role_matches(stakeholders, user_role):
    """Find stakeholders matching the selected user role."""

    role_terms = ROLE_STAKEHOLDER_TERMS[user_role]
    matches = []

    for stakeholder in stakeholders:
        stakeholder_text = str(stakeholder).lower()

        if any(
            contains_term(stakeholder_text, term)
            for term in role_terms
        ):
            matches.append(stakeholder)

    return matches


def check_personal_impact(
    impacts,
    user_role,
    department=None
):
    """
    Identify policy impacts relevant to a selected user role.

    Matching is based on the stakeholder labels produced by
    the impact engine. It does not establish actual personal
    or legal impact.
    """

    normalized_role = normalize_role(user_role)
    relevant_impacts = []

    for impact in impacts:
        stakeholders = impact.get("stakeholders", [])

        if not isinstance(stakeholders, list):
            stakeholders = []

        matched_stakeholders = find_role_matches(
            stakeholders,
            normalized_role
        )

        department_match = None

        if department:
            for stakeholder in stakeholders:
                if contains_term(
                    str(stakeholder),
                    department.strip()
                ):
                    department_match = stakeholder
                    break

        if matched_stakeholders or department_match:
            relevant_impacts.append({
                "heading": impact.get(
                    "heading",
                    "Unspecified policy change"
                ),
                "change_type": impact.get("change_type"),
                "category": impact.get("category"),
                "severity": impact.get("severity"),
                "old_text": impact.get("old_text"),
                "new_text": impact.get("new_text"),
                "matched_stakeholders": matched_stakeholders,
                "department_match": department_match,
                "evidence": impact.get("evidence", {}),
                "recommendations": impact.get(
                    "recommendations", []
                ),
                "ai_analysis": impact.get("ai_analysis"),
                "review_status": impact.get(
                    "review_status",
                    "pending"
                ),
                "impact_status": "potentially_affected"
            })

    return {
        "user_role": normalized_role,
        "department": department,
        "total_impacts_reviewed": len(impacts),
        "relevant_count": len(relevant_impacts),
        "relevant_impacts": relevant_impacts,
        "message": (
            "Potentially relevant policy changes were found. "
            "Review the evidence and your individual circumstances."
            if relevant_impacts
            else
            "No matching stakeholder labels were found. "
            "This does not prove that you are unaffected."
        )
    }