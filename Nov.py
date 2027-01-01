import uuid

import streamlit as st
import streamlit.components.v1 as components
from utils.nov_rutas import limpiar_demos, modo_demo, registrar_quien_es
from utils.sqlite_store import init_db
from utils.nov_memory import get_entries
from utils.nov_idioma import idioma, t
from utils.nov_papelera import mover_a_papelera, vaciar_vencidos
from utils.nov_uso import registrar_evento
from utils.nov_chats import (
    nuevo_chat_id,
    agrupar_chats,
    borrar_chat,
    chats_fijados,
    con_fijados_primero,
    fijar_chat,
    guardar_nombre,
    nombre_de_chat,
    nombres_guardados,
)

# Page title and icon for the browser tab, and make sure the database exists
st.set_page_config(page_title="Noviembre", page_icon="🟣")

# Demo mode (NOVIEMBRE_DEMO=1): every visitor works in a folder of their own, so
# nobody sees what somebody else wrote. The id lives in the session, so reloading
# the page starts a new, empty one. Folders nobody used for a day are removed.
if modo_demo():
    if "demo_id" not in st.session_state:
        st.session_state["demo_id"] = uuid.uuid4().hex[:16]
        limpiar_demos()
    registrar_quien_es(lambda: st.session_state.get("demo_id"))
init_db()

# Chats that have waited 30 days in the trash are deleted for good, once per session
if not st.session_state.get("papelera_revisada"):
    vaciar_vencidos()
    st.session_state["papelera_revisada"] = True

if modo_demo():
    # In the public demo the three-dots menu (settings, print, record) is not needed
    st.markdown(
        "<style>[data-testid='stMainMenu'] {display: none;}</style>",
        unsafe_allow_html=True,
    )

# Every page is a file in pages/. The menu is drawn by hand below, so Streamlit's
# own menu is hidden; the pages still work the same.
# The titles follow the language chosen in Settings
pagina_chat = st.Page("pages/0_Chat.py", title=t("nav.chat"), default=True)
pagina_emociones = st.Page("pages/1_Emotions.py", title=t("nav.emotions"))
pagina_reflexiones = st.Page("pages/2_Reflections.py", title=t("nav.reflections"))
pagina_metas = st.Page("pages/3_Goals.py", title=t("nav.goals"))
pagina_momentos = st.Page("pages/4_Moments.py", title=t("nav.moments"))
pagina_historial = st.Page("pages/5_History.py", title=t("nav.history"))
pagina_conocerse = st.Page("pages/6_Patterns.py", title=t("nav.patterns"))
pagina_ajustes = st.Page("pages/7_Settings.py", title=t("nav.settings"))

pagina_actual = st.navigation(
    [
        pagina_chat,
        pagina_emociones,
        pagina_reflexiones,
        pagina_metas,
        pagina_momentos,
        pagina_historial,
        pagina_conocerse,
        pagina_ajustes,
    ],
    position="hidden",
)

# Anonymous counts for the public demo (only in demo mode; nothing a person writes is ever counted)
if not st.session_state.get("uso_sesion"):
    st.session_state["uso_sesion"] = True
    registrar_evento("sesion", idioma=idioma())
if st.session_state.get("uso_pagina") != pagina_actual.url_path:
    st.session_state["uso_pagina"] = pagina_actual.url_path
    registrar_evento("pagina", pagina=pagina_actual.url_path or "chat")

# How many chats the sidebar list shows; History > Chats has all of them
CHATS_EN_LA_LISTA = 20
LARGO_NOMBRE_EN_LA_LISTA = 40  # the sidebar cuts what does not fit with "…" by itself


def nuevo_chat():
    """Start a fresh conversation: clear the chat and its counters, keep the name.

    Everything already saved stays in History and Know yourself; this only resets
    what belongs to the conversation on screen.
    """
    st.session_state["chat"] = []
    st.session_state["turnos_usuario"] = 0
    st.session_state["last_emotion"] = None
    st.session_state["ultimo_turno_puente"] = None
    st.session_state["ultimo_turno_hilo"] = None
    st.session_state["hilos_usados"] = set()
    st.session_state["chat_id"] = nuevo_chat_id()
    st.session_state["logo_icon"] = "🟣"


