import json
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    KeepTogether
)


def safe_text(value, fallback="Not available"):
    """Convert values safely into printable text."""

    if value is None or value == "":
        return fallback

    if isinstance(value, (dict, list)):
        value = json.dumps(value, ensure_ascii=False)

    return escape(str(value))


def make_paragraph(value, style):
    return Paragraph(safe_text(value), style)


def generate_pdf_report(report, output_path=None):
    """
    Generate a PDF report from get_comparison_report() output.

    Returns PDF bytes when output_path is not supplied.
    Writes the PDF to output_path when supplied.
    """

    if not report or not report.get("comparison"):
        raise ValueError("A valid comparison report is required.")

    comparison = report["comparison"]
    changes = report.get("changes", [])

    buffer = BytesIO()

    destination = output_path if output_path else buffer

    document = SimpleDocTemplate(
        destination,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
        title="PolicyPulse Policy Comparison Report",
        author="PolicyPulse"
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="ReportTitle",
        parent=styles["Title"],
        fontSize=23,
        leading=29,
        textColor=colors.HexColor("#16365C"),
        alignment=TA_CENTER,
        spaceAfter=8
    ))

    styles.add(ParagraphStyle(
        name="ReportSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        leading=15,
        textColor=colors.HexColor("#52657A"),
        alignment=TA_CENTER,
        spaceAfter=15
    ))

    styles.add(ParagraphStyle(
        name="SectionHeading",
        parent=styles["Heading2"],
        fontSize=14,
        leading=19,
        textColor=colors.HexColor("#16365C"),
        spaceBefore=14,
        spaceAfter=8
    ))

    styles.add(ParagraphStyle(
        name="SubHeading",
        parent=styles["Heading3"],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#24527A"),
        spaceBefore=8,
        spaceAfter=5
    ))

    styles.add(ParagraphStyle(
        name="BodySmall",
        parent=styles["BodyText"],
        fontSize=8.5,
        leading=12,
        spaceAfter=5,
        wordWrap="CJK"
    ))

    styles.add(ParagraphStyle(
        name="TableText",
        parent=styles["BodyText"],
        fontSize=7.5,
        leading=10,
        wordWrap="CJK"
    ))

    styles.add(ParagraphStyle(
        name="Notice",
        parent=styles["BodyText"],
        fontSize=8,
        leading=12,
        textColor=colors.HexColor("#704D12"),
        backColor=colors.HexColor("#FFF5D9"),
        borderPadding=8,
        spaceBefore=8,
        spaceAfter=10
    ))

    story = []

    # --------------------------------------------------
    # TITLE
    # --------------------------------------------------

    story.append(Paragraph(
        "PolicyPulse",
        styles["ReportTitle"]
    ))

    story.append(Paragraph(
        "POLICY CHANGE &amp; IMPACT INTELLIGENCE REPORT",
        styles["ReportSubtitle"]
    ))

    story.append(Paragraph(
        "Change → Consequence → Action",
        styles["Heading3"]
    ))

    story.append(Spacer(1, 8))

    # --------------------------------------------------
    # COMPARISON INFORMATION
    # --------------------------------------------------

    story.append(Paragraph(
        "1. Comparison Information",
        styles["SectionHeading"]
    ))

    metadata = [
        ["Field", "Value"],
        [
            "Comparison ID",
            safe_text(comparison.get("comparison_id"))
        ],
        [
            "Original Document",
            safe_text(comparison.get("original_document_id"))
        ],
        [
            "Revised Document",
            safe_text(comparison.get("revised_document_id"))
        ],
        [
            "Comparison Date",
            safe_text(comparison.get("created_at"))
        ],
        [
            "Status",
            safe_text(comparison.get("status"))
        ]
    ]

    metadata_table = Table(
        [
            [
                Paragraph(safe_text(cell), styles["TableText"])
                for cell in row
            ]
            for row in metadata
        ],
        colWidths=[45 * mm, 115 * mm],
        repeatRows=1
    )

    metadata_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#16365C")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D4DCE5")),
        ("BACKGROUND", (0, 1), (0, -1), colors.HexColor("#EAF0F6")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7)
    ]))

    story.append(metadata_table)

    # --------------------------------------------------
    # CHANGE SUMMARY
    # --------------------------------------------------

    story.append(Paragraph(
        "2. Change Summary",
        styles["SectionHeading"]
    ))

    change_counts = {
        "modified": 0,
        "added": 0,
        "deleted": 0,
        "unchanged": 0
    }

    for item in changes:
        change_type = item.get("change_type", "unknown")

        if change_type in change_counts:
            change_counts[change_type] += 1

    summary_data = [
        ["Change Type", "Count"],
        ["Modified", str(change_counts["modified"])],
        ["Added", str(change_counts["added"])],
        ["Deleted", str(change_counts["deleted"])],
        ["Unchanged", str(change_counts["unchanged"])]
    ]

    summary_table = Table(
        summary_data,
        colWidths=[100 * mm, 60 * mm]
    )

    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#24527A")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D4DCE5")),
        ("ALIGN", (1, 1), (1, -1), "CENTER"),
        ("PADDING", (0, 0), (-1, -1), 7)
    ]))

    story.append(summary_table)

    # --------------------------------------------------
    # DETAILED CHANGE RECORDS
    # --------------------------------------------------

    story.append(Paragraph(
        "3. Detailed Policy Changes",
        styles["SectionHeading"]
    ))

    if not changes:

        story.append(Paragraph(
            "No change records were found.",
            styles["BodySmall"]
        ))

    for index, item in enumerate(changes, start=1):

        change_type = item.get("change_type", "unknown")
        heading = (
            item.get("new_heading")
            or item.get("old_heading")
            or "Unspecified clause"
        )

        section = [
            Paragraph(
                f"3.{index} {safe_text(heading)}",
                styles["SubHeading"]
            )
        ]

        details = [
            ["Field", "Value"],
            ["Change Type", change_type.title()],
            ["Category", item.get("category") or "Not classified"],
            ["Severity", item.get("severity") or "Not assessed"],
            [
                "Similarity Score",
                (
                    str(item.get("similarity_score"))
                    if item.get("similarity_score") is not None
                    else "Not available"
                )
            ],
            [
                "Confidence Label",
                item.get("confidence_level") or "Not available"
            ],
            [
                "Review Status",
                item.get("review_status") or "pending"
            ]
        ]

        details_table = Table(
            [
                [
                    Paragraph(safe_text(cell), styles["TableText"])
                    for cell in row
                ]
                for row in details
            ],
            colWidths=[42 * mm, 118 * mm]
        )

        details_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EAF0F6")),
            ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#D4DCE5")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("PADDING", (0, 0), (-1, -1), 5)
        ]))

        section.append(details_table)

        section.append(Paragraph(
            "Original Policy Text",
            styles["SubHeading"]
        ))

        section.append(Paragraph(
            safe_text(item.get("old_text")),
            styles["BodySmall"]
        ))

        section.append(Paragraph(
            f"Original page: {safe_text(item.get('old_page'))}",
            styles["BodySmall"]
        ))

        section.append(Paragraph(
            "Revised Policy Text",
            styles["SubHeading"]
        ))

        section.append(Paragraph(
            safe_text(item.get("new_text")),
            styles["BodySmall"]
        ))

        section.append(Paragraph(
            f"Revised page: {safe_text(item.get('new_page'))}",
            styles["BodySmall"]
        ))

        section.append(Paragraph(
            "Stakeholders",
            styles["SubHeading"]
        ))

        stakeholders = item.get("stakeholders") or []

        section.append(Paragraph(
            safe_text(", ".join(map(str, stakeholders)))
            if stakeholders else "No stakeholder labels available.",
            styles["BodySmall"]
        ))

        section.append(Paragraph(
            "Evidence References",
            styles["SubHeading"]
        ))

        section.append(Paragraph(
            safe_text(item.get("evidence")),
            styles["BodySmall"]
        ))

        section.append(Paragraph(
            "Recommendations",
            styles["SubHeading"]
        ))

        recommendations = item.get("recommendations") or []

        if recommendations:

            for recommendation in recommendations:

                source = recommendation.get("source", "unknown")

                text = (
                    recommendation.get("recommendation_text", "")
                    if isinstance(recommendation, dict)
                    else str(recommendation)
                )

                section.append(Paragraph(
                    f"• [{safe_text(source)}] {safe_text(text)}",
                    styles["BodySmall"]
                ))

        else:

            section.append(Paragraph(
                "No recommendations recorded.",
                styles["BodySmall"]
            ))

        # AI explanation and limitations

        if item.get("ai_explanation"):

            section.append(Paragraph(
                "AI Explanation",
                styles["SubHeading"]
            ))

            section.append(Paragraph(
                safe_text(item.get("ai_explanation")),
                styles["BodySmall"]
            ))

        if item.get("ai_consequences"):

            section.append(Paragraph(
                "AI-Identified Potential Consequences",
                styles["SubHeading"]
            ))

            for consequence in item["ai_consequences"]:

                section.append(Paragraph(
                    f"• {safe_text(consequence)}",
                    styles["BodySmall"]
                ))

        if item.get("ai_limitations"):

            section.append(Paragraph(
                "AI Limitations",
                styles["SubHeading"]
            ))

            section.append(Paragraph(
                safe_text(item.get("ai_limitations")),
                styles["BodySmall"]
            ))

        # Review history

        section.append(Paragraph(
            "Human Review History",
            styles["SubHeading"]
        ))

        reviews = item.get("reviews") or []

        if reviews:

            for review in reviews:

                section.append(Paragraph(
                    (
                        f"Reviewer: {safe_text(review.get('reviewer_name'))}"
                        f" | Decision: {safe_text(review.get('decision'))}"
                        f" | Date: {safe_text(review.get('reviewed_at'))}"
                    ),
                    styles["BodySmall"]
                ))

                if review.get("comments"):

                    section.append(Paragraph(
                        f"Comments: {safe_text(review.get('comments'))}",
                        styles["BodySmall"]
                    ))

        else:

            section.append(Paragraph(
                "No human review has been recorded.",
                styles["BodySmall"]
            ))

        section.append(Spacer(1, 12))

        story.append(KeepTogether(section))

    # --------------------------------------------------
    # DISCLAIMER
    # --------------------------------------------------

    story.append(Paragraph(
        "Important Interpretation &amp; Limitations",
        styles["SectionHeading"]
    ))

    story.append(Paragraph(
        "This report contains automated policy comparison results, "
        "rule-based classifications and, where available, AI-generated "
        "explanations. Similarity scores are matching indicators, not "
        "probabilities. Severity represents a suggested review priority, "
        "not a confirmed real-world consequence. Stakeholder associations "
        "are potential matches and do not establish individual impact. "
        "AI-generated content is not a human approval. Verify all findings "
        "against the original policy documents and obtain appropriate "
        "human review before making decisions.",
        styles["Notice"]
    ))

    # --------------------------------------------------
    # BUILD PDF
    # --------------------------------------------------

    def add_page_number(canvas, doc):

        canvas.saveState()

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#64748B"))

        canvas.drawString(
            18 * mm,
            10 * mm,
            "PolicyPulse | Policy Intelligence Report"
        )

        canvas.drawRightString(
            A4[0] - 18 * mm,
            10 * mm,
            f"Page {doc.page}"
        )

        canvas.restoreState()

    document.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number
    )

    if output_path:
        return output_path

    return buffer.getvalue()