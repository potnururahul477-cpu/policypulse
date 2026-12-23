import os
import tempfile
from pathlib import Path

import pandas as pd
import streamlit as st

from modules.policypulse_pipeline import run_policy_comparison


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Policy Comparison | PolicyPulse",
    page_icon="📄",
    layout="wide"
)

st.title("📄 Policy Comparison")

st.write(
    "Upload two versions of a policy document to identify changes, "
    "understand their potential consequences and generate recommendations."
)

st.divider()


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def save_uploaded_pdf(uploaded_file, destination):
    """Save an uploaded PDF to a temporary file."""

    with open(destination, "wb") as file:
        file.write(uploaded_file.getbuffer())


def display_clause(clause, label):

    if not clause:
        st.write(f"**{label}:** Not applicable")
        return

    st.write(f"**{label}:** {clause.get('heading', 'Untitled clause')}")

    st.write(clause.get("text", "No text available."))

    if clause.get("page_number") is not None:
        st.caption(f"Page: {clause['page_number']}")


def display_change(change, change_type):

    if change_type == "modified":
        title = "✏️ Modified Clause"
    elif change_type == "added":
        title = "🟢 Added Clause"
    else:
        title = "🔴 Deleted Clause"

    with st.expander(
        f"{title} — {change.get('heading', 'Untitled clause')}",
        expanded=False
    ):

        if change_type == "modified":

            col1, col2 = st.columns(2)

            with col1:
                st.markdown("#### Original Version")
                display_clause(change.get("old_clause"), "Original")

            with col2:
                st.markdown("#### Revised Version")
                display_clause(change.get("new_clause"), "Revised")

            st.write(
                "**Similarity score:**",
                f"{change.get('similarity_score', 0)} / 100"
            )

            st.write(
                "**Matching confidence label:**",
                change.get("confidence_level", "Not available")
            )

        elif change_type == "added":

            display_clause(change, "New clause")

        else:

            display_clause(change, "Deleted clause")

        critical_changes = change.get("critical_changes", [])

        if critical_changes:

            st.markdown("#### Critical changes detected")

            for critical in critical_changes:
                st.warning(
                    critical.get("description", str(critical))
                )


def display_impact(impact, index):

    severity = str(impact.get("severity", "unknown")).upper()

    with st.expander(
        f"Impact {index}: {impact.get('heading', 'Policy change')} | "
        f"{severity}",
        expanded=False
    ):

        st.write("**Category:**", impact.get("category", "General"))

        st.write("**Severity:**", severity)

        st.write("**Change type:**", impact.get("change_type"))

        st.write("**Potentially affected stakeholders:**")

        stakeholders = impact.get("stakeholders", [])

        if stakeholders:
            for stakeholder in stakeholders:
                st.write(f"- {stakeholder}")
        else:
            st.write("No stakeholders identified.")

        st.markdown("#### Evidence")

        evidence = impact.get("evidence", {})

        st.json(evidence)

        st.markdown("#### Rule-based recommendations")

        recommendations = impact.get("recommendations", [])

        if recommendations:
            for recommendation in recommendations:
                st.write(f"- {recommendation}")
        else:
            st.write("No recommendations available.")

        st.markdown("#### AI analysis")

        ai_status = impact.get("ai_status", "not_run")

        if ai_status == "success":

            ai_analysis = impact.get("ai_analysis") or {}

            st.success("AI explanation generated.")

            st.write(
                ai_analysis.get(
                    "explanation",
                    "No explanation returned."
                )
            )

            st.markdown("**Potential consequences**")

            for consequence in ai_analysis.get("consequences", []):
                st.write(f"- {consequence}")

            st.markdown("**AI recommendations**")

            for recommendation in ai_analysis.get("recommendations", []):
                st.write(f"- {recommendation}")

            if ai_analysis.get("limitations"):
                st.caption(
                    "Limitations: " +
                    str(ai_analysis["limitations"])
                )

            st.caption(
                "AI-generated content requires human review."
            )

        elif ai_status == "failed":

            st.warning("AI explanation could not be generated.")

            st.caption(
                impact.get("ai_error", "No additional error information.")
            )

        else:

            st.info("AI analysis was not requested.")


# --------------------------------------------------
# UPLOAD SECTION
# --------------------------------------------------

st.subheader("Upload Policy Documents")

col1, col2 = st.columns(2)

with col1:

    st.markdown("### 📘 Original Policy")

    original_file = st.file_uploader(
        "Upload original policy PDF",
        type=["pdf"],
        key="original_policy"
    )

with col2:

    st.markdown("### 📗 Revised Policy")

    revised_file = st.file_uploader(
        "Upload revised policy PDF",
        type=["pdf"],
        key="revised_policy"
    )


# --------------------------------------------------
# ANALYSIS SETTINGS
# --------------------------------------------------

st.divider()

st.subheader("Analysis Configuration")

col1, col2 = st.columns(2)

with col1:

    use_semantic_model = st.checkbox(
        "Enable semantic matching",
        value=True,
        help="Uses sentence embeddings to identify clauses with similar meanings."
    )

with col2:

    use_ai = st.checkbox(
        "Enable Gemini AI explanations",
        value=True,
        help="Generates explanations and recommendations for detected impacts."
    )


# --------------------------------------------------
# RUN COMPARISON
# --------------------------------------------------

st.divider()

