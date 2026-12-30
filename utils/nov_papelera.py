"""The trash for deleted chats.

Deleting a chat moves it here for 30 days. The person can bring it back or
delete it for good before that; after that it goes by itself. While a chat is
in the trash it is gone from everywhere else (the diary, the patterns, the
export, the backups), and its text lives only in the trash file.
"""
import json
import math
from datetime import datetime, timedelta

from utils.nov_chats import (
    _id_de_chat,
    agrupar_chats,
    borrar_chat,
    fijar_chat,
    guardar_nombre,
    nombre_de_chat,
    nombres_guardados,
    chats_fijados,
)
from utils.nov_memory import agregar_tal_cual, get_entries
from utils.nov_rutas import asegurar_carpeta, ruta_datos
from utils.sqlite_store import insertar

DIAS_EN_PAPELERA = 30


def _archivo():
    return ruta_datos("noviembre_papelera.json")


def _leer():
    try:
        with open(_archivo(), "r", encoding="utf-8") as f:
            datos = json.load(f)
    except (OSError, ValueError):
        return []
    return [r for r in datos if isinstance(r, dict)] if isinstance(datos, list) else []


def _guardar(registros):
    asegurar_carpeta()
    with open(_archivo(), "w", encoding="utf-8") as f:
        json.dump(registros, f, indent=2, ensure_ascii=False)


def _ahora():
    return datetime.now().replace(microsecond=0)


def mover_a_papelera(chat_id, ahora=None):
    """Take a chat out of the diary and keep it in the trash. Returns how many messages moved.

    What the person saved from it into Emotions, Reflections, Goals or Moments stays where it is.
    """
    todas = get_entries()
    mensajes = [e for e in todas if e.get("section") == "chat" and _id_de_chat(e) == chat_id]
    if not mensajes:
        return 0
    ids = {e.get("id") for e in mensajes}
    registro = {
        "chat_id": chat_id,
        "nombre": nombres_guardados().get(chat_id, ""),
        "fijado": chat_id in chats_fijados(),
        "borrado_el": (ahora or _ahora()).isoformat(),
        "mensajes": mensajes,
        # saved copies that pointed at these messages, so they can be linked again
        "enlaces": {e["id"]: e["from_chat"] for e in todas if e.get("from_chat") in ids},
    }
    # The trash is written first: if anything fails after this, nothing is lost.
    _guardar([r for r in _leer() if r.get("chat_id") != chat_id] + [registro])
    borrar_chat(chat_id)
    return len(mensajes)


def chats_en_papelera(ahora=None):
    """What the trash holds, newest first: chat_id, name, messages and days left."""
    ahora = ahora or _ahora()
    salida = []
    for r in _leer():
        try:
            borrado = datetime.fromisoformat(r["borrado_el"])
        except (KeyError, ValueError):
            continue
        vence = borrado + timedelta(days=DIAS_EN_PAPELERA)
        chats = agrupar_chats(r.get("mensajes", []))
        nombre = nombre_de_chat(chats[0], {r["chat_id"]: r.get("nombre", "")}) if chats else ""
        salida.append({
            "chat_id": r["chat_id"],
            "nombre": nombre,
            "mensajes": len(r.get("mensajes", [])),
            "dias_restantes": max(0, math.ceil((vence - ahora).total_seconds() / 86400)),
            "borrado": borrado,
        })
    return sorted(salida, key=lambda c: c["borrado"], reverse=True)


def restaurar_chat(chat_id):
    """Bring a chat back from the trash with its name, its pin and its links. Returns how many messages."""
    registros = _leer()
    registro = next((r for r in registros if r.get("chat_id") == chat_id), None)
    if registro is None:
        return 0
    mensajes = registro.get("mensajes", [])
    devueltos = agregar_tal_cual(mensajes, registro.get("enlaces"))
    for e in mensajes:
        insertar("chat", e.get("text", ""), e.get("reply", ""))
    if registro.get("nombre"):
        guardar_nombre(chat_id, registro["nombre"])
    if registro.get("fijado"):
        fijar_chat(chat_id, True)
    _guardar([r for r in registros if r.get("chat_id") != chat_id])
    return devueltos


def borrar_de_la_papelera(chat_id):
    """Delete a chat from the trash for good. Returns True when it was there."""
    registros = _leer()
    quedan = [r for r in registros if r.get("chat_id") != chat_id]
    if len(quedan) == len(registros):
        return False
    _guardar(quedan)
    return True


def vaciar_vencidos(ahora=None):
    """Delete for good whatever has been in the trash for 30 days. Returns how many chats went.

    A record whose date can't be read is kept, never deleted by guesswork.
    """
    ahora = ahora or _ahora()
    registros = _leer()
    vigentes = []
    for r in registros:
        try:
            vencido = ahora - datetime.fromisoformat(r["borrado_el"]) >= timedelta(days=DIAS_EN_PAPELERA)
        except (KeyError, ValueError):
            vencido = False
        if not vencido:
            vigentes.append(r)
    quitados = len(registros) - len(vigentes)
    if quitados:
        _guardar(vigentes)
    return quitados
