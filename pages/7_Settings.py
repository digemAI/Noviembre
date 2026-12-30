import streamlit as st

from utils.nov_ajustes import IDIOMAS, api_aceptada, guardar_api_aceptada, guardar_idioma
from utils.nov_chats import nombres_guardados
from utils.nov_importar import MAX_BYTES, ErrorDeImportacion, importar, leer_paquete
from utils.nov_exportar import a_json, a_markdown, nombre_de_archivo, resumen
from utils.nov_gasto import gastado_mes, tope_mensual
from utils.nov_idioma import idioma, t
from utils.nov_memory import get_entries
from utils.nov_motor import estado_api
from utils.nov_papelera import (
    borrar_de_la_papelera,
    chats_en_papelera,
    restaurar_chat,
)
from utils.nov_rutas import modo_demo
from utils.nov_uso import registrar_evento

# Settings is a screen of its own: a short list of rows, and each row opens its detail.
# Which row is open is remembered in the session; None means the list.
SECCION = "ajustes_seccion"


def cambiar_api():
    """Save the person's choice about Claude, and count it (on or off, nothing else) for the demo."""
    encendida = st.session_state["ajustes_api"]
    guardar_api_aceptada(encendida)
    registrar_evento("api_toggle", estado="on" if encendida else "off")

st.markdown(
    """
<style>
.st-key-filas_ajustes button {
    padding: 0.85rem 1rem;
}
.st-key-filas_ajustes button > div {
    justify-content: flex-start;
    width: 100%;
}
.st-key-filas_ajustes button p {
    text-align: left;
    font-size: 1.05rem;
}
</style>
""",
    unsafe_allow_html=True,
)

st.title(t("set.title"))

seccion = st.session_state.get(SECCION)


def abrir(clave):
    st.session_state[SECCION] = clave


def volver():
    st.session_state[SECCION] = None


def fila(clave, icono, titulo, valor=""):
    """One row of the list: icon, title and, when there is one, the current value."""
    texto = f"{icono}  {titulo}" + (f"  ·  {valor}" if valor else "")
    st.button(texto, key=f"fila_{clave}", use_container_width=True, on_click=abrir, args=(clave,))


if seccion is None:
    with st.container(key="filas_ajustes"):
        fila("nombre", "👤", t("set.row_name"), st.session_state.get("nombre") or "")
        fila("idioma", "🌐", t("set.row_lang"), IDIOMAS[idioma()])
        fila("privacidad", "🔒", t("set.row_privacy"))
        fila("acerca", "💜", t("set.row_about"))
    st.stop()

st.button(t("set.back"), icon=":material/arrow_back:", on_click=volver, key="ajustes_volver")

if seccion == "nombre":
    st.subheader(t("set.row_name"))
    nuevo_nombre = st.text_input(
        t("set.name_label"),
        value=st.session_state.get("nombre") or "",
        key="ajustes_nombre",
    )
    if st.button(t("set.save_name"), key="ajustes_guardar"):
        if nuevo_nombre.strip():
            st.session_state["nombre"] = nuevo_nombre.strip().title()
            st.rerun()
        else:
            st.warning(t("set.name_warn"))

elif seccion == "idioma":
    st.subheader(t("set.row_lang"))
    codigos = list(IDIOMAS)
    st.selectbox(
        t("set.lang_label"),
        codigos,
        index=codigos.index(idioma()),
        format_func=lambda c: IDIOMAS[c],
        key="ajustes_idioma",
        # The choice is saved before the page redraws, so every text changes at once
        on_change=lambda: guardar_idioma(st.session_state["ajustes_idioma"]),
    )
    st.caption(t("set.lang_note"))