if st.button(
    "🚀 Compare Policies",
    type="primary",
    use_container_width=True
):

    if original_file is None or revised_file is None:

        st.error("Please upload both policy PDF documents.")

    elif original_file.size == 0 or revised_file.size == 0:

        st.error("One or both uploaded files are empty.")

    elif original_file.getvalue() == revised_file.getvalue():

        st.error(
            "The original and revised files are identical. "
            "Please upload two different policy versions."
        )

    else:

        original_path = None
        revised_path = None

        try:

            with tempfile.NamedTemporaryFile(
                suffix=".pdf",
                delete=False
            ) as original_temp:

                original_path = original_temp.name

            with tempfile.NamedTemporaryFile(
                suffix=".pdf",
                delete=False
            ) as revised_temp:

                revised_path = revised_temp.name

            save_uploaded_pdf(original_file, original_path)

            save_uploaded_pdf(revised_file, revised_path)

            with st.spinner(
                "Analyzing policy documents. This may take a few minutes..."
            ):

                result = run_policy_comparison(
                    original_pdf_path=original_path,
                    revised_pdf_path=revised_path,
                    use_semantic_model=use_semantic_model,
                    use_ai=use_ai
                )

            if not result.get("success"):

                st.error("Policy comparison was not successful.")

            else:

                st.session_state["policy_comparison_result"] = result

                st.success(
                    "Policy comparison completed successfully!"
                )

        except Exception as error:

            st.error("Policy comparison failed.")

            st.exception(error)

        finally:

            for temporary_path in [original_path, revised_path]:

                if temporary_path and os.path.exists(temporary_path):

                    try:
                        os.remove(temporary_path)
                    except OSError:
                        st.warning(
                            "A temporary upload file could not be removed."
                        )


# --------------------------------------------------
# DISPLAY RESULTS
# --------------------------------------------------

result = st.session_state.get("policy_comparison_result")

if result:

    st.divider()

    st.header("📊 Comparison Results")

    comparison = result.get("comparison_result", {})

    matched = comparison.get("matched", [])
    added = comparison.get("added", [])
    deleted = comparison.get("deleted", [])

    modified = [
        item for item in matched
        if item.get("change_type") == "modified"
    ]

    unchanged = [
        item for item in matched
        if item.get("change_type") == "unchanged"
    ]

    # --------------------------------------------------
    # SUMMARY METRICS
    # --------------------------------------------------

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Modified", len(modified))
    col2.metric("Added", len(added))
    col3.metric("Deleted", len(deleted))
    col4.metric("Unchanged", len(unchanged))

    st.caption(
        "Unchanged clauses are matched clauses classified as unchanged "
        "by the comparison engine."
    )

    st.divider()

    # --------------------------------------------------
    # CHANGE DETECTION
    # --------------------------------------------------

    st.header("🔍 Detected Policy Changes")

    tab1, tab2, tab3 = st.tabs([
        "Modified Clauses",
        "Added Clauses",
        "Deleted Clauses"
    ])

    with tab1:

        if modified:
            for change in modified:
                display_change(change, "modified")
        else:
            st.info("No modified clauses detected.")

    with tab2:

        if added:
            for change in added:
                display_change(change, "added")
        else:
            st.info("No added clauses detected.")

    with tab3:

        if deleted:
            for change in deleted:
                display_change(change, "deleted")
        else:
            st.info("No deleted clauses detected.")

    st.divider()

    # --------------------------------------------------
    # IMPACT INTELLIGENCE
    # --------------------------------------------------

    st.header("🎯 Impact Intelligence")

    impacts = result.get("impacts", [])

    if impacts:

        severity_counts = {}

        for impact in impacts:

            severity = str(
                impact.get("severity", "unknown")
            ).title()

            severity_counts[severity] = (
                severity_counts.get(severity, 0) + 1
            )

        severity_col1, severity_col2, severity_col3 = st.columns(3)

        severity_col1.metric(
            "High",
            severity_counts.get("High", 0)
        )

        severity_col2.metric(
            "Medium",
            severity_counts.get("Medium", 0)
        )

        severity_col3.metric(
            "Low",
            severity_counts.get("Low", 0)
        )

        for index, impact in enumerate(impacts, start=1):
            display_impact(impact, index)

    else:

        st.info("No potential impacts were generated.")

    st.divider()

    # --------------------------------------------------
    # AI PIPELINE SUMMARY
    # --------------------------------------------------

    st.header("🤖 AI Processing Summary")

    ai_summary = result.get("ai_summary", {})

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total AI requests",
        ai_summary.get("total_impacts", 0)
    )

    col2.metric(
        "Successful",
        ai_summary.get("successful", 0)
    )

    col3.metric(
        "Failed",
        ai_summary.get("failed", 0)
    )

    # --------------------------------------------------
    # WARNINGS
    # --------------------------------------------------

    warnings = result.get("warnings", [])

    if warnings:

        st.header("⚠️ Processing Warnings")

        for warning in warnings:
            st.warning(str(warning))

    # --------------------------------------------------
    # DATABASE REPORT
    # --------------------------------------------------

    st.divider()

    st.header("💾 Database Record")

    st.write(
        "**Comparison ID:**",
        result.get("comparison_id", "Not available")
    )

    st.write(
        "**Saved impact records:**",
        len(result.get("saved_impact_ids", []))
    )

    st.success(
        "Comparison results have been saved by the backend pipeline."
    )

    # --------------------------------------------------
    # EXPORT BASIC JSON
    # --------------------------------------------------

    st.download_button(
        label="⬇️ Download Comparison Results (JSON)",
        data=__import__("json").dumps(
            result,
            indent=2,
            default=str
        ),
        file_name="policypulse_comparison.json",
        mime="application/json"
    )

    st.caption(
        "Similarity scores are matching indicators, not probabilities. "
        "Impact severity is a suggested review priority, not a confirmed "
        "real-world outcome. Verify findings against the cited policy text."
    )
    