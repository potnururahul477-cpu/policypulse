import pytest

from modules.ai_pipeline import (
    enrich_single_impact,
    enrich_impacts_with_ai,
    get_ai_pipeline_summary
)


class FakeAIClient:
    def __init__(self, should_fail=False):
        self.should_fail = should_fail
        self.calls = 0

    def generate_result(self, impact):
        self.calls += 1

        if self.should_fail:
            raise RuntimeError("Simulated Gemini API failure")

        return {
            "explanation": "The policy requirement has changed.",
            "consequences": ["Students may be affected."],
            "recommendations": ["Review the revised policy."],
            "evidence_refs": ["OLD001", "NEW001"],
            "limitations": ["Individual records were not supplied."],
            "severity": impact.get("severity"),
            "category": impact.get("category"),
            "review_required": True,
            "is_ai_generated": True
        }


# Replace the real AI function with a controlled test function.
@pytest.fixture
def fake_ai(monkeypatch):
    import modules.ai_pipeline as pipeline

    def fake_generate(impact, client=None, model=None):
        if client is None:
            raise RuntimeError("No fake client supplied")

        return client.generate_result(impact)

    monkeypatch.setattr(
        pipeline,
        "generate_ai_explanation",
        fake_generate
    )


@pytest.fixture
def sample_impacts():
    return [
        {
            "heading": "Attendance Requirements",
            "category": "eligibility",
            "severity": "high",
            "recommendations": ["Review attendance records."]
        },
        {
            "heading": "Examination Fees",
            "category": "financial",
            "severity": "high",
            "recommendations": ["Review the revised fee."]
        }
    ]


def test_successful_single_impact(fake_ai, sample_impacts):
    client = FakeAIClient()

    result = enrich_single_impact(
        sample_impacts[0],
        client=client
    )

    assert result["ai_status"] == "success"
    assert result["ai_analysis"]["is_ai_generated"] is True
    assert result["severity"] == "high"
    assert result["recommendations"] == [
        "Review attendance records."
    ]


def test_batch_processing(fake_ai, sample_impacts):
    client = FakeAIClient()

    results = enrich_impacts_with_ai(
        sample_impacts,
        client=client
    )

    assert len(results) == 2
    assert all(item["ai_status"] == "success" for item in results)
    assert client.calls == 2


def test_api_failure_preserves_original_impact(
    fake_ai,
    sample_impacts
):
    client = FakeAIClient(should_fail=True)

    result = enrich_single_impact(
        sample_impacts[0],
        client=client
    )

    assert result["ai_status"] == "failed"
    assert result["ai_analysis"] is None
    assert result["severity"] == "high"
    assert "ai_error" in result


def test_batch_continues_after_failure(
    fake_ai,
    sample_impacts
):
    import modules.ai_pipeline as pipeline

    call_count = {"value": 0}

    def sometimes_fails(impact, client=None, model=None):
        call_count["value"] += 1

        if call_count["value"] == 1:
            raise RuntimeError("Temporary API failure")

        return {
            "explanation": "Second impact explained.",
            "consequences": [],
            "recommendations": [],
            "evidence_refs": [],
            "limitations": [],
            "severity": impact["severity"],
            "category": impact["category"],
            "review_required": True,
            "is_ai_generated": True
        }

    original = pipeline.generate_ai_explanation

    try:
        pipeline.generate_ai_explanation = sometimes_fails

        results = enrich_impacts_with_ai(sample_impacts)

        assert results[0]["ai_status"] == "failed"
        assert results[1]["ai_status"] == "success"

    finally:
        pipeline.generate_ai_explanation = original


def test_empty_batch(fake_ai):
    results = enrich_impacts_with_ai([])

    assert results == []


def test_pipeline_summary():
    impacts = [
        {"ai_status": "success"},
        {"ai_status": "success"},
        {"ai_status": "failed"}
    ]

    summary = get_ai_pipeline_summary(impacts)

    assert summary["total_impacts"] == 3
    assert summary["successful"] == 2
    assert summary["failed"] == 1
    assert summary["success_rate"] == 66.67


def test_empty_pipeline_summary():
    summary = get_ai_pipeline_summary([])

    assert summary["total_impacts"] == 0
    assert summary["successful"] == 0
    assert summary["failed"] == 0
    assert summary["success_rate"] == 0.0