elif seccion == "privacidad":
    st.subheader(t("set.row_privacy"))
    if modo_demo():
        st.info(t("set.usage_note"))

    st.markdown(t("set.journal_title"))
    todas = get_entries()
    conteo = resumen(todas)
    if conteo["escritas"] or conteo["chats"]:
        st.caption(t("set.journal_caption"))
        if st.download_button(
            t("set.dl_md"),
            data=a_markdown(todas, nombres_guardados()),
            file_name=nombre_de_archivo("md"),
            mime="text/markdown",
            key="descargar_md",
            use_container_width=True,
        ):
            registrar_evento("exportar", tipo="md")
        if st.download_button(
            t("set.dl_json"),
            data=a_json(todas, nombres=nombres_guardados()),
            file_name=nombre_de_archivo("json"),
            mime="application/json",
            key="descargar_json",
            use_container_width=True,
        ):
            registrar_evento("exportar", tipo="json")
    else:
        st.caption(t("set.journal_empty"))

    # Bring a journal back from the .json file downloaded before
    st.markdown(t("set.import_title"))
    st.caption(t("set.import_caption"))
    if resultado := st.session_state.pop("import_resultado", None):
        st.success(t("set.import_done", **resultado))
    archivo = st.file_uploader(
        t("set.import_label"), type=["json"], key=f"importar_{st.session_state.get('import_n', 0)}",
    )
    if archivo is not None:
        try:
            a_importar, nombres_del_archivo, omitidas = leer_paquete(archivo.getvalue())
        except ErrorDeImportacion as error:
            st.error(t("set.import_err_" + error.codigo, mb=MAX_BYTES // 1_000_000))
        else:
            chats_en_archivo = len({e.get("chat_id") for e in a_importar if e["section"] == "chat"} - {None})
            st.caption(t("set.import_found", n=len(a_importar), chats=chats_en_archivo))
            if st.button(t("set.import_button"), key="importar_boton", type="primary"):
                st.session_state["import_resultado"] = importar(a_importar, nombres_del_archivo, omitidas)
                registrar_evento("importar")
                st.session_state["import_n"] = st.session_state.get("import_n", 0) + 1
                st.rerun()

    st.markdown(t("set.trash_title"))
    st.caption(t("set.trash_caption"))
    en_papelera = chats_en_papelera()
    if not en_papelera:
        st.caption(t("set.trash_empty"))
    for c in en_papelera:
        with st.container(border=True, key=f"papelera_{c['chat_id']}"):
            st.markdown(t(
                "set.trash_item", nombre=c["nombre"], n=c["mensajes"], dias=c["dias_restantes"],
            ))
            clave = f"confirmar_papelera_{c['chat_id']}"
            if st.session_state.get(clave):
                st.warning(t("set.trash_confirm"))
                si, no = st.columns(2)
                if si.button(t("chat.delete_yes"), key=f"pap_si_{c['chat_id']}", type="primary"):
                    borrar_de_la_papelera(c["chat_id"])
                    st.session_state[clave] = False
                    st.rerun()
                if no.button(t("chat.cancel"), key=f"pap_no_{c['chat_id']}"):
                    st.session_state[clave] = False
                    st.rerun()
            else:
                rec, bor = st.columns(2)
                if rec.button(t("set.trash_restore"), key=f"pap_rec_{c['chat_id']}", use_container_width=True):
                    restaurar_chat(c["chat_id"])
                    st.rerun()
                if bor.button(t("set.trash_delete"), key=f"pap_bor_{c['chat_id']}", use_container_width=True):
                    st.session_state[clave] = True
                    st.rerun()

    st.markdown(t("set.api_title"))
    if modo_demo():
        st.caption(t("set.api_demo"))
    st.toggle(
        t("set.api_toggle"),
        value=api_aceptada(),
        key="ajustes_api",
        on_change=cambiar_api,
    )
    with st.expander(t("set.api_more")):
        st.caption(t("set.api_caption"))
    estado = estado_api()
    if estado == "activa":
        usado = st.session_state.get("motor_usado")
        linea = t("set.st_on")
        if usado == "local":
            linea = t("set.st_on_local")
        if modo_demo():
            # Visitors see no money: the limits are not theirs to manage
            st.caption(linea)
        else:
            st.caption(t(
                "set.st_cost", estado=linea,
                usado=f"{gastado_mes():.2f}", tope=f"{tope_mensual():.2f}",
            ))
    elif estado == "sin_llave":
        st.caption(t("set.st_nokey"))
    elif estado == "tope":
        st.caption(t("set.st_limit"))
    elif estado == "tope_sesion":
        st.caption(t("set.st_session"))
    else:
        st.caption(t("set.st_off"))

elif seccion == "acerca":
    st.subheader(t("set.row_about"))
    st.markdown(t("set.about"))
