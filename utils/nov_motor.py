"""The engine that reads what the person writes and answers it.

Today there is one engine, and it runs on rules and curated phrases on this
machine, so nothing leaves it. Nov.py only talks to the two methods below, so
an engine that calls a language model API could be plugged in later without
touching the pages. That one would have to ask the person's consent first,
because their text would leave the machine.

An engine has to offer:
  analizar(texto)  -> {"emocion": str, "aislamiento": bool}
  responder(...)   -> (reply text, emotion the reply is colored with)
"""
from utils.nov_detection import detectar_emocion, detectar_aislamiento
from utils.nov_respuestas import construir_respuesta


class MotorLocal:
    """Rules and curated phrases, all local."""

    nombre = "local"

    def analizar(self, texto):
        return {
            "emocion": detectar_emocion(texto),
            "aislamiento": detectar_aislamiento(texto),
        }

    def responder(self, texto, nombre, emocion, turno, continuidad=False,
                  aislamiento=False, puente_recurrente=False, hilo_frase="",
                  ultima_respuesta=""):
        return construir_respuesta(
            texto, nombre, emocion, turno, continuidad,
            aislamiento, puente_recurrente, hilo_frase, ultima_respuesta,
        )


_MOTOR = MotorLocal()


def obtener_motor():
    """Return the engine the app uses."""
    return _MOTOR