def corto(nombre: str) -> str:
    """Shorten a chat name so it fits in one line of the list."""
    if len(nombre) <= LARGO_NOMBRE_EN_LA_LISTA:
        return nombre
    return nombre[: LARGO_NOMBRE_EN_LA_LISTA - 1].rstrip() + "…"


# Sidebar sizes: bigger icons and text, so every entry is easy to read and tap
st.markdown(
    """
<style>
/* Write, Look back and All share one look: a bold title with an arrow, no box */
section[data-testid="stSidebar"] .st-key-grupo_write [data-testid="stExpander"],
section[data-testid="stSidebar"] .st-key-grupo_look [data-testid="stExpander"],
section[data-testid="stSidebar"] .st-key-grupo_all [data-testid="stExpander"],
section[data-testid="stSidebar"] .st-key-grupo_write [data-testid="stExpander"] details,
section[data-testid="stSidebar"] .st-key-grupo_look [data-testid="stExpander"] details,
section[data-testid="stSidebar"] .st-key-grupo_all [data-testid="stExpander"] details {
    border: none !important;
    background: transparent !important;
    box-shadow: none !important;
}
section[data-testid="stSidebar"] .st-key-grupo_write summary p,
section[data-testid="stSidebar"] .st-key-grupo_look summary p,
section[data-testid="stSidebar"] .st-key-grupo_all summary p {
    font-size: 1.125rem;
    font-weight: 700;
}
section[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"] {
    padding: 0.45rem 0.75rem;
}
section[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"] p {
    font-size: 1.1rem;
}
section[data-testid="stSidebar"] [data-testid="stIconEmoji"] {
    font-size: 1.6rem;
}
/* The "Deploy" button is of no use to the person; the menu next to it also goes in demo mode */
[data-testid="stAppDeployButton"] {
    display: none;
}
/* Space between the gear and the word "Settings" */
section[data-testid="stSidebar"] .st-key-ajustes button p {
    margin-left: 1.1rem;
}
/* Long captions must not stretch the Settings window over the chat */
[data-testid="stPopoverBody"] {
    width: 22rem;
    max-width: 92vw;
}
section[data-testid="stSidebar"] .marca-lateral {
    font-size: 1.35rem;
    font-weight: 700;
    padding: 0 0.25rem 0.6rem 0.25rem;
}
section[data-testid="stSidebar"] .marca-punto {
    font-size: 1.6rem;
    vertical-align: -0.1em;
    margin-right: 0.5rem;
}
section[data-testid="stSidebar"] .st-key-nuevo_chat button {
    padding: 0.6rem 0.75rem;
}
section[data-testid="stSidebar"] .st-key-nuevo_chat button p {
    font-size: 1.025rem;
    font-weight: 600;
}
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] > div > [data-testid="stVerticalBlock"] {
    min-height: calc(100vh - 6rem);
}
section[data-testid="stSidebar"] [data-testid="stLayoutWrapper"]:has(> .st-key-ajustes) {
    position: sticky;
    bottom: 0;
    margin-top: auto;
    padding: 0.6rem 0 0.8rem 0;
    background-color: inherit;
    z-index: 5;
}
/* So the strip behind Settings has the sidebar's own color, in light and dark */
section[data-testid="stSidebar"] [data-testid="stSidebarContent"],
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"],
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] > div,
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] > div > [data-testid="stVerticalBlock"] {
    background-color: inherit;
}
section[data-testid="stSidebar"] .st-key-lista_chats button > div {
    justify-content: flex-start;
    width: 100%;
}
section[data-testid="stSidebar"] .st-key-lista_chats button span {
    min-width: 0;
}
section[data-testid="stSidebar"] .st-key-lista_chats button div[data-testid="stMarkdownContainer"] {
    width: 100%;
}
section[data-testid="stSidebar"] .st-key-lista_chats button p {
    text-align: left;
    font-size: 1rem;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
/* The "..." menu of each chat: show the dots, not the popover arrow */
section[data-testid="stSidebar"] .st-key-lista_chats [data-testid="stPopover"] button {
    padding: 0;
    min-height: 2.2rem;
    justify-content: center;
}
section[data-testid="stSidebar"] .st-key-lista_chats [data-testid="stPopover"] button > div {
    justify-content: center;
}
section[data-testid="stSidebar"] .st-key-lista_chats [data-testid="stPopover"] button p {
    text-align: center;
    font-size: 1.2rem;
    line-height: 1;
}
section[data-testid="stSidebar"] .st-key-lista_chats [data-testid="stPopover"] button [data-testid="stIconMaterial"] {
    display: none;
}
</style>
""",
    unsafe_allow_html=True,
)

