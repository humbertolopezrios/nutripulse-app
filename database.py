# === INICIO BLOQUE 1 DE 3: database.py ===
from datetime import date, timedelta
import json
import os
import urllib.request
import streamlit as st

ARCHIVO_DATOS = "nutripulse_data.json"
USUARIO_ID = "humberto_principal"

RECETAS_BASE = [
    {
        "tiempo": "Desayuno",
        "nombre": "Huevos Revueltos con Espinaca y Pan Integral",
        "kcal": 500, "prot": 32, "carb": 46, "grasa": 20, "carb_load": False,
        "ingredientes": "2 huevos, 2 claras, 1 taza espinaca, 2 rebanadas pan integral, 1/3 aguacate.",
        "preparacion": "1. Bate los huevos con claras.\n2. Saltea espinaca y cocina el huevo 3 min.\n3. Sirve con pan tostado y aguacate.",
        "items_compra": {"Huevo entero (pza)": 2, "Pan integral (reb)": 2, "Aguacate (pza)": 0.33},
    },
    {
        "tiempo": "Comida",
        "nombre": "Fajitas de Pollo a la Plancha con Arroz y Aguacate",
        "kcal": 700, "prot": 56, "carb": 68, "grasa": 22, "carb_load": False,
        "ingredientes": "180g pechuga pollo, 3/4 taza arroz, 1 taza pimiento y cebolla, 2 tortillas maíz, 1/3 aguacate.",
        "preparacion": "1. Sazona el pollo y cocina en sartén caliente 6 min.\n2. Agrega pimientos y saltea 3 min.\n3. Sirve con arroz, tortillas y aguacate.",
        "items_compra": {"Pechuga de pollo (g)": 180, "Arroz cocido (taza)": 0.75, "Tortilla de maíz (pza)": 2, "Aguacate (pza)": 0.33},
    },
    {
        "tiempo": "Cena",
        "nombre": "Tacos de Picadillo Magro con Guacamole",
        "kcal": 500, "prot": 38, "carb": 44, "grasa": 19, "carb_load": False,
        "ingredientes": "150g carne molida 95/5, 3 tortillas maíz, 1/2 taza calabacita, 1/3 aguacate.",
        "preparacion": "1. Cocina la carne molida 6 min.\n2. Agrega calabacita picada y tapa 4 min.\n3. Sirve en tortillas con guacamole.",
        "items_compra": {"Carne molida magra (g)": 150, "Tortilla de maíz (pza)": 3, "Aguacate (pza)": 0.33},
    },
    {
        "tiempo": "Snack",
        "nombre": "Yogurt Griego con Frutos Rojos y Almendras",
        "kcal": 300, "prot": 22, "carb": 26, "grasa": 12, "carb_load": False,
        "ingredientes": "1 taza yogurt griego sin azúcar, 1/2 taza frutos rojos, 12 almendras.",
        "preparacion": "1. Sirve el yogurt frío.\n2. Agrega frutos rojos y almendras encima.",
        "items_compra": {"Yogurt griego (taza)": 1, "Frutos rojos (taza)": 0.5, "Almendras (pza)": 12},
    },
]

def obtener_todas_recetas():
  return RECETAS_BASE + st.session_state.get("recetas_custom", [])
# === FIN BLOQUE 1 DE 3: database.py ===
# === INICIO BLOQUE 2 DE 3: database.py ===
def _supa_headers():
  try:
    url = st.secrets.get("SUPABASE_URL", "").rstrip("/")
    key = st.secrets.get("SUPABASE_KEY", "")
    if url and key:
      return url, {
          "apikey": key,
          "Authorization": f"Bearer {key}",
          "Content-Type": "application/json",
          "Prefer": "resolution=merge-duplicates",
      }
  except Exception:
    pass
  return "", None

def _leer_supabase():
  url, headers = _supa_headers()
  if not url:
    return None
  try:
    req = urllib.request.Request(
        f"{url}/rest/v1/app_storage?usuario_id=eq.{USUARIO_ID}&select=datos_json",
        headers=headers,
    )
    resp = json.loads(urllib.request.urlopen(req, timeout=6).read().decode())
    if resp and len(resp) > 0:
      return resp[0].get("datos_json")
  except Exception:
    pass
  return None

def _guardar_supabase(payload):
  url, headers = _supa_headers()
  if not url:
    return
  try:
    body = json.dumps(
        [{"usuario_id": USUARIO_ID, "datos_json": payload}]
    ).encode("utf-8")
    req = urllib.request.Request(
        f"{url}/rest/v1/app_storage?on_conflict=usuario_id",
        data=body,
        headers=headers,
        method="POST",
    )
    urllib.request.urlopen(req, timeout=6)
  except Exception:
    pass
