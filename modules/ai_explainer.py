import json
import os

from dotenv import load_dotenv
from google import genai

load_dotenv()

DEFAULT_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-2.5-flash"
)


def create_gemini_client():
    """Create a Gemini client using local or Streamlit Cloud secrets."""

    # First, check the local environment (.env)
    api_key = os.getenv("GEMINI_API_KEY")

    # If not found, check Streamlit Cloud Secrets
    if not api_key:
        try:
            import streamlit as st
            api_key = st.secrets.get("GEMINI_API_KEY")
        except Exception:
            api_key = None

    # Validate the API key
    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is missing. Configure it in .env "
            "or Streamlit Cloud Secrets."
        )

    return genai.Client(api_key=api_key)


def build_explanation_prompt(impact):
    """Build an evidence-grounded prompt from one detected policy impact."""

    evidence = impact.get("evidence", {})

    return f"""
You are PolicyPulse, a policy change impact analysis assistant.

Explain the policy change using ONLY the information supplied below.

DETECTED POLICY CHANGE:
Change type: {impact.get("change_type")}
Heading: {impact.get("heading")}
Category: {impact.get("category")}
Rule-based severity: {impact.get("severity")}

OLD POLICY TEXT:
{impact.get("old_text")}

NEW POLICY TEXT:
{impact.get("new_text")}

POTENTIALLY AFFECTED STAKEHOLDERS:
{json.dumps(impact.get("stakeholders", []))}

EXISTING RULE-BASED RECOMMENDATIONS:
{json.dumps(impact.get("recommendations", []))}

EVIDENCE REFERENCES:
{json.dumps(evidence)}

Return a valid JSON object with exactly these fields:

{{
  "explanation": "Clear explanation of what changed.",
  "consequences": [
    "Possible consequence 1",
    "Possible consequence 2"
  ],
  "recommendations": [
    "Practical recommendation 1",
    "Practical recommendation 2"
  ],
  "evidence_refs": [
    "Only clause IDs or page references present in the supplied evidence"
  ],
  "limitations": [
    "Any uncertainty or missing information"
  ]
}}

IMPORTANT RULES:
1. Do not invent policy clauses, facts, dates, or page numbers.
2. Do not claim that a possible consequence is confirmed.
3. Do not make legal conclusions.
4. Do not change the supplied severity.
5. If information is insufficient, explicitly state that.
6. Use clear and professional language.
7. Return JSON only, without Markdown fences.
"""


def generate_ai_explanation(impact, client=None, model=None):
    """
    Generate an evidence-grounded explanation for one policy impact.

    The supplied impact analysis remains the source of truth.
    Gemini adds explanations and possible actions.
    """

    if client is None:
        client = create_gemini_client()

    selected_model = model or DEFAULT_MODEL
    prompt = build_explanation_prompt(impact)

    response = client.models.generate_content(
        model=selected_model,
        contents=prompt,
        config={
            "response_mime_type": "application/json"
        }
    )

    if not response or not response.text:
        raise ValueError("Gemini returned an empty response.")

    try:
        result = json.loads(response.text)
    except json.JSONDecodeError as error:
        raise ValueError(
            "Gemini returned invalid JSON."
        ) from error

    required_fields = [
        "explanation",
        "consequences",
        "recommendations",
        "evidence_refs",
        "limitations"
    ]

    if not isinstance(result, dict):
        raise ValueError("Gemini response must be a JSON object.")

    for field in required_fields:
        if field not in result:
            raise ValueError(
                f"Gemini response is missing field: {field}"
            )

    for field in [
        "explanation",
        "consequences",
        "recommendations",
        "evidence_refs",
        "limitations"
    ]:
        expected_type = str if field == "explanation" else list

        if not isinstance(result[field], expected_type):
            raise ValueError(
                f"Gemini returned an invalid type for: {field}"
            )

    # Only retain evidence references that actually exist in our input.
    allowed_refs = set()

    for key in ["old_clause_id", "new_clause_id"]:
        value = impact.get("evidence", {}).get(key)
        if value is not None:
            allowed_refs.add(str(value))

    for key in ["old_page", "new_page"]:
        value = impact.get("evidence", {}).get(key)
        if value is not None:
            allowed_refs.add(f"Page {value}")

    verified_refs = [
        str(reference)
        for reference in result["evidence_refs"]
        if str(reference) in allowed_refs
    ]

    return {
        "explanation": result["explanation"],
        "consequences": result["consequences"],
        "recommendations": result["recommendations"],
        "evidence_refs": verified_refs,
        "limitations": result["limitations"],
        "severity": impact.get("severity"),
        "category": impact.get("category"),
        "review_required": True,
        "is_ai_generated": True
    }
