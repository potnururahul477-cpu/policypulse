from modules.semantic_matcher import load_semantic_model
from modules.clause_matcher import match_clauses


old_clauses = [
    {
        "clause_id": "OLD001",
        "heading": "Examination Fees",
        "text": "Students must pay the examination fee."
    }
]

new_clauses = [
    {
        "clause_id": "NEW001",
        "heading": "Examination Charges",
        "text": "Payment of examination charges is compulsory."
    }
]


print("Loading semantic model...")

model = load_semantic_model()

print("Comparing policy clauses...")

result = match_clauses(
    old_clauses,
    new_clauses,
    semantic_model=model
)

for item in result["matched"]:

    print("\nChange type:", item["change_type"])
    print("Similarity:", item["similarity_score"])
    print("Confidence:", item["confidence_level"])
    print("Critical changes:", item["critical_changes"])

print("\nAdded:", len(result["added"]))
print("Deleted:", len(result["deleted"]))