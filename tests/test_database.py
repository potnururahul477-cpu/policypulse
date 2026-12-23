import sqlite3
import pytest

from modules.database import (
    initialize_database,
    insert_document,
    insert_comparison,
    insert_clauses,
    insert_change,
    insert_impact,
    insert_recommendations,
    insert_review,
    get_comparison_report
)


@pytest.fixture
def db_path(tmp_path):
    path = tmp_path / "test_policypulse.db"
    initialize_database(path)
    return path


@pytest.fixture
def saved_comparison(db_path):
    original_id = insert_document(
        filename="original.pdf",
        document_type="original",
        file_hash="original_hash",
        total_pages=2,
        database_path=db_path
    )

    revised_id = insert_document(
        filename="revised.pdf",
        document_type="revised",
        file_hash="revised_hash",
        total_pages=2,
        database_path=db_path
    )

    comparison_id = insert_comparison(
        original_id,
        revised_id,
        database_path=db_path
    )

    old_clause_ids = insert_clauses(
        original_id,
        [{
            "clause_id": "OLD001",
            "heading": "Attendance Requirements",
            "text": "Students must maintain 75% attendance.",
            "page_number": 1
        }],
        database_path=db_path
    )

    new_clause_ids = insert_clauses(
        revised_id,
        [{
            "clause_id": "NEW001",
            "heading": "Attendance Requirements",
            "text": "Students must maintain 80% attendance.",
            "page_number": 1
        }],
        database_path=db_path
    )

    return {
        "comparison_id": comparison_id,
        "old_clause_id": old_clause_ids[0],
        "new_clause_id": new_clause_ids[0],
        "database_path": db_path
    }


def test_database_initialization(db_path):
    with sqlite3.connect(db_path) as connection:
        tables = connection.execute(
            """
            SELECT name FROM sqlite_master
            WHERE type = 'table'
            """
        ).fetchall()

    table_names = {row[0] for row in tables}

    expected = {
        "documents",
        "comparisons",
        "clauses",
        "changes",
        "impacts",
        "recommendations",
        "reviews"
    }

    assert expected.issubset(table_names)


def test_database_initialization_is_repeatable(db_path):
    initialize_database(db_path)
    initialize_database(db_path)


def test_insert_document(db_path):
    document_id = insert_document(
        "policy.pdf",
        "original",
        database_path=db_path
    )

    assert document_id > 0


def test_invalid_document_type(db_path):
    with pytest.raises(ValueError):
        insert_document(
            "policy.pdf",
            "invalid",
            database_path=db_path
        )


def test_insert_comparison(saved_comparison):
    assert saved_comparison["comparison_id"] > 0


def test_insert_clauses(saved_comparison):
    assert saved_comparison["old_clause_id"] > 0
    assert saved_comparison["new_clause_id"] > 0


def test_insert_modified_change(saved_comparison):
    change_id = insert_change(
        comparison_id=saved_comparison["comparison_id"],
        change_type="modified",
        old_clause_id=saved_comparison["old_clause_id"],
        new_clause_id=saved_comparison["new_clause_id"],
        similarity_score=85.5,
        confidence_level="high",
        critical_changes=[],
        database_path=saved_comparison["database_path"]
    )

    assert change_id > 0


def test_added_change_allows_missing_old_clause(db_path):
    original_id = insert_document(
        "old.pdf", "original", database_path=db_path
    )
    revised_id = insert_document(
        "new.pdf", "revised", database_path=db_path
    )
    comparison_id = insert_comparison(
        original_id, revised_id, database_path=db_path
    )

    new_clause_id = insert_clauses(
        revised_id,
        [{"clause_id": "NEW001", "text": "New rule"}],
        database_path=db_path
    )[0]

    change_id = insert_change(
        comparison_id,
        "added",
        new_clause_id=new_clause_id,
        database_path=db_path
    )

    assert change_id > 0


