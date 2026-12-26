import streamlit as st
from utils.sqlite_store import init_db
from utils.nov_memory import get_entries
from utils.nov_chats import (
    nuevo_chat_id,
    agrupar_chats,
    nombre_de_chat,
    nombres_guardados,
)

# Page title and icon for the browser tab, and make sure the database exists
st.set_page_config(page_title="Noviembre", page_icon="🟣")
init_db()

# Every page is a file in pages/. The menu is drawn by hand below, so Streamlit's
# own menu is hidden; the pages still work the same.
pagina_chat = st.Page("pages/0_Chat.py", title="Chat", default=True)
pagina_emociones = st.Page("pages/1_Emotions.py", title="Emotions")
pagina_reflexiones = st.Page("pages/2_Reflections.py", title="Reflections")
pagina_metas = st.Page("pages/3_Goals.py", title="Goals")
pagina_momentos = st.Page("pages/4_Moments.py", title="Moments")
pagina_historial = st.Page("pages/5_History.py", title="History")
pagina_conocerse = st.Page("pages/6_Patterns.py", title="Know yourself")

pagina_actual = st.navigation(
    [
        pagina_chat,
        pagina_emociones,
        pagina_reflexiones,
        pagina_metas,
        pagina_momentos,
        pagina_historial,
        pagina_conocerse,
    ],
    position="hidden",
)

# How many chats the sidebar list shows; History > Chats has all of them
CHATS_EN_LA_LISTA = 20
LARGO_NOMBRE_EN_LA_LISTA = 26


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
    if st.button("➕  New chat", use_container_width=True, key="nuevo_chat"):
        nuevo_chat()
        st.switch_page(pagina_chat)

    # 2. Places to write, in a group that opens and closes
    with st.container(key="grupo_write"):
        with st.expander("✏️  Write", expanded=True):
            st.page_link(pagina_emociones, label="Emotions")
            st.page_link(pagina_reflexiones, label="Reflections")
            st.page_link(pagina_metas, label="Goals")
            st.page_link(pagina_momentos, label="Moments")

    # 3. Places to look back
    with st.container(key="grupo_look"):
        with st.expander("🔍  Look back", expanded=True):
            st.page_link(pagina_historial, label="History")
            st.page_link(pagina_conocerse, label="Know yourself")

    # 4. Every chat, in a list that opens and closes
    chats = agrupar_chats(get_entries())
    nombres = nombres_guardados()
    with st.container(key="grupo_all"):
        with st.expander("All", expanded=True):
            if not chats:
                st.caption("Your chats will show up here.")
            with st.container(key="lista_chats"):
                for chat in chats[:CHATS_EN_LA_LISTA]:
                    es_el_actual = chat["id"] == st.session_state.get("chat_id")
                    nombre = corto(nombre_de_chat(chat, nombres))
                    if st.button(
                        nombre,
                        key=f"lista_{chat['id']}",
                        use_container_width=True,
                        type="secondary" if es_el_actual else "tertiary",
                    ):
                        st.session_state["retomar_chat"] = chat["id"]
                        st.switch_page(pagina_chat)

    # 5. Settings, pinned to the bottom corner. It opens a small window, so more
    # options can be added there later without adding pages.
    with st.container(key="ajustes"):
        with st.popover("Settings", icon="⚙️", use_container_width=True):
            st.markdown("**Your name**")
            nuevo_nombre = st.text_input(
                "What should I call you?",
                value=st.session_state.get("nombre") or "",
                key="ajustes_nombre",
            )
            if st.button("Save name", key="ajustes_guardar"):
                if nuevo_nombre.strip():
                    st.session_state["nombre"] = nuevo_nombre.strip().title()
                    st.rerun()
                else:
                    st.warning("Write a name so I can save it.")

            st.markdown("**Language**")
            st.caption("English. More languages are coming later.")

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

pagina_actual.run()
