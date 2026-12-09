# === INICIO DE ARCHIVO: estilos.py ===
import streamlit as st

def aplicar_estilos():
  st.markdown(
      """
    <style>
        /* Blindaje absoluto Modo Claro en iOS Safari */
        :root, html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"], section[data-testid="stSidebar"] {
            color-scheme: light only !important;
            background-color: #F4F6F9 !important;
            color: #0F172A !important;
        }
        p, span, label, h1, h2, h3, h4, div, small, li, td, th, strong, b {
            color: #0F172A !important;
        }
        /* Cajas de metricas de bascula, expanders y cargador de archivos en Escáner */
        [data-testid="stMetric"], [data-testid="stExpander"], [data-testid="stFileUploader"] section,
        input, textarea, select, [data-baseweb="select"] > div, [data-baseweb="input"] > div {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
            border-radius: 14px !important;
            border: 1px solid #E2E8F0 !important;
        }
        [data-testid="stMetric"] {
            padding: 10px !important;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04) !important;
        }
        [data-testid="stMetricValue"] > div {
            font-size: 20px !important;
            font-weight: 800 !important;
            color: #0F172A !important;
        }
        .app-header {
            font-size: 25px; font-weight: 900; letter-spacing: -0.6px;
            color: #0F172A !important; padding: 2px 0 6px 0;
        }
        .app-badge {
            background-color: #DCFCE7 !important; color: #15803D !important;
            font-size: 11px; font-weight: 800; padding: 3px 9px;
            border-radius: 20px; vertical-align: middle; margin-left: 6px;
        }
        .hero-card {
            background-color: #FFFFFF !important; border-radius: 20px; padding: 16px;
            box-shadow: 0 4px 18px rgba(15, 23, 42, 0.06);
            border: 1px solid #E2E8F0; text-align: center; margin-bottom: 10px;
        }
        .macro-box {
            background-color: #FFFFFF !important; border-radius: 14px; padding: 10px;
            border: 1px solid #E2E8F0; box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
            text-align: center;
        }
        .macro-bar-bg {
            background-color: #E2E8F0 !important; border-radius: 8px; height: 8px; width: 100%; margin-top: 6px; overflow: hidden;
        }
        .recipe-card {
            background-color: #FFFFFF !important; border-left: 5px solid #10B981;
            border-radius: 14px; padding: 13px; margin-bottom: 8px;
            box-shadow: 0 2px 10px rgba(15, 23, 42, 0.05); border-top: 1px solid #E2E8F0;
            border-right: 1px solid #E2E8F0; border-bottom: 1px solid #E2E8F0;
        }
        .carb-badge {
            background-color: #FEF3C7 !important; color: #B45309 !important;
            padding: 2px 7px; border-radius: 8px; font-size: 11px; font-weight: 800; margin-left: 6px;
        }
        div.stButton > button {
            width: 100%; border-radius: 12px; font-weight: 700; min-height: 40px;
            background-color: #FFFFFF !important; color: #0F172A !important;
            border: 1px solid #CBD5E1 !important; padding: 4px 8px !important;
        }
        div.stButton > button[kind="primary"] {
            background-color: #10B981 !important; border: none !important;
        }
        div.stButton > button[kind="primary"] p, div.stButton > button[kind="primary"] span {
            color: #FFFFFF !important;
        }
        .stTabs [data-baseweb="tab-list"] {
            background-color: #E2E8F0 !important; padding: 4px; border-radius: 12px; gap: 2px;
        }
        .stTabs [data-baseweb="tab"] {
            border-radius: 9px; font-weight: 700; font-size: 13px !important; padding: 6px 8px !important;
        }
        .stTabs [aria-selected="true"] {
            background-color: #FFFFFF !important; box-shadow: 0 2px 5px rgba(0,0,0,0.08);
        }
    </style>
    """,
      unsafe_allow_html=True,
  )
# === FIN DE ARCHIVO: estilos.py ===
