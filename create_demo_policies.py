import pymupdf
from pathlib import Path


OUTPUT_DIR = Path("demo_policies")
OUTPUT_DIR.mkdir(exist_ok=True)


def create_policy(filename, title, clauses):
    """Create a synthetic, text-based university policy PDF."""

    document = pymupdf.open()
    page = document.new_page()

    page.insert_text(
        (60, 60),
        title,
        fontsize=18,
        fontname="helv"
    )

    y_position = 110

    for heading, body in clauses:
        text = f"{heading}\n{body}"

        remaining = page.insert_textbox(
            pymupdf.Rect(60, y_position, 535, 760),
            text,
            fontsize=11,
            fontname="helv",
            lineheight=1.5
        )

        if remaining < 0:
            page = document.new_page()
            y_position = 60
            page.insert_textbox(
                pymupdf.Rect(60, y_position, 535, 760),
                text,
                fontsize=11,
                fontname="helv",
                lineheight=1.5
            )

        y_position += 130

        if y_position > 650:
            page = document.new_page()
            y_position = 60

    document.set_metadata({
        "title": title,
        "author": "PolicyPulse Synthetic Demo",
        "subject": "Fictional university policy for hackathon testing"
    })

    output_path = OUTPUT_DIR / filename
    document.save(output_path)
    document.close()

    print("Created:", output_path.resolve())


original_clauses = [
    (
        "1. Attendance Requirements",
        "Students must maintain at least 75% attendance "
        "in each semester."
    ),
    (
        "2. Examination Fees",
        "The examination fee is Rs. 500 per semester."
    ),
    (
        "3. Assignment Submission",
        "Students must submit assignments within 7 days "
        "of the assigned date."
    )
]


revised_clauses = [
    (
        "1. Attendance Requirements",
        "Students must maintain at least 80% attendance "
        "in each semester."
    ),
    (
        "2. Examination Fees",
        "The examination fee is Rs. 750 per semester."
    ),
    (
        "3. Assignment Submission",
        "Students must submit assignments within 3 days "
        "of the assigned date."
    ),
    (
        "4. Scholarship Eligibility",
        "Students must secure at least 75% marks "
        "to qualify for the scholarship."
    )
]


if __name__ == "__main__":
    create_policy(
        "original_policy.pdf",
        "SYNTHETIC UNIVERSITY POLICY - ORIGINAL VERSION",
        original_clauses
    )

    create_policy(
        "revised_policy.pdf",
        "SYNTHETIC UNIVERSITY POLICY - REVISED VERSION",
        revised_clauses
    )

    print("\nBoth synthetic policy PDFs are ready.")