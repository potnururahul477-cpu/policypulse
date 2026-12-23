import re


# Matches numbered clauses such as:
# 1. Attendance
# 2.1 Medical Exemptions
# 3) Examination Fees
NUMBERED_PATTERN = re.compile(
    r"^\s*(\d+(?:\.\d+)*)(?:[.)])?\s+(.+?)\s*$"
)


def clean_line(line):
    """Remove unnecessary spaces and clean a text line."""
    return re.sub(r"\s+", " ", line).strip()


def is_heading(line):
    """
    Identify a standalone heading.

    Examples:
    Eligibility Requirements
    EXAMINATION FEES
    Submission Deadline:
    """

    line = clean_line(line)

    if not line:
        return False

    if len(line) > 90:
        return False

    words = line.rstrip(":").split()

    if len(words) > 10:
        return False

    # A complete sentence is generally not a heading.
    if line.endswith((".", "!", "?")):
        return False

    # Headings ending with a colon.
    if line.endswith(":"):
        return True

    # All-uppercase headings.
    if line.isupper():
        return True

    # Title-case headings.
    if line.istitle():
        return True

    return False


def split_numbered_line(match):
    """Separate a numbered clause into its number and heading/body."""

    number = match.group(1)
    content = clean_line(match.group(2))

    # A colon commonly separates the heading from its description.
    if ":" in content:
        heading, body = content.split(":", 1)
        return number, clean_line(heading), clean_line(body)

    # Short title-like text is treated as a heading.
    if is_heading(content):
        return number, content.rstrip(":"), ""

    # Otherwise, the text is treated as the clause body.
    return number, "", content


def extract_clauses(pages):
    """
    Extract numbered and heading-based clauses from PDF page data.

    Expected input:
        [
            {"page_number": 1, "text": "..."},
            {"page_number": 2, "text": "..."}
        ]
    """

    clauses = []
    current_clause = None

    def save_current_clause():
        """Save the current clause if it contains meaningful content."""
        nonlocal current_clause

        if current_clause is None:
            return

        current_clause["text"] = clean_line(
            current_clause["text"]
        )

        if current_clause["heading"] or current_clause["text"]:
            current_clause["clause_id"] = (
                f"C{len(clauses) + 1:03d}"
            )
            clauses.append(current_clause)

        current_clause = None

    for page in pages:

        page_number = page["page_number"]
        page_text = page.get("text", "")

        for raw_line in page_text.splitlines():

            line = clean_line(raw_line)

            if not line:
                continue

            numbered_match = NUMBERED_PATTERN.match(line)

            # CASE 1: Numbered clause
            if numbered_match:

                save_current_clause()

                number, heading, body = split_numbered_line(
                    numbered_match
                )

                current_clause = {
                    "clause_number": number,
                    "clause_type": "numbered",
                    "heading": heading,
                    "text": body,
                    "page_number": page_number
                }

            # CASE 2: Standalone heading
            elif is_heading(line):

                save_current_clause()

                current_clause = {
                    "clause_number": None,
                    "clause_type": "heading_based",
                    "heading": line.rstrip(":"),
                    "text": "",
                    "page_number": page_number
                }

            # CASE 3: Normal paragraph or continuation
            else:

                if current_clause is None:
                    current_clause = {
                        "clause_number": None,
                        "clause_type": "unclassified",
                        "heading": "",
                        "text": line,
                        "page_number": page_number
                    }

                else:
                    if current_clause["text"]:
                        current_clause["text"] += " " + line
                    else:
                        current_clause["text"] = line

    # Save the final clause.
    save_current_clause()

    return clauses