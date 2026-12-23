import pytest

from modules import policypulse_pipeline as pipeline


@pytest.fixture
def fake_pdf_results():
    def result(filename, text, file_hash):
        return {
            "success": True,
            "document": {
                "filename": filename,
                "file_path": filename,
                "file_hash": file_hash,
                "file_size_mb": 0.01,
                "total_pages": 1
            },
            "metadata": {"title": filename},
            "statistics": {
                "total_characters": len(text),
                "pages_with_text": 1,
                "empty_pages": [],
                "extraction_coverage": 100.0
            },
            "pages": [
                {
                    "page_number": 1,
                    "text": text,
                    "character_count": len(text),
                    "has_text": True
                }
            ],
            "status": "success"
        }

    return result


def test_full_pipeline_with_mocked_engines(
    tmp_path,
    monkeypatch,
    fake_pdf_results
):
    original_pdf = tmp_path / "original.pdf"
    revised_pdf = tmp_path / "revised.pdf"

    original_pdf.write_bytes(b"original test file")
    revised_pdf.write_bytes(b"revised test file")

    database_path = tmp_path / "integration.db"

    old_clause = {
        "clause_id": "C001",
        "heading": "Attendance Requirements",
        "text": "Students must maintain 75% attendance.",
        "page_number": 1
    }

    new_clause = {
        "clause_id": "C001",
        "heading": "Attendance Requirements",
        "text": "Students must maintain 80% attendance.",
        "page_number": 1
    }

    pdf_results = [
        fake_pdf_results(
            "original.pdf",
            old_clause["text"],
            "hash_old"
        ),
        fake_pdf_results(
            "revised.pdf",
            new_clause["text"],
            "hash_new"
        )
    ]

    monkeypatch.setattr(
        pipeline,
        "extract_pdf",
        lambda path: pdf_results.pop(0)
    )

    monkeypatch.setattr(
        pipeline,
        "extract_clauses",
        lambda pages: (
            [old_clause]
            if "75%" in pages[0]["text"]
            else [new_clause]
        )
    )

    monkeypatch.setattr(
        pipeline,
        "match_clauses",
        lambda old, new, semantic_model=None: {
            "matched": [{
                "old_clause": old[0],
                "new_clause": new[0],
                "similarity_score": 85.0,
                "confidence_level": "high",
                "change_type": "modified",
                "critical_changes": []
            }],
            "added": [],
            "deleted": []
        }
    )

    monkeypatch.setattr(
        pipeline,
        "analyze_impacts",
        lambda comparison: [{
            "change_type": "modified",
            "heading": "Attendance Requirements",
            "category": "eligibility",
            "severity": "high",
            "old_text": old_clause["text"],
            "new_text": new_clause["text"],
            "stakeholders": ["Students"],
            "evidence": {
                "old_clause_id": "C001",
                "new_clause_id": "C001",
                "old_page": 1,
                "new_page": 1
            },
            "recommendations": ["Review attendance records."],
            "review_status": "pending"
        }]
    )

    monkeypatch.setattr(
        pipeline,
        "enrich_impacts_with_ai",
        lambda impacts, model=None: [
            {
                **impacts[0],
                "ai_status": "success",
                "ai_analysis": {
                    "explanation": "Attendance increased.",
                    "consequences": ["Students may be affected."],
                    "recommendations": ["Communicate the change."],
                    "evidence_refs": ["C001", "Page 1"],
                    "limitations": ["Individual records unavailable."],
                    "is_ai_generated": True,
                    "review_required": True
                }
            }
        ]
    )

    monkeypatch.setattr(
        pipeline,
        "get_ai_pipeline_summary",
        lambda impacts: {
            "total_impacts": 1,
            "successful": 1,
            "failed": 0,
            "success_rate": 100.0
        }
    )

    result = pipeline.run_policy_comparison(
        str(original_pdf),
        str(revised_pdf),
        database_path=database_path,
        use_semantic_model=False,
        use_ai=True
    )

    assert result["success"] is True
    assert result["comparison_id"] > 0
    assert len(result["impacts"]) == 1
    assert result["ai_summary"]["successful"] == 1
    assert len(result["report"]["changes"]) == 1
    assert result["report"]["changes"][0]["severity"] == "high"


def test_same_pdf_is_rejected(tmp_path):
    pdf = tmp_path / "same.pdf"
    pdf.write_bytes(b"test")

    with pytest.raises(ValueError, match="must be different"):
        pipeline.run_policy_comparison(
            str(pdf),
            str(pdf),
            use_semantic_model=False
        )


def test_missing_original_pdf_is_rejected(tmp_path):
    revised = tmp_path / "revised.pdf"
    revised.write_bytes(b"test")

    with pytest.raises(FileNotFoundError):
        pipeline.run_policy_comparison(
            str(tmp_path / "missing.pdf"),
            str(revised),
            use_semantic_model=False
        )


def test_missing_revised_pdf_is_rejected(tmp_path):
    original = tmp_path / "original.pdf"
    original.write_bytes(b"test")

    with pytest.raises(FileNotFoundError):
        pipeline.run_policy_comparison(
            str(original),
            str(tmp_path / "missing.pdf"),
            use_semantic_model=False
        )