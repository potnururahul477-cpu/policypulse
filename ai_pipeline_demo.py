from modules.impact_engine import analyze_impacts
from modules.ai_pipeline import (
    enrich_impacts_with_ai,
    get_ai_pipeline_summary
)

# Synthetic policy comparison data.
# These are demonstration policies, not actual university rules.

comparison_result = {
    "matched": [
        {
            "change_type": "modified",
            "old_clause": {
                "clause_id": "OLD001",
                "heading": "Attendance Requirements",
                "text": "Students must maintain 75% attendance.",
                "page_number": 1
            },
            "new_clause": {
                "clause_id": "NEW001",
                "heading": "Attendance Requirements",
                "text": "Students must maintain 80% attendance.",
                "page_number": 1
            },
            "similarity_score": 85.0,
            "confidence_level": "high",
            "critical_changes": []
        },
        {
            "change_type": "modified",
            "old_clause": {
                "clause_id": "OLD002",
                "heading": "Examination Fees",
                "text": "The examination fee is Rs. 500.",
                "page_number": 2
            },
            "new_clause": {
                "clause_id": "NEW002",
                "heading": "Examination Fees",
                "text": "The examination fee is Rs. 750.",
                "page_number": 2
            },
            "similarity_score": 80.0,
            "confidence_level": "high",
            "critical_changes": []
        }
    ],
    "added": [
        {
            "clause_id": "NEW003",
            "heading": "Scholarship Eligibility",
            "text": "Students must have 75% marks.",
            "page_number": 3
        }
    ],
    "deleted": []
}


def main():
    print("=" * 60)
    print("POLICYPULSE - BATCH AI IMPACT ANALYSIS")
    print("=" * 60)

    print("\nStep 1: Running rule-based impact analysis...")
    impacts = analyze_impacts(comparison_result)

    print("Detected impacts:", len(impacts))

    print("\nStep 2: Generating Gemini explanations...")
    enriched = enrich_impacts_with_ai(impacts)

    print("\nStep 3: Pipeline summary")
    summary = get_ai_pipeline_summary(enriched)

    for key, value in summary.items():
        print(f"{key}: {value}")

    print("\nStep 4: Individual impact results")

    for index, item in enumerate(enriched, start=1):
        print("\n" + "-" * 60)
        print(f"IMPACT {index}: {item.get('heading')}")
        print("Category:", item.get("category"))
        print("Severity:", item.get("severity"))
        print("AI status:", item.get("ai_status"))

        ai = item.get("ai_analysis")

        if ai:
            print("\nExplanation:")
            print(ai["explanation"])

            print("\nPossible consequences:")
            for consequence in ai["consequences"]:
                print("-", consequence)

            print("\nAI recommendations:")
            for recommendation in ai["recommendations"]:
                print("-", recommendation)

            print("\nEvidence references:")
            for reference in ai["evidence_refs"]:
                print("-", reference)

        else:
            print("AI explanation unavailable:", item.get("ai_error"))

    print("\nBatch analysis completed.")


if __name__ == "__main__":
    main()