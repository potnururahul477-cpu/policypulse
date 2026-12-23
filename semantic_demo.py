from modules.semantic_matcher import semantic_similarity


old_clause = (
    "Students must pay the examination fee."
)

new_clause = (
    "Payment of examination charges is compulsory."
)

different_clause = (
    "Students must maintain minimum attendance."
)


print("\n========== SEMANTIC MATCHING ==========")

score1 = semantic_similarity(
    old_clause,
    new_clause
)

score2 = semantic_similarity(
    old_clause,
    different_clause
)

print("\nFirst comparison:")
print("Old:", old_clause)
print("New:", new_clause)
print("Semantic similarity:", score1)

print("\nSecond comparison:")
print("Old:", old_clause)
print("New:", different_clause)
print("Semantic similarity:", score2)