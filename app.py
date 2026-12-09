# === INICIO PARTE 1 DE 3: app.py ===
from datetime import date, datetime
import json, re
import urllib.request
from database import cargar_datos, guardar_datos, obtener_todas_recetas
from datos_nutri import ALIMENTOS_OFFLINE
from estilos import aplicar_estilos
from PIL import Image
import streamlit as st
from vistas_extra import mostrar_menus_y_chef, mostrar_progreso_y_plan

APP_NAME = "NutriPulse"
st.set_page_config(
    page_title=APP_NAME,
    page_icon="🥑",
    layout="centered",
    initial_sidebar_state="collapsed",
)
aplicar_estilos()
cargar_datos()

def limpiar_json_ia(texto):
  limpio = texto.strip()
  if "```" in limpio:
    limpio = re.sub(r"```(?:json)?", "", limpio).replace("```", "").strip()
  return json.loads(limpio)

def analizar_offline(texto):
  t = texto.lower()
  kcal = prot = carb = grasa = 0
  encontrados = []
  for pal in sorted(ALIMENTOS_OFFLINE.keys(), key=len, reverse=True):
    if pal in t:
      m = re.search(r"(\d+)\s*" + re.escape(pal), t)
      cant = int(m.group(1)) if m else 1
      vals = ALIMENTOS_OFFLINE[pal]
      kcal += vals[0] * cant
      prot += vals[1] * cant
      carb += vals[2] * cant
      grasa += vals[3] * cant
      encontrados.append(f"{cant}x {pal}")
      t = t.replace(pal, "")
  if kcal == 0:
    return {
        "nombre": texto[:35].capitalize(),
        "desglose": "Base offline (estimación estándar).",
        "kcal": 300,
        "prot": 12,
        "carb": 35,
        "grasa": 10,
    }
  return {
      "nombre": texto[:38].capitalize(),
      "desglose": "Base Offline: " + ", ".join(encontrados),
      "kcal": int(kcal),
      "prot": int(prot),
      "carb": int(carb),
      "grasa": int(grasa),
  }

st.markdown(
    f'<div class="app-header">🥑 {APP_NAME}<span'
    ' class="app-badge">PRO</span></div>',
    unsafe_allow_html=True,
)

if st.session_state.get("pendiente_ayer"):
  pend = st.session_state.pendiente_ayer
  st.warning(
      f"⚠️ **Revisión del día anterior ({pend['fecha']}):** Confirma estas"
      " comidas pendientes:"
  )
  for idx, item in enumerate(pend["faltantes"]):
    c_txt, c_si, c_no = st.columns([3, 1.2, 1.2])
    c_txt.markdown(
        f"**{item['tiempo']}:** {item['nombre']} (`{item['kcal']} kcal`)"
    )
    if c_si.button("✅ Sí", key=f"ayer_si_{idx}"):
      pend["kcal_base"] += item["kcal"]
      pend["faltantes"].pop(idx)
      guardar_datos()
      st.rerun()
    if c_no.button("❌ No", key=f"ayer_no_{idx}"):
      pend["faltantes"].pop(idx)
      guardar_datos()
      st.rerun()
  if not pend["faltantes"]:
    st.session_state.historial_diario.append({
        "fecha": pend["fecha"],
        "kcal_in": pend["kcal_base"],
        "kcal_out": pend["entreno"],
        "peso": st.session_state.bascula_history[-1]["peso"],
    })
    st.session_state.pendiente_ayer = None
    guardar_datos()
    st.rerun()
  st.stop()

with st.expander("🔑 Conectar IA (Gemini API Key)"):
  api_key = st.text_input("Gemini API Key:", type="password", key="api_key_main")

cfg_al = st.session_state.get(
    "alertas_cfg",
    {
        "comidas": True,
        "entreno": False,
        "bascula": False,
        "habitos": False,
        "estilo": "Recordatorio a hora fija",
    },
)
alertas_activas = cfg_al.get("estilo") != "Silencioso (Todo apagado)"

