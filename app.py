import streamlit as st

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="PolicyPulse | Policy Intelligence",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>
    .stApp {
        background-color: #0b1120;
        color: #f1f5f9;
    }

    [data-testid="stSidebar"] {
        background-color: #111c32;
        border-right: 1px solid #263650;
    }

    .hero {
        padding: 35px;
        border-radius: 18px;
        background: linear-gradient(120deg, #172b4d, #123b59);
        border: 1px solid #315477;
        margin-bottom: 25px;
    }

    .hero h1 {
        color: #ffffff;
        font-size: 42px;
        margin-bottom: 8px;
    }

    .hero p {
        color: #cbd5e1;
        font-size: 17px;
    }

    .feature-card {
        background: #14213a;
        border: 1px solid #293b58;
        padding: 22px;
        border-radius: 14px;
        min-height: 165px;
        margin-bottom: 12px;
    }

    .feature-card h3 {
        color: #7dd3fc;
        margin-bottom: 10px;
    }

    .feature-card p {
        color: #cbd5e1;
        font-size: 14px;
    }

    .section-title {
        color: #f8fafc;
        font-size: 25px;
        font-weight: 700;
        margin-top: 25px;
        margin-bottom: 15px;
    }

    .workflow {
        background: #14213a;
        border: 1px solid #293b58;
        padding: 18px;
        border-radius: 12px;
        text-align: center;
    }

    .workflow h3 {
        color: #7dd3fc;
    }

    .workflow p {
        color: #cbd5e1;
        font-size: 13px;
    }

    div.stButton > button {
        background-color: #0284c7;
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 20px;
    }

    div.stButton > button:hover {
        background-color: #0369a1;
        color: white;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown("# 📘 PolicyPulse")

    st.caption("Policy Change & Impact Intelligence")

    st.divider()

    st.markdown("### Navigation")

    st.page_link("app.py", label="Home", icon="🏠")
    st.page_link("pages/1_Dashboard.py", label="Dashboard", icon="📊")
    st.page_link("pages/2_Policy_Comparison.py", label="Policy Comparison", icon="📄")
    st.page_link("pages/3_Impact_Intelligence.py", label="Impact Intelligence", icon="🎯")
    st.page_link("pages/4_Personal_Impact.py", label="Personal Impact", icon="👤")
    st.page_link("pages/5_Review_Center.py", label="Review Center", icon="✅")
    st.page_link("pages/6_Reports.py", label="Reports", icon="📑")

    st.divider()

    st.caption("IGNITE 2026 Hackathon")
    st.caption("AI-powered Policy Intelligence")


# --------------------------------------------------
# HERO SECTION
# --------------------------------------------------

st.markdown("""
<div class="hero">
    <h1>PolicyPulse</h1>
    <p><b>Don't just detect what changed. Understand what that change means.</b></p>
    <p>
        An AI-powered platform that compares policy documents,
        identifies important changes, evaluates their potential impact,
        and recommends actionable next steps.
    </p>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# MAIN INTRODUCTION
# --------------------------------------------------

st.markdown('<div class="section-title">Welcome to PolicyPulse</div>',
            unsafe_allow_html=True)

st.write(
    "PolicyPulse transforms complex policy revisions into understandable "
    "changes, potential consequences, and actionable recommendations."
)

# --------------------------------------------------
# WORKFLOW
# --------------------------------------------------

st.markdown('<div class="section-title">How PolicyPulse Works</div>',
            unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="workflow">
        <h3>📄 CHANGE</h3>
        <p>Upload and compare original and revised policy documents.</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="workflow">
        <h3>🎯 CONSEQUENCE</h3>
        <p>Identify affected stakeholders, categories and severity.</p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="workflow">
        <h3>🚀 ACTION</h3>
        <p>Generate recommendations and send changes for human review.</p>
    </div>
    """, unsafe_allow_html=True)


# --------------------------------------------------
# FEATURE CARDS
# --------------------------------------------------

st.markdown('<div class="section-title">Platform Capabilities</div>',
            unsafe_allow_html=True)

row1_col1, row1_col2 = st.columns(2)

with row1_col1:
    st.markdown("""
    <div class="feature-card">
        <h3>📄 Intelligent Policy Comparison</h3>
        <p>
            Compare PDF documents using text matching and semantic similarity.
            Identify modified, added and deleted clauses.
        </p>
    </div>
    """, unsafe_allow_html=True)

with row1_col2:
    st.markdown("""
    <div class="feature-card">
        <h3>🎯 Impact Intelligence</h3>
        <p>
            Classify changes, assess potential severity and identify
            stakeholders who may be affected.
        </p>
    </div>
    """, unsafe_allow_html=True)

row2_col1, row2_col2 = st.columns(2)

with row2_col1:
    st.markdown("""
    <div class="feature-card">
        <h3>🤖 AI-Powered Explanations</h3>
        <p>
            Generate understandable explanations, consequences and
            recommendations with supporting evidence.
        </p>
    </div>
    """, unsafe_allow_html=True)

with row2_col2:
    st.markdown("""
    <div class="feature-card">
        <h3>👤 Personal Impact Checker</h3>
        <p>
            Check potential policy impacts based on stakeholder roles
            such as students, faculty and administrators.
        </p>
    </div>
    """, unsafe_allow_html=True)

row3_col1, row3_col2 = st.columns(2)

with row3_col1:
    st.markdown("""
    <div class="feature-card">
        <h3>🕸️ Interactive Impact Graph</h3>
        <p>
            Explore relationships between policy changes, impact categories
            and affected stakeholders.
        </p>
    </div>
    """, unsafe_allow_html=True)

with row3_col2:
    st.markdown("""
    <div class="feature-card">
        <h3>✅ Human Review & Audit</h3>
        <p>
            Review AI-generated findings, record decisions and maintain
            evidence-linked comparison records.
        </p>
    </div>
    """, unsafe_allow_html=True)


# --------------------------------------------------
# GET STARTED
# --------------------------------------------------

st.markdown('<div class="section-title">Get Started</div>',
            unsafe_allow_html=True)

st.info(
    "Start by uploading an original policy PDF and its revised version. "
    "PolicyPulse will analyze the differences and evaluate their potential impact."
)

st.page_link(
    "pages/2_Policy_Comparison.py",
    label="Start Policy Comparison →",
    icon="🚀"
)


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "PolicyPulse | AI-powered Policy Change & Impact Intelligence Platform"
)

st.caption(
    "AI-generated analysis is decision support and requires appropriate human review."
)