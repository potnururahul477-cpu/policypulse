from modules.pdf_processor import (
    extract_pdf,
    PDFProcessingError
)

PDF_PATH = "sample_data/sample_policy.pdf"


def main():

    try:
        result = extract_pdf(PDF_PATH)

        print("\n========== PDF INFORMATION ==========")

        print("Filename:",
              result["document"]["filename"])

        print("Total pages:",
              result["document"]["total_pages"])

        print("File hash:",
              result["document"]["file_hash"])

        print("\n========== METADATA ==========")

        print(result["metadata"])

        print("\n========== STATISTICS ==========")

        print(result["statistics"])

        print("\n========== EXTRACTED TEXT ==========")

        for page in result["pages"]:

            print(f"\n--- PAGE {page['page_number']} ---")

            print(page["text"][:2000])

        print("\nProcessing status:",
              result["status"])

    except PDFProcessingError as error:

        print("PDF processing failed:", error)


if __name__ == "__main__":
    main()