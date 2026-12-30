"""Checks bringing a journal back from the exported .json. Run from the project root:

    python tests/probar_importar.py

It works inside temporary folders, so it never touches your Data/ folder.
"""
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


os.environ.pop("NOVIEMBRE_DEMO", None)
from utils import nov_chats, nov_exportar, nov_importar as imp, nov_memory, sqlite_store

with tempfile.TemporaryDirectory() as origen, tempfile.TemporaryDirectory() as destino:
    # --- A journal in one place...
    os.chdir(origen)
    sqlite_store.init_db()
    c = nov_memory.append_entry({"section": "chat", "text": "hola, tuve un día largo", "reply": "te leo",
                                 "detected_emotion": "tired", "chat_id": "chat1", "tags": [], "mode": "normal"})
    nov_memory.append_entry({"section": "goals", "text": "salir a caminar", "extra": "2027-01-10 | salud",
                             "estado": "paused", "from_chat": c, "chat_id": "chat1", "tags": []})
    nov_memory.append_entry({"section": "moments", "text": "el primer día de sol", "tags": ["sol"], "importance": 8})
    nov_memory.append_entry({"section": "reflections", "text": "pienso en descansar", "tags": ["descanso"]})
    nov_chats.guardar_nombre("chat1", "Un día largo")
    archivo = nov_exportar.a_json(nov_memory.get_entries(), nombres=nov_chats.nombres_guardados())
    originales = {e["id"]: e for e in nov_memory.get_entries()}

    # --- ...brought into an empty one
    os.chdir(destino)
    sqlite_store.init_db()
    entradas, nombres, omitidas = imp.leer_paquete(archivo)
    comprobar("lee las 4 entradas del archivo", len(entradas) == 4 and omitidas == 0)
    resultado = imp.importar(entradas, nombres, omitidas)
    comprobar("agrega las 4 y cuenta 1 chat", resultado == {"nuevas": 4, "repetidas": 0, "omitidas": 0, "chats": 1})

    traidas = {e["id"]: e for e in nov_memory.get_entries()}
    comprobar("conservan sus ids", set(traidas) == set(originales))
    comprobar("conservan su fecha y su texto",
              all(traidas[i]["timestamp"] == originales[i]["timestamp"] and traidas[i]["text"] == originales[i]["text"] for i in traidas))
    meta = [e for e in traidas.values() if e["section"] == "goals"][0]
    comprobar("la meta conserva su estado y su enlace al chat", meta["estado"] == "paused" and meta["from_chat"] == c)
    comprobar("el momento conserva su importancia", [e for e in traidas.values() if e["section"] == "moments"][0]["importance"] == 8)
    comprobar("el chat conserva su nombre", nov_chats.nombres_guardados().get("chat1") == "Un día largo")
    filas = str(sqlite_store.leer_todo())
    comprobar("también quedan en el registro de SQLite", "hola, tuve un día largo" in filas and "salir a caminar" in filas)

    # --- Twice is the same as once
    de_nuevo = imp.importar(*imp.leer_paquete(archivo)[:2])
    comprobar("importar otra vez no duplica nada", de_nuevo["nuevas"] == 0 and de_nuevo["repetidas"] == 4)
    comprobar("la memoria sigue con 4 entradas", len(nov_memory.get_entries()) == 4)

    # --- It only adds
    nov_memory.actualizar_campos(c, {"text": "lo edité aquí"})
    nov_chats.guardar_nombre("chat1", "Mi nombre")
    imp.importar(*imp.leer_paquete(archivo)[:2])
    comprobar("no cambia el texto de lo que ya estaba",
              [e for e in nov_memory.get_entries() if e["id"] == c][0]["text"] == "lo edité aquí")
    comprobar("no pisa un nombre de chat que ya existía", nov_chats.nombres_guardados()["chat1"] == "Mi nombre")

    # --- Files that are not what they seem
    def falla(contenido, codigo):
        try:
            imp.leer_paquete(contenido)
        except imp.ErrorDeImportacion as e:
            return e.codigo == codigo
        return False

    comprobar("un archivo enorme se rechaza", falla(b"x" * (imp.MAX_BYTES + 1), "big"))
    comprobar("algo que no es json se rechaza", falla(b"esto no es json", "json"))
    comprobar("un json de otra cosa se rechaza", falla(json.dumps({"app": "Otra", "entries": []}), "app"))
    comprobar("una lista suelta se rechaza", falla(json.dumps([1, 2, 3]), "app"))
    comprobar("un diario sin entradas útiles se rechaza",
              falla(json.dumps({"app": "Noviembre", "entries": [{"section": "otra", "text": "x"}]}), "empty"))

    hostil = {"app": "Noviembre", "entries": [
        {"id": "ok1", "timestamp": "2026-12-01T10:00:00", "section": "reflections", "text": "x" * 50_000,
         "html": "<script>alert(1)</script>", "tags": "no es lista", "importance": 99, "reply": 5},
        {"id": "mala_fecha", "timestamp": "ayer", "section": "reflections", "text": "sin fecha buena"},
        {"id": "mala_seccion", "timestamp": "2026-12-01T10:00:00", "section": "admin", "text": "x"},
        {"id": "sin_texto", "timestamp": "2026-12-01T10:00:00", "section": "goals", "text": "   "},
        "no soy un diccionario",
    ], "chat_names": {"chat1": "y" * 500, "x": 5}}
    entradas, nombres, omitidas = imp.leer_paquete("\ufeff" + json.dumps(hostil))
    comprobar("funciona aunque el archivo traiga BOM y mezcla de basura", len(entradas) == 1 and omitidas == 4)
    e = entradas[0]
    comprobar("solo guarda los campos que conoce", "html" not in e)
    comprobar("recorta los textos enormes", len(e["text"]) == imp.MAX_TEXTO)
    comprobar("una importancia fuera de rango se descarta", "importance" not in e)
    comprobar("unas etiquetas mal formadas quedan vacías", e["tags"] == [])
    comprobar("un reply que no es texto se descarta", "reply" not in e)
    comprobar("los nombres de chat se recortan y los inválidos se descartan",
              nombres == {"chat1": "y" * imp.MAX_NOMBRE_CHAT})

    os.chdir(RAIZ)

print()
if fallos:
    print(f"FALLARON {len(fallos)}:")
    for f in fallos:
        print(" -", f)
    sys.exit(1)
print("TODO BIEN")
