"""Keeping a chat message in one of the Write sections.

No st.* in here: the page decides what to draw, this module decides when an
offer makes sense and writes the copy. Nothing is ever saved without the
person saying yes, because the detector gets the section wrong often enough
that a silent guess would fill their diary with the wrong things.
"""

from utils.nov_memory import append_entry
from utils.sqlite_store import insertar

# Section key -> (name shown to the person, type used in the SQLite log)
SECCIONES = {
    "emotions": ("Emotions", "emotion"),
    "reflections": ("Reflections", "reflection"),
    "goals": ("Goals", "goal"),
    "moments": ("Moments", "moment"),
}

# What the chat detector found -> the section that usually fits
_SECCION_POR_EMOCION = {
    "joy": "emotions",
    "sadness": "emotions",
    "anger": "emotions",
    "reflection": "reflections",
    "goal": "goals",
    "moment": "moments",
}

# A very short message ("feliz") is not worth keeping on its own
MINIMO_PALABRAS = 4

# Not on the first message, and never more than once every few messages
PRIMER_TURNO_OFERTA = 2
ESPACIO_ENTRE_OFERTAS = 4


def seccion_sugerida(emocion):
    """Return the Write section that fits a detected emotion, or None when none does."""
    return _SECCION_POR_EMOCION.get(emocion)


def ya_guardado(entries, fuente_id, seccion):
    """Tell whether this chat message was already kept in that section."""
    # The oldest entries have no id; without one there is nothing to compare
    if not fuente_id:
        return False
    return any(
        e.get("from_chat") == fuente_id and e.get("section") == seccion
        for e in entries
    )


def debe_ofrecer(emocion, texto, turno, ultimo_turno_oferta, hay_puente, entries, fuente_id):
    """Return the section to offer for this message, or None to stay quiet.

    Stays quiet when there is nothing to suggest, when the reply already
    carries the bridge toward someone in the person's life (one thing at a
    time on a hard moment), when the message is too short, when it is too
    early in the chat, when an offer was made a moment ago, or when the
    message was already kept.
    """
    seccion = seccion_sugerida(emocion)
    if seccion is None or hay_puente:
        return None
    if len(str(texto).split()) < MINIMO_PALABRAS:
        return None
    if turno < PRIMER_TURNO_OFERTA:
        return None
    if ultimo_turno_oferta is not None and turno - ultimo_turno_oferta < ESPACIO_ENTRE_OFERTAS:
        return None
    if ya_guardado(entries, fuente_id, seccion):
        return None
    return seccion


def guardar_desde_chat(fuente, seccion):
    """Write a copy of a chat entry into a Write section and return its id.

    The copy keeps `from_chat`, the id of the chat entry it came from, so the
    patterns pages can leave it out and never count one message twice.
    """
    etiqueta, tipo = SECCIONES[seccion]
    texto = str(fuente.get("text", "")).strip()

    # Same two layers every Write page uses: the SQLite log and the JSON memory
    insertar(tipo, texto, "from chat")

    entrada = {
        "section": seccion,
        "text": texto,
        "tags": [],
        "mode": "normal",
        "from_chat": fuente.get("id"),
        "chat_id": fuente.get("chat_id"),
    }
    if seccion == "emotions" and fuente.get("detected_emotion"):
        entrada["detected_emotion"] = fuente["detected_emotion"]

    return append_entry(entrada)