# === FIN BLOQUE 2 DE 3: database.py ===
# === INICIO BLOQUE 3 DE 3: database.py ===
def cargar_datos():
  if "datos_cargados" in st.session_state:
    return

  datos_nube = _leer_supabase()
  if datos_nube:
    for k, v in datos_nube.items():
      st.session_state[k] = v
  elif os.path.exists(ARCHIVO_DATOS):
    try:
      with open(ARCHIVO_DATOS, "r", encoding="utf-8") as f:
        for k, v in json.load(f).items():
          st.session_state[k] = v
    except Exception:
      pass

  hoy_str = str(date.today())
  if "fecha_activa" not in st.session_state:
    st.session_state["fecha_activa"] = hoy_str

  defaults = {
      "perfil": {"sexo": "Hombre", "edad": 35, "estatura_cm": 173},
      "metas_dias": {"Lunes": 2000, "Martes": 2000, "Miércoles": 2000, "Jueves": 2000, "Viernes": 2000, "Sábado": 3000, "Domingo": 3000},
      "checklist_hoy": [
          {"tiempo": "Desayuno", "nombre": "Huevos Revueltos con Espinaca y Pan Integral", "kcal": 500, "prot": 32, "carb": 46, "grasa": 20, "cumplida": False},
          {"tiempo": "Comida", "nombre": "Fajitas de Pollo a la Plancha con Arroz y Aguacate", "kcal": 700, "prot": 56, "carb": 68, "grasa": 22, "cumplida": False},
          {"tiempo": "Cena", "nombre": "Tacos de Picadillo Magro con Guacamole", "kcal": 500, "prot": 38, "carb": 44, "grasa": 19, "cumplida": False},
          {"tiempo": "Snack", "nombre": "Yogurt Griego con Frutos Rojos y Almendras", "kcal": 300, "prot": 22, "carb": 26, "grasa": 12, "cumplida": False},
      ],
      "consumo_extra_hoy": [],
      "entreno_hoy": [],
      "habitos": [
          {"nombre": "Creatina Monohidratada 5g", "marca": "Birdman", "kcal": 0, "prot": 0, "carb": 0, "grasa": 0, "hecho": False},
          {"nombre": "Meta Agua 3.0 Litros", "marca": "Hidratación", "kcal": 0, "prot": 0, "carb": 0, "grasa": 0, "hecho": False},
          {"nombre": "Café Americano / Pre-Entreno", "marca": "Sin azúcar", "kcal": 5, "prot": 0, "carb": 1, "grasa": 0, "hecho": False},
      ],
      "bascula_history": [
          {"fecha": "2026-03-01", "peso": 87.20, "grasa_pct": 23.4, "musculo_kg": 63.1, "esq_kg": 37.8, "agua_kg": 48.2, "visceral": 7, "tmb": 1825, "score": 76, "imc": 29.1},
          {"fecha": "2026-04-06", "peso": 85.70, "grasa_pct": 22.0, "musculo_kg": 63.5, "esq_kg": 38.2, "agua_kg": 48.9, "visceral": 6, "tmb": 1842, "score": 78, "imc": 28.6},
      ],
      "historial_diario": [
          {"fecha": str(date.today() - timedelta(days=3)), "kcal_in": 1950, "kcal_out": 420, "peso": 86.2},
          {"fecha": str(date.today() - timedelta(days=2)), "kcal_in": 2010, "kcal_out": 350, "peso": 86.0},
          {"fecha": str(date.today() - timedelta(days=1)), "kcal_in": 2950, "kcal_out": 650, "peso": 85.9},
          {"fecha": hoy_str, "kcal_in": 1980, "kcal_out": 380, "peso": 85.7},
      ],
      "recetas_custom": [],
      "recetas_ocultas": [],
      "plan_semanal": {},
      "lista_super_actual": {},
  }
  for k, v in defaults.items():
    if k not in st.session_state:
      st.session_state[k] = v

  if st.session_state["fecha_activa"] != hoy_str:
    faltantes = [c for c in st.session_state["checklist_hoy"] if not c["cumplida"]]
    kcal_base = sum(c["kcal"] for c in st.session_state["checklist_hoy"] if c["cumplida"]) + sum(i["kcal"] for i in st.session_state["consumo_extra_hoy"])
    entreno_ayer = sum(e["kcal"] for e in st.session_state["entreno_hoy"])
    if faltantes:
      st.session_state["pendiente_ayer"] = {"fecha": st.session_state["fecha_activa"], "faltantes": faltantes, "kcal_base": kcal_base, "entreno": entreno_ayer}
    else:
      st.session_state["historial_diario"].append({"fecha": st.session_state["fecha_activa"], "kcal_in": kcal_base, "kcal_out": entreno_ayer, "peso": st.session_state["bascula_history"][-1]["peso"]})
    st.session_state["fecha_activa"] = hoy_str
    for c in st.session_state["checklist_hoy"]:
      c["cumplida"] = False
    st.session_state["consumo_extra_hoy"] = []
    st.session_state["entreno_hoy"] = []
    for h in st.session_state["habitos"]:
      h["hecho"] = False
    guardar_datos()

  st.session_state["datos_cargados"] = True

def guardar_datos():
  claves = [
      "fecha_activa", "perfil", "metas_dias", "checklist_hoy", "consumo_extra_hoy",
      "entreno_hoy", "habitos", "bascula_history", "historial_diario", "recetas_custom",
      "recetas_ocultas", "plan_semanal", "lista_super_actual", "pendiente_ayer",
      "semana_real", "en_despensa", "alertas_cfg", "hora_alerta",
  ]
  data = {k: st.session_state[k] for k in claves if k in st.session_state}
  with open(ARCHIVO_DATOS, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
  _guardar_supabase(data)
# === FIN BLOQUE 3 DE 3: database.py ===
