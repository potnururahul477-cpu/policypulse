import pytest

from modules.personal_impact_checker import (
    normalize_role,
    find_role_matches,
    check_personal_impact
)


@pytest.fixture
def sample_impacts():
    return [
        {
            "heading": "Attendance Requirements",
            "change_type": "modified",
            "category": "eligibility",
            "severity": "high",
            "old_text": "Students must maintain 75% attendance.",
            "new_text": "Students must maintain 80% attendance.",
            "stakeholders": ["Students", "Admissions Office"],
            "evidence": {
                "old_clause_id": "OLD001",
                "new_clause_id": "NEW001",
                "old_page": 1,
                "new_page": 1
            },
            "recommendations": ["Review attendance records."]
        },
        {
            "heading": "Examination Fees",
            "change_type": "modified",
            "category": "financial",
            "severity": "high",
            "old_text": "The examination fee is Rs. 500.",
            "new_text": "The examination fee is Rs. 750.",
            "stakeholders": ["Students", "Finance Department"],
            "evidence": {
                "old_clause_id": "OLD002",
                "new_clause_id": "NEW002",
                "old_page": 2,
                "new_page": 2
            },
            "recommendations": ["Review the revised fee."]
        },
        {
            "heading": "Faculty Responsibilities",
            "change_type": "modified",
            "category": "responsibility",
            "severity": "medium",
            "old_text": "Faculty submit reports monthly.",
            "new_text": "Faculty submit reports weekly.",
            "stakeholders": ["Faculty", "Department Head"],
            "evidence": {},
            "recommendations": ["Review reporting procedures."]
        }
    ]


def test_normalize_role():
    assert normalize_role("Student") == "student"
    assert normalize_role("HOD") == "department_head"
    assert normalize_role("Admin") == "administrator"
    assert normalize_role("Teachers") == "faculty"


def test_invalid_role():
    with pytest.raises(ValueError, match="Unsupported role"):
        normalize_role("Visitor")


def test_find_student_stakeholders():
    matches = find_role_matches(
        ["Students", "Finance Department"],
        "student"
    )

    assert matches == ["Students"]


def test_student_personal_impact(sample_impacts):
    result = check_personal_impact(
        sample_impacts,
        "student"
    )

    assert result["user_role"] == "student"
    assert result["relevant_count"] == 2
    assert result["total_impacts_reviewed"] == 3
    assert result["relevant_impacts"][0]["heading"] == (
        "Attendance Requirements"
    )
    assert result["relevant_impacts"][0]["impact_status"] == (
        "potentially_affected"
    )


def test_faculty_personal_impact(sample_impacts):
    result = check_personal_impact(
        sample_impacts,
        "faculty"
    )

    assert result["relevant_count"] == 1
    assert result["relevant_impacts"][0]["heading"] == (
        "Faculty Responsibilities"
    )


def test_department_head_personal_impact(sample_impacts):
    result = check_personal_impact(
        sample_impacts,
        "department_head"
    )

    assert result["relevant_count"] == 1
    assert result["relevant_impacts"][0]["heading"] == (
        "Faculty Responsibilities"
    )


def test_department_filter(sample_impacts):
    result = check_personal_impact(
        sample_impacts,
        "administrator",
        department="Finance Department"
    )

    assert result["relevant_count"] == 1
    assert result["relevant_impacts"][0]["heading"] == (
        "Examination Fees"
    )


def test_no_matching_impacts(sample_impacts):
    result = check_personal_impact(
        sample_impacts,
        "administrator"
    )

    assert result["relevant_count"] == 0
    assert "does not prove" in result["message"]


def test_empty_impacts():
    result = check_personal_impact([], "student")

    assert result["total_impacts_reviewed"] == 0
    assert result["relevant_count"] == 0


def test_missing_role():
    with pytest.raises(ValueError, match="required"):
        check_personal_impact([], "")


def test_evidence_is_preserved(sample_impacts):
    result = check_personal_impact(
        sample_impacts,
        "student"
    )

    evidence = result["relevant_impacts"][0]["evidence"]

    assert evidence["old_clause_id"] == "OLD001"
    assert evidence["new_clause_id"] == "NEW001"