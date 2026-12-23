import pandas as pd
import streamlit as st

from modules.personal_impact_checker import (
    check_personal_impact,
    SUPPORTED_ROLES
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Personal Impact | PolicyPulse",
    page_icon="👤",
    layout="wide"
)


# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown("""
<style>
    .personal-header {
        background: linear-gradient(120deg, #172b4d, #123b59);
        padding: 25px;
        border-radius: 15px;
        border: 1px solid #315477;
        margin-bottom: 20px;
    }

    .personal-header h1 {
        color: white;
    }

    .personal-header p {
        color: #cbd5e1;
    }

    .impact-card {
        background: #14213a;
        border: 1px solid #293b58;
        padding: 18px;
        border-radius: 12px;
        margin-bottom: 12px;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

st.markdown("""
<div class="personal-header">
    <h1>👤 Personal Impact Checker</h1>
    <p>
        Discover which policy changes may be relevant to your role.
        Understand potential consequences and review supporting evidence.
    </p>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# LOAD LATEST COMPARISON
# --------------------------------------------------

result = st.session_state.get("policy_comparison_result")

if not result:

    st.warning(
        "No policy comparison is available. "
        "Please compare two policy documents first."
    )

    st.page_link(
        "pages/2_Policy_Comparison.py",
        label="Go to Policy Comparison →",
        icon="📄"
    )

    st.stop()


impacts = result.get("impacts", [])

if not impacts:

    st.info(
        "No potential impacts were identified in the latest comparison."
    )

    st.stop()


# --------------------------------------------------
# ROLE SELECTION
# --------------------------------------------------

st.subheader("Tell us about your role")

role_options = {
    "Student": "student",
    "Faculty / Teacher": "faculty",
    "Department Head (HOD)": "department_head",
    "Administrator": "administrator"
}

selected_role = st.selectbox(
    "Select your role",
    options=list(role_options.keys())
)

department = st.text_input(
    "Department (optional)",
    placeholder="Example: Finance Department",
    help=(
        "Enter a department or stakeholder name to include matching "
        "department-specific impacts."
    )
)

st.caption(
    "Department filtering checks stakeholder labels in the analysis. "
    "It does not establish that every person in that department is affected."
)


# --------------------------------------------------
# RUN PERSONAL IMPACT CHECK
# --------------------------------------------------

if st.button(
    "🔍 Check My Potential Impact",
    type="primary",
    use_container_width=True
):

    try:

        normalized_role = role_options[selected_role]

        personal_result = check_personal_impact(
            impacts=impacts,
            user_role=normalized_role,
            department=department.strip() or None
        )

        st.session_state["personal_impact_result"] = personal_result

    except ValueError as error:

        st.error(str(error))


# --------------------------------------------------
# DISPLAY RESULTS
# --------------------------------------------------

personal_result = st.session_state.get("personal_impact_result")

if personal_result:

    # --------------------------------------------------
    # SUMMARY
    # --------------------------------------------------

    st.divider()

    st.header("📊 Your Impact Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Selected Role",
        personal_result["user_role"].replace("_", " ").title()
    )

    col2.metric(
        "Impacts Reviewed",
        personal_result["total_impacts_reviewed"]
    )

    col3.metric(
        "Potentially Relevant",
        personal_result["relevant_count"]
    )

    st.info(personal_result["message"])

    # --------------------------------------------------
    # RELEVANT IMPACTS
    # --------------------------------------------------

    st.divider()

    st.header("🎯 Potentially Relevant Policy Changes")

    relevant_impacts = personal_result["relevant_impacts"]

    if not relevant_impacts:

        st.success(
            "No stakeholder labels matched your selected role "
            "or department."
        )

        st.warning(
            "This is not proof that you are unaffected. "
            "Some impacts may not have been classified or matched."
        )

    else:

        for index, impact in enumerate(relevant_impacts, start=1):

            severity = str(
                impact.get("severity", "unknown")
            ).upper()

            heading = impact.get(
                "heading",
                "Unspecified policy change"
            )

            with st.expander(
                f"{index}. {heading} | {severity}",
                expanded=True
            ):

                # Basic information

                col1, col2 = st.columns(2)

                with col1:

                    st.write(
                        "**Impact category:**",
                        str(
                            impact.get("category", "general")
                        ).title()
                    )

                    st.write(
                        "**Change type:**",
                        str(
                            impact.get("change_type", "unknown")
                        ).title()
                    )

                with col2:

                    st.write(
                        "**Severity:**",
                        severity
                    )

                    st.write(
                        "**Review status:**",
                        str(
                            impact.get("review_status", "pending")
                        ).title()
                    )

                # Matched stakeholders

                st.markdown("#### Why this may be relevant")

                matched_stakeholders = impact.get(
                    "matched_stakeholders", []
                )

                department_match = impact.get(
                    "department_match"
                )

                if matched_stakeholders:

                    st.write(
                        "**Matching stakeholder labels:**",
                        ", ".join(matched_stakeholders)
                    )

                if department_match:

                    st.write(
                        "**Matching department label:**",
                        department_match
                    )

                st.success(
                    "A stakeholder label matched your selected role "
                    "or department."
                )

                # Policy comparison

                st.markdown("#### Policy Change")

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

                # Evidence

                st.markdown("#### Supporting Evidence")

                evidence = impact.get("evidence", {})

                if evidence:

                    evidence_rows = [
                        {
                            "Reference": key,
                            "Value": value
                        }
                        for key, value in evidence.items()
                    ]

                    st.dataframe(
                        pd.DataFrame(evidence_rows),
                        use_container_width=True,
                        hide_index=True
                    )

                else:

                    st.warning(
                        "No supporting clause references are available."
                    )

                # Rule-based recommendations

                st.markdown("#### Recommended Actions")

                recommendations = impact.get(
                    "recommendations", []
                )

                if recommendations:

                    for recommendation in recommendations:
                        st.write(f"- {recommendation}")

                else:

                    st.info(
                        "No rule-based recommendations are available."
                    )

                # AI explanation

                st.markdown("#### Gemini AI Explanation")

                ai_analysis = impact.get("ai_analysis")

                if ai_analysis:

                    st.write(
                        ai_analysis.get(
                            "explanation",
                            "No AI explanation available."
                        )
                    )

                    st.markdown("**Potential Consequences**")

                    for consequence in ai_analysis.get(
                        "consequences", []
                    ):

                        st.write(f"- {consequence}")

                    st.markdown("**AI Recommendations**")

                    for recommendation in ai_analysis.get(
                        "recommendations", []
                    ):

                        st.write(f"- {recommendation}")

                    if ai_analysis.get("limitations"):

                        st.caption(
                            "Limitations: "
                            + str(ai_analysis["limitations"])
                        )

                elif impact.get("ai_status") == "failed":

                    st.warning(
                        "AI explanation generation failed for this impact."
                    )

                else:

                    st.info(
                        "AI analysis was not requested for this comparison."
                    )

                st.caption(
                    "This result identifies potential relevance based on "
                    "stakeholder labels. It does not confirm individual impact."
                )

    # --------------------------------------------------
    # EXPORT PERSONAL RESULTS
    # --------------------------------------------------

    st.divider()

    st.header("📥 Export Your Impact Summary")

    if relevant_impacts:

        export_data = []

        for impact in relevant_impacts:

            export_data.append({

                "Heading": impact.get("heading"),

                "Role": personal_result["user_role"],

                "Category": impact.get("category"),

                "Severity": impact.get("severity"),

                "Change Type": impact.get("change_type"),

                "Matched Stakeholders": ", ".join(
                    impact.get("matched_stakeholders", [])
                ),

                "Department Match": impact.get(
                    "department_match"
                ),

                "Review Status": impact.get("review_status")

            })

        export_df = pd.DataFrame(export_data)

        st.download_button(
            "⬇️ Download Personal Impact Report",
            data=export_df.to_csv(index=False).encode("utf-8"),
            file_name="policypulse_personal_impact.csv",
            mime="text/csv",
            use_container_width=True
        )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "PolicyPulse | Personal Impact Intelligence"
)

st.caption(
    "Potential impact matching is based on stakeholder labels. "
    "Always verify the original policy and consult the appropriate "
    "institutional authority for individual decisions."
)