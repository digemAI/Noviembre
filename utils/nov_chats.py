import json
import os
import uuid
from collections import Counter

from utils.nov_rutas import asegurar_carpeta, ruta_datos
from utils.nov_memory import quitar_entradas
from utils.sqlite_store import borrar_registros_de_chat
from utils.nov_crisis import RESPUESTAS_DE_CRISIS
from utils.nov_detection import detectar_crisis, detectar_emocion
from utils.nov_idioma import fecha_corta, t
from utils.nov_patterns import fecha_de_entrada, palabras_clave
from utils.nov_continuidad import clave_de_entrada

# Names the person gave to their chats live apart from the entries, so
# renaming a chat never touches what was written


def _archivo_nombres():
    return ruta_datos("noviembre_chats.json")

MAX_LARGO_NOMBRE = 60
PALABRAS_DEL_NOMBRE_AUTOMATICO = 4


def nuevo_chat_id():
    """Return a fresh id for a conversation."""
    return uuid.uuid4().hex


def _id_de_chat(entrada):
    """The chat an entry belongs to.

    Entries saved before chats had ids are grouped by the day they were written,
    so older conversations still show up as one chat per day.
    """
    chat_id = entrada.get("chat_id")
    if chat_id:
        return chat_id
    fecha = fecha_de_entrada(entrada)
    return f"dia-{fecha}" if fecha else "sin-fecha"


def agrupar_chats(entries):
    """Group the saved chat messages into conversations, the latest first.

    Each chat is {"id", "entradas", "inicio" (a date or None), "fin" (timestamp)}.
    Only the chat section counts; Emotions, Goals and the rest are not chats.
    """
    grupos = {}
    for entrada in sorted(entries, key=lambda e: e.get("timestamp", "")):
        if entrada.get("section") != "chat":
            continue
        grupos.setdefault(_id_de_chat(entrada), []).append(entrada)

    chats = []
    for chat_id, entradas in grupos.items():
        chats.append({
            "id": chat_id,
            "entradas": entradas,
            "inicio": fecha_de_entrada(entradas[0]),
            "fin": entradas[-1].get("timestamp", ""),
        })
    return sorted(chats, key=lambda c: c["fin"], reverse=True)


def nombre_automatico(chat):
    """A plain name for a chat: its date plus a word it kept coming back to.

    The word is only a count, with no interpretation, and emotion words are left
    out. When no word repeats, the start of the first message stands in.
    """
    fecha = fecha_corta(chat["inicio"]) if chat.get("inicio") else t("chats.fallback")

    # A crisis message never becomes the name of a chat
    textos = [
        e.get("text", "") for e in chat["entradas"]
        if isinstance(e.get("text"), str) and not detectar_crisis(e.get("text"))
        and e.get("reply") not in RESPUESTAS_DE_CRISIS
    ]

    # Count each word once per message, so one long message can't make a "theme"
    cuenta = Counter()
    escrita = {}
    for texto in textos:
        raices_del_mensaje = set()
        for raiz, palabra in palabras_clave(texto):
            if detectar_emocion(palabra) != "neutral":
                continue
            raices_del_mensaje.add(raiz)
            escrita.setdefault(raiz, palabra)
        cuenta.update(raices_del_mensaje)

    repetidas = [(veces, len(raiz), raiz) for raiz, veces in cuenta.items() if veces >= 2]
    if repetidas:
        _, _, raiz = max(repetidas)
        return f"{fecha} · {escrita[raiz]}"

    primeras = (textos[0].split()[:PALABRAS_DEL_NOMBRE_AUTOMATICO]) if textos else []
    if primeras:
        return f"{fecha} · {' '.join(primeras)}…"
    return fecha


def nombres_guardados():
    """Names chosen by the person, as {chat id: name}."""
    if not os.path.exists(_archivo_nombres()):
        return {}
    try:
        with open(_archivo_nombres(), "r", encoding="utf-8") as f:
            datos = json.load(f)
    except (OSError, ValueError):
        return {}
    return datos if isinstance(datos, dict) else {}


def guardar_nombre(chat_id, nombre):
    """Save the name the person gave a chat. An empty name goes back to the automatic one."""
    nombres = nombres_guardados()
    nombre = (nombre or "").strip()[:MAX_LARGO_NOMBRE]
    if nombre:
        nombres[chat_id] = nombre
    else:
        nombres.pop(chat_id, None)

    asegurar_carpeta()
    with open(_archivo_nombres(), "w", encoding="utf-8") as f:
        json.dump(nombres, f, indent=2, ensure_ascii=False)


def nombre_de_chat(chat, nombres=None):
    """The name to show: the one the person chose, or the automatic one."""
    if nombres is None:
        nombres = nombres_guardados()
    return nombres.get(chat["id"]) or nombre_automatico(chat)


def reconstruir_chat(chat):
    """Everything needed to pick a saved conversation back up.

    Returns the bubbles as the chat page keeps them, how many turns the person
    has taken, the last emotion detected, and the keys of its entries, so an
    old message of this same chat is never pointed back to as "an earlier day".
    """
    burbujas = []
    ultima_emocion = None
    for entrada in chat["entradas"]:
        burbujas.append({"role": "user", "text": entrada.get("text", ""), "emotion": None})
        if entrada.get("reply"):
            burbujas.append({
                "role": "bot",
                "text": entrada["reply"],
                "emotion": entrada.get("reply_emotion") or "neutral",
            })
        ultima_emocion = entrada.get("detected_emotion") or ultima_emocion

    return {
        "burbujas": burbujas,
        "turnos": len(chat["entradas"]),
        "ultima_emocion": ultima_emocion,
        "claves": {clave_de_entrada(e) for e in chat["entradas"]},
    }


def _archivo_fijados():
    return ruta_datos("noviembre_fijados.json")


def chats_fijados():
    """The ids of the chats pinned to the top, as a list."""
    try:
        with open(_archivo_fijados(), "r", encoding="utf-8") as f:
            datos = json.load(f)
    except (OSError, ValueError):
        return []
    return [i for i in datos if isinstance(i, str)] if isinstance(datos, list) else []


def fijar_chat(chat_id, fijado=True):
    """Pin a chat to the top of the list, or unpin it."""
    ids = [i for i in chats_fijados() if i != chat_id]
    if fijado:
        ids.append(chat_id)
    asegurar_carpeta()
    with open(_archivo_fijados(), "w", encoding="utf-8") as f:
        json.dump(ids, f, indent=2)


def con_fijados_primero(chats, fijados):
    """The same chats with the pinned ones first; each group keeps its order (latest first)."""
    fijados = set(fijados)
    return [c for c in chats if c["id"] in fijados] + [c for c in chats if c["id"] not in fijados]


def borrar_chat(chat_id):
    """Delete a conversation for good and return how many messages went.

    The messages leave the memory file, every backup and the SQLite log. What the
    person chose to keep from it in Reflections, Goals, Moments or Emotions stays,
    as entries of their own. Its name and its pin go too.
    """
    quitadas = quitar_entradas(
        lambda e: e.get("section") == "chat" and _id_de_chat(e) == chat_id
    )
    borrar_registros_de_chat([(e.get("text", ""), e.get("reply", "")) for e in quitadas])
    guardar_nombre(chat_id, "")
    fijar_chat(chat_id, False)
    return len(quitadas)
