import re

from rapidfuzz import fuzz
from modules.semantic_matcher import semantic_similarity


MATCH_THRESHOLD = 55
HIGH_CONFIDENCE_THRESHOLD = 80


# Important words that can reverse or restrict policy meaning.
NEGATION_WORDS = {
    "not", "never", "prohibited", "forbidden",
    "banned", "disallowed", "cannot", "mustn't",
    "shall not", "may not"
}

# Words indicating responsibility or affected roles.
ROLE_WORDS = {
    "student", "students", "faculty", "teacher",
    "administrator", "administrators", "department",
    "principal", "employee", "employees", "applicant",
    "applicants", "institution", "university"
}


def normalize_text(text):
    """Normalize text for comparison."""

    if not text:
        return ""

    text = text.lower()
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()

    return text


def calculate_text_similarity(text1, text2):
    """Calculate wording similarity."""

    text1 = normalize_text(text1)
    text2 = normalize_text(text2)

    if not text1 or not text2:
        return 0.0

    return round(
        float(fuzz.token_set_ratio(text1, text2)),
        2
    )


def calculate_heading_similarity(heading1, heading2):
    """Calculate heading similarity."""

    heading1 = normalize_text(heading1)
    heading2 = normalize_text(heading2)

    if not heading1 or not heading2:
        return 0.0

    return round(
        float(fuzz.ratio(heading1, heading2)),
        2
    )


def extract_numbers(text):
    """
    Extract numbers, percentages, currencies,
    and quantities with their units.
    """

    pattern = re.compile(
        r"₹\s*\d+(?:,\d{3})*(?:\.\d+)?"
        r"|"
        r"\$\s*\d+(?:,\d{3})*(?:\.\d+)?"
        r"|"
        r"\b\d+(?:\.\d+)?\s*%"
        r"|"
        r"\b\d+(?:,\d{3})*(?:\.\d+)?"
        r"(?:\s*(?:days?|weeks?|months?|years?|hours?|marks?))?\b",
        re.IGNORECASE
    )

    return [
        re.sub(r"\s+", "", value.lower())
        for value in pattern.findall(text or "")
    ]


def detect_critical_changes(old_text, new_text):
    """
    Identify potentially important changes in
    numbers, amounts, permissions and responsibilities.

    These are signals for review, not final legal conclusions.
    """

    old_normalized = normalize_text(old_text)
    new_normalized = normalize_text(new_text)

    changes = []

    old_numbers = extract_numbers(old_text)
    new_numbers = extract_numbers(new_text)

    if old_numbers != new_numbers:
        changes.append({
            "category": "numeric_or_financial",
            "old_values": old_numbers,
            "new_values": new_numbers,
            "description": "Numeric, percentage, amount or quantity changed."
        })

    old_negations = sorted(
        word for word in NEGATION_WORDS
        if re.search(
            r"\b" + re.escape(word) + r"\b",
            old_normalized
        )
    )

    new_negations = sorted(
        word for word in NEGATION_WORDS
        if re.search(
            r"\b" + re.escape(word) + r"\b",
            new_normalized
        )
    )

    if old_negations != new_negations:
        changes.append({
            "category": "permission_or_restriction",
            "old_values": old_negations,
            "new_values": new_negations,
            "description": "Permission or restriction wording changed."
        })

    old_roles = sorted(
        word for word in ROLE_WORDS
        if re.search(
            r"\b" + re.escape(word) + r"\b",
            old_normalized
        )
    )

    new_roles = sorted(
        word for word in ROLE_WORDS
        if re.search(
            r"\b" + re.escape(word) + r"\b",
            new_normalized
        )
    )

    if old_roles and new_roles and old_roles != new_roles:
        changes.append({
            "category": "responsibility_or_stakeholder",
            "old_values": old_roles,
            "new_values": new_roles,
            "description": "Potentially affected roles or responsibilities changed."
        })

    return changes


def calculate_hybrid_score(
    old_clause,
    new_clause,
    semantic_model=None
):
    """
    Calculate hybrid similarity.

    With semantic model:
        30% text + 40% semantic + 30% heading

    Without semantic model:
        60% text + 40% heading
    """

    old_heading = old_clause.get("heading", "")
    new_heading = new_clause.get("heading", "")

    old_text = old_clause.get("text", "")
    new_text = new_clause.get("text", "")

    text_score = calculate_text_similarity(
        old_text,
        new_text
    )

    heading_score = calculate_heading_similarity(
        old_heading,
        new_heading
    )

    if semantic_model is not None:

        semantic_score = semantic_similarity(
            old_text,
            new_text,
            model=semantic_model
        )

        hybrid_score = (
            0.30 * text_score
            + 0.40 * semantic_score
            + 0.30 * heading_score
        )

    else:

        hybrid_score = (
            0.60 * text_score
            + 0.40 * heading_score
        )

    return round(hybrid_score, 2)


def classify_change(old_clause, new_clause):
    """Classify a matched pair."""

    old_heading = normalize_text(
        old_clause.get("heading", "")
    )

    new_heading = normalize_text(
        new_clause.get("heading", "")
    )

    old_text = normalize_text(
        old_clause.get("text", "")
    )

    new_text = normalize_text(
        new_clause.get("text", "")
    )

    if (
        old_heading == new_heading
        and old_text == new_text
    ):
        return "unchanged"

    return "modified"


def match_clauses(
    old_clauses,
    new_clauses,
    semantic_model=None
):
    """
    Match old and new clauses.

    Each new clause can match only one old clause.

    Returns matched, added and deleted clauses.
    """

    matched = []
    added = []
    deleted = []

    used_new_indexes = set()

    for old_clause in old_clauses:

        best_match = None
        best_score = -1
        best_index = None

        for index, new_clause in enumerate(new_clauses):

            if index in used_new_indexes:
                continue

            score = calculate_hybrid_score(
                old_clause,
                new_clause,
                semantic_model=semantic_model
            )

            if score > best_score:
                best_score = score
                best_match = new_clause
                best_index = index

        if (
            best_match is not None
            and best_score >= MATCH_THRESHOLD
        ):

            used_new_indexes.add(best_index)

            change_type = classify_change(
                old_clause,
                best_match
            )

            critical_changes = detect_critical_changes(
                old_clause.get("text", ""),
                best_match.get("text", "")
            )

            matched.append({
                "old_clause": old_clause,
                "new_clause": best_match,
                "similarity_score": best_score,
                "confidence_level": (
                    "high"
                    if best_score >= HIGH_CONFIDENCE_THRESHOLD
                    else "review_required"
                ),
                "change_type": change_type,
                "critical_changes": critical_changes
            })

        else:
            deleted.append(old_clause)

    for index, new_clause in enumerate(new_clauses):

        if index not in used_new_indexes:
            added.append(new_clause)

    return {
        "matched": matched,
        "added": added,
        "deleted": deleted
    }