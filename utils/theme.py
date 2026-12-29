import streamlit as st

def apply_theme():
    st.markdown(
        '''
        <style>
        .stApp { background: #172033; color: #F4F5F7; }
        [data-testid="stSidebar"] { background: #252B36; }
        h1, h2, h3 { color: #F4F5F7; }
        div.stButton > button[kind="primary"] {
            background: #9F2638; color: white; border: 1px solid #C5A45D;
            border-radius: 8px; font-weight: 600;
        }
        div.stButton > button[kind="primary"]:hover {
            background: #B23A48; border-color: #D4AF37;
        }
        [data-testid="stMetric"] {
            background: #252B36; padding: 14px; border-radius: 12px;
            border: 1px solid rgba(197,164,93,.35);
        }
        </style>
        ''',
        unsafe_allow_html=True
    )
