from copy import deepcopy

from modules.ai_explainer import generate_ai_explanation


def enrich_single_impact(impact, client=None, model=None):
    """
    Add Gemini's explanation to one rule-based impact.

    Original impact fields are preserved.
    AI output is stored separately under ai_analysis.
    """

    enriched = deepcopy(impact)

    try:
        ai_result = generate_ai_explanation(
            impact,
            client=client,
            model=model
        )

        enriched["ai_analysis"] = ai_result
        enriched["ai_status"] = "success"

    except Exception as error:
        # Keep the original impact even if Gemini fails.
        enriched["ai_analysis"] = None
        enriched["ai_status"] = "failed"
        enriched["ai_error"] = str(error)

    return enriched


def enrich_impacts_with_ai(impacts, client=None, model=None):
    """
    Process all detected impacts sequentially.

    Returns:
        A list of enriched impacts, preserving original order.
    """

    results = []

    for index, impact in enumerate(impacts, start=1):
        print(
            f"Generating AI explanation "
            f"for impact {index}/{len(impacts)}..."
        )

        enriched = enrich_single_impact(
            impact,
            client=client,
            model=model
        )

        results.append(enriched)

    return results


def get_ai_pipeline_summary(enriched_impacts):
    """Summarize successful and failed AI explanations."""

    successful = sum(
        item.get("ai_status") == "success"
        for item in enriched_impacts
    )

    failed = sum(
        item.get("ai_status") == "failed"
        for item in enriched_impacts
    )

    return {
        "total_impacts": len(enriched_impacts),
        "successful": successful,
        "failed": failed,
        "success_rate": (
            round(successful / len(enriched_impacts) * 100, 2)
            if enriched_impacts else 0.0
        )
    }