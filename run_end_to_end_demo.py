import json

from modules.policypulse_pipeline import run_policy_comparison
from modules.personal_impact_checker import check_personal_impact


ORIGINAL_PDF = "demo_policies/original_policy.pdf"
REVISED_PDF = "demo_policies/revised_policy.pdf"


def main():
    print("=" * 70)
    print("POLICYPULSE - END-TO-END POLICY COMPARISON")
    print("=" * 70)

    result = run_policy_comparison(
        original_pdf_path=ORIGINAL_PDF,
        revised_pdf_path=REVISED_PDF,
        use_semantic_model=True,
        use_ai=True
    )

    comparison = result["comparison_result"]
    report = result["report"]

    print("\nCOMPARISON COMPLETED")
    print("Comparison ID:", result["comparison_id"])

    print("\nCLAUSE MATCHING SUMMARY")
    print("Matched:", len(comparison["matched"]))
    print("Added:", len(comparison["added"]))
    print("Deleted:", len(comparison["deleted"]))

    print("\nAI PIPELINE SUMMARY")
    print(json.dumps(result["ai_summary"], indent=4))

    print("\nIMPACT SUMMARY")

    for index, impact in enumerate(result["impacts"], start=1):
        print("\n" + "-" * 60)
        print(f"IMPACT {index}: {impact.get('heading')}")
        print("Change:", impact.get("change_type"))
        print("Category:", impact.get("category"))
        print("Severity:", impact.get("severity"))
        print("AI status:", impact.get("ai_status", "not requested"))

        ai = impact.get("ai_analysis")

        if ai:
            print("AI explanation:", ai["explanation"])
        elif impact.get("ai_error"):
            print("AI error:", impact["ai_error"])

    print("\nDATABASE VERIFICATION")
    print("Stored comparison:", report["comparison"]["comparison_id"])
    print("Stored change records:", len(report["changes"]))

    print("\nPERSONAL IMPACT CHECK - STUDENT")

    personal_report = check_personal_impact(
        result["impacts"],
        "student"
    )

    print("Potentially relevant changes:", personal_report["relevant_count"])

    for item in personal_report["relevant_impacts"]:
        print("-", item["heading"], "|", item["severity"])

    print("\nWARNINGS")
    if result["warnings"]:
        for warning in result["warnings"]:
            print("-", warning)
    else:
        print("No PDF extraction warnings.")

    print("\nEND-TO-END DEMO COMPLETED.")
    print("All policy data is synthetic demonstration data.")


if __name__ == "__main__":
    main()