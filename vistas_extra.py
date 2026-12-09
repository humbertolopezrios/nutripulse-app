# === INICIO PARTE 1 DE 3: vistas_extra.py ===
from datetime import date, datetime
import json, re
import altair as alt
from database import guardar_datos, obtener_todas_recetas
import pandas as pd
from PIL import Image
import streamlit as st

def limpiar_json_ia(texto):
  limpio = texto.strip()
  if "```" in limpio:
    limpio = re.sub(r"```(?:json)?", "", limpio).replace("```", "").strip()
  return json.loads(limpio)

def formatear_pasos(texto):
  pasos = re.split(r"(?=\b\d+\.)", str(texto).strip())
  lineas = [p.strip() for p in pasos if p.strip()]
  return "\n\n".join(lineas) if len(lineas) > 1 else str(texto)

def redondear_porcion_humana(nombre_ing, cantidad):
  if "(g)" in nombre_ing or "(ml)" in nombre_ing:
    return max(5, round(cantidad / 5) * 5)
  cuartos = round(cantidad * 4) / 4
  return max(0.25, cuartos)

def escalar_receta_a_meta(receta, meta_kcal_tiempo):
  if not receta or receta.get("kcal", 0) <= 0 or receta["kcal"] == meta_kcal_tiempo:
    return receta
  factor = meta_kcal_tiempo / receta["kcal"]
  r_aj = dict(receta)
  r_aj["kcal"] = round(receta["kcal"] * factor)
  r_aj["prot"] = round(receta["prot"] * factor)
  r_aj["carb"] = round(receta["carb"] * factor)
  r_aj["grasa"] = round(receta["grasa"] * factor)
  if "items_compra" in receta:
    r_aj["items_compra"] = {
        k: redondear_porcion_humana(k, v * factor)
        for k, v in receta["items_compra"].items()
    }
  return r_aj

def es_receta_duplicada(nueva_r, lista_existente):
  ings_nuevos = set(nueva_r.get("items_compra", {}).keys())
  for ex in lista_existente:
    if ex["nombre"].lower().strip() == nueva_r["nombre"].lower().strip():
      return True
    ings_ex = set(ex.get("items_compra", {}).keys())
    if ings_nuevos and ings_ex:
      similitud = len(ings_nuevos & ings_ex) / max(len(ings_nuevos | ings_ex), 1)
      if similitud >= 0.75:
        return True
  return False

def mostrar_imagen_platillo(r):
  colores = {
      "Desayuno": ("#FEF3C7", "#D97706", "🍳"),
      "Comida": ("#DCFCE7", "#059669", "🥗"),
      "Cena": ("#DBEAFE", "#2563EB", "🌮"),
      "Snack": ("#FCE7F3", "#DB2777", "🍓"),
  }
  bg, fg, icono = colores.get(r["tiempo"], ("#F1F5F9", "#475569", "🍽️"))
  st.markdown(
      f"""<div style="border-radius:16px; background:{bg}; border:1px solid {fg}33; height:76px; display:flex; flex-direction:column; align-items:center; justify-content:center;">
        <div style="font-size:28px; line-height:1;">{icono}</div>
        <div style="font-size:10px; font-weight:800; color:{fg} !important; margin-top:4px;">{r['tiempo'].upper()}</div>
    </div>""",
      unsafe_allow_html=True,
  )
