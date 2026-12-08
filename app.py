# === INICIO BLOQUE 1 DE 3: app.py ===
from datetime import date, datetime
import json, re
import urllib.request
from database import cargar_datos, guardar_datos, obtener_todas_recetas
from datos_nutri import ALIMENTOS_OFFLINE
from estilos import aplicar_estilos
from PIL import Image
import streamlit as st
from vistas_extra import mostrar_plan, mostrar_planificador_y_menus, mostrar_progreso_y_bascula

APP_NAME = "NutriPulse"
st.set_page_config(
    page_title=APP_NAME,
    page_icon="🥑",
    layout="centered",
    initial_sidebar_state="collapsed",
)
aplicar_estilos()
cargar_datos()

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
      f"⚠️ **Revisión del día anterior ({pend['fecha']}):** Antes de empezar"
      " hoy, confirma qué pasó con estas comidas que quedaron sin marcar:"
  )
  for idx, item in enumerate(pend["faltantes"]):
    c_txt, c_si, c_no = st.columns([3, 1.2, 1.2])
    c_txt.markdown(
        f"**{item['tiempo']}:** {item['nombre']} (`{item['kcal']} kcal`)"
    )
    if c_si.button("✅ Sí la comí", key=f"ayer_si_{idx}"):
      pend["kcal_base"] += item["kcal"]
      pend["faltantes"].pop(idx)
      guardar_datos()
      st.rerun()
    if c_no.button("❌ No la comí", key=f"ayer_no_{idx}"):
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

with st.expander("🔑 Conectar IA en la Nube (Opcional)"):
  api_key = st.text_input("Gemini API Key:", type="password", key="api_key_main")

