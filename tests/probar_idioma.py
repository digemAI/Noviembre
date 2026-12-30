"""Checks the language layer: no missing texts, the choice is saved, and what the person
reads (replies, introduction, exported journal, the model's instructions) follows it.
Run from the project root:

    python tests/probar_idioma.py

It works inside a temporary folder, so it never touches your Data/ folder.
"""
import os
import re
import sys
import tempfile
from datetime import date, datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

fallos = []


def comprobar(nombre, condicion):
    print(("ok    " if condicion else "FALLA ") + nombre)
    if not condicion:
        fallos.append(nombre)


def huecos(valor):
    """The {holes} a text asks to be filled, as a set (for a list: those of all its items)."""
    textos = valor if isinstance(valor, list) else [valor]
    return {h for texto in textos for h in re.findall(r"\{(\w+)\}", texto)}


with tempfile.TemporaryDirectory() as carpeta:
    os.chdir(carpeta)

    from utils.nov_textos import TEXTOS, EN_US, ES_MX, EN_GB
    from utils import nov_ajustes
    from utils.nov_idioma import (
        t, idioma, fecha_corta, mes_y_anio, nombre_sentimiento, etiqueta_seccion,
        claves_faltantes, IDIOMA_DE_RESPUESTA,
    )

    # --- the texts themselves
    comprobar("Spanish has every key English has", set(EN_US) <= set(ES_MX))
    comprobar("Spanish has no key English lacks", set(ES_MX) <= set(EN_US))
    comprobar("British English only overrides keys that exist", set(EN_GB) <= set(EN_US))
    comprobar("claves_faltantes() reports nothing", claves_faltantes() == {})
    distintos = [k for k in EN_US if huecos(EN_US[k]) != huecos(ES_MX[k])]
    comprobar("every text asks for the same {holes} in both languages" + (f" ({distintos})" if distintos else ""),
              not distintos)
    comprobar("no empty text", all(v and (not isinstance(v, list) or all(v)) for d in (EN_US, ES_MX) for v in d.values()))
    comprobar("the pools have the same size in both languages",
              all(len(EN_US[k]) == len(ES_MX[k]) for k in EN_US if isinstance(EN_US[k], list)))

    # --- the choice is saved
    comprobar("with nothing saved the language is US English", idioma() == "en-US")
    nov_ajustes.guardar_idioma("es-MX")
    comprobar("a saved choice is used", idioma() == "es-MX")
    nov_ajustes.guardar_idioma("klingon")
    comprobar("an unknown language is ignored", idioma() == "es-MX")
    comprobar("it lives next to the other settings without erasing them",
              (nov_ajustes.guardar_api_aceptada(True), nov_ajustes.idioma_elegido() == "es-MX"
               and nov_ajustes.api_aceptada())[1])
    nov_ajustes.guardar_api_aceptada(False)

    # --- t() and the helpers
    comprobar("t() answers in Spanish", t("side.settings") == "Ajustes")
    comprobar("t() fills the holes", t("chat.greeting", n="Mike").startswith("Mike,"))
    comprobar("t() gives a list for a pool", isinstance(t("emo.companion"), list))
    comprobar("a missing key comes back as itself", t("no.existe") == "no.existe")
    nov_ajustes.guardar_idioma("en-GB")
    comprobar("UK English falls back to US English", t("side.settings") == "Settings")
    comprobar("UK English uses its own spelling", "organised" in t("hist.intro"))

    d = date(2026, 12, 5)
    comprobar("US date", fecha_corta(d, "en-US") == "Dec 05")
    comprobar("UK date", fecha_corta(d, "en-GB") == "5 Dec")
    comprobar("Spanish date", fecha_corta(d, "es-MX") == "5 dic")
    comprobar("a datetime works as a date", fecha_corta(datetime(2026, 1, 20, 9, 0), "es-MX") == "20 ene")
    comprobar("month and year in English", mes_y_anio(2026, 12, "en-US") == "December 2026")
    comprobar("month and year in Spanish", mes_y_anio(2026, 12, "es-MX") == "diciembre de 2026")
    nov_ajustes.guardar_idioma("es-MX")
    comprobar("feeling names follow the language", nombre_sentimiento("joy") == "Feliz")
    comprobar("section names follow the language", etiqueta_seccion("goals") == "Metas")
    comprobar("an unknown section falls back to its own name", etiqueta_seccion("entry") == "Entry")
    nov_ajustes.guardar_idioma("en-US")
    comprobar("feeling names in English are the old ones", nombre_sentimiento("at peace") == "At peace")

    # --- what the person reads
    from utils.nov_intro import mensajes_de_bienvenida
    from utils.nov_respuestas import construir_respuesta, frases_puente
    from utils.nov_continuidad import frase_hilo
    from utils.nov_exportar import a_markdown
    from utils.nov_api import motivo_de_rechazo, respuesta_valida

    en = mensajes_de_bienvenida("Mike")
    nov_ajustes.guardar_idioma("es-MX")
    es = mensajes_de_bienvenida("Mike")
    comprobar("the introduction changes with the language", en != es and "Hola Mike" in es[0] and len(es) == 3)

    emociones = ("joy", "sadness", "anger", "goal", "reflection", "moment", "neutral")
    todas_en_espanol = True
    for emocion in emociones:
        for _ in range(12):
            texto, _color = construir_respuesta("x", "Mike", emocion, 2)
            if re.search(r"\b(the|you|your|and|is)\b", texto):
                todas_en_espanol = False
    comprobar("local replies in Spanish contain no English words", todas_en_espanol)
    primera, _ = construir_respuesta("x", "Mike", "neutral", 1)
    comprobar("the opening reply is in Spanish", "¿Quieres contarme" in primera)
    puente, _ = construir_respuesta("x", "Mike", "sadness", 2, aislamiento=True)
    comprobar("the bridge is in Spanish", any(f in puente for f in frases_puente()))
    recurrente, _ = construir_respuesta("x", "Mike", "sadness", 2, aislamiento=True, puente_recurrente=True)
    comprobar("the recurring bridge is in Spanish", any(f in recurrente for f in frases_puente(True)))

    hilo = frase_hilo({"palabra": "trabajo", "fecha": date(2026, 12, 20), "cita": "me cansa el trabajo"})
    comprobar("the line about an earlier day is in Spanish", "20 dic" in hilo and "trabajo" in hilo and "¿" in hilo)

    md = a_markdown(
        [{"section": "emotions", "text": "hoy bien", "detected_emotion": "happy", "timestamp": "2026-12-23T10:00:00"},
         {"section": "chat", "text": "hola", "reply": "Te escucho.", "chat_id": "a", "timestamp": "2026-12-23T11:00:00"}],
        None, datetime(2026, 12, 25),
    )
    comprobar("the exported journal is in Spanish", "tu diario" in md and "## Emociones" in md and "Sentimiento: Feliz" in md and "**Tú**" in md)
    comprobar("an empty export says so in Spanish", "Todavía no hay nada guardado." in a_markdown([], None, datetime(2026, 12, 25)))

    # --- the rules for the model's replies work in Spanish too
    for texto, bueno in [
        ("Dices que necesitas el dinero y no ves cómo conseguirlo. Eso pesa mucho.", True),
        ("Todo está en desorden, y aquí estoy contigo. ¿Qué es lo que más pesa?", True),
        ("Deberías descansar.", False),
        ("Quizá necesitas hablar con alguien.", False),
        ("Tienes que hablar con un psicólogo.", False),
        ("Suena a un trastorno de ansiedad.", False),
        ("¡Qué bien!", False),
        ("Te recomiendo respirar hondo.", False),
        ("Qué pesado. ¿Qué pasó? ¿Y luego?", False),
    ]:
        comprobar(("accepted: " if bueno else "rejected: ") + texto, respuesta_valida(texto) == bueno)

    # --- the model is told which language to write in
    from utils.nov_api import MotorAPI
    from utils.nov_motor import MotorLocal

    class Bloque:
        type = "text"

        def __init__(self, texto):
            self.text = texto

    class Resp:
        def __init__(self, texto):
            self.content = [Bloque(texto)]
            self.usage = None

    class Mensajes:
        def __init__(self):
            self.llamadas = []

        def create(self, **kw):
            self.llamadas.append(kw)
            return Resp("Te escucho, y aquí sigo.")

    class Cliente:
        def __init__(self):
            self.messages = Mensajes()

    for codigo, esperado in IDIOMA_DE_RESPUESTA.items():
        nov_ajustes.guardar_idioma(codigo)
        cliente = Cliente()
        motor = MotorAPI(local=MotorLocal(), cliente=cliente)
        motor.responder("hola", "Mike", "neutral", 2, historial=[])
        enviado = cliente.messages.llamadas[0]["system"]
        comprobar(f"the model is told to answer in {esperado.split(' (')[0]} ({codigo})",
                  esperado in enviado and "{idioma_respuesta}" not in enviado)

print()
print("TODO BIEN" if not fallos else f"{len(fallos)} fallo(s)")
sys.exit(1 if fallos else 0)
