import json
import sqlite3

from pathlib import Path
from contextlib import contextmanager


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATABASE_PATH = PROJECT_ROOT / "policypulse.db"


SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS documents (
    document_id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT NOT NULL,
    file_path TEXT,
    file_hash TEXT,
    file_size INTEGER,
    total_pages INTEGER,
    document_type TEXT NOT NULL
        CHECK(document_type IN ('original', 'revised')),
    metadata_json TEXT,
    uploaded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS comparisons (
    comparison_id INTEGER PRIMARY KEY AUTOINCREMENT,
    original_document_id INTEGER NOT NULL,
    revised_document_id INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'completed',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(original_document_id)
        REFERENCES documents(document_id),
    FOREIGN KEY(revised_document_id)
        REFERENCES documents(document_id),

    CHECK(original_document_id != revised_document_id)
);

CREATE TABLE IF NOT EXISTS clauses (
    clause_id INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id INTEGER NOT NULL,
    source_clause_id TEXT,
    heading TEXT,
    clause_text TEXT NOT NULL,
    page_number INTEGER,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(document_id)
        REFERENCES documents(document_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS changes (
    change_id INTEGER PRIMARY KEY AUTOINCREMENT,
    comparison_id INTEGER NOT NULL,
    old_clause_id INTEGER,
    new_clause_id INTEGER,
    change_type TEXT NOT NULL
        CHECK(change_type IN ('modified', 'added', 'deleted', 'unchanged')),
    similarity_score REAL,
    confidence_level TEXT,
    critical_changes_json TEXT,

    FOREIGN KEY(comparison_id)
        REFERENCES comparisons(comparison_id) ON DELETE CASCADE,
    FOREIGN KEY(old_clause_id)
        REFERENCES clauses(clause_id),
    FOREIGN KEY(new_clause_id)
        REFERENCES clauses(clause_id),

    CHECK(
        change_type != 'added'
        OR (old_clause_id IS NULL AND new_clause_id IS NOT NULL)
    ),
    CHECK(
        change_type != 'deleted'
        OR (old_clause_id IS NOT NULL AND new_clause_id IS NULL)
    ),
    CHECK(
        change_type != 'modified'
        OR (old_clause_id IS NOT NULL AND new_clause_id IS NOT NULL)
    )
);

CREATE TABLE IF NOT EXISTS impacts (
    impact_id INTEGER PRIMARY KEY AUTOINCREMENT,
    change_id INTEGER NOT NULL UNIQUE,
    category TEXT NOT NULL,
    severity TEXT NOT NULL,
    stakeholders_json TEXT NOT NULL DEFAULT '[]',
    evidence_json TEXT NOT NULL DEFAULT '{}',
    ai_explanation TEXT,
    ai_consequences_json TEXT,
    ai_limitations_json TEXT,
    review_status TEXT NOT NULL DEFAULT 'pending',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(change_id)
        REFERENCES changes(change_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS recommendations (
    recommendation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    impact_id INTEGER NOT NULL,
    recommendation_text TEXT NOT NULL,
    source TEXT NOT NULL
        CHECK(source IN ('rule_based', 'ai_generated')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(impact_id)
        REFERENCES impacts(impact_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS reviews (
    review_id INTEGER PRIMARY KEY AUTOINCREMENT,
    impact_id INTEGER NOT NULL,
    reviewer_name TEXT,
    decision TEXT NOT NULL
        CHECK(decision IN ('approved', 'rejected', 'needs_changes')),
    comments TEXT,
    reviewed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(impact_id)
        REFERENCES impacts(impact_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_documents_hash
ON documents(file_hash);

CREATE INDEX IF NOT EXISTS idx_clauses_document
ON clauses(document_id);

CREATE INDEX IF NOT EXISTS idx_changes_comparison
ON changes(comparison_id);

CREATE INDEX IF NOT EXISTS idx_impacts_severity
ON impacts(severity);

CREATE INDEX IF NOT EXISTS idx_reviews_impact
ON reviews(impact_id);
"""


@contextmanager
def get_connection(database_path=DEFAULT_DATABASE_PATH):
    """Open a SQLite connection with foreign-key support."""

    connection = sqlite3.connect(str(database_path))
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database(database_path=DEFAULT_DATABASE_PATH):
    """Create all PolicyPulse database tables and indexes."""

    with get_connection(database_path) as connection:
        connection.executescript(SCHEMA)

    return str(database_path)


def insert_document(
    filename,
    document_type,
    file_path=None,
    file_hash=None,
    file_size=None,
    total_pages=None,
    metadata=None,
    database_path=DEFAULT_DATABASE_PATH
):
    """Save an original or revised policy document."""

    if document_type not in ("original", "revised"):
        raise ValueError("document_type must be original or revised")

    with get_connection(database_path) as connection:
        cursor = connection.execute(
            """
            INSERT INTO documents (
                filename, file_path, file_hash, file_size,
                total_pages, document_type, metadata_json
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                filename,
                file_path,
                file_hash,
                file_size,
                total_pages,
                document_type,
                json.dumps(metadata or {})
            )
        )

        return cursor.lastrowid


def insert_comparison(
    original_document_id,
    revised_document_id,
    database_path=DEFAULT_DATABASE_PATH
):
    """Create a comparison between two stored documents."""

    with get_connection(database_path) as connection:
        cursor = connection.execute(
            """
            INSERT INTO comparisons (
                original_document_id,
                revised_document_id
            )
            VALUES (?, ?)
            """,
            (original_document_id, revised_document_id)
        )

        return cursor.lastrowid


def insert_clauses(
    document_id,
    clauses,
    database_path=DEFAULT_DATABASE_PATH
):
    """Save extracted clauses belonging to a document."""

    inserted_ids = []

    with get_connection(database_path) as connection:
        for clause in clauses:
            cursor = connection.execute(
                """
                INSERT INTO clauses (
                    document_id, source_clause_id,
                    heading, clause_text, page_number
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    document_id,
                    clause.get("clause_id"),
                    clause.get("heading"),
                    clause.get("text", ""),
                    clause.get("page_number")
                )
            )

            inserted_ids.append(cursor.lastrowid)

    return inserted_ids


def insert_change(
    comparison_id,
    change_type,
    old_clause_id=None,
    new_clause_id=None,
    similarity_score=None,
    confidence_level=None,
    critical_changes=None,
    database_path=DEFAULT_DATABASE_PATH
):
    """Save one detected policy change."""

    with get_connection(database_path) as connection:
        cursor = connection.execute(
            """
            INSERT INTO changes (
                comparison_id, old_clause_id, new_clause_id,
                change_type, similarity_score, confidence_level,
                critical_changes_json
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                comparison_id,
                old_clause_id,
                new_clause_id,
                change_type,
                similarity_score,
                confidence_level,
                json.dumps(critical_changes or [])
            )
        )

        return cursor.lastrowid


def insert_impact(
    change_id,
    category,
    severity,
    stakeholders=None,
    evidence=None,
    ai_analysis=None,
    review_status="pending",
    database_path=DEFAULT_DATABASE_PATH
):
    """Save impact analysis and optional Gemini explanation."""

    ai_analysis = ai_analysis or {}

    with get_connection(database_path) as connection:
        cursor = connection.execute(
            """
            INSERT INTO impacts (
                change_id, category, severity,
                stakeholders_json, evidence_json,
                ai_explanation, ai_consequences_json,
                ai_limitations_json, review_status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                change_id,
                category,
                severity,
                json.dumps(stakeholders or []),
                json.dumps(evidence or {}),
                ai_analysis.get("explanation"),
                json.dumps(ai_analysis.get("consequences", [])),
                json.dumps(ai_analysis.get("limitations", [])),
                review_status
            )
        )

        return cursor.lastrowid


def insert_recommendations(
    impact_id,
    recommendations,
    source="rule_based",
    database_path=DEFAULT_DATABASE_PATH
):
    """Save recommendations with their origin."""

    if source not in ("rule_based", "ai_generated"):
        raise ValueError("Invalid recommendation source")

    inserted_ids = []

    with get_connection(database_path) as connection:
        for recommendation in recommendations:
            cursor = connection.execute(
                """
                INSERT INTO recommendations (
                    impact_id, recommendation_text, source
                )
                VALUES (?, ?, ?)
                """,
                (impact_id, recommendation, source)
            )

            inserted_ids.append(cursor.lastrowid)

    return inserted_ids


def insert_review(
    impact_id,
    decision,
    reviewer_name=None,
    comments=None,
    database_path=DEFAULT_DATABASE_PATH
):
    """Record a human review decision."""

    with get_connection(database_path) as connection:
        cursor = connection.execute(
            """
            INSERT INTO reviews (
                impact_id, reviewer_name, decision, comments
            )
            VALUES (?, ?, ?, ?)
            """,
            (impact_id, reviewer_name, decision, comments)
        )

        connection.execute(
            """
            UPDATE impacts
            SET review_status = ?
            WHERE impact_id = ?
            """,
            (decision, impact_id)
        )

        return cursor.lastrowid


def get_comparison_report(
    comparison_id,
    database_path=DEFAULT_DATABASE_PATH
):
    """Retrieve changes, impacts, recommendations and reviews."""

    with get_connection(database_path) as connection:
        comparison = connection.execute(
            """
            SELECT *
            FROM comparisons
            WHERE comparison_id = ?
            """,
            (comparison_id,)
        ).fetchone()

        if comparison is None:
            return None

        rows = connection.execute(
            """
            SELECT
                ch.change_id,
                ch.change_type,
                ch.similarity_score,
                ch.confidence_level,
                old_clause.heading AS old_heading,
                old_clause.clause_text AS old_text,
                old_clause.page_number AS old_page,
                old_clause.source_clause_id AS old_source_clause_id,
                new_clause.heading AS new_heading,
                new_clause.clause_text AS new_text,
                new_clause.page_number AS new_page,
                new_clause.source_clause_id AS new_source_clause_id,
                im.impact_id,
                im.category,
                im.severity,
                im.stakeholders_json,
                im.evidence_json,
                im.ai_explanation,
                im.ai_consequences_json,
                im.ai_limitations_json,
                im.review_status
            FROM changes ch
            LEFT JOIN clauses old_clause
                ON ch.old_clause_id = old_clause.clause_id
            LEFT JOIN clauses new_clause
                ON ch.new_clause_id = new_clause.clause_id
            LEFT JOIN impacts im
                ON ch.change_id = im.change_id
            WHERE ch.comparison_id = ?
            ORDER BY ch.change_id
            """,
            (comparison_id,)
        ).fetchall()

        report = []

        for row in rows:
            item = dict(row)

            for field in (
                "stakeholders_json",
                "evidence_json",
                "ai_consequences_json",
                "ai_limitations_json"
            ):
                value = item.pop(field, None)

                if value is not None:
                    output_field = field.replace("_json", "")
                    item[output_field] = json.loads(value)

            recommendations = []
            reviews = []

            if item.get("impact_id") is not None:
                recommendations = connection.execute(
                    """
                    SELECT recommendation_text, source
                    FROM recommendations
                    WHERE impact_id = ?
                    ORDER BY recommendation_id
                    """,
                    (item["impact_id"],)
                ).fetchall()

                reviews = connection.execute(
                    """
                    SELECT reviewer_name, decision, comments, reviewed_at
                    FROM reviews
                    WHERE impact_id = ?
                    ORDER BY review_id
                    """,
                    (item["impact_id"],)
                ).fetchall()

            item["recommendations"] = [
                dict(value) for value in recommendations
            ]
            item["reviews"] = [
                dict(value) for value in reviews
            ]

            report.append(item)

        return {
            "comparison": dict(comparison),
            "changes": report
        }