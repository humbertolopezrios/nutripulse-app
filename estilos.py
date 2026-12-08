import streamlit as st

def aplicar_estilos():
  st.markdown(
      """
    <style>
        .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
            background-color: #F4F6F9 !important; color: #0F172A !important;
        }
        p, span, label, h1, h2, h3, h4, div { color: #0F172A; }

        .app-header {
            font-size: 28px; font-weight: 900; letter-spacing: -0.6px;
            color: #0F172A !important; padding: 4px 0 8px 0;
        }
        .app-badge {
            background-color: #DCFCE7; color: #15803D !important;
            font-size: 12px; font-weight: 700; padding: 3px 10px;
            border-radius: 20px; vertical-align: middle; margin-left: 6px;
        }
        .hero-card {
            background-color: #FFFFFF; border-radius: 22px; padding: 20px;
            box-shadow: 0 4px 20px rgba(15, 23, 42, 0.06);
            border: 1px solid #E2E8F0; text-align: center; margin-bottom: 14px;
        }
        .macro-box {
            background-color: #FFFFFF; border-radius: 16px; padding: 12px;
            border: 1px solid #E2E8F0; box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
            text-align: center;
        }
        .macro-bar-bg {
            background-color: #E2E8F0; border-radius: 8px; height: 7px; width: 100%; margin-top: 6px; overflow: hidden;
        }
        .recipe-card {
            background-color: #FFFFFF; border-left: 5px solid #10B981;
            border-radius: 16px; padding: 16px; margin-bottom: 12px;
            box-shadow: 0 2px 12px rgba(15, 23, 42, 0.05); border-top: 1px solid #E2E8F0;
            border-right: 1px solid #E2E8F0; border-bottom: 1px solid #E2E8F0;
        }
        .adjust-box {
            background-color: #EFF6FF; border-left: 4px solid #3B82F6;
            border-radius: 10px; padding: 10px 14px; margin: 8px 0; font-size: 13px; color: #1E3A8A !important;
        }
        .carb-badge {
            background-color: #FEF3C7; color: #B45309 !important;
            padding: 3px 8px; border-radius: 8px; font-size: 11px; font-weight: 800; margin-left: 8px;
        }
        div.stButton > button {
            width: 100%; border-radius: 14px; font-weight: 700; height: 46px;
            background-color: #FFFFFF !important; color: #0F172A !important;
            border: 1px solid #CBD5E1 !important;
        }
        div.stButton > button[kind="primary"] {
            background-color: #10B981 !important; color: #FFFFFF !important; border: none !important;
        }
        .stTabs [data-baseweb="tab-list"] { background-color: #E2E8F0; padding: 5px; border-radius: 14px; gap: 4px; }
        .stTabs [data-baseweb="tab"] { border-radius: 10px; color: #475569 !important; font-weight: 700; }
        .stTabs [aria-selected="true"] { background-color: #FFFFFF !important; color: #0F172A !important; }
    </style>
    """,
      unsafe_allow_html=True,
  )
