
import streamlit as st
import base64
from pathlib import Path


def apply_theme():

    # Load background image
    image_path = (
        Path(__file__).resolve().parent.parent
        / "assets"
        / "cloud_background.png"
    )

    background = ""

    if image_path.exists():
        with open(image_path, "rb") as image_file:
            encoded = base64.b64encode(
                image_file.read()
            ).decode()

        background = (
            f"data:image/png;base64,{encoded}"
        )

    # Background CSS
    background_css = (
        f"""
        background-image:
            linear-gradient(
                rgba(3, 10, 30, 0.78),
                rgba(5, 12, 35, 0.88)
            ),
            url("{background}");
        """
        if background
        else """
        background:
            linear-gradient(
                135deg,
                #050B20,
                #101044,
                #071A35
            );
        """
    )

    css = """
    <style>

    /* GLOBAL BACKGROUND */

    .stApp {
        __BACKGROUND__
        background-size: cover !important;
        background-position: center !important;
        background-attachment: fixed !important;
        color: #F1F5F9 !important;
    }

    [data-testid="stAppViewContainer"] {
        background: transparent !important;
    }

    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1500px;
    }

    /* SIDEBAR */

    [data-testid="stSidebar"] {
        background: rgba(5, 12, 38, 0.96) !important;
        border-right: 1px solid #087EA4 !important;
    }

    [data-testid="stSidebar"] * {
        color: #DCEEFF !important;
    }

    [data-testid="stSidebar"] a:hover {
        color: #22D3EE !important;
    }

    /* HEADINGS */

    h1 {
        color: #F8FAFC !important;
        font-size: 36px !important;
        font-weight: 800 !important;
    }

    h2 {
        color: #22D3EE !important;
        font-size: 27px !important;
        font-weight: 700 !important;
    }

    h3 {
        color: #A78BFA !important;
        font-size: 21px !important;
        font-weight: 650 !important;
    }

    p, label {
        color: #CBD5E1 !important;
    }

    /* METRIC CARDS */

    [data-testid="stMetric"] {
        background: linear-gradient(
            145deg,
            rgba(15, 35, 75, 0.96),
            rgba(35, 15, 85, 0.96)
        ) !important;
        border: 1px solid #2563EB !important;
        border-radius: 15px !important;
        padding: 20px !important;
        box-shadow: 0 5px 18px rgba(0, 191, 255, 0.12) !important;
        transition: 0.3s ease;
    }

    [data-testid="stMetric"]:hover {
        border-color: #22D3EE !important;
        box-shadow: 0 0 18px rgba(34, 211, 238, 0.3) !important;
    }

    [data-testid="stMetricLabel"] {
        color: #CBD5E1 !important;
    }

    [data-testid="stMetricValue"] {
        color: #22D3EE !important;
        font-size: 32px !important;
        font-weight: 800 !important;
    }

    [data-testid="stMetricDelta"] {
        color: #34D399 !important;
    }

    /* BUTTONS */

    .stButton > button,
    .stDownloadButton > button {
        background: linear-gradient(
            90deg,
            #087EA4,
            #6D28D9,
            #9333EA
        ) !important;
        color: #FFFFFF !important;
        border: 1px solid #22D3EE !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
        padding: 8px 18px !important;
        transition: all 0.3s ease !important;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover {
        background: linear-gradient(
            90deg,
            #06B6D4,
            #A855F7
        ) !important;
        color: #FFFFFF !important;
        box-shadow: 0 0 18px rgba(147, 51, 234, 0.5) !important;
        border-color: #C084FC !important;
    }

    /* INPUT FIELDS */

    .stTextInput input,
    .stNumberInput input,
    .stTextArea textarea {
        background-color: rgba(10, 25, 55, 0.96) !important;
        color: #F1F5F9 !important;
        border: 1px solid #2563EB !important;
        border-radius: 8px !important;
    }

    .stTextInput input:focus,
    .stNumberInput input:focus,
    .stTextArea textarea:focus {
        border-color: #22D3EE !important;
        box-shadow: 0 0 8px rgba(34, 211, 238, 0.3) !important;
    }

    /* SELECT BOX */

    [data-baseweb="select"] > div {
        background-color: #101B42 !important;
        color: #F1F5F9 !important;
        border: 1px solid #2563EB !important;
        border-radius: 8px !important;
    }

    [data-baseweb="popover"],
    [role="listbox"] {
        background-color: #101B42 !important;
    }

    [role="option"] {
        background-color: #101B42 !important;
        color: #F1F5F9 !important;
    }

    [role="option"]:hover {
        background-color: #312E81 !important;
    }

    /* TABS */

    .stTabs [data-baseweb="tab-list"] {
        background-color: rgba(8, 18, 48, 0.95) !important;
        border-radius: 10px !important;
        gap: 8px;
    }

    .stTabs [data-baseweb="tab"] {
        color: #CBD5E1 !important;
    }

    .stTabs [aria-selected="true"] {
        color: #22D3EE !important;
        border-bottom: 2px solid #A855F7 !important;
    }

    /* DATAFRAME */

    [data-testid="stDataFrame"] {
        background-color: rgba(10, 25, 55, 0.95) !important;
        border: 1px solid #2563EB !important;
        border-radius: 12px !important;
        overflow: hidden;
    }

    /* TABLE */

    [data-testid="stTable"] {
        background-color: rgba(10, 25, 55, 0.95) !important;
        border: 1px solid #2563EB !important;
        border-radius: 10px !important;
    }

    [data-testid="stTable"] th {
        background-color: #172554 !important;
        color: #67E8F9 !important;
    }

    [data-testid="stTable"] td {
        background-color: #0B1735 !important;
        color: #CBD5E1 !important;
        border-bottom: 1px solid #1E3A8A !important;
    }

    /* EXPANDERS */

    [data-testid="stExpander"] {
        background-color: rgba(10, 25, 55, 0.95) !important;
        border: 1px solid #2563EB !important;
        border-radius: 10px !important;
    }

    /* ALERTS */

    [data-testid="stAlert"] {
        background-color: rgba(15, 30, 65, 0.95) !important;
        border-radius: 10px !important;
        border: 1px solid #2563EB !important;
    }

    /* CHECKBOX AND RADIO */

    [data-testid="stCheckbox"] label,
    [data-testid="stRadio"] label {
        color: #CBD5E1 !important;
    }

    /* SLIDER */

    [data-testid="stSlider"] {
        accent-color: #A855F7 !important;
    }

    /* DIVIDERS */

    hr {
        border-color: #2563EB !important;
    }

    /* SCROLLBAR */

    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }

    ::-webkit-scrollbar-track {
        background: #071426;
    }

    ::-webkit-scrollbar-thumb {
        background: linear-gradient(
            #087EA4,
            #9333EA
        );
        border-radius: 10px;
    }

    /* LINKS */

    a {
        color: #22D3EE !important;
    }

    </style>
    """

    css = css.replace("__BACKGROUND__", background_css)

    st.markdown(css, unsafe_allow_html=True)