# === FIN PARTE 1 DE 3: vistas_extra.py ===
# === INICIO PARTE 2 DE 3: vistas_extra.py ===
def mostrar_menus_y_chef(api_key=""):
  todas = obtener_todas_recetas()
  todas_ord = list(reversed(st.session_state.get("recetas_custom", []))) + [
      r for r in todas if r not in st.session_state.get("recetas_custom", [])
  ]
  mapa_recetas = {r["nombre"]: r for r in todas_ord}
  ocultas = st.session_state.get("recetas_ocultas", [])
  activas = [r for r in todas_ord if r["nombre"] not in ocultas]

  dias_sem = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
  reparto = {"Desayuno": 0.25, "Comida": 0.35, "Cena": 0.25, "Snack": 0.15}

  desayunos = [r["nombre"] for r in activas if r["tiempo"] == "Desayuno"]
  comidas = [r["nombre"] for r in activas if r["tiempo"] == "Comida"]
  cenas = [r["nombre"] for r in activas if r["tiempo"] == "Cena"]
  snacks = [r["nombre"] for r in activas if r["tiempo"] == "Snack"]

  if "semana_real" not in st.session_state:
    st.session_state["semana_real"] = {
        d: {
            "activo": d in ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"],
            "Desayuno": desayunos[0],
            "Comida": comidas[0],
            "Cena": cenas[0],
            "Snack": snacks[0],
        }
        for d in dias_sem
    }
  sem = st.session_state["semana_real"]

  def recalcular_super_real():
    lista_s = {}
    for d_nom, d_info in sem.items():
      if d_info.get("activo"):
        meta_d = st.session_state.metas_dias.get(d_nom, 2000)
        for t_lbl in ["Desayuno", "Comida", "Cena", "Snack"]:
          nom = d_info.get(t_lbl, "")
          r_esc = escalar_receta_a_meta(mapa_recetas.get(nom, {}), round(meta_d * reparto[t_lbl]))
          for prod, cant in r_esc.get("items_compra", {}).items():
            lista_s[prod] = round(lista_s.get(prod, 0) + cant, 2)
    st.session_state.lista_super_actual = lista_s

  if not st.session_state.get("lista_super_actual"):
    recalcular_super_real()

  v_sem, v_sup, v_rec = st.tabs(["📅 Mi Semana", "🛒 Lista Súper", "📖 Recetas & Chef IA"])

  with v_sem:
    dia_hoy_n = dias_sem[datetime.today().weekday()]
    c_sel, c_act = st.columns([2.5, 1.5])
    dia_ver = c_sel.selectbox("Día:", dias_sem, index=dias_sem.index(dia_hoy_n), key="sel_dia_cocinar", label_visibility="collapsed")
    es_act = c_act.toggle("Dieta Activa", value=sem[dia_ver].get("activo", True), key=f"tgl_sem_{dia_ver}")
    if es_act != sem[dia_ver].get("activo", True):
      sem[dia_ver]["activo"] = es_act
      recalcular_super_real()
      guardar_datos()
      st.rerun()

    info_ver = sem[dia_ver]
    meta_ver = st.session_state.metas_dias.get(dia_ver, 2000)

    if not es_act:
      st.info(f"🌴 **{dia_ver}** está configurado como **Día Libre** (no suma ingredientes al súper).")
    else:
      modo_ed = st.toggle("✏️ Cambiar platillos de este día", key=f"ed_mode_{dia_ver}")
      if modo_ed:
        c1, c2 = st.columns(2)
        sd = c1.selectbox("Desayuno", desayunos, index=desayunos.index(info_ver["Desayuno"]) if info_ver["Desayuno"] in desayunos else 0, key=f"sd_{dia_ver}")
        sc = c2.selectbox("Comida", comidas, index=comidas.index(info_ver["Comida"]) if info_ver["Comida"] in comidas else 0, key=f"sc_{dia_ver}")
        sn = c1.selectbox("Cena", cenas, index=cenas.index(info_ver["Cena"]) if info_ver["Cena"] in cenas else 0, key=f"sn_{dia_ver}")
        ss = c2.selectbox("Snack", snacks, index=snacks.index(info_ver["Snack"]) if info_ver["Snack"] in snacks else 0, key=f"ss_{dia_ver}")
        b1, b2 = st.columns(2)
        if b1.button("💾 Guardar Día", type="primary", key="btn_save_dia_real"):
          sem[dia_ver].update({"Desayuno": sd, "Comida": sc, "Cena": sn, "Snack": ss})
          recalcular_super_real()
          guardar_datos()
          st.rerun()
        if b2.button("📋 Copiar a Días Activos", key="btn_copy_activos"):
          for d_k, d_v in sem.items():
            if d_v["activo"]:
              sem[d_k].update({"Desayuno": sd, "Comida": sc, "Cena": sn, "Snack": ss})
          recalcular_super_real()
          guardar_datos()
          st.rerun()
      else:
        for tiempo_lbl in ["Desayuno", "Comida", "Cena", "Snack"]:
          r_base = mapa_recetas.get(info_ver[tiempo_lbl])
          if r_base:
            r = escalar_receta_a_meta(r_base, round(meta_ver * reparto[tiempo_lbl]))
            c_img, c_info = st.columns([1, 3])
            with c_img:
              mostrar_imagen_platillo(r)
            with c_info:
              st.markdown(f"**{r['nombre']}**")
              st.caption(f"🔥 {r['kcal']} kcal • P:{r['prot']}g C:{r['carb']}g G:{r['grasa']}g")
              with st.expander("Ver receta"):
                if "items_compra" in r:
                  st.write("**Porciones:** " + ", ".join([f"{k}: {v}" for k, v in r["items_compra"].items()]))
                st.markdown(formatear_pasos(r.get("preparacion", "")))

  with v_sup:
    dias_on = [d[:3] for d, v in sem.items() if v.get("activo")]
    st.caption(f"Calculado para tus días activos: **{', '.join(dias_on) if dias_on else 'Ninguno'}**")
    lista_actual = st.session_state.get("lista_super_actual", {})
    if not lista_actual:
      st.info("Activa al menos un día en **Mi Semana** para generar tu lista.")
    else:
      if "en_despensa" not in st.session_state:
        st.session_state["en_despensa"] = {}
      desp = st.session_state["en_despensa"]
      for prod, total_req in lista_actual.items():
        tengo_cant = desp.get(prod, 0)
        completo = tengo_cant >= total_req
        falta_cant = round(max(0, total_req - tengo_cant), 2)
        etiqueta = f"**{prod}:** {total_req} ✅" if completo else f"**{prod}:** {total_req} *(Falta: {falta_cant})*"
        marcado = st.checkbox(etiqueta, value=completo, key=f"chk_sp_{prod}_{total_req}")
        if marcado and not completo:
          desp[prod] = total_req
          guardar_datos()
          st.rerun()
        elif not marcado and completo:
          desp[prod] = 0
          guardar_datos()
          st.rerun()

  with v_rec:
    crear_ia = st.toggle("👨‍🍳 Chef Virtual IA (Inventar Receta)", key="tgl_chef_ia")
    if crear_ia:
      c_ia1, c_ia2 = st.columns([1.3, 2.7])
      t_chef_sel = c_ia1.selectbox("Tiempo:", ["Desayuno", "Comida", "Cena", "Snack"], key="sel_t_chef")
      antojo = c_ia2.text_input("Ingredientes:", placeholder="Ej. Arrachera y nopales", key="in_ant_chef")
      if st.button("🤖 Inventar Receta con IA", type="primary", key="btn_inv_chef"):
        if not api_key:
          st.warning("Conecta tu Gemini API Key arriba para usar el Chef IA.")
        else:
          try:
            from google import genai
            cl = genai.Client(api_key=api_key)
            meta_obj = round(2000 * reparto.get(t_chef_sel, 0.25))
            prompt_ia = f"Crea 1 receta fit mexicana de aprox {meta_obj} kcal para {t_chef_sel} usando '{antojo}'. Responde SOLO JSON válido: {{\"nombre\":\"X\",\"kcal\":{meta_obj},\"prot\":35,\"carb\":42,\"grasa\":16,\"ingredientes\":\"lista\",\"preparacion\":\"1. Paso uno. 2. Paso dos.\",\"items_compra\":{{\"Ingrediente (g/pza)\":1}}}}"
            resp = cl.models.generate_content(model="gemini-2.5-flash", contents=prompt_ia)
            d_ia = limpiar_json_ia(resp.text)
            d_ia.update({"tiempo": t_chef_sel, "carb_load": False})
            st.session_state.nueva_receta_ia = d_ia
          except Exception as e:
            st.error(f"Error al generar receta: {e}")

      if st.session_state.get("nueva_receta_ia"):
        nr = st.session_state.nueva_receta_ia
        st.success(f"**{nr['nombre']}** ({nr['kcal']} kcal)")
        st.markdown(formatear_pasos(nr["preparacion"]))
        if st.button("💾 Guardar en Recetario", key="btn_save_chef"):
          if es_receta_duplicada(nr, todas_ord):
            st.warning("⚠️ Ya existe una receta muy similar.")
          else:
            st.session_state.recetas_custom.append(nr)
            guardar_datos()
            del st.session_state.nueva_receta_ia
            st.rerun()

    filtro_t = st.selectbox("Categoría:", ["Desayuno", "Comida", "Cena", "Snack", "🔥 Carb Load"], key="sel_f_cat")
    for idx_r, r in enumerate(activas):
      if filtro_t == "🔥 Carb Load" and not r.get("carb_load"):
        continue
      if filtro_t != "🔥 Carb Load" and r["tiempo"] != filtro_t:
        continue
      badge = '<span class="carb-badge">🔥 CARB LOAD</span>' if r.get("carb_load") else ""
      c_rec, c_del = st.columns([5, 1])
      c_rec.markdown(
          f"""<div class="recipe-card"><b>{r['nombre']}{badge}</b><br>
                <span style="color:#059669 !important; font-size:12px; font-weight:700;">{r['kcal']} kcal • P:{r['prot']}g C:{r['carb']}g G:{r['grasa']}g</span><br>
                <small>{r['ingredientes']}</small></div>""",
          unsafe_allow_html=True,
      )
      if c_del.button("🗑️", key=f"del_rec_{idx_r}_{r['nombre']}"):
        st.session_state.recetas_custom = [x for x in st.session_state.recetas_custom if x["nombre"] != r["nombre"]]
        if "recetas_ocultas" not in st.session_state:
          st.session_state["recetas_ocultas"] = []
        st.session_state["recetas_ocultas"].append(r["nombre"])
        guardar_datos()
        st.rerun()
