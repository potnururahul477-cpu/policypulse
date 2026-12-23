import os

from modules.pdf_processor import extract_pdf
from modules.clause_extractor import extract_clauses
from modules.clause_matcher import match_clauses
from modules.semantic_matcher import load_semantic_model
from modules.impact_engine import analyze_impacts
from modules.ai_pipeline import (
    enrich_impacts_with_ai,
    get_ai_pipeline_summary
)

from modules.database import (
    DEFAULT_DATABASE_PATH,
    initialize_database,
    insert_document,
    insert_comparison,
    insert_clauses,
    insert_change,
    insert_impact,
    insert_recommendations,
    get_comparison_report
)


def _document_metadata(pdf_result):
    """Combine PDF metadata and extraction statistics."""

    return {
        "metadata": pdf_result.get("metadata", {}),
        "statistics": pdf_result.get("statistics", {}),
        "extraction_status": pdf_result.get("status")
    }


def _build_source_clause_map(clauses, database_ids):
    """Map each extractor-generated clause ID to its database ID."""

    result = {}

    for clause, database_id in zip(clauses, database_ids):
        source_id = clause.get("clause_id")

        if source_id:
            result[source_id] = database_id

    return result


def _change_key(change_type, old_clause, new_clause):
    """Create a stable key for matching impact results to changes."""

    return (
        change_type,
        old_clause.get("clause_id") if old_clause else None,
        new_clause.get("clause_id") if new_clause else None
    )


def _save_comparison_changes(
    comparison_id,
    comparison_result,
    old_clause_map,
    new_clause_map,
    database_path
):
    """
    Store matched, added and deleted changes.

    Returns a map from source clause IDs to database change IDs.
    """

    change_id_map = {}

    for matched in comparison_result.get("matched", []):
        old_clause = matched["old_clause"]
        new_clause = matched["new_clause"]
        change_type = matched["change_type"]

        key = _change_key(
            change_type,
            old_clause,
            new_clause
        )

        change_id = insert_change(
            comparison_id=comparison_id,
            change_type=change_type,
            old_clause_id=old_clause_map.get(
                old_clause.get("clause_id")
            ),
            new_clause_id=new_clause_map.get(
                new_clause.get("clause_id")
            ),
            similarity_score=matched.get("similarity_score"),
            confidence_level=matched.get("confidence_level"),
            critical_changes=matched.get("critical_changes", []),
            database_path=database_path
        )

        change_id_map[key] = change_id

    for clause in comparison_result.get("added", []):
        key = _change_key("added", None, clause)

        change_id = insert_change(
            comparison_id=comparison_id,
            change_type="added",
            new_clause_id=new_clause_map.get(
                clause.get("clause_id")
            ),
            database_path=database_path
        )

        change_id_map[key] = change_id

    for clause in comparison_result.get("deleted", []):
        key = _change_key("deleted", clause, None)

        change_id = insert_change(
            comparison_id=comparison_id,
            change_type="deleted",
            old_clause_id=old_clause_map.get(
                clause.get("clause_id")
            ),
            database_path=database_path
        )

        change_id_map[key] = change_id

    return change_id_map


def _save_impact_results(
    impacts,
    change_id_map,
    database_path
):
    """Save impact records and separately preserve recommendation origins."""

    saved_impact_ids = []

    for impact in impacts:
        evidence = impact.get("evidence", {})

        key = (
            impact.get("change_type"),
            evidence.get("old_clause_id"),
            evidence.get("new_clause_id")
        )

        change_id = change_id_map.get(key)

        if change_id is None:
            raise ValueError(
                "Could not connect an impact to its detected change: "
                f"{key}"
            )

        ai_analysis = impact.get("ai_analysis") or {}

        impact_id = insert_impact(
            change_id=change_id,
            category=impact.get("category", "general"),
            severity=impact.get("severity", "unknown"),
            stakeholders=impact.get("stakeholders", []),
            evidence=evidence,
            ai_analysis=ai_analysis,
            review_status=impact.get("review_status", "pending"),
            database_path=database_path
        )

        rule_recommendations = impact.get(
            "recommendations", []
        )

        if rule_recommendations:
            insert_recommendations(
                impact_id,
                rule_recommendations,
                source="rule_based",
                database_path=database_path
            )

        ai_recommendations = ai_analysis.get(
            "recommendations", []
        )

        if ai_recommendations:
            insert_recommendations(
                impact_id,
                ai_recommendations,
                source="ai_generated",
                database_path=database_path
            )

        saved_impact_ids.append(impact_id)

    return saved_impact_ids


