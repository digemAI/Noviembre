"""Checks the chat actions: pin, and delete for good. Run from the project root:

    python tests/probar_chats_acciones.py

It works inside a temporary folder, so it never touches your Data/ folder.
"""
import glob
import json
import os
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

fallos = []


def comprobar(nombre, condicion):
    print(("ok    " if condicion else "FALLA ") + nombre)
    if not condicion:
        fallos.append(nombre)


with tempfile.TemporaryDirectory() as tmp:
    os.chdir(tmp)
    os.environ.pop("NOVIEMBRE_DEMO", None)

    from utils import nov_chats, nov_memory, sqlite_store
    from utils.nov_patterns import sin_copias

    sqlite_store.init_db()

    def mensaje(chat_id, texto, respuesta):
        sqlite_store.insertar("chat", texto, respuesta)
        return nov_memory.append_entry({
            "section": "chat", "text": texto, "reply": respuesta,
            "detected_emotion": "sadness", "chat_id": chat_id, "tags": [], "mode": "normal",
        })

    a1 = mensaje("chatA", "secreto de A uno", "respuesta A uno")
    a2 = mensaje("chatA", "secreto de A dos", "respuesta A dos")
    mensaje("chatB", "mensaje de B", "respuesta B")
    # Something the person kept from chat A into Goals
    copia = nov_memory.append_entry({
        "section": "goals", "text": "secreto de A dos", "from_chat": a2, "chat_id": "chatA",
    })
    nov_chats.guardar_nombre("chatA", "Mi chat A")

    # --- Pin
    chats = nov_chats.agrupar_chats(nov_memory.get_entries())
    comprobar("al inicio nadie está fijado", nov_chats.chats_fijados() == [])
    nov_chats.fijar_chat("chatB")
    orden = [c["id"] for c in nov_chats.con_fijados_primero(chats, nov_chats.chats_fijados())]
    comprobar("el chat fijado va primero", orden[0] == "chatB")
    comprobar("el otro chat sigue en la lista", set(orden) == {"chatA", "chatB"})
    nov_chats.fijar_chat("chatB", False)
    comprobar("al desfijar vuelve a su lugar", nov_chats.chats_fijados() == [])
    comprobar("sin fijados el orden no cambia",
              [c["id"] for c in nov_chats.con_fijados_primero(chats, [])] == [c["id"] for c in chats])

    # --- Delete: a backup exists that still holds chat A (made by earlier saves)
    respaldos = glob.glob("Data/noviembre_memory_backup_*.json")
    comprobar("hay respaldos que todavía tienen el chat A",
              any("secreto de A uno" in open(r, encoding="utf-8").read() for r in respaldos))
    nov_chats.fijar_chat("chatA")

    cuantos = nov_chats.borrar_chat("chatA")
    comprobar("borrar devuelve cuántos mensajes se fueron", cuantos == 2)

    memoria = open("Data/noviembre_memory.json", encoding="utf-8").read()
    comprobar("el texto del chat A ya no está en la memoria", "secreto de A uno" not in memoria
              and "respuesta A uno" not in memoria)
    comprobar("tampoco en ningún respaldo",
              not any("secreto de A uno" in open(r, encoding="utf-8").read()
                      for r in glob.glob("Data/noviembre_memory_backup_*.json")))
    filas = str(sqlite_store.leer_todo())
    comprobar("tampoco en el registro de SQLite", "secreto de A uno" not in filas and "respuesta A uno" not in filas)
    comprobar("el chat B queda completo en memoria", "mensaje de B" in memoria)
    comprobar("el chat B queda en SQLite", "mensaje de B" in filas)

    restantes = nov_memory.get_entries()
    copia_ahora = [e for e in restantes if e.get("id") == copia]
    comprobar("lo que guardó en Metas se queda", len(copia_ahora) == 1 and copia_ahora[0]["section"] == "goals")
    comprobar("esa copia ya no depende del chat borrado (sí cuenta en los patrones)",
              "from_chat" not in copia_ahora[0] and copia in [e.get("id") for e in sin_copias(restantes)])
    comprobar("el nombre del chat borrado se va",
              "chatA" not in nov_chats.nombres_guardados())
    comprobar("el chat borrado ya no está fijado", "chatA" not in nov_chats.chats_fijados())
    comprobar("solo queda el chat B en la lista",
              [c["id"] for c in nov_chats.agrupar_chats(restantes)] == ["chatB"])
    comprobar("borrar un chat que no existe no rompe nada", nov_chats.borrar_chat("no-existe") == 0)

    os.chdir(RAIZ)

print()
if fallos:
    print(f"FALLARON {len(fallos)}:")
    for f in fallos:
        print(" -", f)
    sys.exit(1)
print("TODO BIEN")