# === FIN PARTE 2 DE 3: vistas_extra.py ===
# === INICIO PARTE 3A: vistas_extra.py ===
def mostrar_progreso_y_plan(api_key=""):
  df_r = pd.DataFrame(st.session_state.bascula_history)
  ini, ult = df_r.iloc[0], df_r.iloc[-1]
  ant = df_r.iloc[-2] if len(df_r) > 1 else ult
  est_m = st.session_state.perfil["estatura_cm"] / 100
  imc_calc = round(ult["peso"] / (est_m**2), 1)
  peso_ideal = round(23.9 * (est_m**2), 1)

  st.markdown(
      f"""<div class="hero-card"><div style="font-size:11px; font-weight:700;">PUNTUACIÓN CORPORAL ({ult['fecha']})</div>
          <div style="font-size:34px; font-weight:900; color:#0EA5E9 !important;">{ult.get('score', 78)}<span style="font-size:15px;">/100 pts</span></div>
          <div style="font-size:12px;">Peso Ideal: <b>{peso_ideal} kg</b> • Estatura: {st.session_state.perfil['estatura_cm']} cm</div></div>""",
      unsafe_allow_html=True,
  )
  c1, c2, c3 = st.columns(3)
  c1.metric("⚖️ Peso", f"{ult['peso']} kg", f"{round(ult['peso']-ant['peso'], 2)} kg")
  c2.metric("🔥 Grasa", f"{ult['grasa_pct']}%", f"{round(ult['grasa_pct']-ant['grasa_pct'], 1)}%", delta_color="inverse")
  c3.metric("💪 Músculo", f"{ult['musculo_kg']} kg", f"{round(ult['musculo_kg']-ant['musculo_kg'], 2)} kg")

  c4, c5, c6 = st.columns(3)
  c4.metric("🦴 Músq. Esq.", f"{ult.get('esq_kg', 38.2)} kg", f"{round(ult.get('esq_kg', 38.2)-ant.get('esq_kg', 38.2), 2)} kg")
  c5.metric("💧 Agua Corp.", f"{ult.get('agua_kg', 48.9)} kg", f"{round(ult.get('agua_kg', 48.9)-ant.get('agua_kg', 48.9), 2)} kg")
  c6.metric("🫀 Visceral", f"Nivel {ult['visceral']}", "1–9 sano")

  c7, c8, c9 = st.columns(3)
  c7.metric("📊 IMC", f"{imc_calc}", "Normal" if imc_calc < 25 else "Músculo")
  c8.metric("⚡ TMB Basal", f"{ult['tmb']} kcal", "Reposo")
  c9.metric("🎯 Meta Grasa", f"{peso_ideal} kg", f"{round(peso_ideal - ult['peso'], 1)} kg")

  with st.expander("🤖 Subir PDF de Dieta o Foto de Báscula (Procesar con IA)"):
    c_up1, c_up2 = st.columns(2)
    pdf_nutri = c_up1.file_uploader("📄 PDF Dieta", type=["pdf"], key="up_pdf_nutri")
    if pdf_nutri:
      st.session_state["archivo_pdf_bytes"] = pdf_nutri.getvalue()
      st.session_state["archivo_pdf_nombre"] = pdf_nutri.name

    img_nutri = c_up2.file_uploader("⚖️ Foto Báscula", type=["jpg", "png"], key="up_img_nutri")
    if img_nutri:
      st.session_state["archivo_img_bytes"] = img_nutri.getvalue()
      st.session_state["archivo_img_nombre"] = img_nutri.name

    c_ia1, c_ia2 = st.columns(2)
    if st.session_state.get("archivo_pdf_bytes") and c_ia1.button("🤖 Extraer Recetas PDF (IA)", type="primary", key="btn_ia_pdf"):
      if not api_key:
        st.warning("Conecta tu Gemini API Key arriba.")
      else:
        try:
          from google import genai
          from google.genai import types
          cl = genai.Client(api_key=api_key)
          prompt_pdf = 'Analiza este PDF de dieta y extrae todos los platillos. Responde SOLO JSON válido como lista: [{"tiempo":"Desayuno","nombre":"X","kcal":500,"prot":35,"carb":45,"grasa":15,"carb_load":false,"ingredientes":"lista","preparacion":"1. Paso 1. 2. Paso 2.","items_compra":{"Ingrediente (g/pza)":1}}]'
          resp_pdf = cl.models.generate_content(
              model="gemini-2.5-flash",
              contents=[types.Part.from_bytes(data=st.session_state["archivo_pdf_bytes"], mime_type="application/pdf"), prompt_pdf],
          )
          nuevas_r = limpiar_json_ia(resp_pdf.text)
          agregadas = 0
          todas_act = obtener_todas_recetas()
          for r_item in nuevas_r:
            if not es_receta_duplicada(r_item, todas_act):
              st.session_state.recetas_custom.append(r_item)
              agregadas += 1
          guardar_datos()
          st.success(f"✅ ¡IA importó {agregadas} recetas nuevas!")
          st.rerun()
        except Exception as e:
          st.error(f"Error leyendo PDF: {e}")

    if st.session_state.get("archivo_img_bytes") and c_ia2.button("🤖 Leer Báscula Foto (IA)", type="primary", key="btn_ia_img"):
      if not api_key:
        st.warning("Conecta tu Gemini API Key arriba.")
      else:
        try:
          from google import genai
          from google.genai import types
          cl = genai.Client(api_key=api_key)
          prompt_b = 'Extrae los datos de esta báscula y responde SOLO JSON: {"peso":85.0,"grasa_pct":21.0,"musculo_kg":63.0,"esq_kg":38.5,"agua_kg":49.0,"visceral":6,"tmb":1820,"score":80}'
          resp_b = cl.models.generate_content(
              model="gemini-2.5-flash",
              contents=[types.Part.from_bytes(data=st.session_state["archivo_img_bytes"], mime_type="image/png"), prompt_b],
          )
          db_ia = limpiar_json_ia(resp_b.text)
          st.session_state.bascula_history.append({
              "fecha": str(date.today()), "peso": float(db_ia["peso"]), "grasa_pct": float(db_ia["grasa_pct"]),
              "musculo_kg": float(db_ia["musculo_kg"]), "esq_kg": float(db_ia["esq_kg"]), "agua_kg": float(db_ia["agua_kg"]),
              "visceral": int(db_ia["visceral"]), "tmb": int(db_ia["tmb"]), "score": int(db_ia.get("score", 80)),
              "imc": round(float(db_ia["peso"]) / (est_m**2), 1),
          })
          guardar_datos()
          st.success("✅ ¡Báscula actualizada!")
          st.rerun()
        except Exception as e:
          st.error(f"Error leyendo imagen: {e}")

    c_dl1, c_dl2 = st.columns(2)
    if st.session_state.get("archivo_pdf_bytes"):
      c_dl1.download_button("⬇️ Descargar PDF", data=st.session_state["archivo_pdf_bytes"], file_name=st.session_state.get("archivo_pdf_nombre", "Dieta.pdf"), mime="application/pdf", key="dl_pdf_btn")
    if st.session_state.get("archivo_img_bytes"):
      c_dl2.download_button("⬇️ Descargar Foto", data=st.session_state["archivo_img_bytes"], file_name=st.session_state.get("archivo_img_nombre", "Bascula.png"), mime="image/png", key="dl_img_btn")
