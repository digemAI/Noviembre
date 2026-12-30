"""Noviembre's replies: warm, varied and never an instruction.

Plain logic with no Streamlit in it, so the same replies can be reused by
any engine (see nov_motor.py).
"""
import random

from utils.nov_idioma import t
from utils.nov_textos import EN_US


# V4: soft, optional bridge toward real human connection — always framed
# as an invitation, never as an alert. This exists specifically so the
# attachment builds toward people in the person's life, not toward the app.
# V5: the recurring one names the repetition instead of reacting to a single
# moment. It states what was noticed and leaves the decision open.
# These two lists are the US English ones; the text in use comes from
# frases_puente(), which follows the language chosen in Settings.
FRASES_PUENTE = EN_US["r.bridge"]
FRASES_PUENTE_RECURRENTE = EN_US["r.bridge_recurring"]


def frases_puente(recurrente=False):
    """The bridge phrases in the language in use."""
    return t("r.bridge_recurring" if recurrente else "r.bridge")


def _elegir(opciones, ultima, nombre_marca=""):
    """Pick a random option that the previous reply did not already use.

    If every option was used (a very short pool), any of them will do.
    """
    def sin_nombre(texto):
        return texto.replace(nombre_marca, "") if nombre_marca else texto

    nuevas = [o for o in opciones if sin_nombre(o) not in sin_nombre(ultima)]
    return random.choice(nuevas or opciones)


def construir_respuesta(texto_usuario: str, nombre: str, emocion: str, turno: int, continuidad: bool = False, aislamiento: bool = False, puente_recurrente: bool = False, hilo_frase: str = "", ultima_respuesta: str = ""):
    """Build a warm, natural reply for the current turn.

    V4: adds follow-up question variety and a soft bridge toward real human
    connection when an isolation signal was detected — never an alert.
    V5: when that signal keeps returning across days, the bridge shifts from
    "this sounds hard" to "I've noticed this comes back", still just an
    observation with an open invitation, never an instruction.
    V7: `hilo_frase` is an optional line that points back to something the
    person wrote on an earlier day. It replaces the random follow-up question,
    because it already ends in one.
    `ultima_respuesta` is the previous reply: no phrase used in it is picked
    again right away, so two turns in a row never sound the same.
    """

    # Used to compare replies without the name, which comes and goes at random
    nombre_marca = f", {nombre}" if nombre else ""

    # V2: occasionally use the person's name past the opening turn so it reads
    # like a friend talking, not a form addressing a user
    usar_nombre = nombre and (turno == 1 or random.random() < 0.35)
    nombre_frase = f", {nombre}" if usar_nombre else ""

    # First turn always opens space rather than reacting to emotion
    if turno == 1:
        if hilo_frase:
            # The thread already ends in an open question; a second one would be too much
            apertura = t("r.opening_hilo", n=nombre_frase, hilo=hilo_frase)
        else:
            apertura = t("r.opening", n=nombre_frase)

        # The bridge must not be lost just because the signal came in the very first message
        if aislamiento:
            apertura += " " + _elegir(frases_puente(puente_recurrente), ultima_respuesta, nombre_marca)

        return apertura, "neutral"

    # V2: four varied replies per emotion instead of V1's two, cutting down
    # on repetition and generic phrasing across a longer conversation.
    # The phrases live in nov_textos.py, one set per language.
    emociones = ("joy", "sadness", "anger", "goal", "reflection", "moment", "neutral")
    clave = emocion if emocion in emociones else "neutral"
    opciones = t(f"r.{clave}", n=nombre_frase)

    # V4: a small pool per emotion instead of one fixed line, so the
    # follow-up feels intentional rather than a repeated template
    preguntas = t(f"q.{emocion}") if emocion in ("joy", "sadness", "goal", "reflection", "moment", "neutral") else []

    # V2: acknowledges the thread instead of resetting when the same
    # feeling has already come up earlier in this same chat session
    frases_continuidad = t("r.continuity")

    base = _elegir(opciones, ultima_respuesta, nombre_marca)

    # Layer in continuity if the same feeling resurfaced, otherwise sometimes
    # invite the person to go a little deeper into what they just shared
    if continuidad:
        base += " " + _elegir(frases_continuidad, ultima_respuesta, nombre_marca)
    elif preguntas and not hilo_frase and random.random() < 0.5:
        base += " " + _elegir(preguntas, ultima_respuesta, nombre_marca)

    # V7: point back to something written on an earlier day, if there is one
    if hilo_frase:
        base += " " + hilo_frase

    # V4: the bridge is additive, on top of whatever was already built above —
    # it never replaces the emotional response itself. V5 picks the recurring
    # wording when the isolation signal has shown up across several days.
    if aislamiento:
        base += " " + _elegir(frases_puente(puente_recurrente), ultima_respuesta, nombre_marca)

    return base, emocion
