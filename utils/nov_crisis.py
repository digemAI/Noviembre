"""What happens in a chat after a crisis message: only hand-written replies.

Once a chat has had the fixed crisis reply, nothing Noviembre says there is written
by a model. Each new message is sorted into one of four kinds and gets the text for
that kind. Claude may do the sorting; the words are always the ones in nov_textos.py.
"""
import re

from utils.nov_idioma import t
from utils.nov_textos import TEXTOS

# The kinds of follow-up: where to find help, "you don't understand", "what if it
# doesn't work", and anything else
TIPOS = ("help", "understand", "doubt", "other")
_CLAVES = {
    "help": "r.crisis_help",
    "understand": "r.crisis_understand",
    "doubt": "r.crisis_doubt",
    "other": "r.crisis_other",
}

# Every crisis text in every language, so a chat is recognised after a language change
RESPUESTAS_DE_CRISIS = {
    textos[clave]
    for textos in TEXTOS.values()
    for clave in ("r.crisis", *_CLAVES.values())
    if clave in textos
}

# Checked in this order: the first that matches wins
_LOCAL = (
    ("understand", r"entiend|entender|comprend|understand|you don'?t get"),
    ("doubt", r"funcion|\bsirve|\bservir|y si no|para qu[eé]|\bwork|pointless|what if"),
    ("help", r"d[oó]nde|n[uú]mero|tel[eé]fono|l[ií]nea|llamar|pa[ií]s|latino|m[eé]xico|"
             r"estoy en\b|where|number|hotline|helpline|\bcall|country"),
)


def chat_en_crisis(mensajes) -> bool:
    """True if Noviembre already gave a crisis reply among these chat messages."""
    return any(
        m.get("role") == "bot" and m.get("text") in RESPUESTAS_DE_CRISIS
        for m in mensajes or []
    )


def tipo_de_seguimiento(texto) -> str:
    """Sort a follow-up with local rules, for when Claude did not do it."""
    for tipo, patron in _LOCAL:
        if re.search(patron, str(texto), re.IGNORECASE):
            return tipo
    return "other"


def respuesta_de_seguimiento(texto, tipo=None) -> str:
    """The hand-written reply for this follow-up. `tipo` is Claude's sorting, if any."""
    if tipo not in TIPOS:
        tipo = tipo_de_seguimiento(texto)
    return t(_CLAVES[tipo])
