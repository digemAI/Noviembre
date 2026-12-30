import streamlit as st
from utils.nov_memory import get_entries
from utils.nov_chats import agrupar_chats, nombre_de_chat, nombres_guardados, guardar_nombre
from utils.nov_idioma import mes_y_anio, t
from utils.nov_vistas import chats_por_mes

# Page title
st.title(t("hist.title"))

# Past conversations by the month they started: read them, rename them, or pick one back up
chats = agrupar_chats(get_entries())
nombres = nombres_guardados()

if not chats:
    st.info(t("hist.no_chats"))

# Each month is a header you open and close, so a long history stays easy to scan.
# (Streamlit does not allow an expander inside an expander, and each chat is one,
# so the month is a button that remembers what is open.)
grupos = chats_por_mes(chats)
if grupos and "hist_abiertos" not in st.session_state:
    # The newest month starts open, the rest closed
    st.session_state["hist_abiertos"] = {f"{g['anio']}-{g['mes']}" for g in grupos[:1]}


# The month buttons should read like the section titles they replace, not like small links
st.markdown(
    """
    <style>
    [class*="st-key-mes_"] button { padding-left: 0; color: inherit; }
    [class*="st-key-mes_"] button p { font-size: 1.35rem; font-weight: 600; }
    [class*="st-key-mes_"] button [data-testid="stIconMaterial"] { font-size: 2.1rem; width: 2.1rem; }
    [class*="st-key-mes_"] button [data-testid="stMarkdownContainer"] { margin-left: 1rem; }
    [class*="st-key-mes_"] button:hover, [class*="st-key-mes_"] button:focus { color: inherit; opacity: 0.75; }
    </style>
    """,
    unsafe_allow_html=True,
)


def alternar_mes(clave):
    abiertos = st.session_state.setdefault("hist_abiertos", set())
    abiertos.symmetric_difference_update({clave})


for grupo in grupos:
    clave = f"{grupo['anio']}-{grupo['mes']}"
    abierto = clave in st.session_state.get("hist_abiertos", set())
    nombre_mes = mes_y_anio(grupo["anio"], grupo["mes"]) if grupo["anio"] else t("view.undated")
    total = len(grupo["chats"])
    cuenta_mes = t("hist.month_one" if total == 1 else "hist.month_other", n=total)
    flecha = ":material/expand_more:" if abierto else ":material/chevron_right:"

    st.button(
        f"{nombre_mes}  ·  {cuenta_mes}",
        icon=flecha,
        key=f"mes_{clave}",
        type="tertiary",
        on_click=alternar_mes,
        args=(clave,),
    )
    if not abierto:
        continue

    for chat in grupo["chats"]:
        chat_id = chat["id"]
        nombre = nombre_de_chat(chat, nombres)
        mensajes = len(chat["entradas"])
        cuenta = t("hist.msg_one" if mensajes == 1 else "hist.msg_other", n=mensajes)
        titulo = f"{nombre}  ·  {cuenta}"

        with st.expander(titulo):
            # A name of your own, or back to the automatic one by leaving it empty
            nuevo_nombre = st.text_input(
                t("hist.name_label"),
                value=nombres.get(chat_id, ""),
                placeholder=nombre,
                key=f"nombre_{chat_id}",
                help=t("hist.name_help"),
            )
            col_guardar, col_seguir, _ = st.columns([1, 2, 3])

            if col_guardar.button(t("hist.save_name"), key=f"guardar_{chat_id}"):
                guardar_nombre(chat_id, nuevo_nombre)
                st.rerun()

            if col_seguir.button(t("hist.continue"), key=f"seguir_{chat_id}"):
                st.session_state["retomar_chat"] = chat_id
                st.switch_page("pages/0_Chat.py")

            st.divider()
            for entrada in chat["entradas"]:
                hora = entrada.get("timestamp", "").replace("T", " · ")
                st.caption(hora)
                st.markdown(f"**{t('hist.you')}** {entrada.get('text', '')}")
                if entrada.get("reply"):
                    st.markdown(f"**{t('hist.nov')}** {entrada['reply']}")