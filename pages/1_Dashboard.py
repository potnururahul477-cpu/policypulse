import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Dashboard | PolicyPulse",
    page_icon="📊",
    layout="wide"
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "policypulse.db"


# --------------------------------------------------
# DATABASE FUNCTIONS
# --------------------------------------------------

def get_table_names(connection):
    cursor = connection.cursor()

    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
    """)

    return {row[0] for row in cursor.fetchall()}


def get_table_count(connection, table_name, available_tables):
    if table_name not in available_tables:
        return 0

    cursor = connection.cursor()
    cursor.execute(f'SELECT COUNT(*) FROM "{table_name}"')

    return cursor.fetchone()[0]


def get_recent_comparisons(connection, available_tables):
    if "comparisons" not in available_tables:
        return pd.DataFrame()

    cursor = connection.cursor()

    cursor.execute("PRAGMA table_info(comparisons)")
    columns = [row[1] for row in cursor.fetchall()]

    if not columns:
        return pd.DataFrame()

    order_column = "id" if "id" in columns else columns[0]

    cursor.execute(
        f'SELECT * FROM comparisons ORDER BY "{order_column}" DESC LIMIT 8'
    )

    rows = cursor.fetchall()

    return pd.DataFrame(rows, columns=columns)


def get_severity_data(connection, available_tables):
    if "impacts" not in available_tables:
        return pd.DataFrame(columns=["severity", "total"])

    cursor = connection.cursor()

    cursor.execute("PRAGMA table_info(impacts)")
    columns = [row[1] for row in cursor.fetchall()]

    if "severity" not in columns:
        return pd.DataFrame(columns=["severity", "total"])

    cursor.execute("""
        SELECT severity, COUNT(*) AS total
        FROM impacts
        GROUP BY severity
    """)

    rows = cursor.fetchall()

    return pd.DataFrame(rows, columns=["severity", "total"])


# --------------------------------------------------
# LOAD DASHBOARD DATA
# --------------------------------------------------

def load_dashboard_data():

    if not DATABASE_PATH.exists():
        return None

    try:
        with sqlite3.connect(DATABASE_PATH) as connection:

            available_tables = get_table_names(connection)

            statistics = {
                "documents": get_table_count(
                    connection, "documents", available_tables
                ),
                "comparisons": get_table_count(
                    connection, "comparisons", available_tables
                ),
                "changes": get_table_count(
                    connection, "changes", available_tables
                ),
                "impacts": get_table_count(
                    connection, "impacts", available_tables
                ),
            }

            recent_comparisons = get_recent_comparisons(
                connection, available_tables
            )

            severity_data = get_severity_data(
                connection, available_tables
            )

            return {
                "statistics": statistics,
                "recent_comparisons": recent_comparisons,
                "severity_data": severity_data,
                "tables": available_tables
            }

    except sqlite3.Error as error:
        st.error(f"Database error: {error}")
        return None


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

st.title("📊 PolicyPulse Dashboard")

st.write(
    "Monitor policy comparisons, detected changes and potential impacts "
    "from one central workspace."
)

st.divider()


# --------------------------------------------------
# REFRESH
# --------------------------------------------------

if st.button("🔄 Refresh Dashboard"):
    st.rerun()


# --------------------------------------------------
# DATABASE STATUS
# --------------------------------------------------

if not DATABASE_PATH.exists():

    st.error(
        "Database not found. Run the PolicyPulse end-to-end demo first."
    )

    st.caption(f"Expected location: {DATABASE_PATH}")

    st.stop()


dashboard_data = load_dashboard_data()

if dashboard_data is None:
    st.error("Unable to load dashboard information.")
    st.stop()


statistics = dashboard_data["statistics"]
severity_data = dashboard_data["severity_data"]
recent_comparisons = dashboard_data["recent_comparisons"]


st.success("Connected to PolicyPulse SQLite database.")


# --------------------------------------------------
# KPI CARDS
# --------------------------------------------------

st.subheader("Platform Overview")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="📄 Documents Processed",
        value=statistics["documents"]
    )

with col2:
    st.metric(
        label="🔄 Comparisons",
        value=statistics["comparisons"]
    )

with col3:
    st.metric(
        label="🔍 Detected Changes",
        value=statistics["changes"]
    )

with col4:
    st.metric(
        label="🎯 Potential Impacts",
        value=statistics["impacts"]
    )


st.divider()


# --------------------------------------------------
# SEVERITY ANALYSIS
# --------------------------------------------------

st.subheader("Impact Severity Analysis")

if not severity_data.empty:

    chart_col, detail_col = st.columns([2, 1])

    with chart_col:

        severity_data["severity"] = (
            severity_data["severity"]
            .fillna("Unknown")
            .astype(str)
            .str.title()
        )

        fig = px.pie(
            severity_data,
            names="severity",
            values="total",
            hole=0.55,
            title="Distribution of Potential Impact Severity"
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(fig, use_container_width=True)

    with detail_col:

        st.markdown("#### Severity Breakdown")

        for _, row in severity_data.iterrows():

            st.write(
                f"**{str(row['severity']).title()}**: {row['total']}"
            )

else:

    st.info("No impact severity information is available yet.")


st.divider()


# --------------------------------------------------
# RECENT COMPARISONS
# --------------------------------------------------

st.subheader("Recent Policy Comparisons")

if not recent_comparisons.empty:

    st.dataframe(
        recent_comparisons,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info(
        "No policy comparisons have been recorded yet. "
        "Upload and compare two policy documents to get started."
    )


# --------------------------------------------------
# DATABASE INFORMATION
# --------------------------------------------------

with st.expander("Database Information"):

    st.write("**Database file:**", str(DATABASE_PATH))

    st.write("**Available database tables:**")

    for table in sorted(dashboard_data["tables"]):
        st.write(f"- {table}")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "PolicyPulse | Dashboard data is retrieved directly from SQLite."
)