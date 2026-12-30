"""Bring a journal back from the .json file the app exports.

No st.* in here. The file comes from outside, so nothing in it is trusted:
its size is limited, only known fields are kept, texts are capped, and an
entry that doesn't look right is skipped instead of guessed. Importing only
adds: it never deletes or changes what is already saved, and an entry that is
already here (same id) is not added twice.
"""
import json
import uuid
from datetime import datetime

from utils.nov_chats import guardar_nombre, nombres_guardados
from utils.nov_memory import agregar_tal_cual, get_entries
from utils.sqlite_store import TIPOS_POR_SECCION, insertar

MAX_BYTES = 5_000_000
MAX_ENTRADAS = 20_000
MAX_TEXTO = 20_000
MAX_CAMPO = 200
MAX_NOMBRE_CHAT = 60

SECCIONES = tuple(TIPOS_POR_SECCION)  # chat, emotions, reflections, goals, moments

# Fields kept as short text, and fields with their own shape. Anything else is dropped.
CAMPOS_TEXTO_CORTO = (
    "mode", "detected_emotion", "mood", "chat_id", "from_chat", "estado", "seguimiento",
    "read_by", "isolation_signal", "extra", "edited_at",
)
CAMPOS_TEXTO_LARGO = ("reply", "original_text")


class ErrorDeImportacion(Exception):
    """The file can't be imported. `codigo` is one of: big, json, app, empty."""

    def __init__(self, codigo):
        super().__init__(codigo)
        self.codigo = codigo


def _texto(valor, limite):
    return valor[:limite] if isinstance(valor, str) else None


def limpiar_entrada(crudo):
    """A safe copy of one entry from the file, or None when it can't be used."""
    if not isinstance(crudo, dict) or crudo.get("section") not in SECCIONES:
        return None
    texto = _texto(crudo.get("text"), MAX_TEXTO)
    if not texto or not texto.strip():
        return None
    try:
        datetime.fromisoformat(crudo.get("timestamp"))
    except (TypeError, ValueError):
        return None

    entrada = {
        "id": _texto(crudo.get("id"), 64) or uuid.uuid4().hex,
        "timestamp": crudo["timestamp"][:40],
        "section": crudo["section"],
        "text": texto,
    }
    for campo in CAMPOS_TEXTO_CORTO:
        valor = crudo.get(campo)
        if isinstance(valor, str):
            entrada[campo] = valor[:MAX_CAMPO]
        elif isinstance(valor, bool):
            entrada[campo] = valor
    for campo in CAMPOS_TEXTO_LARGO:
        valor = _texto(crudo.get(campo), MAX_TEXTO)
        if valor is not None:
            entrada[campo] = valor
    tags = crudo.get("tags")
    entrada["tags"] = [t[:MAX_CAMPO] for t in tags[:20] if isinstance(t, str)] if isinstance(tags, list) else []
    importancia = crudo.get("importance")
    if isinstance(importancia, int) and not isinstance(importancia, bool) and 0 <= importancia <= 10:
        entrada["importance"] = importancia
    return entrada


def leer_paquete(contenido):
    """Read the file's bytes or text. Returns (entries, chat_names, skipped), or raises ErrorDeImportacion."""
    if isinstance(contenido, str):
        contenido = contenido.encode("utf-8")
    if len(contenido) > MAX_BYTES:
        raise ErrorDeImportacion("big")
    try:
        paquete = json.loads(contenido.decode("utf-8-sig"))
    except (UnicodeDecodeError, ValueError):
        raise ErrorDeImportacion("json")
    if not isinstance(paquete, dict) or paquete.get("app") != "Noviembre" or not isinstance(paquete.get("entries"), list):
        raise ErrorDeImportacion("app")

    crudas = paquete["entries"][:MAX_ENTRADAS]
    limpias = [limpiar_entrada(c) for c in crudas]
    entradas = [e for e in limpias if e]
    omitidas = len(paquete["entries"]) - len(entradas)
    if not entradas:
        raise ErrorDeImportacion("empty")

    nombres = {}
    crudos = paquete.get("chat_names")
    if isinstance(crudos, dict):
        for chat_id, nombre in crudos.items():
            if isinstance(chat_id, str) and isinstance(nombre, str) and nombre.strip():
                nombres[chat_id[:64]] = nombre.strip()[:MAX_NOMBRE_CHAT]
    return entradas, nombres, omitidas


def _extra_para_sqlite(entrada):
    """What the SQLite log keeps next to the text, as when the entry was first saved."""
    seccion = entrada["section"]
    if seccion == "chat":
        return entrada.get("reply", "")
    if seccion == "goals":
        return entrada.get("extra", "")
    if seccion == "moments":
        return f"Importance: {entrada['importance']}" if "importance" in entrada else ""
    if seccion == "emotions":
        return str(entrada.get("detected_emotion", "")).capitalize()
    return ", ".join(entrada.get("tags", []))


def importar(entradas, nombres=None, omitidas=0):
    """Add the entries that aren't here yet. Returns the counts: added, already here, skipped, chats."""
    ya = {e.get("id") for e in get_entries()}
    nuevas = []
    for e in entradas:
        if e["id"] in ya:
            continue
        ya.add(e["id"])
        nuevas.append(e)

    agregar_tal_cual(nuevas)
    for e in nuevas:
        insertar(TIPOS_POR_SECCION[e["section"]][0], e["text"], _extra_para_sqlite(e))

    # A name that came with the file never replaces one the person already gave
    existentes = nombres_guardados()
    chats_nuevos = {e.get("chat_id") for e in nuevas if e["section"] == "chat"}
    for chat_id, nombre in (nombres or {}).items():
        if chat_id in chats_nuevos and chat_id not in existentes:
            guardar_nombre(chat_id, nombre)

    return {
        "nuevas": len(nuevas),
        "repetidas": len(entradas) - len(nuevas),
        "omitidas": omitidas,
        "chats": len(chats_nuevos - {None}),
    }