# Type sizes: text a little larger than Streamlit's 16 px and page titles a little
# smaller than its 44 px, so a title is about twice the size of the text, not 2.75 times.
# (Done here and not in config.toml because a [theme] table there stops the app from
# following the person's light or dark setting.)
st.markdown(
    """
<style>
html { font-size: 17px; }
[data-testid="stMain"] h1 { font-size: 2rem !important; }
[data-testid="stMain"] h2 { font-size: 1.6rem !important; }
[data-testid="stMain"] h3 { font-size: 1.35rem !important; }
/* Field labels and the grey explanations are real text: close to body size, not tiny */
[data-testid="stMain"] [data-testid="stWidgetLabel"] p { font-size: 1rem; }
[data-testid="stMain"] [data-testid="stCaptionContainer"] { font-size: 0.95rem; }
</style>
""",
    unsafe_allow_html=True,
)

with st.sidebar:
    # 0. The app's name with its dot, which takes the color of the last mood
    st.markdown(
        f"<div class='marca-lateral'><span class='marca-punto'>{st.session_state.get('logo_icon') or '🟣'}</span>Noviembre</div>",
        unsafe_allow_html=True,
    )

    # 1. The main action goes first, like in any chat app
    if st.button(t("side.new_chat"), use_container_width=True, key="nuevo_chat"):
        nuevo_chat()
        st.switch_page(pagina_chat)

    # 2. Places to write, in a group that opens and closes
    with st.container(key="grupo_write"):
        with st.expander(t("side.write"), expanded=True):
            st.page_link(pagina_emociones, label=t("nav.emotions"))
            st.page_link(pagina_reflexiones, label=t("nav.reflections"))
            st.page_link(pagina_metas, label=t("nav.goals"))
            st.page_link(pagina_momentos, label=t("nav.moments"))

    # 3. Places to look back
    with st.container(key="grupo_look"):
        with st.expander(t("side.look"), expanded=True):
            st.page_link(pagina_historial, label=t("nav.history"))
            st.page_link(pagina_conocerse, label=t("nav.patterns"))

    # 4. Every chat, in a list that opens and closes. Each row has a "⋯" menu to
    # rename, pin or delete it. Pinned chats go first.
    fijados = chats_fijados()
    chats = con_fijados_primero(agrupar_chats(get_entries()), fijados)
    nombres = nombres_guardados()
    with st.container(key="grupo_all"):
        with st.expander(t("side.all"), expanded=True):
            if not chats:
                st.caption(t("side.no_chats"))
            with st.container(key="lista_chats"):
                for chat in chats[:CHATS_EN_LA_LISTA]:
                    chat_id = chat["id"]
                    es_el_actual = chat_id == st.session_state.get("chat_id")
                    esta_fijado = chat_id in fijados
                    nombre_completo = nombre_de_chat(chat, nombres)
                    etiqueta = (t("chat.pinned") if esta_fijado else "") + corto(nombre_completo)

                    col_chat, col_menu = st.columns([5, 1], vertical_alignment="center", gap="small")
                    if col_chat.button(
                        etiqueta,
                        key=f"lista_{chat_id}",
                        use_container_width=True,
                        type="secondary" if es_el_actual else "tertiary",
                    ):
                        st.session_state["retomar_chat"] = chat_id
                        st.switch_page(pagina_chat)

                    with col_menu:
                        with st.popover("⋯", help=t("chat.options"), use_container_width=True):
                            nuevo = st.text_input(
                                t("chat.rename"),
                                value=nombres.get(chat_id, ""),
                                placeholder=nombre_completo,
                                key=f"nombre_lista_{chat_id}",
                            )
                            if st.button(t("hist.save_name"), key=f"guardar_lista_{chat_id}"):
                                guardar_nombre(chat_id, nuevo)
                                st.rerun()

                            if st.button(
                                t("chat.unpin") if esta_fijado else t("chat.pin"),
                                key=f"fijar_lista_{chat_id}",
                            ):
                                fijar_chat(chat_id, not esta_fijado)
                                st.rerun()

                            clave_borrar = f"confirmar_borrar_{chat_id}"
                            if st.session_state.get(clave_borrar):
                                st.warning(t("chat.delete_confirm"))
                                a_papelera = st.button(
                                    t("chat.to_trash"), key=f"papelera_si_{chat_id}",
                                    type="primary", use_container_width=True,
                                )
                                ya = st.button(
                                    t("chat.delete_now"), key=f"borrar_ya_{chat_id}",
                                    use_container_width=True,
                                )
                                no = st.button(
                                    t("chat.cancel"), key=f"borrar_no_{chat_id}",
                                    use_container_width=True,
                                )
                                if a_papelera or ya:
                                    if a_papelera:
                                        mover_a_papelera(chat_id)
                                    else:
                                        borrar_chat(chat_id)
                                    st.session_state[clave_borrar] = False
                                    if es_el_actual:
                                        nuevo_chat()
                                    st.rerun()
                                if no:
                                    st.session_state[clave_borrar] = False
                                    st.rerun()
                            elif st.button(t("chat.delete"), key=f"borrar_lista_{chat_id}"):
                                st.session_state[clave_borrar] = True
                                st.rerun()

    # 5. Settings, pinned to the bottom corner. It opens a screen of its own.
    with st.container(key="ajustes"):
        if st.button(t("side.settings"), icon="⚙️", use_container_width=True, key="abrir_ajustes"):
            st.session_state["ajustes_seccion"] = None
            st.switch_page(pagina_ajustes)

