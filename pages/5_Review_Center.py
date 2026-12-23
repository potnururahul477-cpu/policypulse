import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

from modules.database import (
    DEFAULT_DATABASE_PATH,
    insert_review
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Human Review Center | PolicyPulse",
    page_icon="✅",
    layout="wide"
)


# --------------------------------------------------
# DATABASE FUNCTIONS
# --------------------------------------------------

DATABASE_PATH = Path(DEFAULT_DATABASE_PATH)


def get_impact_review_statuses(impact_ids):

    if not impact_ids:
        return {}

    placeholders = ",".join("?" for _ in impact_ids)

    with sqlite3.connect(DATABASE_PATH) as connection:

        rows = connection.execute(
            f"""
            SELECT impact_id, review_status
            FROM impacts
            WHERE impact_id IN ({placeholders})
            """,
            impact_ids
        ).fetchall()

    return {
        impact_id: status
        for impact_id, status in rows
    }


def get_review_history(impact_ids):

    if not impact_ids:
        return pd.DataFrame()

    placeholders = ",".join("?" for _ in impact_ids)

    with sqlite3.connect(DATABASE_PATH) as connection:

        rows = connection.execute(
            f"""
            SELECT
                review_id,
                impact_id,
                reviewer_name,
                decision,
                comments,
                reviewed_at
            FROM reviews
            WHERE impact_id IN ({placeholders})
            ORDER BY reviewed_at DESC, review_id DESC
            """,
            impact_ids
        ).fetchall()

    columns = [
        "Review ID",
        "Impact ID",
        "Reviewer",
        "Decision",
        "Comments",
        "Reviewed At"
    ]

    return pd.DataFrame(rows, columns=columns)


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

st.title("✅ Human Review Center")

st.write(
    "Review AI-generated policy impact findings, verify supporting "
    "evidence and record human decisions."
)

st.info(
    "AI-generated findings are suggestions. Human reviewers should "
    "verify the original policy evidence before approving a finding."
)

st.divider()


# --------------------------------------------------
# LOAD COMPARISON
# --------------------------------------------------

result = st.session_state.get("policy_comparison_result")

if not result:

    st.warning(
        "No policy comparison is available in this session. "
        "Run a policy comparison first."
    )

    st.page_link(
        "pages/2_Policy_Comparison.py",
        label="Go to Policy Comparison",
        icon="📄"
    )

    st.stop()


impacts = result.get("impacts", [])
impact_ids = result.get("saved_impact_ids", [])

if not impacts:

    st.info("There are no impact findings available for review.")
    st.stop()


if len(impacts) != len(impact_ids):

    st.error(
        "The number of impact records does not match the number of "
        "saved database IDs. Review submission is disabled to prevent "
        "a decision from being attached to the wrong impact."
    )

    st.stop()


# --------------------------------------------------
# LOAD DATABASE REVIEW STATUS
# --------------------------------------------------

try:

    review_statuses = get_impact_review_statuses(impact_ids)
    review_history = get_review_history(impact_ids)

except sqlite3.Error as error:

    st.error(f"Unable to load review records: {error}")
    st.stop()


# --------------------------------------------------
# REVIEW SUMMARY
# --------------------------------------------------

st.header("📊 Review Overview")

status_counts = {
    "pending": 0,
    "approved": 0,
    "rejected": 0,
    "needs_changes": 0
}

for impact_id in impact_ids:

    status = review_statuses.get(impact_id, "pending")

    if status in status_counts:
        status_counts[status] += 1

col1, col2, col3, col4 = st.columns(4)

col1.metric("Pending", status_counts["pending"])
col2.metric("Approved", status_counts["approved"])
col3.metric("Rejected", status_counts["rejected"])
col4.metric("Needs Changes", status_counts["needs_changes"])

st.divider()


# --------------------------------------------------
# REVIEW FILTER
# --------------------------------------------------

st.header("🔍 Review Policy Impact Findings")

filter_options = [
    "All",
    "Pending",
    "Approved",
    "Rejected",
    "Needs Changes"
]

selected_filter = st.selectbox(
    "Filter findings by review status",
    filter_options
)

filter_mapping = {
    "All": None,
    "Pending": "pending",
    "Approved": "approved",
    "Rejected": "rejected",
    "Needs Changes": "needs_changes"
}

required_status = filter_mapping[selected_filter]


# --------------------------------------------------
# INDIVIDUAL IMPACT REVIEW
# --------------------------------------------------

displayed_count = 0

