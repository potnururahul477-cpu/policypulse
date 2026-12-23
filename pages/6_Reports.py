import sqlite3
from io import StringIO

import pandas as pd
import streamlit as st

from modules.database import (
    DEFAULT_DATABASE_PATH,
    get_comparison_report
)

from modules.report_generator import generate_pdf_report


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Reports | PolicyPulse",
    page_icon="📑",
    layout="wide"
)


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

st.title("📑 Reports & Export Center")

st.write(
    "Generate professional policy comparison reports containing "
    "detected changes, potential impacts, evidence, recommendations "
    "and human review history."
)

st.divider()


# --------------------------------------------------
# LOAD COMPARISON ID
# --------------------------------------------------

session_result = st.session_state.get("policy_comparison_result")

if session_result:

    default_comparison_id = session_result.get("comparison_id")

else:

    default_comparison_id = None


# --------------------------------------------------
# SELECT COMPARISON
# --------------------------------------------------

st.subheader("Select a Policy Comparison")

if default_comparison_id is not None:

    st.info(
        f"Latest comparison ID: {default_comparison_id}"
    )

    comparison_id = st.number_input(
        "Comparison ID",
        min_value=1,
        value=int(default_comparison_id),
        step=1
    )

else:

    comparison_id = st.number_input(
        "Enter Comparison ID",
        min_value=1,
        value=1,
        step=1
    )

if st.button(
    "📂 Load Comparison Report",
    type="primary",
    use_container_width=True
):

    try:

        report = get_comparison_report(
            int(comparison_id),
            database_path=DEFAULT_DATABASE_PATH
        )

        if report:

            st.session_state["loaded_report"] = report
            st.session_state["loaded_report_id"] = int(comparison_id)

            st.success("Comparison report loaded successfully.")

        else:

            st.session_state.pop("loaded_report", None)
            st.session_state.pop("loaded_report_id", None)

            st.error(
                "No comparison found with the supplied ID."
            )

    except (sqlite3.Error, ValueError, TypeError) as error:

        st.error(f"Unable to retrieve report: {error}")


# --------------------------------------------------
# DISPLAY REPORT
# --------------------------------------------------

report = st.session_state.get("loaded_report")

