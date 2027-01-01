import random
from datetime import date

import streamlit as st

from utils.nov_idioma import fecha_corta, mes_y_anio, t
from utils.nov_memory import append_entry, get_entries
from utils.nov_detection import detectar_crisis
from utils.nov_patterns import fecha_de_entrada
from utils.nov_seguimiento import (
    ACTIVA,
    ESTADOS,
    dejar_de_preguntar,
    estado_de_meta,
    fecha_de_meta,
    marcar_estado,
    meta_para_seguimiento,
)
from utils.nov_vistas import guardado_en
from utils.sqlite_store import insertar

# Page title and what the page is for
st.title(t("goal.title"))
st.caption(t("goal.purpose"))

# A soft question about a goal whose date has passed. At most one per visit, and the
# person can answer it, set it aside for good, or just leave it: nothing is asked twice in a row.
if "seguimiento_id" not in st.session_state:
    pendiente = meta_para_seguimiento(get_entries(), date.today())
    st.session_state["seguimiento_id"] = pendiente["id"] if pendiente else ""

seguimiento_id = st.session_state["seguimiento_id"]
if seguimiento_id and not st.session_state.get("seguimiento_cerrado"):
    meta_pendiente = next((e for e in get_entries() if e.get("id") == seguimiento_id), None)
    if meta_pendiente is None:
        st.session_state["seguimiento_cerrado"] = True
    else:
        with st.container(border=True):
            st.write(t(
                "goal.followup",
                meta=meta_pendiente.get("text", ""),
                fecha=fecha_corta(fecha_de_meta(meta_pendiente)),
            ))
            col1, col2 = st.columns(2)
            col3, col4 = st.columns(2)
            respuesta = None
            if col1.button(t("goal.f_tell"), use_container_width=True, key="seg_contar"):
                respuesta = "contar"
            if col2.button(t("goal.f_done"), use_container_width=True, key="seg_lograda"):
                marcar_estado(seguimiento_id, "done")
                respuesta = "cerrar"
            if col3.button(t("goal.f_pause"), use_container_width=True, key="seg_pausa"):
                marcar_estado(seguimiento_id, "paused")
                respuesta = "cerrar"
            if col4.button(t("goal.f_never"), use_container_width=True, key="seg_nunca"):
                dejar_de_preguntar(seguimiento_id)
                respuesta = "cerrar"
            if respuesta:
                st.session_state["seguimiento_cerrado"] = True
                if respuesta == "contar":
                    st.switch_page("pages/0_Chat.py")
                st.rerun()

# Goal, target date, and optional motivation behind it
meta = st.text_input(t("goal.q"))
fecha = st.date_input(t("goal.date"))
razon = st.text_area(t("goal.why"))

# Warm, randomized companion message shown above the save button
st.info(random.choice(t("goal.companion")))

# Persist the entry to SQLite and to the JSON memory on save
if st.button(t("common.save")):

    # Require at least the goal text before saving
    if meta.strip() == "":
        st.warning(t("goal.warn"))
    else:

        # Bundle date and reason into a single extra field
        extra = f"{fecha} | {razon}"

        # Persist the entry to SQLite and to the JSON memory
        insertar("goal", meta, extra)
        append_entry(
            {
                "section": "goals",
                "text": meta.strip(),
                "tags": [],
                "mode": "normal",
                "extra": extra,
                "estado": ACTIVA,
            }
        )
        # Saved as always; an explicit crisis message gets the same fixed text as in the chat
        if detectar_crisis(f"{meta}. {razon}"):
            st.info(t("r.crisis").replace("findahelpline.com", "[findahelpline.com](https://findahelpline.com)"))
        else:
            st.success(t("goal.ok"))

# What has been saved here, month by month, each goal with its status
st.divider()
st.subheader(t("view.saved_title"))
meses = guardado_en(get_entries(), "goals")
if not meses:
    st.caption(t("view.empty"))

ETIQUETA_ESTADO = {"active": "goal.s_active", "paused": "goal.s_paused", "done": "goal.s_done"}


def guardar_estado(entry_id, clave):
    marcar_estado(entry_id, st.session_state[clave])


for i, mes in enumerate(meses):
    nombre_mes = mes_y_anio(mes["anio"], mes["mes"]) if mes["anio"] else t("view.undated")
    with st.expander(t("view.month", mes=nombre_mes, n=len(mes["entradas"])), expanded=(i == 0)):
        for e in mes["entradas"]:
            st.write(e.get("text", ""))
            para = fecha_de_meta(e)
            if para:
                st.caption(t("goal.date_was", fecha=fecha_corta(para)))
            if e.get("id"):
                clave = f"estado_{e['id']}"
                st.selectbox(
                    t("goal.state"),
                    ESTADOS,
                    index=ESTADOS.index(estado_de_meta(e)),
                    format_func=lambda v: t(ETIQUETA_ESTADO[v]),
                    key=clave,
                    on_change=guardar_estado,
                    args=(e["id"], clave),
                )
            st.divider()
