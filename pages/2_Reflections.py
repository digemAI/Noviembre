import streamlit as st
from utils.nov_idioma import fecha_corta, mes_y_anio, t
import random
from utils.sqlite_store import insertar
from utils.nov_memory import append_entry, get_entries
from utils.nov_detection import detectar_crisis
from utils.nov_patterns import fecha_de_entrada
from utils.nov_vistas import guardado_en

# Page title and what the page is for
st.title(t("refl.title"))
st.caption(t("refl.purpose"))

# Main input plus an optional tag for the reflection
texto = st.text_area(t("refl.q"))
extra = st.text_input(t("refl.tag"))

# Warm, randomized companion message shown above the save button
st.info(random.choice(t("refl.companion")))

# Persist the entry to SQLite and to the JSON memory on save
if st.button(t("common.save")):
    if texto.strip() == "":
        st.warning(t("refl.warn"))
    else:

        # Save to SQLite as historial
        insertar("reflection", texto, extra)
        append_entry(
            {
                "section": "reflections",
                "text": texto.strip(),
                "tags": [extra.strip()] if extra.strip() else [],
                "mode": "normal",
            }
        )
        # Saved as always; an explicit crisis message gets the same fixed text as in the chat
        if detectar_crisis(texto):
            st.info(t("r.crisis").replace("findahelpline.com", "[findahelpline.com](https://findahelpline.com)"))
        else:
            st.success(t("refl.ok"))

# What has been saved here, month by month. It is read after the save above, so a new entry shows up at once.
st.divider()
st.subheader(t("view.saved_title"))
meses = guardado_en(get_entries(), "reflections")
if not meses:
    st.caption(t("view.empty"))
for i, mes in enumerate(meses):
    nombre_mes = mes_y_anio(mes["anio"], mes["mes"]) if mes["anio"] else t("view.undated")
    with st.expander(t("view.month", mes=nombre_mes, n=len(mes["entradas"])), expanded=(i == 0)):
        for e in mes["entradas"]:
            fecha = fecha_de_entrada(e)
            detalles = [fecha_corta(fecha)] if fecha else []
            if e.get("tags"):
                detalles.append(", ".join(e["tags"]))
            if e.get("from_chat"):
                detalles.append(t("view.from_chat"))
            st.caption(" · ".join(detalles))
            st.write(e.get("text", ""))
