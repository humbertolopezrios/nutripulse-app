# === INICIO DE ARCHIVO: database.py ===
from datetime import date
import json
import os
from datos_cenas_snacks import CENAS_SNACKS
from datos_nutri import DESAYUNOS_COMIDAS
import streamlit as st

ARCHIVO_DB = "nutripulse_data.json"

CHECKLIST_DEFAULT = [
    {
        "tiempo": "Desayuno",
        "nombre": "Wrap de Huevo",
        "kcal": 460,
        "prot": 28,
        "carb": 38,
        "grasa": 21,
        "cumplida": False,
    },
    {
        "tiempo": "Comida",
        "nombre": "Yakimeshi de Pollo",
        "kcal": 580,
        "prot": 48,
        "carb": 54,
        "grasa": 18,
        "cumplida": False,
    },
    {
        "tiempo": "Cena",
        "nombre": "Tacos de Picadillo Magro",
        "kcal": 410,
        "prot": 28,
        "carb": 36,
        "grasa": 16,
        "cumplida": False,
    },
    {
        "tiempo": "Snack",
        "nombre": "Yogurt Griego y Frutos Rojos",
        "kcal": 250,
        "prot": 16,
        "carb": 22,
        "grasa": 10,
        "cumplida": False,
    },
]

ESTADO_INICIAL = {
    "fecha_activa": str(date.today()),
    "pendiente_ayer": None,
    "perfil": {"sexo": "Hombre", "edad": 30, "estatura_cm": 180},
    "metas_dias": {
        "Lunes": 2000,
        "Martes": 2000,
        "Miércoles": 2000,
        "Jueves": 2000,
        "Viernes": 2000,
        "Sábado": 3000,
        "Domingo": 3000,
    },
    "checklist_hoy": [dict(x) for x in CHECKLIST_DEFAULT],
    "consumo_extra_hoy": [],
    "entreno_hoy": [],
    "plan_semanal": {},
    "habitos": [
        {
            "nombre": "Creatina Monohidratada (5g)",
            "marca": "Genérica / Birdman",
            "kcal": 0,
            "prot": 0,
            "carb": 0,
            "grasa": 0,
            "hecho": False,
        },
        {
            "nombre": "Omega 3 (2 cápsulas)",
            "marca": "Genérica",
            "kcal": 20,
            "prot": 0,
            "carb": 0,
            "grasa": 2,
            "hecho": False,
        },
        {
            "nombre": "Jugo Verde Reset",
            "marca": "Casero",
            "kcal": 80,
            "prot": 2,
            "carb": 18,
            "grasa": 0,
            "hecho": False,
        },
        {
            "nombre": "2.5 Litros de Agua",
            "marca": "Natural",
            "kcal": 0,
            "prot": 0,
            "carb": 0,
            "grasa": 0,
            "hecho": False,
        },
    ],
    "recetas_custom": [],
    "historial_diario": [
        {
            "fecha": "2026-04-01",
            "kcal_in": 1980,
            "kcal_out": 380,
            "peso": 86.0,
        },
        {
            "fecha": "2026-04-03",
            "kcal_in": 2050,
            "kcal_out": 450,
            "peso": 85.8,
        },
        {
            "fecha": "2026-04-05",
            "kcal_in": 2920,
            "kcal_out": 600,
            "peso": 85.9,
        },
        {
            "fecha": "2026-04-06",
            "kcal_in": 1950,
            "kcal_out": 350,
            "peso": 85.7,
        },
    ],
    "bascula_history": [
        {
            "fecha": "2025-12-30",
            "peso": 86.20,
            "grasa_pct": 23.9,
            "musculo_kg": 61.2,
            "esq_kg": 37.5,
            "agua_kg": 48.1,
            "visceral": 7,
            "tmb": 1786,
            "score": 75,
            "imc": 26.6,
        },
        {
            "fecha": "2026-02-03",
            "peso": 84.60,
            "grasa_pct": 21.7,
            "musculo_kg": 61.9,
            "esq_kg": 37.9,
            "agua_kg": 48.6,
            "visceral": 6,
            "tmb": 1802,
            "score": 78,
            "imc": 26.1,
        },
        {
            "fecha": "2026-03-09",
            "peso": 85.90,
            "grasa_pct": 21.4,
            "musculo_kg": 63.0,
            "esq_kg": 38.7,
            "agua_kg": 49.5,
            "visceral": 6,
            "tmb": 1828,
            "score": 79,
            "imc": 26.5,
        },
        {
            "fecha": "2026-04-06",
            "peso": 85.70,
            "grasa_pct": 22.0,
            "musculo_kg": 62.3,
            "esq_kg": 38.2,
            "agua_kg": 48.9,
            "visceral": 7,
            "tmb": 1812,
            "score": 78,
            "imc": 26.5,
        },
    ],
}

def cargar_datos():
  if os.path.exists(ARCHIVO_DB):
    try:
      with open(ARCHIVO_DB, "r", encoding="utf-8") as f:
        data = json.load(f)
        for k, v in ESTADO_INICIAL.items():
          if k not in st.session_state:
            st.session_state[k] = data.get(k, v)
    except Exception:
      for k, v in ESTADO_INICIAL.items():
        if k not in st.session_state:
          st.session_state[k] = v
  else:
    for k, v in ESTADO_INICIAL.items():
      if k not in st.session_state:
        st.session_state[k] = v

  hoy_str = str(date.today())
  if st.session_state.fecha_activa != hoy_str:
    no_cumplidas = [
        c for c in st.session_state.checklist_hoy if not c["cumplida"]
    ]
    kcal_ayer = (
        sum(c["kcal"] for c in st.session_state.checklist_hoy if c["cumplida"])
        + sum(x["kcal"] for x in st.session_state.consumo_extra_hoy)
        + sum(h["kcal"] for h in st.session_state.habitos if h["hecho"])
    )
    ent_ayer = sum(e["kcal"] for e in st.session_state.entreno_hoy)

    # Si dejó comidas sin marcar ayer, activar revisión obligatoria antes de iniciar hoy
    if no_cumplidas and (kcal_ayer > 0 or len(no_cumplidas) < 4):
      st.session_state.pendiente_ayer = {
          "fecha": st.session_state.fecha_activa,
          "kcal_base": kcal_ayer,
          "entreno": ent_ayer,
          "faltantes": no_cumplidas,
      }
    elif kcal_ayer > 0 or ent_ayer > 0:
      st.session_state.historial_diario.append({
          "fecha": st.session_state.fecha_activa,
          "kcal_in": kcal_ayer,
          "kcal_out": ent_ayer,
          "peso": st.session_state.bascula_history[-1]["peso"],
      })

    st.session_state.checklist_hoy = [dict(x) for x in CHECKLIST_DEFAULT]
    st.session_state.consumo_extra_hoy = []
    st.session_state.entreno_hoy = []
    for h in st.session_state.habitos:
      h["hecho"] = False
    st.session_state.fecha_activa = hoy_str
    guardar_datos()

def guardar_datos():
  data = {k: st.session_state[k] for k in ESTADO_INICIAL.keys()}
  with open(ARCHIVO_DB, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

def obtener_todas_recetas():
  return DESAYUNOS_COMIDAS + CENAS_SNACKS + st.session_state.recetas_custom

# === FIN DE ARCHIVO: database.py ===