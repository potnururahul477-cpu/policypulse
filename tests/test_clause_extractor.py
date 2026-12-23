import pytest

from modules.clause_extractor import extract_clauses


def test_numbered_clauses():
    pages = [
        {
            "page_number": 1,
            "text": """
            1. Attendance Requirements
            Students must maintain 75% attendance.

            2. Examination Fees
            The examination fee is Rs. 500.
            """
        }
    ]

    result = extract_clauses(pages)

    assert len(result) == 2
    assert result[0]["clause_number"] == "1"
    assert result[0]["heading"] == "Attendance Requirements"
    assert result[1]["heading"] == "Examination Fees"


def test_decimal_numbered_clauses():
    pages = [
        {
            "page_number": 1,
            "text": """
            1. Attendance
            Students must attend classes.

            1.1 Medical Exemptions
            Medical certificates are required.
            """
        }
    ]

    result = extract_clauses(pages)

    assert len(result) == 2
    assert result[1]["clause_number"] == "1.1"


def test_heading_based_clauses():
    pages = [
        {
            "page_number": 1,
            "text": """
            Eligibility Requirements
            Students must have 75% attendance.

            Examination Fees
            Students must pay Rs. 500.
            """
        }
    ]

    result = extract_clauses(pages)

    assert len(result) == 2
    assert result[0]["clause_type"] == "heading_based"
    assert result[0]["heading"] == "Eligibility Requirements"


def test_page_number_preservation():
    pages = [
        {
            "page_number": 1,
            "text": "Attendance Requirements\nStudents must attend."
        },
        {
            "page_number": 2,
            "text": "Examination Fees\nFee is Rs. 500."
        }
    ]

    result = extract_clauses(pages)

    assert result[0]["page_number"] == 1
    assert result[1]["page_number"] == 2


def test_paragraph_continuation():
    pages = [
        {
            "page_number": 1,
            "text": """
            Attendance Requirements
            Students must maintain 75%
            attendance to appear for exams.
            """
        }
    ]

    result = extract_clauses(pages)

    assert "attendance to appear for exams" in result[0]["text"]


def test_empty_input():
    assert extract_clauses([]) == []