# The "open menu" button (top-left, shown when the sidebar is closed) becomes the
# Noviembre dot, with the color of the last detected mood. The arrow icon inside it
# is hidden and the emoji is drawn in its place; the button itself, and what it does,
# stay Streamlit's own.
icono_menu = st.session_state.get("logo_icon") or "🟣"
st.markdown(
    f"""
<style>
[data-testid="stExpandSidebarButton"] > *,
[data-testid="stSidebarCollapsedControl"] button > * {{
    display: none !important;
}}
[data-testid="stExpandSidebarButton"]::after,
[data-testid="stSidebarCollapsedControl"] button::after {{
    content: "{icono_menu}";
    font-size: 1.6rem;
    line-height: 1;
}}
</style>
""",
    unsafe_allow_html=True,
)

# In the public demo the notice goes at the top of every page, where nobody can miss it
if modo_demo():
    st.info(t("demo.banner"))

# The app has its own language setting. A browser translating the page on top of it
# rewrites the text under Streamlit's feet and ends in a red error, so the page says
# which language it is in and asks not to be translated
components.html(
    f"""<script>
const d = window.parent.document;
d.documentElement.lang = "{idioma()}";
d.documentElement.setAttribute("translate", "no");
d.documentElement.classList.add("notranslate");
if (!d.querySelector('meta[name="google"]')) {{
  const m = d.createElement("meta"); m.name = "google"; m.content = "notranslate"; d.head.appendChild(m);
}}
</script>""",
    height=0,
)

pagina_actual.run()