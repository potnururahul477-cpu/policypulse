import os
import tempfile
from collections import Counter

import pandas as pd
import plotly.express as px
import streamlit as st
import streamlit.components.v1 as components

from modules.impact_graph import (
    create_impact_graph,
    export_impact_graph
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Impact Intelligence | PolicyPulse",
    page_icon="🎯",
    layout="wide"
)


# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown("""
<style>
    .impact-header {
        background: linear-gradient(120deg, #172b4d, #123b59);
        padding: 25px;
        border-radius: 15px;
        border: 1px solid #315477;
        margin-bottom: 20px;
    }

    .impact-header h1 {
        color: white;
    }

    .impact-header p {
        color: #cbd5e1;
    }

    .section-heading {
        font-size: 23px;
        font-weight: 700;
        margin-top: 20px;
        margin-bottom: 12px;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

st.markdown("""
<div class="impact-header">
    <h1>🎯 Impact Intelligence</h1>
    <p>
        Understand the potential consequences of policy changes.
        Explore severity, affected stakeholders, recommendations
        and relationships between detected changes.
    </p>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# LOAD COMPARISON RESULTS
# --------------------------------------------------

result = st.session_state.get("policy_comparison_result")

if not result:

    st.warning(
        "No comparison results are available in this session. "
        "Please run a policy comparison first."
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
        "The latest comparison did not produce any potential impact records."
    )

    st.stop()


# --------------------------------------------------
# SUMMARY METRICS
# --------------------------------------------------

st.markdown(
    '<div class="section-heading">Impact Overview</div>',
    unsafe_allow_html=True
)

severity_counts = Counter(
    str(item.get("severity", "unknown")).lower()
    for item in impacts
)

category_counts = Counter(
    str(item.get("category", "general")).lower()
    for item in impacts
)

total_stakeholders = len({
    stakeholder
    for impact in impacts
    for stakeholder in impact.get("stakeholders", [])
})

high_count = severity_counts.get("high", 0)
medium_count = severity_counts.get("medium", 0)
low_count = severity_counts.get("low", 0)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Potential Impacts", len(impacts))
col2.metric("High Priority", high_count)
col3.metric("Impact Categories", len(category_counts))
col4.metric("Unique Stakeholders", total_stakeholders)

st.divider()


# --------------------------------------------------
# SEVERITY ANALYSIS
# --------------------------------------------------

st.markdown(
    '<div class="section-heading">Severity Distribution</div>',
    unsafe_allow_html=True
)

severity_col, category_col = st.columns(2)

with severity_col:

    severity_df = pd.DataFrame(
        [
            {"Severity": key.title(), "Count": value}
            for key, value in severity_counts.items()
        ]
    )

    if not severity_df.empty:

        severity_fig = px.bar(
            severity_df,
            x="Severity",
            y="Count",
            color="Severity",
            title="Potential Impact by Severity",
            text="Count"
        )

        severity_fig.update_layout(
            template="plotly_dark",
            showlegend=False,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(
            severity_fig,
            use_container_width=True
        )

with category_col:

    category_df = pd.DataFrame(
        [
            {"Category": key.title(), "Count": value}
            for key, value in category_counts.items()
        ]
    )

    if not category_df.empty:

        category_fig = px.pie(
            category_df,
            names="Category",
            values="Count",
            hole=0.5,
            title="Potential Impact by Category"
        )

        category_fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(
            category_fig,
            use_container_width=True
        )


st.divider()


# --------------------------------------------------
# STAKEHOLDER ANALYSIS
# --------------------------------------------------

st.markdown(
    '<div class="section-heading">Stakeholder Analysis</div>',
    unsafe_allow_html=True
)

stakeholder_counter = Counter(
    stakeholder
    for impact in impacts
    for stakeholder in set(impact.get("stakeholders", []))
)

if stakeholder_counter:

    stakeholder_df = pd.DataFrame(
        [
            {
                "Stakeholder": stakeholder,
                "Potential Impacts": count
            }
            for stakeholder, count in stakeholder_counter.items()
        ]
    ).sort_values(
        "Potential Impacts",
        ascending=False
    )

    st.dataframe(
        stakeholder_df,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info("No stakeholder labels were identified.")


st.divider()


# --------------------------------------------------
# CATEGORY DETAILS
# --------------------------------------------------

st.markdown(
    '<div class="section-heading">Impact Category Breakdown</div>',
    unsafe_allow_html=True
)

for category in sorted(category_counts):

    category_impacts = [
        item for item in impacts
        if str(item.get("category", "general")).lower() == category
    ]

    with st.expander(
        f"{category.title()} — {len(category_impacts)} potential impact(s)"
    ):

        for index, impact in enumerate(category_impacts, start=1):

            st.markdown(
                f"**{index}. {impact.get('heading', 'Untitled clause')}**"
            )

            st.write(
                "Severity:",
                str(impact.get("severity", "unknown")).upper()
            )

            st.write(
                "Change type:",
                impact.get("change_type", "Unknown")
            )

            st.write(
                "Stakeholders:",
                ", ".join(impact.get("stakeholders", []))
                or "Not identified"
            )


st.divider()


# --------------------------------------------------
# INTERACTIVE IMPACT GRAPH
# --------------------------------------------------

st.markdown(
    '<div class="section-heading">🕸️ Interactive Impact Relationship Graph</div>',
    unsafe_allow_html=True
)

st.write(
    "Explore the relationships between policy changes, impact categories, "
    "potentially affected stakeholders and recommended actions. "
    "Hover over nodes for additional information."
)

graph = create_impact_graph(impacts)

graph_col1, graph_col2 = st.columns(2)

with graph_col1:
    st.metric("Graph Nodes", graph.number_of_nodes())

with graph_col2:
    st.metric("Graph Relationships", graph.number_of_edges())


graph_file_path = None

try:

    with tempfile.NamedTemporaryFile(
        suffix=".html",
        delete=False
    ) as graph_file:

        graph_file_path = graph_file.name

    export_impact_graph(
        graph,
        output_path=graph_file_path
    )

    with open(
        graph_file_path,
        "r",
        encoding="utf-8"
    ) as file:

        graph_html = file.read()

    components.html(
        graph_html,
        height=780,
        scrolling=True
    )

except Exception as error:

    st.error("Unable to render the interactive impact graph.")

    st.exception(error)

finally:

    if graph_file_path and os.path.exists(graph_file_path):

        try:
            os.remove(graph_file_path)
        except OSError:
            pass


st.divider()


# --------------------------------------------------
# DETAILED IMPACT INSPECTION
# --------------------------------------------------

st.markdown(
    '<div class="section-heading">Evidence & Recommendations</div>',
    unsafe_allow_html=True
)

for index, impact in enumerate(impacts, start=1):

    heading = impact.get("heading", "Untitled clause")

    with st.expander(f"Impact {index}: {heading}"):

        st.markdown("#### Potential consequences")

        st.write(
            "Original policy text:",
            impact.get("old_text") or "Not applicable"
        )

        st.write(
            "Revised policy text:",
            impact.get("new_text") or "Not applicable"
        )

        st.markdown("#### Evidence references")

        st.json(impact.get("evidence", {}))

        st.markdown("#### Rule-based recommendations")

        recommendations = impact.get("recommendations", [])

        if recommendations:

            for recommendation in recommendations:
                st.write(f"- {recommendation}")

        else:

            st.write("No recommendations available.")

        st.markdown("#### Gemini AI analysis")

        if impact.get("ai_status") == "success":

            ai_analysis = impact.get("ai_analysis") or {}

            st.success("AI analysis available.")

            st.write(
                ai_analysis.get(
                    "explanation",
                    "No explanation available."
                )
            )

            st.markdown("**Consequences**")

            for consequence in ai_analysis.get("consequences", []):
                st.write(f"- {consequence}")

            st.markdown("**AI recommendations**")

            for recommendation in ai_analysis.get("recommendations", []):
                st.write(f"- {recommendation}")

            st.caption("AI-generated analysis requires human review.")

        elif impact.get("ai_status") == "failed":

            st.warning("AI analysis failed for this impact.")

        else:

            st.info("AI analysis was not requested.")


# --------------------------------------------------
# EXPORT IMPACT SUMMARY
# --------------------------------------------------

st.divider()

st.markdown(
    '<div class="section-heading">Export Impact Summary</div>',
    unsafe_allow_html=True
)

export_rows = []

for impact in impacts:

    export_rows.append({
        "Heading": impact.get("heading"),
        "Change Type": impact.get("change_type"),
        "Category": impact.get("category"),
        "Severity": impact.get("severity"),
        "Stakeholders": ", ".join(impact.get("stakeholders", [])),
        "AI Status": impact.get("ai_status", "not_run"),
        "Review Status": impact.get("review_status", "pending")
    })

export_df = pd.DataFrame(export_rows)

st.download_button(
    label="⬇️ Download Impact Summary (CSV)",
    data=export_df.to_csv(index=False).encode("utf-8"),
    file_name="policypulse_impact_summary.csv",
    mime="text/csv",
    use_container_width=True
)


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "PolicyPulse | Impact Intelligence"
)

st.caption(
    "Impact classifications and stakeholder associations are suggestions "
    "for review. They do not establish confirmed real-world consequences."
)