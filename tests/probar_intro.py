"""Checks when the first-use introduction shows. Run from the project root:

    python tests/probar_intro.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.nov_intro import es_primer_uso, mensajes_de_bienvenida

fallos = []


def comprobar(nombre, condicion):
    print(("ok    " if condicion else "FALLA ") + nombre)
    if not condicion:
        fallos.append(nombre)


actual = "chat-actual"
comprobar("sin nada guardado es primer uso", es_primer_uso([], actual))
comprobar("con solo mensajes de este chat sigue siendo primer uso",
          es_primer_uso([{"section": "chat", "chat_id": actual}], actual))
comprobar("con un chat anterior ya no es primer uso",
          not es_primer_uso([{"section": "chat", "chat_id": "otro"}], actual))
comprobar("con algo escrito en Emotions ya no es primer uso",
          not es_primer_uso([{"section": "emotions"}], actual))
comprobar("un chat viejo sin id no cuenta como de este chat",
          not es_primer_uso([{"section": "chat"}], actual))

textos = mensajes_de_bienvenida("Mike")
comprobar("son tres burbujas", len(textos) == 3)
comprobar("saluda por el nombre", "Mike" in textos[0])
comprobar("dice lo que no es: sin diagnóstico ni órdenes", "diagnose" in textos[1] and "tell you what to do" in textos[1])
comprobar("dice que se puede descargar desde Settings", "Settings" in textos[2])
comprobar("no promete dónde se guardan los datos",
          not any(p in " ".join(textos).lower() for p in ("this device", "your computer", "never leaves", "private")))
comprobar("ninguna burbuja es larga (máximo 35 palabras)", all(len(t.split()) <= 35 for t in textos))

print()
print("TODO BIEN" if not fallos else f"{len(fallos)} fallo(s)")
sys.exit(1 if fallos else 0)