def run_policy_comparison(
    original_pdf_path,
    revised_pdf_path,
    database_path=None,
    semantic_model=None,
    use_semantic_model=True,
    use_ai=True,
    ai_model=None
):
    """
    Run the complete PolicyPulse workflow.

    PDF extraction -> clause extraction -> matching ->
    impact analysis -> optional Gemini analysis -> SQLite.

    Returns a dictionary containing comparison ID, report,
    impacts, AI summary and extraction warnings.
    """

    if not os.path.isfile(original_pdf_path):
        raise FileNotFoundError(
            f"Original PDF not found: {original_pdf_path}"
        )

    if not os.path.isfile(revised_pdf_path):
        raise FileNotFoundError(
            f"Revised PDF not found: {revised_pdf_path}"
        )

    if os.path.abspath(original_pdf_path) == os.path.abspath(
        revised_pdf_path
    ):
        raise ValueError(
            "Original and revised PDFs must be different files."
        )

    database_path = database_path or DEFAULT_DATABASE_PATH
    initialize_database(database_path)

    # 1. Extract PDF content.
    original_result = extract_pdf(original_pdf_path)
    revised_result = extract_pdf(revised_pdf_path)

    if original_result.get("status") == "no_text_detected":
        raise ValueError(
            "No extractable text found in the original PDF. "
            "OCR support is required for scanned documents."
        )

    if revised_result.get("status") == "no_text_detected":
        raise ValueError(
            "No extractable text found in the revised PDF. "
            "OCR support is required for scanned documents."
        )

    # 2. Extract clauses.
    original_clauses = extract_clauses(
        original_result["pages"]
    )

    revised_clauses = extract_clauses(
        revised_result["pages"]
    )

    if not original_clauses:
        raise ValueError(
            "No clauses could be extracted from the original PDF."
        )

    if not revised_clauses:
        raise ValueError(
            "No clauses could be extracted from the revised PDF."
        )

    # 3. Load semantic model when requested.
    if use_semantic_model and semantic_model is None:
        semantic_model = load_semantic_model()

    comparison_result = match_clauses(
        original_clauses,
        revised_clauses,
        semantic_model=semantic_model
    )

    # 4. Run rule-based impact analysis.
    impacts = analyze_impacts(comparison_result)

    # 5. Generate Gemini explanations if enabled.
    if use_ai:
        enriched_impacts = enrich_impacts_with_ai(
            impacts,
            model=ai_model
        )
        ai_summary = get_ai_pipeline_summary(enriched_impacts)
    else:
        enriched_impacts = impacts
        ai_summary = {
            "total_impacts": len(impacts),
            "successful": 0,
            "failed": 0,
            "success_rate": 0.0
        }

    # 6. Prepare database records.
    old_document = original_result["document"]
    new_document = revised_result["document"]

    old_document_id = insert_document(
        filename=old_document["filename"],
        file_path=old_document["file_path"],
        file_hash=old_document["file_hash"],
        file_size=os.path.getsize(original_pdf_path),
        total_pages=old_document["total_pages"],
        document_type="original",
        metadata=_document_metadata(original_result),
        database_path=database_path
    )

    new_document_id = insert_document(
        filename=new_document["filename"],
        file_path=new_document["file_path"],
        file_hash=new_document["file_hash"],
        file_size=os.path.getsize(revised_pdf_path),
        total_pages=new_document["total_pages"],
        document_type="revised",
        metadata=_document_metadata(revised_result),
        database_path=database_path
    )

    comparison_id = insert_comparison(
        old_document_id,
        new_document_id,
        database_path=database_path
    )

    # 7. Store extracted clauses.
    old_database_ids = insert_clauses(
        old_document_id,
        original_clauses,
        database_path=database_path
    )

    new_database_ids = insert_clauses(
        new_document_id,
        revised_clauses,
        database_path=database_path
    )

    old_clause_map = _build_source_clause_map(
        original_clauses,
        old_database_ids
    )

    new_clause_map = _build_source_clause_map(
        revised_clauses,
        new_database_ids
    )

    # 8. Store all detected changes.
    change_id_map = _save_comparison_changes(
        comparison_id,
        comparison_result,
        old_clause_map,
        new_clause_map,
        database_path
    )

    # 9. Store impact analysis and recommendations.
    saved_impact_ids = _save_impact_results(
        enriched_impacts,
        change_id_map,
        database_path
    )

    # 10. Retrieve persisted comparison report.
    report = get_comparison_report(
        comparison_id,
        database_path=database_path
    )

    warnings = []

    if original_result.get("status") == "partial":
        warnings.append(
            "Original PDF has pages with no extractable text."
        )

    if revised_result.get("status") == "partial":
        warnings.append(
            "Revised PDF has pages with no extractable text."
        )

    return {
        "success": True,
        "comparison_id": comparison_id,
        "comparison_result": comparison_result,
        "impacts": enriched_impacts,
        "ai_summary": ai_summary,
        "saved_impact_ids": saved_impact_ids,
        "report": report,
        "warnings": warnings
    }