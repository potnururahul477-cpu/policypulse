import json
import pytest

from modules.ai_explainer import (
    build_explanation_prompt,
    generate_ai_explanation
)


class FakeResponse:
    def __init__(self, text):
        self.text = text


class FakeModels:
    def __init__(self, response):
        self.response = response
        self.received_model = None
        self.received_prompt = None

    def generate_content(self, model, contents, config):
        self.received_model = model
        self.received_prompt = contents
        return self.response


class FakeClient:
    def __init__(self, response):
        self.models = FakeModels(response)


@pytest.fixture
def sample_impact():
    return {
        "change_type": "modified",
        "heading": "Attendance Requirements",
        "category": "eligibility",
        "severity": "high",
        "old_text": "Students must maintain 75% attendance.",
        "new_text": "Students must maintain 80% attendance.",
        "stakeholders": ["Students", "Admissions Office"],
        "recommendations": ["Review attendance records."],
        "evidence": {
            "old_clause_id": "OLD001",
            "new_clause_id": "NEW001",
            "old_page": 1,
            "new_page": 2
        }
    }


def test_prompt_contains_policy_evidence(sample_impact):
    prompt = build_explanation_prompt(sample_impact)

    assert "75% attendance" in prompt
    assert "80% attendance" in prompt
    assert "OLD001" in prompt
    assert "NEW001" in prompt


def test_generate_ai_explanation(sample_impact):
    response_data = {
        "explanation": "Attendance requirement increased from 75% to 80%.",
        "consequences": ["Students may need to attend more classes."],
        "recommendations": ["Review attendance records."],
        "evidence_refs": ["OLD001", "NEW001", "Page 1", "Page 2"],
        "limitations": ["Individual student attendance is not available."]
    }

    fake_client = FakeClient(
        FakeResponse(json.dumps(response_data))
    )

    result = generate_ai_explanation(
        sample_impact,
        client=fake_client,
        model="test-model"
    )

    assert result["severity"] == "high"
    assert result["category"] == "eligibility"
    assert result["is_ai_generated"] is True
    assert result["review_required"] is True
    assert "OLD001" in result["evidence_refs"]
    assert "NEW001" in result["evidence_refs"]
    assert fake_client.models.received_model == "test-model"


def test_unverified_evidence_is_removed(sample_impact):
    response_data = {
        "explanation": "The requirement changed.",
        "consequences": ["Possible attendance impact."],
        "recommendations": ["Review the new policy."],
        "evidence_refs": ["OLD001", "FAKE999", "Page 99"],
        "limitations": ["Further review is needed."]
    }

    fake_client = FakeClient(
        FakeResponse(json.dumps(response_data))
    )

    result = generate_ai_explanation(
        sample_impact,
        client=fake_client
    )

    assert result["evidence_refs"] == ["OLD001"]


def test_invalid_json_raises_error(sample_impact):
    fake_client = FakeClient(
        FakeResponse("This is not JSON")
    )

    with pytest.raises(ValueError, match="invalid JSON"):
        generate_ai_explanation(
            sample_impact,
            client=fake_client
        )


def test_missing_response_field_raises_error(sample_impact):
    response_data = {
        "explanation": "The requirement changed."
    }

    fake_client = FakeClient(
        FakeResponse(json.dumps(response_data))
    )

    with pytest.raises(ValueError, match="missing field"):
        generate_ai_explanation(
            sample_impact,
            client=fake_client
        )


def test_empty_response_raises_error(sample_impact):
    fake_client = FakeClient(FakeResponse(""))

    with pytest.raises(ValueError, match="empty response"):
        generate_ai_explanation(
            sample_impact,
            client=fake_client
        )