import html
from contextlib import nullcontext
import streamlit as st
from utils.sqlite_store import insertar
from utils.nov_memory import append_entry, get_entries
from utils.nov_patterns import hay_patron_aislamiento
from utils.nov_motor import obtener_motor
from utils.nov_crisis import chat_en_crisis
from utils.nov_detection import detectar_crisis
from utils.nov_uso import registrar_evento
from utils.nov_rutas import modo_demo
from utils.nov_continuidad import buscar_hilo, frase_hilo
from utils.nov_chats import nuevo_chat_id, agrupar_chats, reconstruir_chat, nombres_guardados, guardar_nombre
from utils.nov_idioma import etiqueta_seccion, t
from utils.nov_intro import es_primer_uso, mensajes_de_bienvenida
from utils.nov_guardar import SECCIONES, debe_ofrecer, guardar_desde_chat, seccion_sugerida, ya_guardado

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

# V8: the offer to keep a message in Write (one at a time, tied to the chat it
# was made in) and the turn of the last one, so offers never pile up
if "oferta" not in st.session_state:
    st.session_state["oferta"] = None

if "ultimo_turno_oferta" not in st.session_state:
    st.session_state["ultimo_turno_oferta"] = None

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
    st.session_state["oferta"] = None
    st.session_state["ultimo_turno_oferta"] = None
    # What was written in this same chat is never pointed back to as "an earlier day"
    st.session_state["hilos_usados"] = set(datos["claves"])
    st.session_state["logo_icon"] = emocion_a_icono(datos["ultima_emocion"] or "neutral")


def guardar_en_write(fuente, seccion):
    """Keep a chat message in a Write section, once, and leave a quiet notice."""
    etiqueta = etiqueta_seccion(seccion)
    if ya_guardado(get_entries(), fuente.get("id"), seccion):
        st.session_state["aviso"] = t("chat.kept_already", seccion=etiqueta)
    else:
        guardar_desde_chat(fuente, seccion)
        registrar_evento("guardado", seccion=seccion)
        st.session_state["aviso"] = t("chat.kept", seccion=etiqueta)


# History asks to continue a chat by leaving its id here before coming over
pendiente = st.session_state.pop("retomar_chat", None)
if pendiente:
    retomar_chat(pendiente)




# A notice left by the last click on "Save it" or "Save to..."
aviso = st.session_state.pop("aviso", None)
if aviso:
    st.toast(aviso, icon="✅")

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