tab_hoy, tab_escaner, tab_menus, tab_entreno, tab_progreso = st.tabs(
    ["📊 Hoy", "📸 Escáner", "🍽️ Menús", "🏃‍♂️ Entreno", "⚖️ Progreso & Info"]
)
# === FIN PARTE 1 DE 3: app.py ===
# === INICIO PARTE 2A: app.py ===
with tab_hoy:
  dias_lista = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
  dia_activo = dias_lista[datetime.today().weekday()]

  c_d1, c_d2 = st.columns([2.3, 1.7])
  c_d1.markdown(f"### 📅 {dia_activo}")

  todas_recetas = obtener_todas_recetas()
  mapa_rec = {r["nombre"]: r for r in todas_recetas}
  reparto = {"Desayuno": 0.25, "Comida": 0.35, "Cena": 0.25, "Snack": 0.15}
  meta_total = st.session_state.metas_dias[dia_activo]

  sem_real = st.session_state.get("semana_real", {})
  info_dia_sem = sem_real.get(dia_activo, {"activo": True})

  es_dia_libre = not info_dia_sem.get("activo", True)
  toggle_libre = c_d2.toggle(
      "🌴 Día Libre",
      value=es_dia_libre,
      help="Pausa la dieta programada de hoy sin borrar lo que ya registraste",
      key=f"tgl_libre_{dia_activo}",
  )
  if toggle_libre != es_dia_libre:
    if "semana_real" not in st.session_state:
      st.session_state["semana_real"] = {}
    if dia_activo not in st.session_state["semana_real"]:
      st.session_state["semana_real"][dia_activo] = {}
    st.session_state["semana_real"][dia_activo]["activo"] = not toggle_libre
    guardar_datos()

  kcal_quemadas = sum(e["kcal"] for e in st.session_state.entreno_hoy)
  chk_kcal = sum(c["kcal"] for c in st.session_state.checklist_hoy if c["cumplida"])
  chk_prot = sum(c["prot"] for c in st.session_state.checklist_hoy if c["cumplida"])
  chk_carb = sum(c["carb"] for c in st.session_state.checklist_hoy if c["cumplida"])
  chk_grasa = sum(c["grasa"] for c in st.session_state.checklist_hoy if c["cumplida"])

  ext_kcal = sum(i["kcal"] for i in st.session_state.consumo_extra_hoy)
  ext_prot = sum(i["prot"] for i in st.session_state.consumo_extra_hoy)
  ext_carb = sum(i["carb"] for i in st.session_state.consumo_extra_hoy)
  ext_grasa = sum(i["grasa"] for i in st.session_state.consumo_extra_hoy)

  hab_kcal = sum(h["kcal"] for h in st.session_state.habitos if h["hecho"])
  hab_prot = sum(h["prot"] for h in st.session_state.habitos if h["hecho"])
  hab_carb = sum(h["carb"] for h in st.session_state.habitos if h["hecho"])
  hab_grasa = sum(h["grasa"] for h in st.session_state.habitos if h["hecho"])

  tk = chk_kcal + ext_kcal + hab_kcal
  tp = chk_prot + ext_prot + hab_prot
  tc = chk_carb + ext_carb + hab_carb
  tg = chk_grasa + ext_grasa + hab_grasa
  rest = meta_total - tk
  pct_kcal = min(int((tk / max(meta_total, 1)) * 100), 100)

  hora_alerta = st.session_state.get("hora_alerta", 20)
  pendientes_hoy = [c["tiempo"] for c in st.session_state.checklist_hoy if not c["cumplida"]]
  mostrar_aviso = (not toggle_libre) and alertas_activas and cfg_al.get("comidas") and pendientes_hoy
  if mostrar_aviso and (cfg_al.get("estilo") == "Suave (Solo al abrir app)" or datetime.now().hour >= hora_alerta):
    st.warning(f"⏰ **Pendientes hoy:** {', '.join(pendientes_hoy)}")

  bg_hero = "background: linear-gradient(135deg, #FFFBEB 0%, #FEF3C7 100%) !important; border: 2px solid #F59E0B !important;" if toggle_libre else ""
  titulo_hero = f"🌴 DÍA LIBRE ACTIVO ({dia_activo.upper()})" if toggle_libre else f"CALORÍAS CONSUMIDAS ({dia_activo.upper()})"

  st.markdown(
      f"""<div class="hero-card" style="{bg_hero}">
        <div style="font-size:11px; font-weight:800;">{titulo_hero}</div>
        <div style="font-size:38px; font-weight:900; color:{'#10B981' if rest >= 0 else '#EF4444'} !important;">{tk} <span style="font-size:16px; color:#64748B !important;">/ {meta_total} kcal</span></div>
        <div style="font-size:13px; margin-bottom:6px;">Disponibles: <b>{rest} kcal</b> • 🔥 Quemadas entreno: <b>{kcal_quemadas} kcal</b></div>
        <div class="macro-bar-bg"><div style="background:{'#F59E0B' if toggle_libre else ('#10B981' if rest >= 0 else '#EF4444')}; width:{pct_kcal}%; height:100%;"></div></div>
    </div>""",
      unsafe_allow_html=True,
  )

  c1, c2, c3 = st.columns(3)
  c1.markdown(f"""<div class="macro-box"><div style="font-size:11px; font-weight:700;">🥩 Proteína</div><div style="font-size:20px; font-weight:800; color:#3B82F6 !important;">{tp}g</div></div>""", unsafe_allow_html=True)
  c2.markdown(f"""<div class="macro-box"><div style="font-size:11px; font-weight:700;">🍚 Carbs</div><div style="font-size:20px; font-weight:800; color:#F59E0B !important;">{tc}g</div></div>""", unsafe_allow_html=True)
  c3.markdown(f"""<div class="macro-box"><div style="font-size:11px; font-weight:700;">🥑 Grasas</div><div style="font-size:20px; font-weight:800; color:#EC4899 !important;">{tg}g</div></div>""", unsafe_allow_html=True)

  if toggle_libre:
    st.warning("🌴 **Menú programado pausado por hoy.** Registra directamente abajo o con el **Escáner** todo lo que comas para mantener real tu historial.")
    cumplidas_prev = [c for c in st.session_state.checklist_hoy if c["cumplida"]]
    if cumplidas_prev:
      for c_p in cumplidas_prev:
        st.caption(f"✅ Conservado de tu plan: **{c_p['tiempo']}** ({c_p['nombre']} — {c_p['kcal']} kcal)")
  else:
    st.markdown("#### ✅ Comidas del Día")
    for idx, c_item in enumerate(st.session_state.checklist_hoy):
      meta_c_item = round(meta_total * reparto.get(c_item["tiempo"], 0.25))
      kcal_aj = c_item["kcal"] if c_item.get("editado") else max(c_item["kcal"], meta_c_item)
      col_chk, col_ed, col_chg = st.columns([4.2, 0.9, 0.9])
      marcado = col_chk.checkbox(f"**{c_item['tiempo']}:** {c_item['nombre']} ({kcal_aj} kcal)", value=c_item["cumplida"], key=f"chk_meal_{idx}")
      if marcado != c_item["cumplida"]:
        f_aj = kcal_aj / max(c_item["kcal"], 1)
        st.session_state.checklist_hoy[idx].update({
            "cumplida": marcado, "kcal": kcal_aj,
            "prot": round(c_item["prot"] * f_aj), "carb": round(c_item["carb"] * f_aj), "grasa": round(c_item["grasa"] * f_aj),
        })
        guardar_datos()
        st.rerun()
      if col_ed.button("✏️", key=f"btn_ed_{idx}"):
        st.session_state.pop("cambiando_idx", None)
        st.session_state["editando_idx"] = idx
      if col_chg.button("🔄", key=f"btn_chg_{idx}"):
        st.session_state.pop("editando_idx", None)
        st.session_state["cambiando_idx"] = idx
