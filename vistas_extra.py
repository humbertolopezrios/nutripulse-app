# === INICIO PARTE 1 DE 4: vistas_extra.py ===
from datetime import date, datetime
import json
import altair as alt
from database import guardar_datos, obtener_todas_recetas
import pandas as pd
from PIL import Image
import streamlit as st

RECETAS_COMUNIDAD_BASE = [
    {
        "autor": "Carlos M. • Monterrey",
        "tiempo": "Comida",
        "nombre": "Tostadas de Atún a la Mexicana",
        "kcal": 430,
        "prot": 36,
        "carb": 38,
        "grasa": 14,
        "likes": 24,
        "ingredientes": (
            "2 latas atún en agua, 3 tostadas horneadas, pico de gallo, 1/3"
            " aguacate."
        ),
        "preparacion": (
            "1. Escurre el atún y mézclalo con pico de gallo y limón. 2. Sirve"
            " sobre tostadas con aguacate."
        ),
        "items_compra": {
            "Atún en agua (lata)": 2,
            "Tostadas horneadas (pza)": 3,
            "Aguacate (pza)": 0.33,
        },
    },
    {
        "autor": "Sofía R. • Guadalajara",
        "tiempo": "Desayuno",
        "nombre": "Hot Cakes de Avena y Plátano",
        "kcal": 460,
        "prot": 28,
        "carb": 54,
        "grasa": 13,
        "likes": 31,
        "ingredientes": (
            "1/2 taza avena, 1/2 plátano, 2 huevos, 1/2 scoop proteína, canela."
        ),
        "preparacion": (
            "1. Licúa avena, plátano, huevos, proteína y canela. 2. Cocina en"
            " sartén antiadherente."
        ),
        "items_compra": {
            "Avena (taza)": 0.5,
            "Plátano (pza)": 0.5,
            "Huevo entero (pza)": 2,
        },
    },
    {
        "autor": "Diego T. • CDMX",
        "tiempo": "Cena",
        "nombre": "Alambre de Pollo con Pimientos",
        "kcal": 440,
        "prot": 42,
        "carb": 32,
        "grasa": 15,
        "likes": 19,
        "ingredientes": (
            "150g pechuga pollo, 1 taza pimiento y cebolla, 30g queso Oaxaca"
            " light, 2 tortillas maíz."
        ),
        "preparacion": (
            "1. Saltea pollo en cubos con pimiento y cebolla. 2. Gratina con"
            " queso y sirve en tortillas."
        ),
        "items_compra": {
            "Pechuga de pollo (g)": 150,
            "Pimiento morrón (pza)": 1,
            "Tortilla de maíz (pza)": 2,
        },
    },
]

def mostrar_imagen_platillo(r):
  url_img = r.get("img", "")
  colores = {
      "Desayuno": ("#FEF3C7", "#D97706", "🍳"),
      "Comida": ("#DCFCE7", "#059669", "🥗"),
      "Cena": ("#DBEAFE", "#2563EB", "🌮"),
      "Snack": ("#FCE7F3", "#DB2777", "🍓"),
  }
  bg, fg, icono = colores.get(r["tiempo"], ("#F1F5F9", "#475569", "🍽️"))

  st.markdown(
      f"""
    <div style="position:relative; border-radius:14px; overflow:hidden; background:{bg}; border:1px solid {fg}33; min-height:95px; display:flex; align-items:center; justify-content:center;">
        <div style="text-align:center; padding:10px;">
            <div style="font-size:30px;">{icono}</div>
            <div style="font-size:9px; font-weight:800; color:{fg}; text-transform:uppercase;">{r['tiempo']}</div>
        </div>
        <img src="{url_img}" onerror="this.style.display='none'" style="position:absolute; top:0; left:0; width:100%; height:100%; object-fit:cover; border-radius:14px;" />
    </div>""",
      unsafe_allow_html=True,
  )
