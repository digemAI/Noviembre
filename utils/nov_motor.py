"""The engine that reads what the person writes and answers it.

There are two. The local one runs on rules and curated phrases on this machine,
so nothing leaves it. The API one (nov_api.py) asks Claude to read and answer; it
is used only if the person turned it on in Settings, there is a key on this
machine and this month's limit has not been reached, because its text leaves the
machine. Anything else gets the local engine. Pages only talk to the two methods
below, so they do not change.

An engine has to offer:
  analizar(texto)  -> {"emocion": str, "aislamiento": bool, "crisis": bool, "motor": "local" or "api"}
  responder(...)   -> (reply text, emotion the reply is colored with)
  titular(textos)  -> a short title for the chat, or None to keep the automatic name
"""
from utils.nov_crisis import chat_en_crisis, respuesta_de_seguimiento
from utils.nov_detection import detectar_emocion, detectar_aislamiento, detectar_crisis
from utils.nov_respuestas import construir_respuesta
from utils.nov_idioma import t
from utils.nov_ajustes import api_aceptada
from utils.nov_api import MotorAPI, api_disponible
from utils.nov_gasto import hay_presupuesto_mes, hay_presupuesto_sesion


class MotorLocal:
    """Rules and curated phrases, all local."""

    nombre = "local"

    def analizar(self, texto):
        return {
            "emocion": detectar_emocion(texto),
            "aislamiento": detectar_aislamiento(texto),
            "crisis": detectar_crisis(texto),
            "motor": "local",
        }

    def titular(self, textos):
        # Only the API engine names chats; here the automatic name stays
        return None

    def responder(self, texto, nombre, emocion, turno, continuidad=False,
                  aislamiento=False, puente_recurrente=False, hilo_frase="",
                  ultima_respuesta="", historial=None, crisis=False, pide=None):
        # A crisis message gets the fixed reply and nothing else added to it
        if crisis or detectar_crisis(texto):
            return t("r.crisis"), "neutral"
        if chat_en_crisis(historial):
            return respuesta_de_seguimiento(texto, pide), "neutral"
        return construir_respuesta(
            texto, nombre, emocion, turno, continuidad,
            aislamiento, puente_recurrente, hilo_frase, ultima_respuesta,
        )


_MOTOR = MotorLocal()
_API = None


def estado_api():
    """Why the API engine is, or is not, in use: "activa", "off", "sin_llave", "tope" or "tope_sesion"."""
    if not api_aceptada():
        return "off"
    if not api_disponible():
        return "sin_llave"
    if not hay_presupuesto_mes():
        return "tope"
    if not hay_presupuesto_sesion():
        return "tope_sesion"
    return "activa"


def obtener_motor():
    """Return the engine the app uses right now."""
    global _API
    if estado_api() == "activa":
        if _API is None:
            _API = MotorAPI(local=_MOTOR)
        return _API
    return _MOTOR
