"""Checks the trash for deleted chats. Run from the project root:

    python tests/probar_papelera.py

It works inside a temporary folder, so it never touches your Data/ folder.
"""
import glob
import os
import sys
import tempfile
from datetime import datetime, timedelta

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

    from utils import nov_chats, nov_memory, nov_papelera as pap, sqlite_store
    from utils.nov_patterns import sin_copias

    sqlite_store.init_db()

    def mensaje(chat_id, texto, respuesta):
        sqlite_store.insertar("chat", texto, respuesta)
        return nov_memory.append_entry({
            "section": "chat", "text": texto, "reply": respuesta,
            "detected_emotion": "sadness", "chat_id": chat_id, "tags": [], "mode": "normal",
        })

    def texto_de_todo():
        partes = [open(r, encoding="utf-8").read() for r in glob.glob("Data/noviembre_memory*.json")]
        partes.append(str(sqlite_store.leer_todo()))
        return " ".join(partes)

    a1 = mensaje("chatA", "secreto de A uno", "respuesta A uno")
    a2 = mensaje("chatA", "secreto de A dos", "respuesta A dos")
    mensaje("chatB", "mensaje de B", "respuesta B")
    copia = nov_memory.append_entry({"section": "goals", "text": "secreto de A dos", "from_chat": a2, "chat_id": "chatA"})
    nov_chats.guardar_nombre("chatA", "Mi chat A")
    nov_chats.fijar_chat("chatA")

    # --- To the trash
    comprobar("la papelera empieza vacía", pap.chats_en_papelera() == [])
    comprobar("mover devuelve cuántos mensajes", pap.mover_a_papelera("chatA") == 2)
    comprobar("un chat que no existe no se mueve", pap.mover_a_papelera("no-existe") == 0)

    memoria = open("Data/noviembre_memory.json", encoding="utf-8").read()
    comprobar("el chat ya no está en la memoria", "secreto de A uno" not in memoria)
    comprobar("ni en los respaldos ni en SQLite", "secreto de A uno" not in texto_de_todo().replace(
        open("Data/noviembre_papelera.json", encoding="utf-8").read(), ""))
    comprobar("no aparece en la lista de chats",
              [c["id"] for c in nov_chats.agrupar_chats(nov_memory.get_entries())] == ["chatB"])
    comprobar("el chat B no se tocó", "mensaje de B" in memoria)
    comprobar("lo guardado en Metas se queda",
              any(e.get("id") == copia for e in nov_memory.get_entries()))
    comprobar("el nombre y el fijado salen de la lista activa",
              "chatA" not in nov_chats.nombres_guardados() and "chatA" not in nov_chats.chats_fijados())

    lista = pap.chats_en_papelera()
    comprobar("la papelera lo muestra con su nombre", len(lista) == 1 and lista[0]["nombre"] == "Mi chat A")
    comprobar("con 2 mensajes y 30 días por delante", lista[0]["mensajes"] == 2 and lista[0]["dias_restantes"] == 30)

    # --- Restore
    comprobar("recuperar devuelve los mensajes", pap.restaurar_chat("chatA") == 2)
    comprobar("la papelera queda vacía", pap.chats_en_papelera() == [])
    ahora = nov_memory.get_entries()
    comprobar("los mensajes vuelven con su mismo id", {a1, a2} <= {e.get("id") for e in ahora})
    comprobar("vuelven el nombre y el fijado",
              nov_chats.nombres_guardados().get("chatA") == "Mi chat A" and "chatA" in nov_chats.chats_fijados())
    comprobar("vuelve a estar en SQLite", "secreto de A uno" in str(sqlite_store.leer_todo()))
    enlazada = [e for e in ahora if e.get("id") == copia][0]
    comprobar("la copia vuelve a apuntar a su chat", enlazada.get("from_chat") == a2)
    comprobar("y los patrones no la cuentan doble", copia not in [e.get("id") for e in sin_copias(ahora)])
    comprobar("recuperar algo que no está no rompe nada", pap.restaurar_chat("chatA") == 0)

    # --- Delete for good from the trash
    pap.mover_a_papelera("chatA")
    comprobar("borrar de la papelera lo quita", pap.borrar_de_la_papelera("chatA") is True)
    comprobar("y ya no hay nada que recuperar", pap.restaurar_chat("chatA") == 0)
    comprobar("el texto ya no está en ningún archivo", "secreto de A uno" not in texto_de_todo())
    comprobar("borrar algo que no está devuelve False", pap.borrar_de_la_papelera("chatA") is False)

    # --- 30 days
    mensaje("chatC", "mensaje de C", "respuesta C")
    pap.mover_a_papelera("chatC")
    antes = datetime.now() + timedelta(days=29)
    comprobar("a los 29 días sigue ahí", pap.vaciar_vencidos(ahora=antes) == 0 and len(pap.chats_en_papelera()) == 1)
    comprobar("a los 29 días quedan 1 o 2 días",
              pap.chats_en_papelera(ahora=antes)[0]["dias_restantes"] in (1, 2))
    despues = datetime.now() + timedelta(days=30, minutes=1)
    comprobar("a los 30 días se borra solo", pap.vaciar_vencidos(ahora=despues) == 1)
    comprobar("y la papelera queda vacía", pap.chats_en_papelera() == [])
    comprobar("el texto ya no existe en ningún archivo", "mensaje de C" not in texto_de_todo())

    os.chdir(RAIZ)

print()
if fallos:
    print(f"FALLARON {len(fallos)}:")
    for f in fallos:
        print(" -", f)
    sys.exit(1)
print("TODO BIEN")