# === FIN PARTE 1 DE 4: vistas_extra.py ===
# === INICIO PARTE 2 DE 4: vistas_extra.py ===
def mostrar_planificador_y_menus(api_key=""):
  todas = obtener_todas_recetas()
  mapa_recetas = {r["nombre"]: r for r in todas}
  t_hoy_menu, t_plan, t_com, t_cat = st.tabs(
      ["🍽️ Hoy", "🛒 Armar Semana", "🌍 Comunidad", "📖 Recetario & IA"]
  )

  with t_hoy_menu:
    plan = st.session_state.get("plan_semanal", {})
    if not plan:
      st.info("Ve a **'🛒 Armar Semana'** para elegir tus comidas.")
    else:
      dia_ver = st.selectbox(
          "Selecciona el día:", list(plan.keys()), key="sel_dia_cocinar"
      )
      for tiempo_lbl, nombre_platillo in plan[dia_ver].items():
        r = mapa_recetas.get(nombre_platillo)
        if r:
          c_img, c_info = st.columns([1, 2.5])
          with c_img:
            mostrar_imagen_platillo(r)
          with c_info:
            st.markdown(f"**{tiempo_lbl}: {r['nombre']}**")
            st.caption(
                f"🔥 {r['kcal']} kcal | 🥩 {r['prot']}g • 🍚 {r['carb']}g • 🥑"
                f" {r['grasa']}g"
            )
            with st.expander("🥗 Ver Ingredientes"):
              st.write(r["ingredientes"])
            with st.expander("👨‍🍳 Ver Preparación"):
              st.write(
                  r.get("preparacion", "Cocina los ingredientes al gusto.")
              )

  with t_plan:
    dias_dieta = st.slider(
        "Días de dieta:", min_value=1, max_value=7, value=4, key="sld_dias_dieta"
    )
    desayunos = [r["nombre"] for r in todas if r["tiempo"] == "Desayuno"]
    comidas = [r["nombre"] for r in todas if r["tiempo"] == "Comida"]
    cenas = [r["nombre"] for r in todas if r["tiempo"] == "Cena"]
    snacks = [r["nombre"] for r in todas if r["tiempo"] == "Snack"]

    nuevo_plan = {}
    for d in range(1, dias_dieta + 1):
      with st.expander(f"📅 Día {d}", expanded=(d == 1)):
        c1, c2 = st.columns(2)
        nuevo_plan[f"Día {d}"] = {
            "Desayuno": c1.selectbox(f"Desayuno D{d}", desayunos, key=f"d_{d}"),
            "Comida": c2.selectbox(f"Comida D{d}", comidas, key=f"c_{d}"),
            "Cena": c1.selectbox(f"Cena D{d}", cenas, key=f"n_{d}"),
            "Snack": c2.selectbox(f"Snack D{d}", snacks, key=f"s_{d}"),
        }

    if st.button(
        "🔄 Actualizar Menú y Lista del Súper",
        type="primary",
        key="btn_guardar_plan_sem",
    ):
      st.session_state.plan_semanal = nuevo_plan
      lista_super = {}
      for dia_datos in nuevo_plan.values():
        for nom in dia_datos.values():
          for prod, cant in (
              mapa_recetas.get(nom, {}).get("items_compra", {}).items()
          ):
            lista_super[prod] = round(lista_super.get(prod, 0) + cant, 2)
      st.session_state.lista_super_actual = lista_super
      guardar_datos()
      st.success("✅ Menú y lista actualizados.")

    if st.session_state.get("lista_super_actual"):
      if "comprados" not in st.session_state:
        st.session_state.comprados = {}
      faltantes = 0
      for prod, total in st.session_state.lista_super_actual.items():
        ya_tengo = st.checkbox(
            f"**{prod}:** {total}",
            value=st.session_state.comprados.get(prod, False),
            key=f"chk_{prod}",
        )
        st.session_state.comprados[prod] = ya_tengo
        if not ya_tengo:
          faltantes += 1
      st.info(
          f"🛒 Faltan **{faltantes}** ingredientes de"
          f" {len(st.session_state.lista_super_actual)}."
      )

  with t_com:
    if "comunidad_recetas" not in st.session_state:
      st.session_state["comunidad_recetas"] = [
          dict(x) for x in RECETAS_COMUNIDAD_BASE
      ]
    with st.expander("📤 Compartir mi Receta con la Comunidad"):
      c_nom = st.text_input("Nombre del platillo:", key="com_nom")
      c_t = st.selectbox(
          "Tiempo:", ["Desayuno", "Comida", "Cena", "Snack"], key="com_t"
      )
      c_k = st.number_input("Calorías aprox:", 50, 1200, 450, 10, key="com_k")
      c_ing = st.text_input("Ingredientes:", key="com_ing")
      c_prep = st.text_input("Preparación breve:", key="com_prep")
      if st.button("🚀 Publicar Receta", type="primary", key="btn_pub_com"):
        if c_nom and c_ing:
          st.session_state["comunidad_recetas"].insert(
              0,
              {
                  "autor": "Tú • Comunidad NutriPulse",
                  "tiempo": c_t,
                  "nombre": c_nom,
                  "kcal": int(c_k),
                  "prot": 30,
                  "carb": 40,
                  "grasa": 15,
                  "likes": 1,
                  "ingredientes": c_ing,
                  "preparacion": c_prep or "Preparar al gusto.",
                  "items_compra": {c_nom: 1},
              },
          )
          guardar_datos()
          st.success("¡Publicada para toda la comunidad!")
          st.rerun()

    for idx, rc in enumerate(st.session_state["comunidad_recetas"]):
      st.markdown(
          f"""<div class="recipe-card"><small style="color:#64748B !important;">👤 {rc['autor']} • {rc['tiempo']}</small>
                <div style="font-size:15px; font-weight:800;">{rc['nombre']} ({rc['kcal']} kcal)</div></div>""",
          unsafe_allow_html=True,
      )
      with st.expander("🥗 Ver receta completa"):
        st.write(f"**Ingredientes:** {rc['ingredientes']}")
        st.write(f"**Preparación:** {rc['preparacion']}")
      b_like, b_save = st.columns(2)
      if b_like.button(
          f"❤️ Recomendar ({rc['likes']})", key=f"like_com_{idx}"
      ):
        st.session_state["comunidad_recetas"][idx]["likes"] += 1
        guardar_datos()
        st.rerun()
      if b_save.button("➕ Guardar en mi Menú", key=f"save_com_{idx}"):
        st.session_state.recetas_custom.append(rc)
        guardar_datos()
        st.success("Agregada a tu recetario.")

  with t_cat:
    with st.expander("👨‍🍳 Crear Receta Nueva con IA"):
      t_chef_sel = st.selectbox(
          "Tiempo:",
          ["Desayuno", "Comida", "Cena", "Snack"],
          key="sel_tiempo_chef",
      )
      antojo = st.text_input(
          "Ingredientes disponibles:",
          placeholder="Ej. Arrachera y nopales",
          key="in_antojo_chef",
      )
      if st.button("🤖 Inventar", type="primary", key="btn_inventar_chef"):
        st.session_state.nueva_receta_ia = {
            "tiempo": t_chef_sel,
            "nombre": f"Receta Fit: {antojo[:20] or 'Especial'}",
            "kcal": 520,
            "prot": 38,
            "carb": 42,
            "grasa": 19,
            "carb_load": False,
            "ingredientes": antojo or "150g proteína magra, 2 cereales.",
            "preparacion": "1. Cocina a la plancha. 2. Sirve con vegetales.",
            "items_compra": {f"Ingredientes ({antojo[:15] or 'IA'})": 1},
        }
      if st.session_state.get("nueva_receta_ia"):
        nr = st.session_state.nueva_receta_ia
        st.success(f"**{nr['nombre']}** ({nr['kcal']} kcal)")
        if st.button("💾 Guardar en mi Menú", key="btn_guardar_chef"):
          st.session_state.recetas_custom.append(nr)
          guardar_datos()
          del st.session_state.nueva_receta_ia
          st.rerun()

    filtro = st.selectbox(
        "Filtrar:",
        [
            "Todos",
            "Desayuno",
            "Comida",
            "Cena",
            "Snack",
            "🔥 Solo Carb Load",
        ],
        key="sel_filtro_cat",
    )
    for r in todas:
      if filtro == "🔥 Solo Carb Load" and not r.get("carb_load"):
        continue
      if filtro not in ["Todos", "🔥 Solo Carb Load"] and r["tiempo"] != filtro:
        continue
      badge = (
          '<span class="carb-badge">🔥 CARB LOAD</span>'
          if r.get("carb_load")
          else ""
      )
      st.markdown(
          f"""<div class="recipe-card"><div style="font-size:15px; font-weight:800;">{r['nombre']}{badge}</div>
                <div style="color:#059669; font-size:12px; font-weight:700;">{r['tiempo']} • {r['kcal']} kcal | P:{r['prot']}g C:{r['carb']}g G:{r['grasa']}g</div></div>""",
          unsafe_allow_html=True,
      )
      with st.expander("🥗 Ingredientes y Preparación"):
        st.markdown(f"**Ingredientes:** {r['ingredientes']}")
        st.markdown(f"**Preparación:** {r.get('preparacion', '')}")