for index, impact in enumerate(impacts):

    impact_id = impact_ids[index]

    current_status = review_statuses.get(
        impact_id,
        "pending"
    )

    if required_status and current_status != required_status:
        continue

    displayed_count += 1

    heading = impact.get(
        "heading",
        "Unspecified policy change"
    )

    severity = str(
        impact.get("severity", "unknown")
    ).upper()

    with st.expander(
        f"Impact {index + 1}: {heading} | "
        f"{severity} | {current_status.upper()}",
        expanded=(current_status == "pending")
    ):

        # ------------------------------------------
        # IMPACT INFORMATION
        # ------------------------------------------

        col1, col2, col3 = st.columns(3)

        col1.write(f"**Impact ID:** {impact_id}")

        col2.write(
            f"**Category:** {impact.get('category', 'general')}"
        )

        col3.write(f"**Severity:** {severity}")

        st.write(
            "**Change Type:**",
            impact.get("change_type", "Unknown")
        )

        st.write(
            "**Current Review Status:**",
            current_status.replace("_", " ").title()
        )

        # ------------------------------------------
        # POLICY EVIDENCE
        # ------------------------------------------

        st.markdown("### Policy Evidence")

        old_col, new_col = st.columns(2)

        with old_col:

            st.markdown("**Original Policy**")

            st.write(
                impact.get("old_text")
                or "No previous clause."
            )

        with new_col:

            st.markdown("**Revised Policy**")

            st.write(
                impact.get("new_text")
                or "No revised clause."
            )

        with st.expander("View supporting evidence references"):

            st.json(impact.get("evidence", {}))

        # ------------------------------------------
        # STAKEHOLDERS
        # ------------------------------------------

        st.markdown("### Potentially Affected Stakeholders")

        stakeholders = impact.get("stakeholders", [])

        if stakeholders:

            for stakeholder in stakeholders:
                st.write(f"- {stakeholder}")

        else:

            st.write("No stakeholder labels identified.")

        # ------------------------------------------
        # AI EXPLANATION
        # ------------------------------------------

        st.markdown("### AI Analysis")

        ai_analysis = impact.get("ai_analysis")

        if ai_analysis:

            st.write(
                ai_analysis.get(
                    "explanation",
                    "No AI explanation available."
                )
            )

            if ai_analysis.get("consequences"):

                st.markdown("**Potential Consequences**")

                for consequence in ai_analysis["consequences"]:
                    st.write(f"- {consequence}")

        elif impact.get("ai_status") == "failed":

            st.warning("AI explanation generation failed.")

        else:

            st.info("AI analysis was not requested.")

        # ------------------------------------------
        # RULE-BASED RECOMMENDATIONS
        # ------------------------------------------

        st.markdown("### Recommendations")

        recommendations = impact.get("recommendations", [])

        if recommendations:

            for recommendation in recommendations:
                st.write(f"- {recommendation}")

        else:

            st.write("No recommendations available.")

        st.divider()

        # ------------------------------------------
        # SUBMIT HUMAN REVIEW
        # ------------------------------------------

        st.markdown("### Submit Human Review")

        if current_status in ("approved", "rejected"):

            st.warning(
                "This finding already has a final review decision. "
                "Submitting another decision will create an additional "
                "audit record and update its current status."
            )

        with st.form(key=f"review_form_{impact_id}"):

            reviewer_name = st.text_input(
                "Reviewer Name",
                placeholder="Enter reviewer name",
                key=f"reviewer_{impact_id}"
            )

            decision = st.radio(
                "Review Decision",
                options=[
                    "approved",
                    "rejected",
                    "needs_changes"
                ],
                format_func=lambda value: {
                    "approved": "✅ Approve",
                    "rejected": "❌ Reject",
                    "needs_changes": "🔄 Needs Changes"
                }[value],
                horizontal=True,
                key=f"decision_{impact_id}"
            )

            comments = st.text_area(
                "Reviewer Comments",
                placeholder=(
                    "Explain your decision, mention evidence "
                    "or describe required corrections..."
                ),
                key=f"comments_{impact_id}"
            )

            submitted = st.form_submit_button(
                "Submit Review Decision",
                type="primary",
                use_container_width=True
            )

            if submitted:

                if not reviewer_name.strip():

                    st.error("Reviewer name is required.")

                elif decision in ("rejected", "needs_changes") and not comments.strip():

                    st.error(
                        "Please provide comments explaining this decision."
                    )

                else:

                    try:

                        review_id = insert_review(
                            impact_id=impact_id,
                            decision=decision,
                            reviewer_name=reviewer_name.strip(),
                            comments=comments.strip() or None,
                            database_path=DATABASE_PATH
                        )

                        st.success(
                            f"Review recorded successfully. "
                            f"Review ID: {review_id}"
                        )

                        st.rerun()

                    except (sqlite3.Error, ValueError) as error:

                        st.error(
                            f"Unable to save review: {error}"
                        )


if displayed_count == 0:

    st.info(
        "No findings match the selected review status."
    )


# --------------------------------------------------
# REVIEW HISTORY
# --------------------------------------------------

st.divider()

st.header("📜 Review Audit History")

if not review_history.empty:

    st.dataframe(
        review_history,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "⬇️ Download Review History (CSV)",
        data=review_history.to_csv(index=False).encode("utf-8"),
        file_name="policypulse_review_history.csv",
        mime="text/csv"
    )

else:

    st.info(
        "No review decisions have been recorded for this comparison yet."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "PolicyPulse | Human Review & Audit Center"
)

st.caption(
    "Each submitted review is stored as an audit record. "
    "The latest decision determines the current impact review status."
)