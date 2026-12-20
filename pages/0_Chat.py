import html
import streamlit as st
from utils.sqlite_store import insertar
from utils.nov_memory import append_entry, get_entries
from utils.nov_patterns import hay_patron_aislamiento
from utils.nov_motor import obtener_motor
from utils.nov_continuidad import buscar_hilo, frase_hilo
from utils.nov_chats import nuevo_chat_id, agrupar_chats, reconstruir_chat

# V7: the engine reads and answers; swapping it later does not touch this file
motor = obtener_motor()

# V7: turns of space between two "you also mentioned this before" lines
ESPACIO_ENTRE_HILOS = 5


# Store the user's name, chat history, header icon, and turn count
if "nombre" not in st.session_state:
    st.session_state["nombre"] = None

if "chat" not in st.session_state:
    st.session_state["chat"] = []

if "logo_icon" not in st.session_state:
    st.session_state["logo_icon"] = "🟣"

if "turnos_usuario" not in st.session_state:
    st.session_state["turnos_usuario"] = 0

# V2: track the last detected emotion so the chat can notice when the
# same feeling resurfaces within a session, instead of resetting each turn
if "last_emotion" not in st.session_state:
    st.session_state["last_emotion"] = None

# V4: track the last turn the human-connection bridge was shown, so it
# doesn't repeat every time the isolation signal appears — a few turns
# of space keeps it feeling like an occasional invitation, not a nag
if "ultimo_turno_puente" not in st.session_state:
    st.session_state["ultimo_turno_puente"] = None

# V7: same idea for the lines that point back to an earlier day, plus the
# entries already pointed back to, so none is quoted twice in a session
if "ultimo_turno_hilo" not in st.session_state:
    st.session_state["ultimo_turno_hilo"] = None

if "hilos_usados" not in st.session_state:
    st.session_state["hilos_usados"] = set()

# V7: every conversation has an id, so History can list chats one by one
if "chat_id" not in st.session_state:
    st.session_state["chat_id"] = nuevo_chat_id()


def emocion_a_icono(emocion: str) -> str:
    """Map a detected emotion to its header icon color."""
    mapa = {
        "joy": "🟡",
        "sadness": "🔵",
        "anger": "🔴",
        "reflection": "🟠",
        "goal": "🟢",
        "moment": "🟣",   # important moment / memory
        "neutral": "🟣"
    }
    return mapa.get(emocion, "🟣")


def retomar_chat(chat_id: str):
    """Pick a saved conversation back up, so the person can keep writing in it."""
    chat = next((c for c in agrupar_chats(get_entries()) if c["id"] == chat_id), None)
    if chat is None:
        return
    datos = reconstruir_chat(chat)
    st.session_state["chat"] = datos["burbujas"]
    st.session_state["chat_id"] = chat_id
    st.session_state["turnos_usuario"] = datos["turnos"]
    st.session_state["last_emotion"] = datos["ultima_emocion"]
    st.session_state["ultimo_turno_puente"] = None
    st.session_state["ultimo_turno_hilo"] = None
    # What was written in this same chat is never pointed back to as "an earlier day"
    st.session_state["hilos_usados"] = set(datos["claves"])
    st.session_state["logo_icon"] = emocion_a_icono(datos["ultima_emocion"] or "neutral")


# History asks to continue a chat by leaving its id here before coming over
pendiente = st.session_state.pop("retomar_chat", None)
if pendiente:
    retomar_chat(pendiente)