# === FIN PARTE 2 DE 4: vistas_extra.py ===
# === INICIO PARTE 3 DE 4: vistas_extra.py ===
def mostrar_progreso_y_bascula(api_key=""):
  t_basc, t_graf, t_corr = st.tabs(
      ["⚖️ Báscula (9 Métricas)", "📈 Gráficas", "🔍 Correlación Peso/Cal"]
  )

  df_r = pd.DataFrame(st.session_state.bascula_history)
  ini = df_r.iloc[0]
  ult = df_r.iloc[-1]
  ant = df_r.iloc[-2] if len(df_r) > 1 else ult
  est_m = st.session_state.perfil["estatura_cm"] / 100
  imc_calc = round(ult["peso"] / (est_m**2), 1)
  peso_ideal = round(23.9 * (est_m**2), 1)

  with t_basc:
    st.markdown(
        f"""<div class="hero-card"><div style="color:#64748B; font-size:11px; font-weight:700;">PUNTUACIÓN CORPORAL ({ult['fecha']})</div>
            <div style="font-size:36px; font-weight:900; color:#0EA5E9 !important;">{ult.get('score', 78)}<span style="font-size:16px;">/100 pts</span></div>
            <div style="font-size:12px;">Peso Ideal: <b>{peso_ideal} kg</b> • Estatura: {st.session_state.perfil['estatura_cm']} cm</div></div>""",
        unsafe_allow_html=True,
    )

    c1, c2, c3 = st.columns(3)
    c1.metric(
        "⚖️ Peso",
        f"{ult['peso']} kg",
        f"{round(ult['peso']-ant['peso'], 2)} kg",
    )
    c2.metric(
        "🔥 Grasa (11–20%)",
        f"{ult['grasa_pct']}%",
        f"{round(ult['grasa_pct']-ant['grasa_pct'], 1)}%",
        delta_color="inverse",
    )
    c3.metric(
        "💪 Músculo",
        f"{ult['musculo_kg']} kg",
        f"{round(ult['musculo_kg']-ant['musculo_kg'], 2)} kg",
    )

    c4, c5, c6 = st.columns(3)
    c4.metric(
        "🦴 Músq. Esq.",
        f"{ult.get('esq_kg', 38.2)} kg",
        f"{round(ult.get('esq_kg', 38.2)-ant.get('esq_kg', 38.2), 2)} kg",
    )
    c5.metric(
        "💧 Agua Corp.",
        f"{ult.get('agua_kg', 48.9)} kg",
        f"{round(ult.get('agua_kg', 48.9)-ant.get('agua_kg', 48.9), 2)} kg",
    )
    c6.metric("🫀 Visceral (1–9)", f"Nivel {ult['visceral']}", "Saludable")

    c7, c8, c9 = st.columns(3)
    c7.metric(
        "📊 IMC (18.5–24.9)",
        f"{imc_calc}",
        "Normal" if imc_calc < 25 else "Alto",
    )
    c8.metric("⚡ TMB Basal", f"{ult['tmb']} kcal", "Reposo")
    c9.metric(
        "🎯 Meta Grasa",
        f"{peso_ideal} kg",
        f"{round(peso_ideal - ult['peso'], 1)} kg",
    )

    with st.expander("ℹ️ ¿Qué significa cada métrica?"):
      st.markdown(
          "- **🔥 % Grasa Corporal:** Porcentaje de tu peso que es tejido"
          " adiposo (tu indicador real de definición).\n"
          "- **💪 Masa Muscular:** Peso total de todos los músculos (incluye"
          " músculo liso y agua intramuscular).\n"
          "- **🦴 Músculo Esquelético:** Músculo unido a los huesos que"
          " desarrollas entrenando fuerza (clave para estética y metabolismo).\n"
          "- **🫀 Grasa Visceral:** Grasa profunda alrededor de los órganos"
          " internos (riesgo metabólico en 10+).\n"
          "- **💧 Agua Corporal:** Hidratación total en tejidos y sangre"
          " (clave para recuperación muscular).\n"
          "- **⚡ TMB (Metabolismo Basal):** Calorías que quema tu cuerpo en"
          " reposo total solo por vivir.\n"
          "- **📊 IMC:** Relación peso/estatura (en personas con mucho músculo"
          " suele marcar >25 sin tener exceso de grasa)."
      )

    with st.expander("📊 Rangos Completos y Tu Estado Actual"):
      es_h = st.session_state.perfil["sexo"] == "Hombre"
      g_val = ult["grasa_pct"]
      g_ok = g_val <= (20.0 if es_h else 30.0)
      esq_val = ult.get("esq_kg", 38.2)
      visc_val = ult["visceral"]
      agua_val = ult.get("agua_kg", 48.9)
      tmb_val = ult["tmb"]

      filas = [
          {
              "Métrica": "🔥 % Grasa",
              "Tú": f"{g_val}%",
              "Bajo": f"< {10 if es_h else 20}%",
              "Saludable": f"{11 if es_h else 21}–{20 if es_h else 30}%",
              "Alto": f"> {20.1 if es_h else 30.1}%",
              "Estado": "✅ Óptimo" if g_ok else "🟡 Cerca de meta",
          },
          {
              "Métrica": "🦴 Músq. Esq.",
              "Tú": f"{esq_val} kg",
              "Bajo": f"< {33 if es_h else 23} kg",
              "Saludable": f"{33 if es_h else 23}–{40 if es_h else 29}+ kg",
              "Alto": "Sin límite",
              "Estado": "✅ Excelente",
          },
          {
              "Métrica": "💪 Masa Musc.",
              "Tú": f"{ult['musculo_kg']} kg",
              "Bajo": f"< {54 if es_h else 38} kg",
              "Saludable": f"{54 if es_h else 38}–{65 if es_h else 46}+ kg",
              "Alto": "Sin límite",
              "Estado": "✅ Óptimo",
          },
          {
              "Métrica": "🫀 Visceral",
              "Tú": f"Nivel {visc_val}",
              "Bajo": "N/A",
              "Saludable": "Nivel 1–9",
              "Alto": "10–15+",
              "Estado": "✅ Saludable" if visc_val <= 9 else "🔴 Alto",
          },
          {
              "Métrica": "💧 Agua Corp.",
              "Tú": f"{agua_val} kg",
              "Bajo": f"< {45 if es_h else 35} kg",
              "Saludable": f"{45 if es_h else 35}–{55 if es_h else 45} kg",
              "Alto": f"> {56 if es_h else 46} kg",
              "Estado": "✅ Óptimo",
          },
          {
              "Métrica": "📊 IMC",
              "Tú": f"{imc_calc}",
              "Bajo": "< 18.5",
              "Saludable": "18.5–24.9",
              "Alto": "25.0–30+",
              "Estado": "✅ Normal" if imc_calc <= 24.9 else "🟡 Alto (por músculo)",
          },
          {
              "Métrica": "⚡ TMB Basal",
              "Tú": f"{tmb_val} kcal",
              "Bajo": f"< {1500 if es_h else 1200}",
              "Saludable": f"{1650 if es_h else 1300}–{1950 if es_h else 1600}",
              "Alto": "Según músculo",
              "Estado": "✅ Óptimo",
          },
      ]
      st.dataframe(pd.DataFrame(filas), use_container_width=True, hide_index=True)

    with st.expander("➕ Registrar Nuevo Pesaje (Manual o Foto Fitdays)"):
      foto_basc = st.file_uploader(
          "📸 Subir captura de pantalla de tu báscula (IA):",
          type=["jpg", "jpeg", "png"],
          key="up_foto_basc",
      )
      if foto_basc and st.button(
          "🤖 Leer Foto de Báscula y Guardar",
          type="primary",
          key="btn_leer_basc",
      ):
        if not api_key:
          st.warning(
              "Conecta tu Gemini API Key arriba para leer la captura"
              " automáticamente."
          )
        else:
          from google import genai
          cl = genai.Client(api_key=api_key)
          prompt_b = (
              "Extrae los datos de esta captura de báscula corporal y responde"
              ' SOLO JSON válido: {"peso": 85.0, "grasa_pct": 21.0,'
              ' "musculo_kg": 63.0, "esq_kg": 38.5, "agua_kg": 49.0,'
              ' "visceral": 6, "tmb": 1820, "score": 80}'
          )
          resp_b = cl.models.generate_content(
              model="gemini-2.5-flash", contents=[prompt_b, Image.open(foto_basc)]
          )
          db_ia = json.loads(
              resp_b.text.strip().replace("```json", "").replace("```", "")
          )
          st.session_state.bascula_history.append({
              "fecha": str(date.today()),
              "peso": float(db_ia["peso"]),
              "grasa_pct": float(db_ia["grasa_pct"]),
              "musculo_kg": float(db_ia["musculo_kg"]),
              "esq_kg": float(db_ia["esq_kg"]),
              "agua_kg": float(db_ia["agua_kg"]),
              "visceral": int(db_ia["visceral"]),
              "tmb": int(db_ia["tmb"]),
              "score": int(db_ia.get("score", 80)),
              "imc": round(float(db_ia["peso"]) / (est_m**2), 1),
          })
          guardar_datos()
          st.rerun()

      st.markdown("**O ingresa los valores manualmente:**")
      ca, cb = st.columns(2)
      np = ca.number_input(
          "Peso (kg)", value=float(ult["peso"]), step=0.05, key="in_np"
      )
      ng = cb.number_input(
          "% Grasa", value=float(ult["grasa_pct"]), step=0.1, key="in_ng"
      )
      nm = ca.number_input(
          "Músculo (kg)", value=float(ult["musculo_kg"]), step=0.1, key="in_nm"
      )
      ne = cb.number_input(
          "Músq. Esquelético (kg)",
          value=float(ult.get("esq_kg", 38.2)),
          step=0.1,
          key="in_ne",
      )
      na = ca.number_input(
          "Agua Corporal (kg)",
          value=float(ult.get("agua_kg", 48.9)),
          step=0.1,
          key="in_na",
      )
      nv = cb.number_input(
          "Grasa Visceral", value=int(ult["visceral"]), step=1, key="in_nv"
      )
      if st.button("💾 Guardar Medición Manual", key="btn_save_basc"):
        st.session_state.bascula_history.append({
            "fecha": str(date.today()),
            "peso": np,
            "grasa_pct": ng,
            "musculo_kg": nm,
            "esq_kg": ne,
            "agua_kg": na,
            "visceral": nv,
            "tmb": ult["tmb"],
            "score": 79,
            "imc": round(np / (est_m**2), 1),
        })
        guardar_datos()
        st.rerun()