# === FIN PARTE 2A: app.py ===
# === INICIO PARTE 2B: app.py ===
  if "editando_idx" in st.session_state:
    i_ed = st.session_state["editando_idx"]
    item_ed = st.session_state.checklist_hoy[i_ed]
    nom_base = item_ed["nombre"].split(" (")[0]
    rec_orig = mapa_rec.get(nom_base, {})
    ings_base = item_ed.get("ings_custom", rec_orig.get("items_compra", {"Porción completa (pza)": 1.0}))

    st.info(f"✏️ **{nom_base}:** `1.0`=entera • `0.5`=media • `0.25`=cuarto • `0`=quitar")
    nuevos_ings = {}
    cols_ing = st.columns(2)
    for k_i, (ing_nom, cant_val) in enumerate(ings_base.items()):
      paso = 10.0 if "(g)" in ing_nom else 0.25
      nuevos_ings[ing_nom] = cols_ing[k_i % 2].number_input(ing_nom, 0.0, value=float(cant_val), step=paso, key=f"ed_{i_ed}_{k_i}")

    extra_ing = st.text_input("➕ Extra (opcional):", placeholder="Ej. 1 huevo, 0.5 aguacate", key=f"ext_{i_ed}")
    c_sv, c_cn = st.columns(2)
    if c_sv.button("💾 Guardar", type="primary", key="btn_save_ed"):
      orig_d = rec_orig.get("items_compra", ings_base)
      ratios = [nuevos_ings.get(k, 0.0) / v for k, v in orig_d.items() if v > 0]
      fp = sum(ratios) / len(ratios) if ratios else 1.0
      kn = round(rec_orig.get("kcal", item_ed["kcal"]) * fp)
      pn = round(rec_orig.get("prot", item_ed["prot"]) * fp)
      cn = round(rec_orig.get("carb", item_ed["carb"]) * fp)
      gn = round(rec_orig.get("grasa", item_ed["grasa"]) * fp)
      if extra_ing:
        ec = analizar_offline(extra_ing)
        kn += ec["kcal"]; pn += ec["prot"]; cn += ec["carb"]; gn += ec["grasa"]
      st.session_state.checklist_hoy[i_ed].update({
          "nombre": f"{nom_base} (Editado)", "kcal": kn, "prot": pn, "carb": cn, "grasa": gn,
          "ings_custom": nuevos_ings, "editado": True,
      })
      del st.session_state["editando_idx"]
      guardar_datos()
      st.rerun()
    if c_cn.button("Cancelar", key="btn_cancel_ed"):
      del st.session_state["editando_idx"]
      st.rerun()

  if "cambiando_idx" in st.session_state:
    i_chg = st.session_state["cambiando_idx"]
    t_obj = st.session_state.checklist_hoy[i_chg]["tiempo"]
    opts_t = [r for r in todas_recetas if r["tiempo"] == t_obj]
    sel_nueva = st.selectbox(f"Cambiar {t_obj} por:", [r["nombre"] for r in opts_t], key="sel_swap")
    c_sw1, c_sw2 = st.columns(2)
    if c_sw1.button("✅ Confirmar", type="primary", key="btn_conf_swap"):
      rn = next(r for r in opts_t if r["nombre"] == sel_nueva)
      st.session_state.checklist_hoy[i_chg] = {
          "tiempo": t_obj, "nombre": rn["nombre"], "kcal": rn["kcal"],
          "prot": rn["prot"], "carb": rn["carb"], "grasa": rn["grasa"], "cumplida": False,
      }
      del st.session_state["cambiando_idx"]
      guardar_datos()
      st.rerun()
    if c_sw2.button("Cancelar", key="btn_cancel_swap"):
      del st.session_state["cambiando_idx"]
      st.rerun()

  with st.expander("➕ Agregar comida manual / rápida"):
    m_nom = st.text_input("¿Qué comiste?", placeholder="Ej. 2 tacos de asada o 1 manzana", key="in_man_nom")
    m_kcal = st.number_input("Calorías (0 = automático):", 0, 2000, 0, 10, key="in_man_kcal")
    if st.button("➕ Sumar al Día", type="primary", key="btn_add_man") and m_nom:
      calc_m = analizar_offline(m_nom)
      st.session_state.consumo_extra_hoy.append({
          "tiempo": "Manual", "nombre": calc_m["nombre"],
          "kcal": int(m_kcal) if m_kcal > 0 else calc_m["kcal"],
          "prot": calc_m["prot"], "carb": calc_m["carb"], "grasa": calc_m["grasa"],
      })
      guardar_datos()
      st.rerun()

  if st.session_state.consumo_extra_hoy:
    for idx, item in enumerate(st.session_state.consumo_extra_hoy):
      ci, cd = st.columns([5, 1])
      ci.markdown(f"• **{item['nombre']}** — `{item['kcal']} kcal`")
      if cd.button("🗑️", key=f"del_ext_{idx}"):
        st.session_state.consumo_extra_hoy.pop(idx)
        guardar_datos()
        st.rerun()

  with st.expander("⚡ Hábitos & Suplementos"):
    for idx, h in enumerate(st.session_state.habitos):
      c_chk, c_del = st.columns([5, 1])
      lbl = f"{h['nombre']} ({h['marca']}) — {h['kcal']} kcal" if h["kcal"] > 0 else f"{h['nombre']}"
      nuevo_est = c_chk.checkbox(lbl, value=h["hecho"], key=f"hab_{idx}")
      if nuevo_est != h["hecho"]:
        st.session_state.habitos[idx]["hecho"] = nuevo_est
        guardar_datos()
        st.rerun()
      if c_del.button("🗑️", key=f"del_h_{idx}"):
        st.session_state.habitos.pop(idx)
        guardar_datos()
        st.rerun()