/* Keep the page background behind the chat consistent */
[data-testid="stMain"],
[data-testid="stMainBlockContainer"],
[data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] {
    background-color: inherit;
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
    seguro = html.escape(texto)
    if role != "user":
        # A hand-written text can have blank lines between its parts
        seguro = seguro.replace("\n\n", "<br><br>")
        # The one address Noviembre gives out can be tapped
        seguro = seguro.replace(
            "findahelpline.com",
            "<a href='https://findahelpline.com' target='_blank' style='color:inherit; "
            "text-decoration:underline;'>findahelpline.com</a>",
        )
    st.markdown(f"<div class='{css_class}'>{seguro}</div>", unsafe_allow_html=True)


# Ask for the user's name first if we don't have it yet
if st.session_state["nombre"] is None:

    # Neutral welcome header
    st.markdown(
        f"""
        <div style='text-align:center; margin-top: 3rem;'>
            <span style='font-size:3rem;'>🟣</span>
            <span style='font-size:3rem; font-weight:700; margin-left:0.4rem;'>Noviembre</span>
            <p style='margin-top:0.5rem; color:#cccccc;'>{t("chat.welcome")}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("nombre_form"):
        nombre_input = st.text_input(t("chat.name_label"))
        continuar = st.form_submit_button(t("chat.continue"))

    if continuar and nombre_input.strip():
        st.session_state["nombre"] = nombre_input.strip().title()
        st.rerun()

    st.stop()

# Render the header and chat history once the name is known
nombre = st.session_state["nombre"]

# The name is typed by the person and rendered as HTML, so it gets escaped
subtitle = html.escape(t("chat.greeting", n=nombre))

# The very first time, three short bubbles introduce Noviembre instead of the greeting
primer_uso = es_primer_uso(get_entries(), st.session_state["chat_id"])

# In the demo a first visit gets one quiet card instead of the three bubbles
tarjeta = primer_uso and modo_demo()

# The name and the mood dot live in the sidebar, so an empty chat only greets
if not st.session_state["chat"] and not primer_uso:
    st.markdown(
        f"""
        <div style='text-align:center; margin-top: 3rem;'>
            <p style='font-size:2rem; line-height:1.3; color:#cccccc;'>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("<div class='chat-container'>", unsafe_allow_html=True)

# One button with the colors of Noviembre's moods. It never speaks first: it says
# hello only to whoever asks, and none of this is saved
# What the buttons showed stays on top of its own chat: nothing disappears,
# so the short tour can be read while the person tries it
recorrido = (
    modo_demo()
    and st.session_state.get("paso_bienvenida") is not None
    and st.session_state.get("chat_bienvenida") == st.session_state["chat_id"]
)
if (tarjeta and not st.session_state["chat"]) or recorrido:
    paso = st.session_state.get("paso_bienvenida")

    def ir_a(siguiente):
        st.session_state["paso_bienvenida"] = siguiente
        st.session_state["chat_bienvenida"] = st.session_state["chat_id"]
        if siguiente != "platicar":
            st.session_state["vio_recorrido"] = siguiente == "menu"

    st.markdown(
        """
<style>
.st-key-bienvenida {align-items: center; margin-top: 8rem;}
.st-key-opciones {margin-top: 1rem; gap: 0.8rem;}
.st-key-bienvenida button, .st-key-opciones button {
  border: 3px solid transparent; border-radius: 999px; padding: 0.8rem 1.6rem;
  background:
    linear-gradient(FONDO, FONDO) padding-box,
    linear-gradient(90deg, #f7d34a, #3b82c4, #c0392b, #e0883a, #38a169, #8b5cf6, #f7d34a) border-box;
  background-size: 100% 100%, 200% 100%;
  animation: destello 6s linear infinite;
}
.st-key-bienvenida button:hover, .st-key-bienvenida button:focus-visible,
.st-key-opciones button:hover, .st-key-opciones button:focus-visible {box-shadow: 0 0 18px rgba(139, 92, 246, 0.55);}
@keyframes destello {from {background-position: 0 0, 0% 0;} to {background-position: 0 0, 200% 0;}}
@media (prefers-reduced-motion: reduce) {.st-key-bienvenida button, .st-key-opciones button {animation: none;}}
</style>
""".replace("FONDO", "#ffffff" if st.context.theme.type == "light" else "#0e1117"),
        unsafe_allow_html=True,
    )

    if paso is None:
        with st.container(key="bienvenida"):
            st.button(t("welcome.button"), key="que_puedo_boton", on_click=ir_a, args=("hola",))
    else:
        mostrar_burbuja(t("welcome.answer"), "bot")
        vio_recorrido = st.session_state.get("vio_recorrido", False)
        if vio_recorrido:
            mostrar_burbuja(t("welcome.menu"), "bot")
        if paso == "platicar":
            mostrar_burbuja(t("welcome.listen"), "bot")
        elif not st.session_state["chat"]:
            with st.container(key="opciones", horizontal=True):
                if not vio_recorrido:
                    st.button(t("welcome.menu_btn"), key="menu_boton", on_click=ir_a, args=("menu",))
                st.button(t("welcome.talk_btn"), key="platicar_boton", on_click=ir_a, args=("platicar",))

# First use outside the demo: what this is, what it is not, what it keeps
if primer_uso and not tarjeta:
    for texto_intro in mensajes_de_bienvenida(nombre):
        mostrar_burbuja(texto_intro, "bot")

# Replay the full chat history as bubbles
for msg in st.session_state["chat"]:
    if msg["role"] == "user":
        mostrar_burbuja(msg["text"], "user")
    else:
        mostrar_burbuja(msg["text"], "bot", msg.get("emotion", "neutral"))

st.markdown("</div>", unsafe_allow_html=True)

# V8: a soft offer to keep the last message in Write. It never saves by itself.
oferta = st.session_state["oferta"]
if oferta and oferta["chat_id"] == st.session_state["chat_id"]:
    fuente = next((e for e in get_entries() if e.get("id") == oferta["fuente_id"]), None)
    if fuente:
        etiqueta = etiqueta_seccion(oferta["seccion"])
        # Each button as wide as its own text, side by side, even in a narrow window
        st.markdown(
            """
<style>
.st-key-oferta_guardar [data-testid="stHorizontalBlock"] {gap: 0.5rem; justify-content: flex-start;}
.st-key-oferta_guardar [data-testid="stColumn"],
.st-key-oferta_guardar [data-testid="column"] {flex: 0 0 auto !important; width: auto !important; min-width: 0 !important;}
.st-key-oferta_guardar button p {white-space: nowrap;}
</style>
""",
            unsafe_allow_html=True,
        )
        with st.container(key="oferta_guardar"):
            st.caption(t("chat.offer", seccion=etiqueta))
            col_si, col_no = st.columns(2, gap="small")
            if col_si.button(t("chat.save_it"), key="oferta_si"):
                guardar_en_write(fuente, oferta["seccion"])
                st.session_state["oferta"] = None
                st.rerun()
            if col_no.button(t("chat.not_now"), key="oferta_no"):
                st.session_state["oferta"] = None
                st.rerun()

# V8: the same thing on the person's terms, for any message and any section
mensajes_del_chat = [
    e for c in agrupar_chats(get_entries())
    if c["id"] == st.session_state["chat_id"]
    for e in c["entradas"]
    if e.get("id")
]
if mensajes_del_chat:
    with st.popover(t("chat.keep_pop")):
        with st.form("guardar_a", border=False):
            elegido = st.selectbox(
                t("chat.msg"),
                list(reversed(mensajes_del_chat)),
                format_func=lambda e: (e["text"][:60] + "…") if len(e["text"]) > 60 else e["text"],
            )
            # Start on the section that fits the latest message; the person can change it
            sugerida = seccion_sugerida(mensajes_del_chat[-1].get("detected_emotion")) or "emotions"
            destino = st.selectbox(
                t("chat.keep_in"),
                list(SECCIONES),
                index=list(SECCIONES).index(sugerida),
                format_func=etiqueta_seccion,
            )
            if st.form_submit_button(t("chat.keep_btn")):
                guardar_en_write(elegido, destino)
                st.session_state["oferta"] = None
                st.rerun()

# Message input, pinned to the bottom of the screen like in any chat app,
# so it never gets pushed away as the conversation grows
texto_usuario = st.chat_input(t("chat.input"))


# Append the user turn, detect the reply and icon, then rerun
if texto_usuario and texto_usuario.strip():
    contenido = texto_usuario.strip()

    # Log the user's message in the session chat history
    st.session_state["chat"].append(
        {"role": "user", "text": contenido, "emotion": None}
    )

    st.session_state["turnos_usuario"] += 1

    # Detect the emotion and update the header icon color
    # With the API engine this waits for Claude, so a quiet line says so
    # (a new spinner each time: one cannot be entered twice)
    def espera():
        return st.spinner(t("chat.listening")) if motor.nombre == "api" else nullcontext()

    with espera():
        analisis = motor.analizar(contenido)
    emocion_detectada = analisis["emocion"]
    # Settings shows which engine read the last message, so a fallback is never silent
    st.session_state["motor_usado"] = analisis.get("motor", "local")
    st.session_state["logo_icon"] = emocion_a_icono(emocion_detectada)

    # V2: check whether the same feeling is resurfacing within this chat
    # session, so the reply can acknowledge it instead of starting over
    # "neutral" means nothing was detected, so two of them in a row are not a
    # feeling coming back and the reply must not say they are
    continuidad = (
        st.session_state["turnos_usuario"] > 1
        and emocion_detectada != "neutral"
        and st.session_state["last_emotion"] == emocion_detectada
    )
    st.session_state["last_emotion"] = emocion_detectada

    # V4: only show the human-connection bridge if the signal is present
    # and it hasn't been shown in the last few turns
    aislamiento_detectado = analisis["aislamiento"]
    mostrar_puente = False
    puente_recurrente = False
    # The fixed reply to a crisis message goes alone: no bridge, thread, title or offer
    es_crisis = analisis.get("crisis", False)
    # From that message on, the whole chat goes without extras
    sin_extras = es_crisis or chat_en_crisis(st.session_state["chat"])
    if aislamiento_detectado and not sin_extras:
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
    if espacio_ok and not mostrar_puente and not sin_extras:
        hilo = buscar_hilo(contenido, get_entries(), excluir=st.session_state["hilos_usados"])
        if hilo:
            hilo_frase = frase_hilo(hilo)
            st.session_state["ultimo_turno_hilo"] = st.session_state["turnos_usuario"]
            st.session_state["hilos_usados"].add(hilo["clave"])

    # V7: the previous reply, so the new one does not repeat its phrases
    respuestas_previas = [m["text"] for m in st.session_state["chat"] if m["role"] == "bot"]
    ultima_respuesta = respuestas_previas[-1] if respuestas_previas else ""

    # Build Noviembre's reply for this turn
    # The API engine also gets the last turns of this chat (never the saved diary)
    with espera():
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
            historial=st.session_state["chat"][:-1],
            crisis=es_crisis,
            pide=analisis.get("pide"),
        )

    # Anonymous counts for the demo: that a message was answered, by which engine, and whether
    # the API had to fall back. Never the text.
    registrar_evento(
        "mensaje",
        motor=analisis.get("motor", "local"),
        respaldo=(motor.nombre == "api" and analisis.get("motor") == "local"),
    )
    if getattr(motor, "ultimo_error", None):
        registrar_evento("error_api", tipo=str(motor.ultimo_error).split(":")[0])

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
    fuente_id = append_entry(
        {
            "section": "chat",
            "text": contenido,
            "detected_emotion": emocion_detectada,
            "read_by": analisis.get("motor", "local"),
            "isolation_signal": aislamiento_detectado,
            "reply": respuesta,
            "reply_emotion": emocion_respuesta,
            "tags": [],
            "mode": "normal",
            "chat_id": st.session_state["chat_id"],
        }
    )

    # With the API engine, a chat that has no name yet gets a short title once it has
    # a little to name. A name the person gave is never replaced, and after three
    # tries the automatic name stays.
    intentos = st.session_state.setdefault("titulos_intentados", {})
    chat_actual = st.session_state["chat_id"]
    if (
        analisis.get("motor") == "api"
        and not sin_extras
        and chat_actual not in nombres_guardados()
        and intentos.get(chat_actual, 0) < 3
    ):
        propios = [
            m["text"] for m in st.session_state["chat"]
            if m["role"] == "user" and not detectar_crisis(m["text"])
        ]
        if sum(len(x.split()) for x in propios) >= 6:
            intentos[chat_actual] = intentos.get(chat_actual, 0) + 1
            with espera():
                titulo = motor.titular(propios)
            if titulo:
                guardar_nombre(chat_actual, titulo)

    # V8: maybe offer to keep this message in Write. A new message always
    # closes the previous offer, and the bridge never shares the reply with one.
    seccion_oferta = debe_ofrecer(
        emocion_detectada,
        contenido,
        st.session_state["turnos_usuario"],
        st.session_state["ultimo_turno_oferta"],
        mostrar_puente or sin_extras,
        get_entries(),
        fuente_id,
    )
    if seccion_oferta:
        st.session_state["oferta"] = {
            "chat_id": st.session_state["chat_id"],
            "fuente_id": fuente_id,
            "seccion": seccion_oferta,
        }
        st.session_state["ultimo_turno_oferta"] = st.session_state["turnos_usuario"]
    else:
        st.session_state["oferta"] = None

    # Rerun to display the new messages
    st.rerun()