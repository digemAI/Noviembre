"""Checks the journal export. Run from the project root:

    python tests/probar_exportar.py

It builds text from made-up entries and never touches your Data/ folder.
"""
import json
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.nov_exportar import a_json, a_markdown, nombre_de_archivo, resumen

fallos = []


def comprobar(nombre, condicion):
    print(("ok    " if condicion else "FALLA ") + nombre)
    if not condicion:
        fallos.append(nombre)


ahora = datetime(2026, 12, 25, 10, 0)
entradas = [
    {"id": "1", "section": "emotions", "text": "Me senti tranquilo hoy", "detected_emotion": "at peace",
     "timestamp": "2026-12-20T09:00:00"},
    {"id": "2", "section": "goals", "text": "Quiero ahorrar para el viaje", "timestamp": "2026-12-21T10:30:00",
     "original_text": "Quiero ahorrar", "from_chat": "c1"},
    {"id": "3", "section": "chat", "text": "hola, hoy fue un dia largo", "reply": "Thanks for sharing that.",
     "detected_emotion": "sadness", "chat_id": "abc", "timestamp": "2026-12-22T21:00:00"},
    {"id": "4", "section": "chat", "text": "estoy cansado", "reply": "I hear you.",
     "detected_emotion": "tired", "chat_id": "abc", "timestamp": "2026-12-22T21:05:00"},
    {"id": "5", "section": "moments", "text": "Cumpleanos de mi hermana", "timestamp": "sin fecha rara"},
]

md = a_markdown(entradas, {"abc": "Mi noche larga"}, ahora)
comprobar("el título y la fecha de exportación están", "# Noviembre: your journal" in md and "2026-12-25" in md)
comprobar("las secciones escritas aparecen con sus textos",
          "## Emotions" in md and "Me senti tranquilo hoy" in md and "## Goals" in md and "## Moments" in md)
comprobar("una sección vacía no aparece", "## Reflections" not in md)
comprobar("la emoción elegida lleva su nombre", "Feeling: At peace" in md)
comprobar("lo guardado desde el chat se marca", "_Kept from a chat._" in md)
comprobar("el texto original de una edición se conserva", "_First written as: Quiero ahorrar_" in md)
comprobar("el chat usa el nombre elegido y los dos lados", "### Mi noche larga" in md
          and "**You** (2026-12-22 21:00): hola, hoy fue un dia largo" in md and "**Noviembre**: I hear you." in md)
comprobar("no escribe emociones que la app solo adivinó del chat", "sadness" not in md and "Sad" not in md)
comprobar("una fecha rota no rompe la exportación", "undated" in md)
comprobar("el orden va de lo más viejo a lo más nuevo", md.index("Me senti tranquilo") < md.index("Quiero ahorrar"))

vacio = a_markdown([], None, ahora)
comprobar("sin entradas dice que no hay nada", "Nothing saved yet." in vacio)

datos = json.loads(a_json(entradas, ahora))
comprobar("el JSON guarda las 5 entradas tal cual", len(datos["entries"]) == 5 and datos["app"] == "Noviembre")
comprobar("el JSON conserva los campos originales", any(e.get("reply") == "I hear you." for e in datos["entries"]))
comprobar("el resumen cuenta escritas y chats", resumen(entradas) == {"escritas": 3, "chats": 1})
comprobar("el nombre del archivo solo lleva caracteres seguros",
          nombre_de_archivo("md", ahora) == "noviembre_journal_2026-12-25.md")

print()
print("TODO BIEN" if not fallos else f"{len(fallos)} fallo(s)")
sys.exit(1 if fallos else 0)