# === FIN PARTE 2B: app.py ===
# === INICIO PARTE 3 DE 3: app.py ===
with tab_escaner:
  st.subheader("📸 Escáner Inteligente")
  modo = st.radio(
      "Método:",
      ["📷 Foto Platillo / Etiqueta (IA)", "🏷️ Código Barras"],
      horizontal=True,
      key="rad_esc",
  )
  if "Foto" in modo:
    foto = st.file_uploader(
        "Sube foto del platillo o tabla nutrimental",
        type=["jpg", "jpeg", "png"],
        key="u_foto",
    )
    if foto and st.button("⚡ Analizar con IA", type="primary", key="btn_f_ia"):
      if not api_key:
        st.warning("Conecta tu Gemini API Key arriba para analizar fotos con IA.")
      else:
        try:
          from google import genai
          cl = genai.Client(api_key=api_key)
          prompt_foto = 'Analiza esta comida o tabla nutrimental y responde SOLO JSON válido: {"nombre":"Nombre platillo","desglose":"Ingredientes o porción estimada","kcal":500,"prot":25,"carb":55,"grasa":18}'
          resp = cl.models.generate_content(
              model="gemini-2.5-flash", contents=[prompt_foto, Image.open(foto)]
          )
          st.session_state.ultima_ia = limpiar_json_ia(resp.text)
        except Exception as e:
          st.error(f"Error analizando foto: {e}")
  else:
    c_bc1, c_bc2 = st.columns(2)
    foto_bc = c_bc1.file_uploader("Foto código", type=["jpg", "png"], key="u_bc")
    num_bc = c_bc2.text_input("O número:", placeholder="7501055300075", key="n_bc")
    if st.button("🔍 Buscar Producto", type="primary", key="btn_bc"):
      cod = num_bc.strip()
      if foto_bc and not cod and api_key:
        from google import genai
        cl = genai.Client(api_key=api_key)
        cod = cl.models.generate_content(
            model="gemini-2.5-flash",
            contents=["Solo los dígitos del código de barras.", Image.open(foto_bc)],
        ).text.strip()
      if cod:
        try:
          url_off = f"https://openfoodfacts.org{cod}.json"
          req = urllib.request.Request(url_off, headers={"User-Agent": "NutriPulse/1.0"})
          doff = json.loads(urllib.request.urlopen(req, timeout=8).read().decode())
          if doff.get("status") == 1:
            p = doff["product"]
            n = p.get("nutriments", {})
            st.session_state.ultima_ia = {
                "nombre": f"{p.get('product_name_es', p.get('product_name', cod))} ({p.get('brands', '')})".strip(" ()"),
                "desglose": f"Código #{cod}",
                "kcal": round(n.get("energy-kcal_serving", n.get("energy-kcal_100g", 0))),
                "prot": round(n.get("proteins_serving", n.get("proteins_100g", 0))),
                "carb": round(n.get("carbohydrates_serving", n.get("carbohydrates_100g", 0))),
                "grasa": round(n.get("fat_serving", n.get("fat_100g", 0))),
            }
          else:
            st.error("Producto no encontrado.")
        except Exception:
          st.error("Error de red.")

  if st.session_state.get("ultima_ia"):
    res = st.session_state.ultima_ia
    st.markdown(f"""<div class="recipe-card"><b>{res['nombre']}</b><br><small>{res['desglose']}</small><br><b style="color:#059669 !important;">🔥 {res['kcal']} kcal | P:{res['prot']}g C:{res['carb']}g G:{res['grasa']}g</b></div>""", unsafe_allow_html=True)
    if st.button("✅ Sumar a Hoy", key="btn_sum_ia"):
      st.session_state.consumo_extra_hoy.append({
          "tiempo": "Escáner",
          "nombre": res["nombre"],
          "kcal": int(res["kcal"]),
          "prot": int(res["prot"]),
          "carb": int(res["carb"]),
          "grasa": int(res["grasa"]),
      })
      guardar_datos()
      del st.session_state.ultima_ia
      st.rerun()