# === FIN PARTE 3 DE 4: vistas_extra.py ===
# === INICIO PARTE 4 DE 4: vistas_extra.py ===
  with t_graf:
    metrica_g = st.selectbox(
        "Métrica a visualizar:",
        [
            "Peso (kg)",
            "% Grasa Corporal",
            "Masa Muscular (kg)",
            "Músculo Esquelético (kg)",
        ],
        key="sel_graf_basc",
    )
    mapa_g = {
        "Peso (kg)": ("peso", "#0EA5E9", "kg"),
        "% Grasa Corporal": ("grasa_pct", "#F59E0B", "%"),
        "Masa Muscular (kg)": ("musculo_kg", "#10B981", "kg"),
        "Músculo Esquelético (kg)": ("esq_kg", "#8B5CF6", "kg"),
    }
    col_g, color_g, unit_g = mapa_g[metrica_g]
    ymin, ymax = df_r[col_g].min() - 1.5, df_r[col_g].max() + 1.5

    base = alt.Chart(df_r).encode(
        x=alt.X("fecha:N", title="", axis=alt.Axis(labelAngle=0)),
        y=alt.Y(
            f"{col_g}:Q",
            title=unit_g,
            scale=alt.Scale(domain=[round(ymin, 1), round(ymax, 1)]),
        ),
    )
    area = base.mark_area(opacity=0.18, color=color_g)
    linea = base.mark_line(strokeWidth=3.5, color=color_g)
    puntos = base.mark_circle(size=90, color=color_g)
    etiquetas = base.mark_text(
        dy=-14, fontWeight="bold", fontSize=12, color="#0F172A"
    ).encode(text=alt.Text(f"{col_g}:Q", format=".1f"))
    st.altair_chart(
        (area + linea + puntos + etiquetas).properties(height=250),
        use_container_width=True,
    )

  with t_corr:
    df_h = pd.DataFrame(st.session_state.historial_diario)
    df_h["balance_neto"] = df_h["kcal_in"] - df_h["kcal_out"]
    prom_kcal = int(df_h["kcal_in"].mean())
    prom_ent = int(df_h["kcal_out"].mean())
    cambio_peso_total = round(ult["peso"] - ini["peso"], 2)

    st.markdown(
        f"""<div class="hero-card">
            <div style="font-size:11px; font-weight:700;">PESO INICIAL ({ini['peso']} kg) vs. ACTUAL ({ult['peso']} kg)</div>
            <div style="font-size:30px; font-weight:900; color:{'#10B981' if cambio_peso_total <= 0 else '#EF4444'} !important;">{cambio_peso_total:+} kg</div>
            <div style="font-size:12px;">Ingesta Promedio: <b>{prom_kcal} kcal</b> • Entreno: <b>-{prom_ent} kcal</b></div>
        </div>""",
        unsafe_allow_html=True,
    )

    df_melt = df_h.melt(
        id_vars=["fecha"],
        value_vars=["kcal_in", "kcal_out"],
        var_name="Tipo",
        value_name="Calorías",
    )
    df_melt["Tipo"] = df_melt["Tipo"].map(
        {"kcal_in": "Consumidas", "kcal_out": "Quemadas"}
    )
    chart_cal = (
        alt.Chart(df_melt)
        .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
        .encode(
            x=alt.X("fecha:N", title="Fecha", axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Calorías:Q", title="kcal"),
            color=alt.Color(
                "Tipo:N",
                scale=alt.Scale(
                    domain=["Consumidas", "Quemadas"],
                    range=["#3B82F6", "#10B981"],
                ),
            ),
            xOffset="Tipo:N",
        )
        .properties(height=190, title="Calorías Consumidas vs. Quemadas")
    )
    st.altair_chart(chart_cal, use_container_width=True)

    pmin, pmax = df_h["peso"].min() - 0.5, df_h["peso"].max() + 0.5
    chart_peso = (
        alt.Chart(df_h)
        .mark_line(point=True, strokeWidth=3, color="#EF4444")
        .encode(
            x=alt.X("fecha:N", title="", axis=alt.Axis(labelAngle=0)),
            y=alt.Y(
                "peso:Q",
                title="Peso (kg)",
                scale=alt.Scale(domain=[round(pmin, 1), round(pmax, 1)]),
            ),
        )
        .properties(height=160, title="Impacto en tu Peso Corporal (kg)")
    )
    st.altair_chart(chart_peso, use_container_width=True)

def mostrar_plan():
  t_perf, t_alert, t_cal = st.tabs(
      ["👤 Perfil", "🔔 Notificaciones", "📅 Calorías/Día"]
  )
  with t_perf:
    st.session_state.perfil["sexo"] = st.selectbox(
        "Sexo",
        ["Hombre", "Mujer"],
        index=0 if st.session_state.perfil["sexo"] == "Hombre" else 1,
        key="sel_sexo",
    )
    st.session_state.perfil["edad"] = st.number_input(
        "Edad", value=st.session_state.perfil["edad"], step=1, key="in_edad"
    )
    st.session_state.perfil["estatura_cm"] = st.number_input(
        "Estatura (cm)",
        value=st.session_state.perfil["estatura_cm"],
        step=1,
        key="in_est",
    )
  with t_alert:
    if "alertas_cfg" not in st.session_state:
      st.session_state["alertas_cfg"] = {
          "comidas": True,
          "entreno": False,
          "bascula": False,
          "habitos": False,
          "estilo": "Recordatorio a hora fija",
      }
    cfg = st.session_state["alertas_cfg"]
    estilos_lista = [
        "Recordatorio a hora fija",
        "Suave (Solo al abrir app)",
        "Silencioso (Todo apagado)",
    ]
    cfg["estilo"] = st.radio(
        "Intensidad:",
        estilos_lista,
        index=estilos_lista.index(
            cfg.get("estilo", "Recordatorio a hora fija")
        ),
        key="rad_estilo_alerta",
    )
    if cfg["estilo"] != "Silencioso (Todo apagado)":
      cfg["comidas"] = st.toggle(
          "🍽️ Comidas sin marcar",
          value=cfg.get("comidas", True),
          key="tgl_al_com",
      )
      if cfg["comidas"] and cfg["estilo"] == "Recordatorio a hora fija":
        st.session_state["hora_alerta"] = st.slider(
            "Hora límite comidas:",
            12,
            23,
            st.session_state.get("hora_alerta", 20),
            format="%d:00 hrs",
            key="sld_hora_alerta",
        )
      cfg["entreno"] = st.toggle(
          "🏃‍♂️ Entreno diario",
          value=cfg.get("entreno", False),
          key="tgl_al_ent",
      )
      cfg["habitos"] = st.toggle(
          "⚡ Agua y Suplementos",
          value=cfg.get("habitos", False),
          key="tgl_al_hab",
      )
      cfg["bascula"] = st.toggle(
          "⚖️ Pesaje semanal",
          value=cfg.get("bascula", False),
          key="tgl_al_basc",
      )
  with t_cal:
    cols = st.columns(2)
    for idx, dia in enumerate([
        "Lunes",
        "Martes",
        "Miércoles",
        "Jueves",
        "Viernes",
        "Sábado",
        "Domingo",
    ]):
      st.session_state.metas_dias[dia] = cols[idx % 2].number_input(
          f"{dia} (kcal)",
          value=st.session_state.metas_dias[dia],
          step=50,
          key=f"meta_{dia}",
      )
  if st.button("💾 Guardar Plan", type="primary", key="btn_save_plan"):
    guardar_datos()
    st.success("✅ Guardado.")
# === FIN PARTE 4 DE 4: vistas_extra.py ===
