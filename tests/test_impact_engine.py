from modules.impact_engine import (
    classify_impact_category,
    assess_severity,
    analyze_single_change,
    analyze_impacts
)


def test_eligibility_category():

    category = classify_impact_category(
        "Students need 75% attendance",
        "Students need 80% attendance",
        "Attendance Requirements"
    )

    assert category == "eligibility"


def test_financial_category():

    category = classify_impact_category(
        "Fee is Rs. 500",
        "Fee is Rs. 750",
        "Examination Fees"
    )

    assert category == "financial"


def test_deadline_category():

    category = classify_impact_category(
        "Submit within 30 days",
        "Submit within 15 days",
        "Submission Deadline"
    )

    assert category == "deadline"


def test_high_severity():

    severity = assess_severity(
        "modified",
        [
            {
                "category": "numeric_or_financial"
            }
        ],
        "financial"
    )

    assert severity == "high"


def test_single_change_analysis():

    change = {
        "change_type": "modified",

        "old_clause": {
            "clause_id": "C001",
            "heading": "Attendance",
            "text": "Students must maintain 75% attendance",
            "page_number": 1
        },

        "new_clause": {
            "clause_id": "C001",
            "heading": "Attendance",
            "text": "Students must maintain 80% attendance",
            "page_number": 2
        },

        "critical_changes": [
            {
                "category": "numeric_or_financial",
                "old_values": ["75%"],
                "new_values": ["80%"],
                "description": "Percentage changed."
            }
        ]
    }

    result = analyze_single_change(change)

    assert result["category"] == "eligibility"
    assert result["severity"] == "high"
    assert result["review_status"] == "pending"
    assert result["evidence"]["old_page"] == 1
    assert result["evidence"]["new_page"] == 2


def test_unchanged_clauses_are_not_analysed():

    comparison = {
        "matched": [
            {
                "change_type": "unchanged",
                "old_clause": {},
                "new_clause": {}
            }
        ],
        "added": [],
        "deleted": []
    }

    result = analyze_impacts(comparison)

    assert len(result) == 0


def test_added_clause_analysis():

    comparison = {
        "matched": [],
        "added": [
            {
                "clause_id": "C003",
                "heading": "Scholarship Eligibility",
                "text": "Students must have 75% marks.",
                "page_number": 3
            }
        ],
        "deleted": []
    }

    result = analyze_impacts(comparison)

    assert len(result) == 1
    assert result[0]["change_type"] == "added"
    assert result[0]["category"] == "eligibility"


def test_deleted_clause_analysis():

    comparison = {
        "matched": [],
        "added": [],
        "deleted": [
            {
                "clause_id": "C004",
                "heading": "Old Fee Rule",
                "text": "Students must pay Rs. 500.",
                "page_number": 4
            }
        ]
    }

    result = analyze_impacts(comparison)

    assert len(result) == 1
    assert result[0]["change_type"] == "deleted"
    assert result[0]["evidence"]["old_page"] == 4