if report:

    loaded_id = st.session_state.get("loaded_report_id")

    if loaded_id != int(comparison_id):

        st.warning(
            "The selected comparison ID differs from the loaded report. "
            "Click Load Comparison Report to refresh it."
        )

        st.stop()

    comparison = report.get("comparison", {})
    changes = report.get("changes", [])

    # --------------------------------------------------
    # REPORT SUMMARY
    # --------------------------------------------------

    st.divider()

    st.header("📊 Report Overview")

    modified = sum(
        item.get("change_type") == "modified"
        for item in changes
    )

    added = sum(
        item.get("change_type") == "added"
        for item in changes
    )

    deleted = sum(
        item.get("change_type") == "deleted"
        for item in changes
    )

    approved = sum(
        item.get("review_status") == "approved"
        for item in changes
    )

    rejected = sum(
        item.get("review_status") == "rejected"
        for item in changes
    )

    pending = sum(
        item.get("review_status") in (None, "pending")
        for item in changes
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Records", len(changes))
    col2.metric("Modified", modified)
    col3.metric("Added", added)
    col4.metric("Deleted", deleted)

    col5, col6, col7 = st.columns(3)

    col5.metric("Approved", approved)
    col6.metric("Rejected", rejected)
    col7.metric("Pending", pending)

    st.divider()

    # --------------------------------------------------
    # CATEGORY AND SEVERITY SUMMARY
    # --------------------------------------------------

    st.header("Impact Analysis Summary")

    impact_records = [
        item for item in changes
        if item.get("impact_id") is not None
    ]

    if impact_records:

        category_counts = {}

        severity_counts = {}

        for item in impact_records:

            category = item.get("category") or "general"
            severity = item.get("severity") or "unknown"

            category_counts[category] = (
                category_counts.get(category, 0) + 1
            )

            severity_counts[severity] = (
                severity_counts.get(severity, 0) + 1
            )

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("**Impact Categories**")

            st.dataframe(
                pd.DataFrame([
                    {
                        "Category": key.title(),
                        "Count": value
                    }
                    for key, value in category_counts.items()
                ]),
                use_container_width=True,
                hide_index=True
            )

        with col2:

            st.markdown("**Severity Distribution**")

            st.dataframe(
                pd.DataFrame([
                    {
                        "Severity": key.title(),
                        "Count": value
                    }
                    for key, value in severity_counts.items()
                ]),
                use_container_width=True,
                hide_index=True
            )

    else:

        st.info(
            "No impact records are associated with this comparison."
        )

    st.divider()

    # --------------------------------------------------
    # DETAILED CHANGE TABLE
    # --------------------------------------------------

    st.header("Detected Policy Changes")

    display_rows = []

    for item in changes:

        display_rows.append({

            "Change ID": item.get("change_id"),

            "Impact ID": item.get("impact_id"),

            "Heading": (
                item.get("new_heading")
                or item.get("old_heading")
                or "Unspecified"
            ),

            "Change Type": item.get("change_type"),

            "Category": item.get("category"),

            "Severity": item.get("severity"),

            "Similarity": item.get("similarity_score"),

            "Confidence": item.get("confidence_level"),

            "Review Status": item.get("review_status")

        })

    display_df = pd.DataFrame(display_rows)

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    # --------------------------------------------------
    # CSV EXPORT
    # --------------------------------------------------

    st.header("📥 CSV Exports")

    # Change summary CSV

    csv_buffer = StringIO()

    display_df.to_csv(
        csv_buffer,
        index=False
    )

    st.download_button(
        "⬇️ Download Change Summary CSV",
        data=csv_buffer.getvalue().encode("utf-8"),
        file_name=f"policypulse_changes_{loaded_id}.csv",
        mime="text/csv",
        use_container_width=True
    )

    # Detailed recommendations CSV

    recommendation_rows = []

    for item in changes:

        for recommendation in item.get("recommendations", []):

            recommendation_rows.append({

                "Impact ID": item.get("impact_id"),

                "Heading": (
                    item.get("new_heading")
                    or item.get("old_heading")
                ),

                "Recommendation": recommendation.get(
                    "recommendation_text"
                ),

                "Source": recommendation.get("source")

            })

    if recommendation_rows:

        recommendation_df = pd.DataFrame(recommendation_rows)

        st.download_button(
            "⬇️ Download Recommendations CSV",
            data=recommendation_df.to_csv(
                index=False
            ).encode("utf-8"),
            file_name=f"policypulse_recommendations_{loaded_id}.csv",
            mime="text/csv",
            use_container_width=True
        )

    # Review history CSV

    review_rows = []

    for item in changes:

        for review in item.get("reviews", []):

            review_rows.append({

                "Impact ID": item.get("impact_id"),

                "Heading": (
                    item.get("new_heading")
                    or item.get("old_heading")
                ),

                "Reviewer": review.get("reviewer_name"),

                "Decision": review.get("decision"),

                "Comments": review.get("comments"),

                "Reviewed At": review.get("reviewed_at")

            })

    if review_rows:

        review_df = pd.DataFrame(review_rows)

        st.download_button(
            "⬇️ Download Review History CSV",
            data=review_df.to_csv(
                index=False
            ).encode("utf-8"),
            file_name=f"policypulse_reviews_{loaded_id}.csv",
            mime="text/csv",
            use_container_width=True
        )

    st.divider()

    # --------------------------------------------------
    # PDF GENERATION
    # --------------------------------------------------

    st.header("📄 Professional PDF Report")

    st.write(
        "Generate a detailed PDF containing comparison metadata, "
        "policy changes, severity, stakeholder information, "
        "evidence references, recommendations and review history."
    )

    if st.button(
        "📘 Generate PDF Report",
        type="primary",
        use_container_width=True
    ):

        try:

            with st.spinner("Generating PDF report..."):

                pdf_bytes = generate_pdf_report(report)

                st.session_state["generated_pdf"] = pdf_bytes

                st.session_state["generated_pdf_id"] = loaded_id

            st.success("PDF report generated successfully.")

        except Exception as error:

            st.error("PDF generation failed.")

            st.exception(error)

    if (
        st.session_state.get("generated_pdf")
        and st.session_state.get("generated_pdf_id") == loaded_id
    ):

        st.download_button(
            "⬇️ Download PolicyPulse PDF Report",
            data=st.session_state["generated_pdf"],
            file_name=f"PolicyPulse_Report_{loaded_id}.pdf",
            mime="application/pdf",
            use_container_width=True
        )

    st.divider()

    # --------------------------------------------------
    # DETAILED RECORD INSPECTION
    # --------------------------------------------------

    st.header("🔎 Inspect Individual Records")

    for index, item in enumerate(changes, start=1):

        heading = (
            item.get("new_heading")
            or item.get("old_heading")
            or "Unspecified clause"
        )

        with st.expander(
            f"{index}. {heading} — {item.get('change_type')}"
        ):

            st.write("**Original text:**")

            st.write(item.get("old_text") or "Not applicable.")

            st.write("**Revised text:**")

            st.write(item.get("new_text") or "Not applicable.")

            st.write("**Evidence:**")

            st.json(item.get("evidence", {}))

            st.write("**Recommendations:**")

            for recommendation in item.get("recommendations", []):

                st.write(
                    f"- {recommendation.get('recommendation_text')} "
                    f"({recommendation.get('source')})"
                )

            st.write("**Review history:**")

            if item.get("reviews"):

                st.dataframe(
                    pd.DataFrame(item["reviews"]),
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info("No review history recorded.")

    # --------------------------------------------------
    # REPORT DISCLAIMER
    # --------------------------------------------------

    st.divider()

    st.warning(
        "This report contains automated analysis and potential impact "
        "classifications. Similarity scores are not probabilities, "
        "and severity does not establish confirmed consequences. "
        "AI-generated recommendations are not human approvals. "
        "Verify the original policy evidence before taking action."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "PolicyPulse | Reports & Export Center"
)

st.caption(
    "Reports are generated from persisted SQLite comparison records."
)