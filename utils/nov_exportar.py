"""Turns the saved entries into files the person can take with them.

No Streamlit here: it only builds text. The Settings window offers the download.
"""
import json
from datetime import datetime

from utils.nov_chats import agrupar_chats, nombre_de_chat
from utils.nov_idioma import etiqueta_seccion, nombre_sentimiento, t
from utils.nov_mapa import SENTIMIENTOS
from utils.nov_patterns import emocion_de_entrada, fecha_de_entrada

# The sections the person writes in, in the order they appear in the menu
SECCIONES_ESCRITAS = [
    ("emotions", "Emotions"),
    ("reflections", "Reflections"),
    ("goals", "Goals"),
    ("moments", "Moments"),
]  # the names shown come from etiqueta_seccion(), in the language in use


def _cuando(entrada):
    """'2026-12-23 14:05' from the entry's timestamp, or "undated" if it has none."""
    ts = entrada.get("timestamp")
    try:
        return datetime.fromisoformat(ts).strftime("%Y-%m-%d %H:%M")
    except (TypeError, ValueError):
        return t("exp.undated")


def _ordenadas(entradas):
    """Oldest first, so the file reads like a diary."""
    return sorted(entradas, key=lambda e: e.get("timestamp") or "")


def a_json(entries, ahora=None, nombres=None):
    """Everything saved, exactly as stored, with a small header and the names given to chats."""
    ahora = ahora or datetime.now()
    paquete = {
        "app": "Noviembre",
        "exported_on": ahora.strftime("%Y-%m-%d"),
        "entries": _ordenadas(entries),
        "chat_names": nombres or {},
    }
    return json.dumps(paquete, indent=2, ensure_ascii=False)


def a_markdown(entries, nombres=None, ahora=None):
    """A readable journal: what the person wrote by section, then every chat.

    Only what the person chose or wrote is labelled as a feeling. Feelings the
    app guessed from chat text are left out, because guesses are not the person's words.
    """
    ahora = ahora or datetime.now()
    nombres = nombres or {}
    lineas = [
        t("exp.title"),
        "",
        t("exp.exported", fecha=ahora.strftime("%Y-%m-%d")),
        "",
    ]

    for clave, _ in SECCIONES_ESCRITAS:
        propias = _ordenadas([e for e in entries if e.get("section") == clave])
        if not propias:
            continue
        lineas += [f"## {etiqueta_seccion(clave)}", ""]
        for entrada in propias:
            lineas.append(f"### {_cuando(entrada)}")
            if clave == "emotions":
                emocion = emocion_de_entrada(entrada)
                if emocion in SENTIMIENTOS:
                    lineas.append(t("exp.feeling", x=nombre_sentimiento(emocion)))
            lineas += ["", entrada.get("text", "").strip(), ""]
            if entrada.get("original_text") and entrada["original_text"] != entrada.get("text"):
                lineas += [t("exp.first", x=entrada["original_text"].strip()), ""]
            if entrada.get("from_chat"):
                lineas += [t("exp.kept"), ""]

    chats = agrupar_chats(entries)
    if chats:
        lineas += [t("exp.chats"), ""]
        for chat in reversed(chats):  # oldest conversation first
            lineas += [f"### {nombre_de_chat(chat, nombres)}", ""]
            for turno in chat["entradas"]:
                lineas.append(t("exp.you", cuando=_cuando(turno), texto=turno.get("text", "").strip()))
                if turno.get("reply"):
                    lineas.append("")
                    lineas.append(t("exp.nov", texto=turno["reply"].strip()))
                lineas.append("")

    if len(lineas) == 4:
        lineas += [t("exp.nothing"), ""]
    return "\n".join(lineas).rstrip() + "\n"


def resumen(entries):
    """How many things the export holds, for the line shown next to the buttons."""
    escritas = sum(1 for e in entries if e.get("section") in dict(SECCIONES_ESCRITAS))
    return {"escritas": escritas, "chats": len(agrupar_chats(entries))}


def nombre_de_archivo(extension, ahora=None):
    """noviembre_journal_2026-12-25.md, with only letters, digits and . _ -"""
    ahora = ahora or datetime.now()
    return f"noviembre_journal_{ahora.strftime('%Y-%m-%d')}.{extension}"