def test_deleted_change_allows_missing_new_clause(db_path):
    original_id = insert_document(
        "old.pdf", "original", database_path=db_path
    )
    revised_id = insert_document(
        "new.pdf", "revised", database_path=db_path
    )
    comparison_id = insert_comparison(
        original_id, revised_id, database_path=db_path
    )

    old_clause_id = insert_clauses(
        original_id,
        [{"clause_id": "OLD001", "text": "Removed rule"}],
        database_path=db_path
    )[0]

    change_id = insert_change(
        comparison_id,
        "deleted",
        old_clause_id=old_clause_id,
        database_path=db_path
    )

    assert change_id > 0


def test_insert_impact_and_recommendations(saved_comparison):
    path = saved_comparison["database_path"]

    change_id = insert_change(
        saved_comparison["comparison_id"],
        "modified",
        old_clause_id=saved_comparison["old_clause_id"],
        new_clause_id=saved_comparison["new_clause_id"],
        database_path=path
    )

    impact_id = insert_impact(
        change_id,
        "eligibility",
        "high",
        stakeholders=["Students"],
        evidence={"old_page": 1, "new_page": 1},
        ai_analysis={
            "explanation": "Attendance increased.",
            "consequences": ["Students may be affected."],
            "limitations": ["Individual records are unavailable."]
        },
        database_path=path
    )

    ids = insert_recommendations(
        impact_id,
        ["Review attendance records."],
        source="rule_based",
        database_path=path
    )

    assert impact_id > 0
    assert len(ids) == 1


def test_invalid_recommendation_source(saved_comparison):
    path = saved_comparison["database_path"]

    change_id = insert_change(
        saved_comparison["comparison_id"],
        "modified",
        old_clause_id=saved_comparison["old_clause_id"],
        new_clause_id=saved_comparison["new_clause_id"],
        database_path=path
    )

    impact_id = insert_impact(
        change_id,
        "eligibility",
        "high",
        database_path=path
    )

    with pytest.raises(ValueError):
        insert_recommendations(
            impact_id,
            ["Review policy."],
            source="unknown",
            database_path=path
        )


def test_human_review(saved_comparison):
    path = saved_comparison["database_path"]

    change_id = insert_change(
        saved_comparison["comparison_id"],
        "modified",
        old_clause_id=saved_comparison["old_clause_id"],
        new_clause_id=saved_comparison["new_clause_id"],
        database_path=path
    )

    impact_id = insert_impact(
        change_id,
        "eligibility",
        "high",
        database_path=path
    )

    review_id = insert_review(
        impact_id,
        "approved",
        reviewer_name="Demo Reviewer",
        comments="Evidence checked.",
        database_path=path
    )

    assert review_id > 0


def test_invalid_review_decision(saved_comparison):
    path = saved_comparison["database_path"]

    change_id = insert_change(
        saved_comparison["comparison_id"],
        "modified",
        old_clause_id=saved_comparison["old_clause_id"],
        new_clause_id=saved_comparison["new_clause_id"],
        database_path=path
    )

    impact_id = insert_impact(
        change_id,
        "eligibility",
        "high",
        database_path=path
    )

    with pytest.raises(sqlite3.IntegrityError):
        insert_review(
            impact_id,
            "invalid_decision",
            database_path=path
        )


def test_comparison_report(saved_comparison):
    path = saved_comparison["database_path"]

    change_id = insert_change(
        saved_comparison["comparison_id"],
        "modified",
        old_clause_id=saved_comparison["old_clause_id"],
        new_clause_id=saved_comparison["new_clause_id"],
        similarity_score=85,
        confidence_level="high",
        database_path=path
    )

    impact_id = insert_impact(
        change_id,
        "eligibility",
        "high",
        stakeholders=["Students"],
        evidence={"old_page": 1, "new_page": 1},
        database_path=path
    )

    insert_recommendations(
        impact_id,
        ["Review attendance."],
        database_path=path
    )

    report = get_comparison_report(
        saved_comparison["comparison_id"],
        database_path=path
    )

    assert report is not None
    assert len(report["changes"]) == 1
    assert report["changes"][0]["old_text"] == (
        "Students must maintain 75% attendance."
    )
    assert report["changes"][0]["new_text"] == (
        "Students must maintain 80% attendance."
    )
    assert report["changes"][0]["category"] == "eligibility"
    assert len(report["changes"][0]["recommendations"]) == 1


def test_missing_comparison_returns_none(db_path):
    assert get_comparison_report(999, database_path=db_path) is None