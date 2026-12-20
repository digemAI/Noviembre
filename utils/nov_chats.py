import json
import os
import uuid
from collections import Counter

from utils.nov_memory import BASE_PATH
from utils.nov_detection import detectar_emocion
from utils.nov_patterns import fecha_de_entrada, palabras_clave
from utils.nov_continuidad import clave_de_entrada

# Names the person gave to their chats live apart from the entries, so
# renaming a chat never touches what was written
NOMBRES_FILE = os.path.join(BASE_PATH, "noviembre_chats.json")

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
    fecha = f"{chat['inicio']:%b %d}" if chat.get("inicio") else "Chat"

    textos = [e.get("text", "") for e in chat["entradas"] if isinstance(e.get("text"), str)]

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
    if not os.path.exists(NOMBRES_FILE):
        return {}
    try:
        with open(NOMBRES_FILE, "r", encoding="utf-8") as f:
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

    os.makedirs(BASE_PATH, exist_ok=True)
    with open(NOMBRES_FILE, "w", encoding="utf-8") as f:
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
