
import streamlit as st


def apply_theme():

    st.markdown("""
    <style>

    /* Main Background */
    .stApp {
        background: #07111f !important;
        color: #e2e8f0 !important;
    }

    [data-testid="stAppViewContainer"] {
        background: #07111f !important;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: #0b1929 !important;
        border-right: 1px solid #164e63 !important;
    }

    [data-testid="stSidebar"] * {
        color: #bae6fd !important;
    }

    /* Headings */
    h1 {
        color: #38bdf8 !important;
        font-size: 38px !important;
        font-weight: 800 !important;
    }

    h2 {
        color: #7dd3fc !important;
        font-size: 29px !important;
    }

    h3 {
        color: #bae6fd !important;
        font-size: 24px !important;
    }

    p, label, span {
        color: #cbd5e1;
    }

    /* Metric Cards */
    [data-testid="stMetric"] {
        background: #10243a !important;
        border: 1px solid #164e63 !important;
        border-radius: 15px !important;
        padding: 18px !important;
        box-shadow: 0 4px 15px rgba(34, 211, 238, 0.08) !important;
    }

    [data-testid="stMetricLabel"] {
        color: #94a3b8 !important;
    }

    [data-testid="stMetricValue"] {
        color: #22d3ee !important;
        font-size: 34px !important;
        font-weight: 800 !important;
    }

    /* Buttons */
    .stButton > button {
        background: #0e7490 !important;
        color: white !important;
        border: 1px solid #22d3ee !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
    }

    .stButton > button:hover {
        background: #155e75 !important;
        color: white !important;
    }

    /* Input Fields */
    .stTextInput input,
    .stNumberInput input,
    .stSelectbox div[data-baseweb="select"],
    .stTextArea textarea {
        background-color: #10243a !important;
        color: #e2e8f0 !important;
        border: 1px solid #164e63 !important;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        background-color: #0b1929 !important;
    }

    .stTabs [data-baseweb="tab"] {
        color: #7dd3fc !important;
    }

    .stTabs [aria-selected="true"] {
        color: #22d3ee !important;
        border-bottom-color: #22d3ee !important;
    }

    /* DataFrame Tables */
    [data-testid="stDataFrame"] {
        background-color: #10243a !important;
        border: 1px solid #164e63 !important;
        border-radius: 12px !important;
        padding: 8px !important;
    }

    [data-testid="stDataFrame"] * {
        color: #e2e8f0 !important;
    }

    /* Static Tables */
    [data-testid="stTable"] {
        background-color: #10243a !important;
        color: #e2e8f0 !important;
        border: 1px solid #164e63 !important;
        border-radius: 10px !important;
    }

    [data-testid="stTable"] th {
        background-color: #164e63 !important;
        color: #e0f2fe !important;
    }

    [data-testid="stTable"] td {
        background-color: #10243a !important;
        color: #cbd5e1 !important;
        border-bottom: 1px solid #164e63 !important;
    }

    /* Expanders */
    [data-testid="stExpander"] {
        background-color: #10243a !important;
        border: 1px solid #164e63 !important;
    }

    /* Dropdown */
    [data-baseweb="select"] > div {
        background-color: #10243a !important;
        color: #e2e8f0 !important;
        border: 1px solid #164e63 !important;
    }

    [data-baseweb="popover"],
    [role="listbox"] {
        background-color: #10243a !important;
    }

    [role="option"] {
        background-color: #10243a !important;
        color: #e2e8f0 !important;
    }

    [role="option"]:hover {
        background-color: #164e63 !important;
    }

    /* Divider */
    hr {
        border-color: #164e63 !important;
    }

    </style>
    """, unsafe_allow_html=True)
