from modules.pdf_processor import extract_pdf
from modules.clause_extractor import extract_clauses


PDF_PATH = "sample_data/sample_policy.pdf"


def main():

    # Step 1: Extract text from PDF
    pdf_result = extract_pdf(PDF_PATH)

    # Step 2: Extract individual clauses
    clauses = extract_clauses(pdf_result["pages"])

    # Step 3: Display results
    print("\n========== POLICY CLAUSES ==========")

    for clause in clauses:

        print("\nClause ID:", clause["clause_id"])
        print("Type:", clause["clause_type"])
        print("Number:", clause["clause_number"])
        print("Heading:", clause["heading"])
        print("Page:", clause["page_number"])
        print("Content:", clause["text"])

    print("\nTotal clauses extracted:", len(clauses))


if __name__ == "__main__":
    main()