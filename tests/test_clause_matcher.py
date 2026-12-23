from modules.clause_matcher import detect_critical_changes

def test_percentage_change():

    changes = detect_critical_changes(
        "Students must maintain 75% attendance",
        "Students must maintain 80% attendance"
    )

    assert len(changes) > 0
    assert changes[0]["category"] == "numeric_or_financial"


def test_currency_change():

    changes = detect_critical_changes(
        "The examination fee is Rs. 500",
        "The examination fee is Rs. 750"
    )

    assert len(changes) > 0
    assert changes[0]["category"] == "numeric_or_financial"


def test_deadline_change():

    changes = detect_critical_changes(
        "Applications must be submitted within 30 days",
        "Applications must be submitted within 15 days"
    )

    assert len(changes) > 0


def test_permission_change():

    changes = detect_critical_changes(
        "Students are permitted to apply",
        "Students are prohibited from applying"
    )

    categories = [change["category"] for change in changes]

    assert "permission_or_restriction" in categories


def test_responsibility_change():

    changes = detect_critical_changes(
        "Students must submit the application",
        "Administrators must submit the application"
    )

    categories = [change["category"] for change in changes]

    assert "responsibility_or_stakeholder" in categories


def test_no_critical_change():

    changes = detect_critical_changes(
        "Students must maintain 75% attendance",
        "Students must maintain 75% attendance"
    )

    assert changes == []
    
from modules.clause_matcher import (
    normalize_text,
    calculate_text_similarity,
    calculate_heading_similarity,
    calculate_hybrid_score,
    match_clauses
)


def test_normalize_text():

    result = normalize_text(
        "Students MUST maintain 75% Attendance!"
    )

    assert result == "students must maintain 75 attendance"


def test_identical_text_similarity():

    score = calculate_text_similarity(
        "Students must maintain attendance",
        "Students must maintain attendance"
    )

    assert score == 100.0


def test_heading_similarity():

    score = calculate_heading_similarity(
        "Attendance Requirements",
        "Attendance Requirements"
    )

    assert score == 100.0


def test_hybrid_score():

    old = {
        "heading": "Attendance",
        "text": "Students must maintain 75% attendance"
    }

    new = {
        "heading": "Attendance",
        "text": "Students must maintain 75% attendance"
    }

    score = calculate_hybrid_score(old, new)

    assert score == 100.0


def test_modified_clause():

    old_clauses = [
        {
            "clause_id": "C001",
            "heading": "Attendance",
            "text": "Students must maintain 75% attendance"
        }
    ]

    new_clauses = [
        {
            "clause_id": "C001",
            "heading": "Attendance",
            "text": "Students must maintain 80% attendance"
        }
    ]

    result = match_clauses(
        old_clauses,
        new_clauses
    )

    assert len(result["matched"]) == 1

    assert (
        result["matched"][0]["change_type"]
        == "modified"
    )


def test_added_clause():

    old_clauses = []

    new_clauses = [
        {
            "clause_id": "C001",
            "heading": "Scholarship",
            "text": "Students must have 75% marks"
        }
    ]

    result = match_clauses(
        old_clauses,
        new_clauses
    )

    assert len(result["added"]) == 1


def test_deleted_clause():

    old_clauses = [
        {
            "clause_id": "C001",
            "heading": "Attendance",
            "text": "Students must maintain 75% attendance"
        }
    ]

    new_clauses = []

    result = match_clauses(
        old_clauses,
        new_clauses
    )

    assert len(result["deleted"]) == 1


def test_unchanged_clause():

    old_clauses = [
        {
            "clause_id": "C001",
            "heading": "Attendance",
            "text": "Students must maintain 75% attendance"
        }
    ]

    new_clauses = [
        {
            "clause_id": "C001",
            "heading": "Attendance",
            "text": "Students must maintain 75% attendance"
        }
    ]

    result = match_clauses(
        old_clauses,
        new_clauses
    )

    assert result["matched"][0]["change_type"] == "unchanged"