# Chat bubble and floating card styles
st.markdown(
    """
<style>
.chat-container {
    margin-top: 2rem;
}

/* base bubble: explicit text color so it stays readable in Streamlit's light theme too */
.bubble {
    padding: 0.7rem 1rem;
    border-radius: 1rem;
    margin: 0.3rem 0;
    max-width: 70%;
    font-size: 0.95rem;
    color: #ffffff;
}

/* user */
.user-bubble {
    background-color: #3a3a3a;
    margin-left: auto;
    text-align: right;
}

/* Noviembre (bot) by emotion */
.bot-neutral {
    background-color: #2f3136;
}

.bot-joy {
    background-color: #f7d34a;
    color: #000000;
}

.bot-sadness {
    background-color: #1f3b57;
}

.bot-anger {
    background-color: #5c1f1f;
}

.bot-reflection {
    background-color: #b96b2c;
}

.bot-goal {
    background-color: #276749;
}

.bot-moment {
    background-color: #553c9a;
}

/* floating card (for future reminders / suggestions) */
.floating-card {
    margin-top: 1rem;
    padding: 0.8rem 1rem;
    border-radius: 0.8rem;
    background-color: #202225;
    border: 1px solid #444;
    font-size: 0.9rem;
}

/* Bar pinned at the top while the chat grows: the colored dot follows the mood */
[data-testid="stMain"],
[data-testid="stMainBlockContainer"],
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] {
    background-color: inherit;
}
[data-testid="stLayoutWrapper"]:has(> .st-key-barra_marca) {
    position: sticky;
    top: 0;
    /* above Streamlit's own top strip, but only as wide as the text, so its buttons stay clickable */
    z-index: 999990;
    width: fit-content;
    background-color: inherit;
    /* left gap keeps the "open menu" button (top-left) free when the sidebar is closed */
    margin-left: 4.5rem;
    padding: 0.85rem 1rem 0.55rem 0;
}
.barra-marca {
    font-size: 1.35rem;
    font-weight: 700;
}
.barra-icono {
    font-size: 1.6rem;
    vertical-align: -0.1em;
    margin-right: 0.5rem;
}
</style>
""",
    unsafe_allow_html=True,
)


def mostrar_burbuja(texto: str, role: str, emocion: str = "neutral"):
    """Render a single chat bubble styled by role and emotion."""
    if role == "user":
        css_class = "bubble user-bubble"
    else:
        css_class = f"bubble bot-{emocion}"
    # Escape the text: it comes from the person typing, and it is rendered as HTML
    st.markdown(f"<div class='{css_class}'>{html.escape(texto)}</div>", unsafe_allow_html=True)


