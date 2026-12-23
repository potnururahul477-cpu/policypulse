from modules.impact_graph import (
    create_impact_graph,
    export_impact_graph
)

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

print("Matching policy clauses...")

comparison = match_clauses(
    old_clauses,
    new_clauses,
    semantic_model=model
)

print("Analysing impacts...")

impacts = analyze_impacts(comparison)

print("Building impact graph...")

graph = create_impact_graph(impacts)

print("\nGraph information:")

print("Nodes:", graph.number_of_nodes())
print("Relationships:", graph.number_of_edges())

output = export_impact_graph(
    graph,
    "policy_impact_graph.html"
)

print("\nGraph generated successfully!")
print("Output file:", output)