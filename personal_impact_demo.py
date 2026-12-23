from modules.personal_impact_checker import check_personal_impact

# Synthetic demonstration data
demo_impacts = [
    {
        "heading": "Attendance Requirements",
        "change_type": "modified",
        "category": "eligibility",
        "severity": "high",
        "old_text": "Students must maintain 75% attendance.",
        "new_text": "Students must maintain 80% attendance.",
        "stakeholders": ["Students", "Admissions Office"],
        "evidence": {
            "old_clause_id": "OLD001",
            "new_clause_id": "NEW001",
            "old_page": 1,
            "new_page": 1
        },
        "recommendations": [
            "Review attendance records.",
            "Communicate the revised requirement."
        ]
    },
    {
        "heading": "Examination Fees",
        "change_type": "modified",
        "category": "financial",
        "severity": "high",
        "old_text": "The examination fee is Rs. 500.",
        "new_text": "The examination fee is Rs. 750.",
        "stakeholders": ["Students", "Finance Department"],
        "evidence": {
            "old_clause_id": "OLD002",
            "new_clause_id": "NEW002",
            "old_page": 2,
            "new_page": 2
        },
        "recommendations": [
            "Review the revised examination fee."
        ]
    },
    {
        "heading": "Faculty Responsibilities",
        "change_type": "modified",
        "category": "responsibility",
        "severity": "medium",
        "old_text": "Faculty submit reports monthly.",
        "new_text": "Faculty submit reports weekly.",
        "stakeholders": ["Faculty", "Department Head"],
        "evidence": {},
        "recommendations": [
            "Review reporting procedures."
        ]
    }
]


def main():
    print("=" * 60)
    print("POLICYPULSE - AM I AFFECTED?")
    print("=" * 60)

    print("\nAvailable roles:")
    print("1. Student")
    print("2. Faculty")
    print("3. Department Head")
    print("4. Administrator")

    choices = {
        "1": "student",
        "2": "faculty",
        "3": "department_head",
        "4": "administrator"
    }

    choice = input("\nSelect your role (1-4): ").strip()

    if choice not in choices:
        print("Invalid selection.")
        return

    role = choices[choice]
    department = None

    if role == "administrator":
        department = input(
            "Enter your department (or press Enter to skip): "
        ).strip() or None

    result = check_personal_impact(
        demo_impacts,
        user_role=role,
        department=department
    )

    print("\n" + "=" * 60)
    print("YOUR PERSONAL IMPACT REPORT")
    print("=" * 60)

    print("Role:", result["user_role"])
    print("Impacts reviewed:", result["total_impacts_reviewed"])
    print("Potentially relevant:", result["relevant_count"])

    print("\n" + result["message"])

    for index, impact in enumerate(
        result["relevant_impacts"],
        start=1
    ):
        print("\n" + "-" * 60)
        print(f"IMPACT {index}: {impact['heading']}")
        print("Category:", impact["category"])
        print("Severity:", impact["severity"])
        print("Status:", impact["impact_status"])

        print("\nOld policy:", impact["old_text"])
        print("New policy:", impact["new_text"])

        print("\nPotentially matching stakeholders:")
        for stakeholder in impact["matched_stakeholders"]:
            print("-", stakeholder)

        if impact["department_match"]:
            print("Department match:", impact["department_match"])

        print("\nRecommendations:")
        for recommendation in impact["recommendations"]:
            print("-", recommendation)

        print("\nEvidence:", impact["evidence"])

    print("\nPersonal impact check completed.")


if __name__ == "__main__":
    main()