# Ask for the user's name first if we don't have it yet
if st.session_state["nombre"] is None:

    # Neutral welcome header
    st.markdown(
        """
        <div style='text-align:center; margin-top: 3rem;'>
            <span style='font-size:3rem;'>🟣</span>
            <span style='font-size:3rem; font-weight:700; margin-left:0.4rem;'>Noviembre</span>
            <p style='margin-top:0.5rem; color:#cccccc;'>Welcome. Before we begin, what's your name?</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("nombre_form"):
        nombre_input = st.text_input("What's your name?")
        continuar = st.form_submit_button("Continue")

    if continuar and nombre_input.strip():
        st.session_state["nombre"] = nombre_input.strip().title()
        st.rerun()

    st.stop()

# Render the header and chat history once the name is known
nombre = st.session_state["nombre"]
icono_actual = st.session_state["logo_icon"]

# The name is typed by the person and rendered as HTML, so it gets escaped
subtitle = f"{html.escape(nombre)}, it's good to see you again. How was your day?"

if st.session_state["chat"]:
    # With a conversation going, a small bar stays at the top: the dot changes
    # color with the mood of the last message, like the app's own heartbeat
    with st.container(key="barra_marca"):
        st.markdown(
            f"<div class='barra-marca'><span class='barra-icono'>{icono_actual}</span>Noviembre</div>",
            unsafe_allow_html=True,
        )
else:
    st.markdown(
        f"""
        <div style='text-align:center; margin-top: 2rem;'>
            <span style='font-size:3rem;'>{icono_actual}</span>
            <span style='font-size:3rem; font-weight:700; margin-left:0.4rem;'>Noviembre</span>
            <p style='margin-top:0.5rem; color:#cccccc;'>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("<div class='chat-container'>", unsafe_allow_html=True)

# Replay the full chat history as bubbles
for msg in st.session_state["chat"]:
    if msg["role"] == "user":
        mostrar_burbuja(msg["text"], "user")
    else:
        mostrar_burbuja(msg["text"], "bot", msg.get("emotion", "neutral"))

st.markdown("</div>", unsafe_allow_html=True)

# Message input, pinned to the bottom of the screen like in any chat app,
# so it never gets pushed away as the conversation grows
texto_usuario = st.chat_input("Write here whatever you'd like to share...")


# Append the user turn, detect the reply and icon, then rerun
if texto_usuario and texto_usuario.strip():
    contenido = texto_usuario.strip()

    # Log the user's message in the session chat history
    st.session_state["chat"].append(
        {"role": "user", "text": contenido, "emotion": None}
    )

    st.session_state["turnos_usuario"] += 1

    # Detect the emotion and update the header icon color
    analisis = motor.analizar(contenido)
    emocion_detectada = analisis["emocion"]
    st.session_state["logo_icon"] = emocion_a_icono(emocion_detectada)

    # V2: check whether the same feeling is resurfacing within this chat
    # session, so the reply can acknowledge it instead of starting over
    continuidad = (
        st.session_state["turnos_usuario"] > 1
        and st.session_state["last_emotion"] == emocion_detectada
    )
    st.session_state["last_emotion"] = emocion_detectada

    # V4: only show the human-connection bridge if the signal is present
    # and it hasn't been shown in the last few turns
    aislamiento_detectado = analisis["aislamiento"]
    mostrar_puente = False
    puente_recurrente = False
    if aislamiento_detectado:
        ultimo_puente = st.session_state["ultimo_turno_puente"]
        if ultimo_puente is None or (st.session_state["turnos_usuario"] - ultimo_puente) >= 3:
            mostrar_puente = True
            st.session_state["ultimo_turno_puente"] = st.session_state["turnos_usuario"]

            # V5: look back across saved sessions to see if this keeps returning
            puente_recurrente = hay_patron_aislamiento(get_entries())

    # V7: point back to something written on an earlier day, now and then. It is
    # never stacked on top of the bridge, so a hard moment gets one thing at a time.
    hilo_frase = ""
    ultimo_hilo = st.session_state["ultimo_turno_hilo"]
    espacio_ok = ultimo_hilo is None or (st.session_state["turnos_usuario"] - ultimo_hilo) >= ESPACIO_ENTRE_HILOS
    if espacio_ok and not mostrar_puente:
        hilo = buscar_hilo(contenido, get_entries(), excluir=st.session_state["hilos_usados"])
        if hilo:
            hilo_frase = frase_hilo(hilo)
            st.session_state["ultimo_turno_hilo"] = st.session_state["turnos_usuario"]
            st.session_state["hilos_usados"].add(hilo["clave"])

    # V7: the previous reply, so the new one does not repeat its phrases
    respuestas_previas = [m["text"] for m in st.session_state["chat"] if m["role"] == "bot"]
    ultima_respuesta = respuestas_previas[-1] if respuestas_previas else ""

    # Build Noviembre's reply for this turn
    respuesta, emocion_respuesta = motor.responder(
        contenido,
        nombre,
        emocion_detectada,
        st.session_state["turnos_usuario"],
        continuidad,
        mostrar_puente,
        puente_recurrente,
        hilo_frase,
        ultima_respuesta,
    )

    # Log Noviembre's reply in the session chat history
    st.session_state["chat"].append(
        {
            "role": "bot",
            "text": respuesta,
            "emotion": emocion_respuesta,
        }
    )

    # Persist this turn to SQLite and to the JSON memory
    insertar("chat", contenido, respuesta)
    append_entry(
        {
            "section": "chat",
            "text": contenido,
            "detected_emotion": emocion_detectada,
            "isolation_signal": aislamiento_detectado,
            "reply": respuesta,
            "reply_emotion": emocion_respuesta,
            "tags": [],
            "mode": "normal",
            "chat_id": st.session_state["chat_id"],
        }
    )

    # Rerun to display the new messages
    st.rerun()