tab_hoy, tab_entreno, tab_escaner, tab_menu, tab_renpho, tab_config = st.tabs([
    "📊 Hoy",
    "🏃‍♂️ Entreno",
    "📸 Escáner",
    "🛒 Menús",
    "⚖️ Progreso",
    "⚙️ Plan",
])
# === FIN BLOQUE 1 DE 3: app.py ===
# === INICIO BLOQUE 2 DE 3: app.py ===
with tab_hoy:
  dias_lista = [
      "Lunes",
      "Martes",
      "Miércoles",
      "Jueves",
      "Viernes",
      "Sábado",
      "Domingo",
  ]
  dia_hoy_nombre = dias_lista[datetime.today().weekday()]
  dia_activo = st.selectbox(
      "📅 Día activo:",
      dias_lista,
      index=dias_lista.index(dia_hoy_nombre),
      key="sel_dia_activo",
  )

  meta_total = st.session_state.metas_dias[dia_activo]
  kcal_quemadas = sum(e["kcal"] for e in st.session_state.entreno_hoy)

  chk_kcal = sum(
      c["kcal"] for c in st.session_state.checklist_hoy if c["cumplida"]
  )
  chk_prot = sum(
      c["prot"] for c in st.session_state.checklist_hoy if c["cumplida"]
  )
  chk_carb = sum(
      c["carb"] for c in st.session_state.checklist_hoy if c["cumplida"]
  )
  chk_grasa = sum(
      c["grasa"] for c in st.session_state.checklist_hoy if c["cumplida"]
  )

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
  pendientes_hoy = [
      c["tiempo"] for c in st.session_state.checklist_hoy if not c["cumplida"]
  ]
  if datetime.now().hour >= hora_alerta and pendientes_hoy:
    st.warning(
        f"⏰ **Recordatorio ({hora_alerta}:00 hrs):** Aún tienes sin marcar:"
        f" **{', '.join(pendientes_hoy)}**."
    )

  st.markdown(
      f"""<div class="hero-card">
        <div style="color:#64748B; font-size:12px; font-weight:700;">PRESUPUESTO DE COMIDA RESTANTE ({dia_activo.upper()})</div>
        <div style="font-size:40px; font-weight:900; color:{'#10B981' if rest >= 0 else '#EF4444'};">{rest} <span style="font-size:16px; color:#64748B;">kcal</span></div>
        <div style="color:#0F172A; font-size:14px; margin-bottom:8px;">Consumidas: <b>{tk} kcal</b> de {meta_total} kcal • 🔥 Quemadas hoy: <b>{kcal_quemadas} kcal</b></div>
        <div class="macro-bar-bg"><div style="background:#10B981; width:{pct_kcal}%; height:100%;"></div></div>
    </div>""",
      unsafe_allow_html=True,
  )

  c1, c2, c3 = st.columns(3)
  c1.markdown(
      f"""<div class="macro-box"><div style="font-size:12px; color:#64748B; font-weight:700;">🥩 Proteína</div><div style="font-size:22px; font-weight:800; color:#3B82F6;">{tp}g</div><div style="font-size:11px; color:#94A3B8;">Consumida hoy</div></div>""",
      unsafe_allow_html=True,
  )
  c2.markdown(
      f"""<div class="macro-box"><div style="font-size:12px; color:#64748B; font-weight:700;">🍚 Carbs</div><div style="font-size:22px; font-weight:800; color:#F59E0B;">{tc}g</div><div style="font-size:11px; color:#94A3B8;">Consumidos hoy</div></div>""",
      unsafe_allow_html=True,
  )
  c3.markdown(
      f"""<div class="macro-box"><div style="font-size:12px; color:#64748B; font-weight:700;">🥑 Grasas</div><div style="font-size:22px; font-weight:800; color:#EC4899;">{tg}g</div><div style="font-size:11px; color:#94A3B8;">Consumidas hoy</div></div>""",
      unsafe_allow_html=True,
  )

  st.divider()
  st.subheader("✅ Checklist de Comidas de Hoy")
  todas_recetas = obtener_todas_recetas()
  mapa_rec = {r["nombre"]: r for r in todas_recetas}
  reparto = {"Desayuno": 0.25, "Comida": 0.35, "Cena": 0.25, "Snack": 0.15}

  for idx, c_item in enumerate(st.session_state.checklist_hoy):
    meta_c_item = round(meta_total * reparto.get(c_item["tiempo"], 0.25))
    kcal_ajustada = (
        c_item["kcal"]
        if c_item.get("editado")
        else max(c_item["kcal"], meta_c_item)
    )
    col_chk, col_ed, col_chg = st.columns([4.2, 0.9, 0.9])
    marcado = col_chk.checkbox(
        f"**{c_item['tiempo']}:** {c_item['nombre']} ({kcal_ajustada} kcal)",
        value=c_item["cumplida"],
        key=f"chk_meal_{idx}",
    )
    if marcado != c_item["cumplida"]:
      factor = kcal_ajustada / max(c_item["kcal"], 1)
      st.session_state.checklist_hoy[idx]["cumplida"] = marcado
      st.session_state.checklist_hoy[idx]["kcal"] = kcal_ajustada
      st.session_state.checklist_hoy[idx]["prot"] = round(
          c_item["prot"] * factor
      )
      st.session_state.checklist_hoy[idx]["carb"] = round(
          c_item["carb"] * factor
      )
      st.session_state.checklist_hoy[idx]["grasa"] = round(
          c_item["grasa"] * factor
      )
      guardar_datos()
      st.rerun()
    if col_ed.button(
        "✏️", help="Editar porción de cada ingrediente", key=f"btn_ed_{idx}"
    ):
      st.session_state["editando_idx"] = idx
    if col_chg.button(
        "🔄", help="Cambiar por otro platillo", key=f"btn_chg_{idx}"
    ):
      st.session_state["cambiando_idx"] = idx

  # EDITOR POR INGREDIENTE INDIVIDUAL (1 = entera, 0.5 = media, 0.25 = cuarto, 0 = quitar)
  if "editando_idx" in st.session_state:
    i_ed = st.session_state["editando_idx"]
    item_ed = st.session_state.checklist_hoy[i_ed]
    nombre_base = item_ed["nombre"].split(" (")[0]
    rec_orig = mapa_rec.get(nombre_base, {})
    ings_base = item_ed.get(
        "ings_custom",
        rec_orig.get("items_compra", {"Porción completa (pza)": 1.0}),
    )

    st.info(
        f"✏️ **Ingredientes de {item_ed['tiempo']}: {nombre_base}**\n\n*Guía:"
        " `1.0` = pieza/taza entera • `0.5` = media • `0.25` = un cuarto •"
        " `0` = quitar ingrediente*"
    )
    nuevos_ings = {}
    cols_ing = st.columns(2)
    for k_i, (ing_nom, cant_val) in enumerate(ings_base.items()):
      paso = 10.0 if "(g)" in ing_nom else 0.25
      nuevos_ings[ing_nom] = cols_ing[k_i % 2].number_input(
          ing_nom,
          min_value=0.0,
          value=float(cant_val),
          step=paso,
          key=f"ing_ed_{i_ed}_{k_i}",
      )

    extra_ing = st.text_input(
        "➕ ¿Agregaste algún ingrediente extra? (Opcional):",
        placeholder="Ej. 1 huevo, 1 tortilla, 0.5 aguacate",
        key=f"ing_ext_{i_ed}",
    )

    c_sv, c_cn = st.columns(2)
    if c_sv.button(
        "💾 Recalcular y Guardar", type="primary", key="btn_save_ed"
    ):
      orig_dict = rec_orig.get("items_compra", ings_base)
      ratios = []
      for k_nom, v_orig in orig_dict.items():
        if v_orig > 0:
          ratios.append(nuevos_ings.get(k_nom, 0.0) / v_orig)
      factor_promedio = sum(ratios) / len(ratios) if ratios else 1.0

      kcal_n = round(rec_orig.get("kcal", item_ed["kcal"]) * factor_promedio)
      prot_n = round(rec_orig.get("prot", item_ed["prot"]) * factor_promedio)
      carb_n = round(rec_orig.get("carb", item_ed["carb"]) * factor_promedio)
      grasa_n = round(rec_orig.get("grasa", item_ed["grasa"]) * factor_promedio)

      if extra_ing:
        ext_calc = analizar_offline(extra_ing)
        kcal_n += ext_calc["kcal"]
        prot_n += ext_calc["prot"]
        carb_n += ext_calc["carb"]
        grasa_n += ext_calc["grasa"]

      st.session_state.checklist_hoy[i_ed].update({
          "nombre": f"{nombre_base} (Editado)",
          "kcal": kcal_n,
          "prot": prot_n,
          "carb": carb_n,
          "grasa": grasa_n,
          "ings_custom": nuevos_ings,
          "editado": True,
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
    sel_nueva = st.selectbox(
        f"Elige nuevo {t_obj}:",
        [r["nombre"] for r in opts_t],
        key="sel_swap_meal",
    )
    if st.button("✅ Confirmar Cambio", type="primary", key="btn_confirm_swap"):
      r_new = next(r for r in opts_t if r["nombre"] == sel_nueva)
      st.session_state.checklist_hoy[i_chg] = {
          "tiempo": t_obj,
          "nombre": r_new["nombre"],
          "kcal": r_new["kcal"],
          "prot": r_new["prot"],
          "carb": r_new["carb"],
          "grasa": r_new["grasa"],
          "cumplida": False,
      }
      del st.session_state["cambiando_idx"]
      guardar_datos()
      st.rerun()

  if st.session_state.consumo_extra_hoy:
    st.markdown("#### ➕ Comidas Extra / Escáner Hoy:")
    for idx, item in enumerate(st.session_state.consumo_extra_hoy):
      ci, cd = st.columns([5, 1])
      ci.markdown(f"• **{item['nombre']}** — `{item['kcal']} kcal`")
      if cd.button("🗑️", key=f"del_ext_{idx}"):
        st.session_state.consumo_extra_hoy.pop(idx)
        guardar_datos()
        st.rerun()

  st.divider()
  st.subheader("⚡ Hábitos & Suplementos")
  for idx, h in enumerate(st.session_state.habitos):
    c_chk, c_del = st.columns([5, 1])
    lbl = (
        f"{h['nombre']} ({h['marca']}) — {h['kcal']} kcal | P:{h['prot']}g"
        if h["kcal"] > 0 or h["prot"] > 0
        else f"{h['nombre']}"
    )
    nuevo_estado = c_chk.checkbox(lbl, value=h["hecho"], key=f"hab_{idx}")
    if nuevo_estado != h["hecho"]:
      st.session_state.habitos[idx]["hecho"] = nuevo_estado
      guardar_datos()
      st.rerun()
    if c_del.button("🗑️", key=f"del_h_{idx}"):
      st.session_state.habitos.pop(idx)
      guardar_datos()
      st.rerun()
# === FIN BLOQUE 2 DE 3: app.py ===
# === INICIO BLOQUE 3 DE 3: app.py ===
with tab_entreno:
  st.subheader("🏃‍♂️ Registro de Entrenamientos (adidas Running / Pesas)")
  st.markdown(
      f"""<div class="hero-card"><div style="color:#64748B; font-size:12px; font-weight:700;">GASTO CALÓRICO POR ENTRENO HOY</div>
        <div style="font-size:38px; font-weight:900; color:#3B82F6;">{kcal_quemadas} <span style="font-size:16px; color:#64748B;">kcal quemadas</span></div>
        <div style="color:#475569; font-size:13px;">Suma directa a tu déficit calórico diario</div></div>""",
      unsafe_allow_html=True,
  )

  presets = {
      "🏋️‍♂️ Pesas / Fuerza (60 min) — 350 kcal": 350,
      "🏃‍♂️ adidas Running 5K (~30 min) — 380 kcal": 380,
      "🏃‍♂️ adidas Running 10K (~60 min) — 750 kcal": 750,
      "🔥 Pesas + Cardio HIIT (45 min) — 450 kcal": 450,
  }
  sel_e = st.selectbox(
      "Selecciona actividad:", list(presets.keys()), key="sel_entreno_tab"
  )
  c_e1, c_e2 = st.columns(2)
  kcal_custom_e = c_e1.number_input(
      "O ingresa calorías exactas de adidas app:",
      min_value=0,
      value=presets[sel_e],
      step=10,
      key="in_kcal_ent",
  )
  if c_e2.button("➕ Registrar Entreno", type="primary", key="btn_add_ent_tab"):
    st.session_state.entreno_hoy.append({
        "actividad": sel_e.split(" — ")[0],
        "kcal": int(kcal_custom_e),
        "hora": datetime.now().strftime("%H:%M"),
    })
    guardar_datos()
    st.rerun()

  if st.session_state.entreno_hoy:
    st.markdown("#### 📋 Sesiones registradas hoy:")
    for idx, e in enumerate(st.session_state.entreno_hoy):
      ce, cde = st.columns([5, 1])
      ce.markdown(
          f"✅ **{e['actividad']}** ({e.get('hora', 'Hoy')}) —"
          f" `{e['kcal']} kcal`"
      )
      if cde.button("🗑️", key=f"del_ent_tab_{idx}"):
        st.session_state.entreno_hoy.pop(idx)
        guardar_datos()
        st.rerun()

with tab_escaner:
  st.subheader("📸 Escáner Inteligente y Código de Barras")
  modo = st.radio(
      "¿Qué quieres escanear?",
      [
          "🏷️ Código de Barras (Producto)",
          "📷 Foto de Platillo (IA)",
          "✍️ Escribir Comida (Offline)",
      ],
      horizontal=True,
      key="rad_escaner",
  )

  if "Código de Barras" in modo:
    st.caption(
        "Sube foto del código de barras (con IA) o escribe los números"
        " directamente (100% gratis sin API Key):"
    )
    c_bc1, c_bc2 = st.columns(2)
    foto_bc = c_bc1.file_uploader(
        "Foto del código de barras", type=["jpg", "jpeg", "png"], key="up_bc"
    )
    num_bc = c_bc2.text_input(
        "O escribe el número del código:",
        placeholder="Ej. 7501055300075",
        key="in_num_bc",
    )

    if st.button(
        "🔍 Buscar Producto en Base Mundial", type="primary", key="btn_buscar_bc"
    ):
      codigo_detectado = num_bc.strip()
      if foto_bc and not codigo_detectado and api_key:
        from google import genai

        client = genai.Client(api_key=api_key)
        resp_bc = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[
                (
                    "Lee los dígitos del código de barras de esta imagen y"
                    " responde SOLO los números sin espacios."
                ),
                Image.open(foto_bc),
            ],
        )
        codigo_detectado = resp_bc.text.strip()

      if not codigo_detectado:
        st.warning(
            "Escribe los números del código de barras o sube una foto con tu"
            " API Key conectada."
        )
      else:
        try:
          url_off = f"https://openfoodfacts.org{codigo_detectado}.json"
          req = urllib.request.Request(
              url_off, headers={"User-Agent": "NutriPulseApp/1.0"}
          )
          with urllib.request.urlopen(req, timeout=8) as r_url:
            data_off = json.loads(r_url.read().decode())
          if data_off.get("status") == 1:
            prod = data_off["product"]
            nutr = prod.get("nutriments", {})
            nombre_p = prod.get(
                "product_name_es",
                prod.get("product_name", f"Producto {codigo_detectado}"),
            )
            marca_p = prod.get("brands", "")
            kcal_p = round(
                nutr.get(
                    "energy-kcal_serving", nutr.get("energy-kcal_100g", 0)
                )
            )
            prot_p = round(
                nutr.get("proteins_serving", nutr.get("proteins_100g", 0))
            )
            carb_p = round(
                nutr.get(
                    "carbohydrates_serving", nutr.get("carbohydrates_100g", 0)
                )
            )
            grasa_p = round(nutr.get("fat_serving", nutr.get("fat_100g", 0)))
            porcion_lbl = (
                "por porción"
                if "energy-kcal_serving" in nutr
                else "por cada 100g/ml"
            )
            st.session_state.ultima_ia = {
                "nombre": f"{nombre_p} ({marca_p})".strip(" ()"),
                "desglose": (
                    f"Código #{codigo_detectado} • Valores {porcion_lbl}"
                ),
                "kcal": kcal_p,
                "prot": prot_p,
                "carb": carb_p,
                "grasa": grasa_p,
            }
          else:
            st.error(
                f"No encontramos el código {codigo_detectado} en Open Food"
                " Facts. Tómale foto a la tabla nutrimental en 'Foto de"
                " Platillo'."
            )
        except Exception:
          st.error(
              "No se pudo conectar con la base de productos (verifica tu"
              " internet)."
          )

  elif "Foto" in modo:
    foto = st.file_uploader(
        "Foto del platillo o tabla nutrimental",
        type=["jpg", "jpeg", "png"],
        key="up_foto_comida",
    )
    if foto:
      img = Image.open(foto)
      st.image(img, width=220)
      if st.button("⚡ Analizar Foto con IA", type="primary", key="btn_foto_ia"):
        if not api_key:
          st.warning(
              "Conecta tu Gemini API Key arriba para analizar fotografías."
          )
        else:
          from google import genai

          client = genai.Client(api_key=api_key)
          prompt = (
              "Analiza este platillo o etiqueta nutrimental y responde SOLO"
              ' JSON válido: {"nombre": "Nombre", "desglose": "Detalle",'
              ' "kcal": 500, "prot": 25, "carb": 55, "grasa": 18}'
          )
          resp = client.models.generate_content(
              model="gemini-2.5-flash", contents=[prompt, img]
          )
          st.session_state.ultima_ia = json.loads(
              resp.text.strip().replace("```json", "").replace("```", "")
          )

  else:
    txt = st.text_input(
        "¿Qué comiste?",
        placeholder="Ej. 2 burritos de asado y 1 soda de lata",
        key="in_txt_comida",
    )
    if st.button(
        "⚡ Calcular Nutrientes", type="primary", key="btn_calc_offline"
    ):
      if not txt:
        st.warning("Escribe una comida.")
      elif not api_key:
        st.session_state.ultima_ia = analizar_offline(txt)
      else:
        from google import genai

        client = genai.Client(api_key=api_key)
        prompt = (
            'Responde SOLO JSON válido: {"nombre": "Nombre", "desglose":'
            ' "Detalle", "kcal": 500, "prot": 25, "carb": 55, "grasa": 18}'
        )
        resp = client.models.generate_content(
            model="gemini-2.5-flash", contents=[prompt, txt]
        )
        st.session_state.ultima_ia = json.loads(
            resp.text.strip().replace("```json", "").replace("```", "")
        )

  if "ultima_ia" in st.session_state and st.session_state.ultima_ia:
    res = st.session_state.ultima_ia
    st.markdown(
        f"""<div class="recipe-card"><div style="font-size:16px; font-weight:800; color:#0F172A;">{res['nombre']}</div>
            <div style="color:#64748B; font-size:13px; margin:4px 0;">{res['desglose']}</div>
            <div style="color:#059669; font-weight:800;">🔥 {res['kcal']} kcal | 🥩 {res['prot']}g | 🍚 {res['carb']}g | 🥑 {res['grasa']}g</div></div>""",
        unsafe_allow_html=True,
    )
    if st.button("✅ Sumar a mi Día", key="btn_sumar_ia"):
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

with tab_menu:
  mostrar_planificador_y_menus(api_key)
with tab_renpho:
  mostrar_progreso_y_bascula(api_key)
with tab_config:
  mostrar_plan()
# === FIN BLOQUE 3 DE 3: app.py ===
