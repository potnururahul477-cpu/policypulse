from modules.semantic_matcher import load_semantic_model
from modules.clause_matcher import match_clauses
from modules.impact_engine import analyze_impacts


old_clauses = [
    {
        "clause_id": "OLD001",
        "heading": "Attendance Requirements",
        "text": "Students must maintain 75% attendance.",
        "page_number": 1
    },
    {
        "clause_id": "OLD002",
        "heading": "Examination Fees",
        "text": "The examination fee is Rs. 500.",
        "page_number": 2
    }
]


new_clauses = [
    {
        "clause_id": "NEW001",
        "heading": "Attendance Requirements",
        "text": "Students must maintain 80% attendance.",
        "page_number": 1
    },
    {
        "clause_id": "NEW002",
        "heading": "Examination Fees",
        "text": "The examination fee is Rs. 750.",
        "page_number": 2
    },
    {
        "clause_id": "NEW003",
        "heading": "Scholarship Eligibility",
        "text": "Students must have 75% marks.",
        "page_number": 3
    }
]


print("Loading semantic model...")

model = load_semantic_model()

print("Comparing policy versions...")

comparison = match_clauses(
    old_clauses,
    new_clauses,
    semantic_model=model
)

print("Generating impact analysis...")

impacts = analyze_impacts(comparison)


print("\n========== POLICY CHANGE SUMMARY ==========")

print("Matched:", len(comparison["matched"]))
print("Added:", len(comparison["added"]))
print("Deleted:", len(comparison["deleted"]))


print("\n========== IMPACT INTELLIGENCE ==========")

for impact in impacts:

    print("\nHeading:", impact["heading"])
    print("Change:", impact["change_type"])
    print("Category:", impact["category"])
    print("Severity:", impact["severity"])

    print("Stakeholders:")

    for stakeholder in impact["stakeholders"]:
        print("-", stakeholder)

    print("Old text:", impact["old_text"])
    print("New text:", impact["new_text"])

    print("Evidence:", impact["evidence"])

    print("Recommended actions:")

    for action in impact["recommendations"]:
        print("-", action)

    print("Review status:", impact["review_status"])