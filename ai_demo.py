from modules.ai_explainer import generate_ai_explanation

# Sample impact produced by the PolicyPulse impact analysis engine.
# Synthetic demonstration data only.
sample_impact = {
    "change_type": "modified",
    "heading": "Attendance Requirements",
    "category": "eligibility",
    "severity": "high",

    "old_text": "Students must maintain 75% attendance.",
    "new_text": "Students must maintain 80% attendance.",

    "stakeholders": [
        "Students",
        "Admissions Office"
    ],

    "recommendations": [
        "Review attendance records.",
        "Communicate the revised requirement."
    ],

    "evidence": {
        "old_clause_id": "OLD001",
        "new_clause_id": "NEW001",
        "old_page": 1,
        "new_page": 1
    }
}


def main():
    print("=" * 60)
    print("POLICYPULSE - LIVE GEMINI AI DEMO")
    print("=" * 60)

    try:
        print("\nSending policy impact to Gemini...")
        result = generate_ai_explanation(sample_impact)

        print("\nAI EXPLANATION")
        print("-" * 60)
        print(result["explanation"])

        print("\nPOSSIBLE CONSEQUENCES")
        for item in result["consequences"]:
            print("-", item)

        print("\nAI RECOMMENDATIONS")
        for item in result["recommendations"]:
            print("-", item)

        print("\nVERIFIED EVIDENCE REFERENCES")
        for item in result["evidence_refs"]:
            print("-", item)

        print("\nLIMITATIONS")
        for item in result["limitations"]:
            print("-", item)

        print("\nANALYSIS METADATA")
        print("Category:", result["category"])
        print("Rule-based severity:", result["severity"])
        print("AI generated:", result["is_ai_generated"])
        print("Human review required:", result["review_required"])

        print("\nGemini API test completed.")

    except Exception as error:
        print("\nGemini API test failed.")
        print("Error:", str(error))
        print(
            "\nCheck your API key, model name, internet connection "
            "and Google AI Studio API access."
        )


if __name__ == "__main__":
    main()