with tab_menus:
  mostrar_menus_y_chef(api_key)

with tab_entreno:
  if alertas_activas and cfg_al.get("entreno") and not st.session_state.entreno_hoy:
    st.info("🏃‍♂️ Recordatorio: Aún no registras tu sesión de hoy.")
  st.markdown(
      f"""<div class="hero-card"><div style="font-size:11px; font-weight:700;">GASTO POR ENTRENO HOY</div>
        <div style="font-size:34px; font-weight:900; color:#3B82F6 !important;">{kcal_quemadas} <span style="font-size:15px;">kcal</span></div></div>""",
      unsafe_allow_html=True,
  )
  presets = {
      "🏋️‍♂️ Pesas / Fuerza (60m) — 350 kcal": 350,
      "🏃‍♂️ adidas Running 5K — 380 kcal": 380,
      "🏃‍♂️ adidas Running 10K — 750 kcal": 750,
      "🔥 Pesas + HIIT (45m) — 450 kcal": 450,
  }
  sel_e = st.selectbox("Actividad:", list(presets.keys()), key="sel_ent_tab")
  c_e1, c_e2 = st.columns(2)
  kcal_ce = c_e1.number_input("Calorías adidas app:", 0, value=presets[sel_e], step=10, key="in_k_ent")
  if c_e2.button("➕ Registrar", type="primary", key="btn_add_ent"):
    st.session_state.entreno_hoy.append({
        "actividad": sel_e.split(" — ")[0],
        "kcal": int(kcal_ce),
        "hora": datetime.now().strftime("%H:%M"),
    })
    guardar_datos()
    st.rerun()
  for idx, e in enumerate(st.session_state.entreno_hoy):
    ce, cde = st.columns([5, 1])
    ce.markdown(f"✅ **{e['actividad']}** ({e.get('hora', 'Hoy')}) — `{e['kcal']} kcal`")
    if cde.button("🗑️", key=f"del_ent_{idx}"):
      st.session_state.entreno_hoy.pop(idx)
      guardar_datos()
      st.rerun()

with tab_progreso:
  if alertas_activas and cfg_al.get("bascula"):
    st.info("⚖️ Recordatorio: Recuerda registrar tu pesaje semanal.")
  mostrar_progreso_y_plan(api_key)
# === FIN PARTE 3 DE 3: app.py ===
