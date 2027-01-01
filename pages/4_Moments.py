import streamlit as st
from utils.nov_idioma import fecha_corta, mes_y_anio, t
import random
from utils.sqlite_store import insertar
from utils.nov_memory import append_entry, get_entries
from utils.nov_detection import detectar_crisis
from utils.nov_patterns import fecha_de_entrada
from utils.nov_seguimiento import momento_para_recordar
from utils.nov_vistas import guardado_en

# Page title and what the page is for
st.title(t("mom.title"))
st.caption(t("mom.purpose"))

# Now and then a saved moment comes back, chosen once per visit and kept while the page is open
if "momento_recordado" not in st.session_state:
    elegido = momento_para_recordar(get_entries())
    st.session_state["momento_recordado"] = elegido["id"] if elegido and elegido.get("id") else ""
if st.session_state["momento_recordado"]:
    viejo = next((e for e in get_entries() if e.get("id") == st.session_state["momento_recordado"]), None)
    if viejo:
        fecha_vieja = fecha_de_entrada(viejo)
        titulo = ", ".join(viejo.get("tags") or []) or str(viejo.get("text", ""))[:40]
        st.info(t("mom.remember", momento=titulo, fecha=fecha_corta(fecha_vieja) if fecha_vieja else ""))

# Title, description, and a 0-10 impact rating for the moment
momento = st.text_input(t("mom.name"))
descripcion = st.text_area(t("mom.what"))
importancia = st.slider(t("mom.slider"), 0, 10, 5)

# Warm, randomized companion message shown above the save button
st.info(random.choice(t("mom.companion")))

# Persist the entry to SQLite and to the JSON memory on save
if st.button(t("common.save")):

    # Require both title and description before saving
    if momento.strip() == "" or descripcion.strip() == "":
        st.warning(t("mom.warn"))
    else:
        extra = f"Importance: {importancia}"
        insertar("moment", descripcion, extra)

        # Store the moment with its title as a tag and its importance score
        append_entry(
            {
                "section": "moments",
                "text": descripcion.strip(),
                "tags": [momento.strip()] if momento.strip() else [],
                "mode": "normal",
                "importance": int(importancia),
            }
        )
        # Saved as always; an explicit crisis message gets the same fixed text as in the chat
        if detectar_crisis(f"{momento}. {descripcion}"):
            st.info(t("r.crisis").replace("findahelpline.com", "[findahelpline.com](https://findahelpline.com)"))
        else:
            st.success(t("mom.ok"))

# What has been saved here, month by month
st.divider()
st.subheader(t("view.saved_title"))
meses = guardado_en(get_entries(), "moments")
if not meses:
    st.caption(t("view.empty"))
for i, mes in enumerate(meses):
    nombre_mes = mes_y_anio(mes["anio"], mes["mes"]) if mes["anio"] else t("view.undated")
    with st.expander(t("view.month", mes=nombre_mes, n=len(mes["entradas"])), expanded=(i == 0)):
        for e in mes["entradas"]:
            fecha = fecha_de_entrada(e)
            detalles = [fecha_corta(fecha)] if fecha else []
            if e.get("importance") is not None:
                detalles.append(t("view.importance", x=e["importance"]))
            if e.get("from_chat"):
                detalles.append(t("view.from_chat"))
            titulo = ", ".join(e.get("tags") or [])
            if titulo:
                st.markdown(f"**{titulo}**")
            st.caption(" · ".join(detalles))
            st.write(e.get("text", ""))
