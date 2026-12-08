# === INICIO PARTE 1 DE 2: vistas_extra.py ===
from datetime import date, datetime
import json
from database import guardar_datos, obtener_todas_recetas
import pandas as pd
from PIL import Image
import streamlit as st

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
    <div style="position:relative; border-radius:16px; overflow:hidden; background:{bg}; border:1px solid {fg}33; min-height:115px; display:flex; align-items:center; justify-content:center;">
        <div style="text-align:center; padding:16px;">
            <div style="font-size:38px;">{icono}</div>
            <div style="font-size:10px; font-weight:800; color:{fg}; text-transform:uppercase;">{r['tiempo']}</div>
        </div>
        <img src="{url_img}" onerror="this.style.display='none'" style="position:absolute; top:0; left:0; width:100%; height:100%; object-fit:cover; border-radius:16px;" />
    </div>""",
      unsafe_allow_html=True,
  )

def mostrar_planificador_y_menus(api_key=""):
  todas = obtener_todas_recetas()
  mapa_recetas = {r["nombre"]: r for r in todas}
  t_hoy_menu, t_plan, t_cat, t_chef = st.tabs(
      ["🍽️ Mi Menú del Día", "🛒 Armar Semana & Súper", "📖 Recetario", "👨‍🍳 Chef IA"]
  )

  with t_hoy_menu:
    st.subheader("📅 Tu Menú Programado por Día")
    plan = st.session_state.get("plan_semanal", {})
    if not plan:
      st.info(
          "Aún no has armado tu semana. Ve a **'🛒 Armar Semana & Súper'**,"
          " elige tus platillos y presiona **Actualizar Menú y Recalcular**."
      )
    else:
      dia_ver = st.selectbox(
          "Selecciona el día a cocinar:", list(plan.keys()), key="sel_dia_cocinar"
      )
      for tiempo_lbl, nombre_platillo in plan[dia_ver].items():
        r = mapa_recetas.get(nombre_platillo)
        if r:
          st.markdown(f"#### {tiempo_lbl}: {r['nombre']}")
          c_img, c_info = st.columns([1, 2.5])
          with c_img:
            mostrar_imagen_platillo(r)
          with c_info:
            st.markdown(
                f"**🔥 {r['kcal']} kcal** | 🥩 {r['prot']}g Prot • 🍚"
                f" {r['carb']}g Carb • 🥑 {r['grasa']}g Grasa"
            )
            st.markdown(f"**Ingredientes:** {r['ingredientes']}")
            st.markdown(
                f"**Preparación:** {r.get('preparacion', 'Cocina los ingredientes al gusto.')}"
            )
          st.divider()

  with t_plan:
    st.subheader("🗓️ Planificador de Dieta (1 a 7 días)")
    dias_dieta = st.slider(
        "¿Cuántos días harás dieta esta semana?",
        min_value=1,
        max_value=7,
        value=4,
        key="sld_dias_dieta",
    )
    desayunos = [r["nombre"] for r in todas if r["tiempo"] == "Desayuno"]
    comidas = [r["nombre"] for r in todas if r["tiempo"] == "Comida"]
    cenas = [r["nombre"] for r in todas if r["tiempo"] == "Cena"]
    snacks = [r["nombre"] for r in todas if r["tiempo"] == "Snack"]

    nuevo_plan = {}
    for d in range(1, dias_dieta + 1):
      with st.expander(f"📅 Día {d} de Dieta", expanded=(d == 1)):
        c1, c2 = st.columns(2)
        nuevo_plan[f"Día {d}"] = {
            "Desayuno": c1.selectbox(f"Desayuno D{d}", desayunos, key=f"d_{d}"),
            "Comida": c2.selectbox(f"Comida D{d}", comidas, key=f"c_{d}"),
            "Cena": c1.selectbox(f"Cena D{d}", cenas, key=f"n_{d}"),
            "Snack": c2.selectbox(f"Snack D{d}", snacks, key=f"s_{d}"),
        }

    if st.button(
        "🔄 Actualizar Menú y Recalcular lo que Falta Comprar",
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
      st.success("✅ Menú actualizado y lista de compras recalculada.")

    if "lista_super_actual" in st.session_state and st.session_state.lista_super_actual:
      st.markdown(f"#### 🛍️ Lista del Súper ({dias_dieta} días):")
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
          f"🛒 Te faltan **{faltantes}** ingredientes por comprar de"
          f" {len(st.session_state.lista_super_actual)} totales."
      )
# === FIN PARTE 1 DE 2: vistas_extra.py ===
# === INICIO PARTE 2 DE 2: vistas_extra.py ===
    with t_cat:
        filtro = st.selectbox("Filtrar:", ["Todos", "Desayuno", "Comida", "Cena", "Snack", "🔥 Solo Carb Load"], key="sel_filtro_cat")
        for r in todas:
            if filtro == "🔥 Solo Carb Load" and not r.get("carb_load"): continue
            if filtro not in ["Todos", "🔥 Solo Carb Load"] and r["tiempo"] != filtro: continue
            badge = '<span class="carb-badge">🔥 CARB LOAD</span>' if r.get("carb_load") else ""
            st.markdown(f"""<div class="recipe-card"><div style="font-size:16px; font-weight:800;">{r['nombre']}{badge}</div>
                <div style="color:#059669; font-size:13px; font-weight:700;">{r['tiempo']} • {r['kcal']} kcal | P:{r['prot']}g C:{r['carb']}g G:{r['grasa']}g</div>
                <div style="color:#475569; font-size:13px;">{r['ingredientes']}</div></div>""", unsafe_allow_html=True)
            with st.expander("👨‍🍳 Ver preparación paso a paso"):
                st.write(r.get("preparacion", "Prepara los ingredientes al gusto con poco aceite."))

    with t_chef:
        st.subheader("✨ Creador de Recetas con IA")
        t_chef_sel = st.selectbox("Tiempo:", ["Desayuno", "Comida", "Cena", "Snack"], key="sel_tiempo_chef")
        antojo = st.text_input("Ingredientes disponibles:", placeholder="Ej. Arrachera, nopales y tortillas", key="in_antojo_chef")
        if st.button("🤖 Inventar Receta", type="primary", key="btn_inventar_chef"):
            if not api_key:
                st.session_state.nueva_receta_ia = {
                    "tiempo": t_chef_sel, "nombre": f"Receta Fit: {antojo[:20] or 'Especial'}", "kcal": 520, "prot": 38, "carb": 42, "grasa": 19,
                    "carb_load": False,
                    "ingredientes": antojo or "150g proteína magra, 2 cereales, 1 taza vegetales, 1/3 aguacate.",
                    "preparacion": "1. Cocina la proteína a la plancha. 2. Saltea vegetales. 3. Sirve con aguacate.",
                    "items_compra": {f"Ingredientes ({antojo[:15] or 'IA'})": 1}
                }
            else:
                from google import genai
                client = genai.Client(api_key=api_key)
                prompt = f'Crea 1 receta mexicana saludable para {t_chef_sel} usando "{antojo}". Responde SOLO JSON: {{"tiempo": "{t_chef_sel}", "nombre": "Nombre", "kcal": 500, "prot": 35, "carb": 45, "grasa": 16, "carb_load": false, "ingredientes": "lista", "preparacion": "pasos", "items_compra": {{"Pollo (g)": 150}}}}'
                resp = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
                st.session_state.nueva_receta_ia = json.loads(resp.text.strip().replace("```json", "").replace("```", ""))

        if "nueva_receta_ia" in st.session_state and st.session_state.nueva_receta_ia:
            nr = st.session_state.nueva_receta_ia
            st.success(f"**{nr['nombre']}** ({nr['kcal']} kcal)\n\n**Ingredientes:** {nr['ingredientes']}\n\n**Preparación:** {nr['preparacion']}")
            if st.button("💾 Guardar en mi Menú Permanente", key="btn_guardar_chef"):
                st.session_state.recetas_custom.append(nr); guardar_datos(); del st.session_state.nueva_receta_ia; st.rerun()

def mostrar_progreso_y_bascula(api_key=""):
    t_basc, t_hist = st.tabs(["⚖️ Composición Corporal", "📊 Comida vs. Ejercicio"])
    with t_basc:
        df_r = pd.DataFrame(st.session_state.bascula_history)
        ult, ant = df_r.iloc[-1], df_r.iloc[-2] if len(df_r) > 1 else df_r.iloc[-1]
        est_m = st.session_state.perfil["estatura_cm"] / 100
        imc_calc = round(ult["peso"] / (est_m ** 2), 1)
        st.markdown(f"""<div class="hero-card"><div style="color:#64748B; font-size:12px; font-weight:700;">PUNTUACIÓN ({ult['fecha']})</div>
            <div style="font-size:38px; font-weight:900; color:#0EA5E9;">{ult.get('score', 78)}/100 pts</div>
            <div style="color:#475569; font-size:13px;">Peso Ideal: <b>{round(23.9*(est_m**2), 1)} kg</b> • Estatura: {st.session_state.perfil['estatura_cm']} cm</div></div>""", unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)
        c1.metric("⚖️ Peso", f"{ult['peso']} kg", f"{round(ult['peso']-ant['peso'], 2)} kg")
        c2.metric("🔥 Grasa (11–20%)", f"{ult['grasa_pct']}%", f"{round(ult['grasa_pct']-ant['grasa_pct'], 1)}%", delta_color="inverse")
        c3.metric("💪 Músculo", f"{ult['musculo_kg']} kg", f"{round(ult['musculo_kg']-ant['musculo_kg'], 2)} kg")
        c4, c5, c6 = st.columns(3)
        c4.metric("🦴 Músq. Esq.", f"{ult.get('esq_kg', 38.2)} kg", "Excelente")
        c5.metric("🫀 Visceral (1–9)", f"Nivel {ult['visceral']}", "Saludable")
        c6.metric("📊 IMC (18.5–24.9)", f"{imc_calc}", "Normal" if imc_calc < 25 else "Alto")
        st.line_chart(df_r.set_index("fecha")[["peso", "musculo_kg"]], color=["#0EA5E9", "#10B981"])

        with st.expander("📸 Registro Manual de Báscula"):
            ca, cb = st.columns(2)
            np = ca.number_input("Peso (kg)", value=float(ult["peso"]), step=0.05, key="in_np")
            ng = cb.number_input("% Grasa", value=float(ult["grasa_pct"]), step=0.1, key="in_ng")
            nm = ca.number_input("Músculo (kg)", value=float(ult["musculo_kg"]), step=0.1, key="in_nm")
            ne = cb.number_input("Músq. Esquelético (kg)", value=float(ult.get("esq_kg", 38.2)), step=0.1, key="in_ne")
            if st.button("Guardar Medición", type="primary", key="btn_save_basc"):
                st.session_state.bascula_history.append({
                    "fecha": str(date.today()), "peso": np, "grasa_pct": ng, "musculo_kg": nm, "esq_kg": ne,
                    "agua_kg": ult.get("agua_kg", 48.9), "visceral": ult["visceral"], "tmb": ult["tmb"], "score": 79, "imc": imc_calc
                })
                guardar_datos(); st.rerun()

    with t_hist:
        df_h = pd.DataFrame(st.session_state.historial_diario)
        df_h["balance_neto"] = df_h["kcal_in"] - df_h["kcal_out"]
        st.bar_chart(df_h.set_index("fecha")[["kcal_in", "kcal_out"]], color=["#3B82F6", "#10B981"])
        st.dataframe(df_h, use_container_width=True, hide_index=True)

def mostrar_plan():
    st.subheader("👤 Perfil Biométrico")
    c1, c2, c3 = st.columns(3)
    st.session_state.perfil["sexo"] = c1.selectbox("Sexo", ["Hombre", "Mujer"], index=0 if st.session_state.perfil["sexo"] == "Hombre" else 1, key="sel_sexo")
    st.session_state.perfil["edad"] = c2.number_input("Edad", value=st.session_state.perfil["edad"], step=1, key="in_edad")
    st.session_state.perfil["estatura_cm"] = c3.number_input("Estatura (cm)", value=st.session_state.perfil["estatura_cm"], step=1, key="in_est")

    st.divider()
    st.subheader("🎯 Control de Macros (Opcional)")
    usar_macros = st.toggle("Mostrar barras de Proteína, Carbs y Grasas en Hoy", value=st.session_state.get("usar_macros", True), key="tgl_macros")
    st.session_state["usar_macros"] = usar_macros
    if usar_macros:
        m1, m2, m3 = st.columns(3)
        p_pct = m1.number_input("% Proteína", min_value=10, max_value=60, value=st.session_state.get("pct_p", 28), step=1, key="in_pct_p")
        c_pct = m2.number_input("% Carbs", min_value=10, max_value=70, value=st.session_state.get("pct_c", 40), step=1, key="in_pct_c")
        g_pct = m3.number_input("% Grasas", min_value=10, max_value=60, value=st.session_state.get("pct_g", 32), step=1, key="in_pct_g")
        st.session_state["pct_p"], st.session_state["pct_c"], st.session_state["pct_g"] = p_pct, c_pct, g_pct
        if p_pct + c_pct + g_pct != 100:
            st.warning(f"La suma actual es {p_pct + c_pct + g_pct}% (ideal: 100%).")

    st.divider()
    st.subheader("⏰ Alerta de Comidas")
    st.session_state["hora_alerta"] = st.slider(
        "Avisarme si tengo comidas sin marcar a partir de las:",
        min_value=12, max_value=23, value=st.session_state.get("hora_alerta", 20), format="%d:00 hrs", key="sld_hora_alerta"
    )

    st.divider()
    st.subheader("📅 Calorías por Día de la Semana")
    cols = st.columns(2)
    for idx, dia in enumerate(["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]):
        st.session_state.metas_dias[dia] = cols[idx % 2].number_input(f"{dia} (kcal)", value=st.session_state.metas_dias[dia], step=50, key=f"meta_{dia}")

    if st.button("💾 Guardar Cambios del Plan", type="primary", key="btn_save_plan"):
        guardar_datos(); st.success("✅ Configuración guardada.")
# === FIN PARTE 2 DE 2: vistas_extra.py ===