# === FIN PARTE 3A: vistas_extra.py ===
# === INICIO PARTE 3B: vistas_extra.py ===
  df_h = pd.DataFrame(st.session_state.historial_diario)
  prom_kcal = int(df_h["kcal_in"].mean())
  cambio_p = round(ult["peso"] - ini["peso"], 2)
  st.subheader("🔍 Impacto Calorías vs. Peso")
  st.caption(f"Barras azules = Calorías (Prom: {prom_kcal} kcal) • Línea roja = Peso ({cambio_p:+} kg).")
  pmin, pmax = df_h["peso"].min() - 0.5, df_h["peso"].max() + 0.5
  base_c = alt.Chart(df_h).encode(x=alt.X("fecha:N", title="", axis=alt.Axis(labelAngle=0)))
  barras_k = base_c.mark_bar(opacity=0.4, color="#3B82F6", cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(y=alt.Y("kcal_in:Q", title="kcal"))
  linea_p = base_c.mark_line(point=True, strokeWidth=3, color="#EF4444").encode(y=alt.Y("peso:Q", title="kg", scale=alt.Scale(domain=[round(pmin, 1), round(pmax, 1)])))
  etq_p = base_c.mark_text(dy=-12, fontWeight="bold", color="#EF4444").encode(y=alt.Y("peso:Q", scale=alt.Scale(domain=[round(pmin, 1), round(pmax, 1)])), text=alt.Text("peso:Q", format=".1f"))
  st.altair_chart(alt.layer(barras_k, linea_p + etq_p).resolve_scale(y="independent").properties(height=220), use_container_width=True)

  if st.button("🧠 Analizar Mi Progreso con Coach IA", key="btn_coach_ia"):
    if not api_key:
      st.warning("Conecta tu Gemini API Key arriba para obtener tu diagnóstico IA.")
    else:
      try:
        from google import genai
        cl = genai.Client(api_key=api_key)
        resumen_datos = f"Historial diario: {st.session_state.historial_diario}. Historial bascula: {st.session_state.bascula_history}."
        resp_c = cl.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"Eres un nutriólogo deportivo experto. Analiza brevemente en 3 viñetas claras cómo las calorías consumidas y entrenos están impactando en peso, grasa y músculo esquelético: {resumen_datos}",
        )
        st.info(resp_c.text)
      except Exception as e:
        st.error(f"Error en Coach IA: {e}")

  with st.expander("📊 Rangos Clínicos y Tu Estado Actual"):
    es_h = st.session_state.perfil["sexo"] == "Hombre"
    g_ok = ult["grasa_pct"] <= (20.0 if es_h else 30.0)
    filas = [
        {"Métrica": "🔥 % Grasa", "Tú": f"{ult['grasa_pct']}%", "Bajo": "< 10%", "Saludable": "11% – 20%", "Alto": "> 20.1%", "Estado": "✅ Óptimo" if g_ok else "🟡 Cerca de meta"},
        {"Métrica": "🦴 Músq. Esq.", "Tú": f"{ult.get('esq_kg', 38.2)} kg", "Bajo": "< 33 kg", "Saludable": "33 – 40+ kg", "Alto": "Sin límite", "Estado": "✅ Excelente"},
        {"Métrica": "💪 Masa Musc.", "Tú": f"{ult['musculo_kg']} kg", "Bajo": "< 54 kg", "Saludable": "54 – 65+ kg", "Alto": "Sin límite", "Estado": "✅ Óptimo"},
        {"Métrica": "🫀 Visceral", "Tú": f"Nivel {ult['visceral']}", "Bajo": "N/A", "Saludable": "Nivel 1–9", "Alto": "10–15+", "Estado": "✅ Saludable"},
        {"Métrica": "💧 Agua Corp.", "Tú": f"{ult.get('agua_kg', 48.9)} kg", "Bajo": "< 45 kg", "Saludable": "45 – 55 kg", "Alto": "> 56 kg", "Estado": "✅ Óptimo"},
        {"Métrica": "📊 IMC", "Tú": f"{imc_calc}", "Bajo": "< 18.5", "Saludable": "18.5–24.9", "Alto": "25.0–30+", "Estado": "✅ Normal" if imc_calc <= 24.9 else "🟡 Alto (músculo)"},
    ]
    st.dataframe(pd.DataFrame(filas), use_container_width=True, hide_index=True)

  with st.expander("🔔 Notificaciones y ⚙️ Configuración"):
    if "alertas_cfg" not in st.session_state:
      st.session_state["alertas_cfg"] = {"comidas": True, "entreno": False, "bascula": False, "habitos": False, "estilo": "Recordatorio a hora fija"}
    cfg = st.session_state["alertas_cfg"]
    estilos_l = ["Recordatorio a hora fija", "Suave (Solo al abrir app)", "Silencioso (Todo apagado)"]
    cfg["estilo"] = st.radio("Avisos:", estilos_l, index=estilos_l.index(cfg.get("estilo", "Recordatorio a hora fija")), key="rad_estilo_alerta")
    c_p1, c_p2, c_p3 = st.columns(3)
    st.session_state.perfil["sexo"] = c_p1.selectbox("Sexo", ["Hombre", "Mujer"], index=0 if st.session_state.perfil["sexo"] == "Hombre" else 1, key="sel_sexo")
    st.session_state.perfil["edad"] = c_p2.number_input("Edad", value=st.session_state.perfil["edad"], step=1, key="in_edad")
    st.session_state.perfil["estatura_cm"] = c_p3.number_input("Estatura", value=st.session_state.perfil["estatura_cm"], step=1, key="in_est")
    cols = st.columns(2)
    for idx, dia in enumerate(["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]):
      st.session_state.metas_dias[dia] = cols[idx % 2].number_input(f"{dia} (kcal)", value=st.session_state.metas_dias[dia], step=50, key=f"meta_{dia}")
    if st.button("💾 Guardar Todo", type="primary", key="btn_save_plan"):
      guardar_datos()
      st.success("✅ Guardado.")

  with st.expander("💾 Respaldo, Restauración y Reset (Para Nuevas Versiones)"):
    st.caption("Descarga tu historial completo antes de actualizar la app, o restaura un respaldo anterior.")
    claves_respaldo = [
        "perfil",
        "metas_dias",
        "checklist_hoy",
        "consumo_extra_hoy",
        "entreno_hoy",
        "habitos",
        "bascula_history",
        "historial_diario",
        "recetas_custom",
        "semana_real",
        "en_despensa",
    ]
    datos_export = {k: st.session_state[k] for k in claves_respaldo if k in st.session_state}
    c_bk1, c_bk2 = st.columns(2)
    c_bk1.download_button(
        "📥 Descargar Respaldo (.json)",
        data=json.dumps(datos_export, ensure_ascii=False, indent=2),
        file_name=f"nutripulse_backup_{date.today()}.json",
        mime="application/json",
        key="btn_dl_backup",
    )

    archivo_rest = c_bk2.file_uploader("📤 Subir Respaldo (.json)", type=["json"], key="up_restore_json")
    if archivo_rest and st.button("✅ Restaurar Datos Ahora", type="primary", key="btn_apply_restore"):
      try:
        cargado = json.loads(archivo_rest.getvalue().decode("utf-8"))
        for k, v in cargado.items():
          st.session_state[k] = v
        guardar_datos()
        st.success("✅ ¡Historial y configuraciones restauradas!")
        st.rerun()
      except Exception as e:
        st.error(f"Archivo inválido: {e}")

    st.divider()
    if st.button("🔄 Resetear App a Cero (Limpiar Datos)", key="btn_reset_app"):
      import os
      if os.path.exists("nutripulse_data.json"):
        os.remove("nutripulse_data.json")
      for k in list(st.session_state.keys()):
        del st.session_state[k]
      st.rerun()
# === FIN PARTE 3B: vistas_extra.py ===
