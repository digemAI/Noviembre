"""Checks the rules for offering to keep a chat message in Write, and that a
kept copy is never counted twice. Run from the project root:

    python tests/probar_guardar.py

It works inside a temporary folder, so it never touches your Data/ folder.
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

fallos = []


def comprobar(nombre, condicion):
    print(("ok    " if condicion else "FALLA ") + nombre)
    if not condicion:
        fallos.append(nombre)


with tempfile.TemporaryDirectory() as carpeta:
    os.chdir(carpeta)

    from utils.sqlite_store import init_db
    from utils.nov_memory import append_entry, get_entries
    from utils.nov_guardar import debe_ofrecer, guardar_desde_chat, ya_guardado
    from utils.nov_patterns import conteo_emociones, palabras_que_vuelven, sin_copias
    from utils.nov_continuidad import buscar_hilo

    init_db()
    texto = "quiero ahorrar dinero para el viaje"

    # --- when to offer
    ofrecer = lambda **kw: debe_ofrecer(**{**dict(
        emocion="goal", texto=texto, turno=3, ultimo_turno_oferta=None,
        hay_puente=False, entries=[], fuente_id="x"), **kw})
    comprobar("ofrece la sección que encaja (goal -> goals)", ofrecer() == "goals")
    comprobar("joy, sadness y anger van a emotions", all(ofrecer(emocion=e) == "emotions" for e in ("joy", "sadness", "anger")))
    comprobar("neutral no ofrece nada", ofrecer(emocion="neutral") is None)
    comprobar("no ofrece con el puente de aislamiento", ofrecer(hay_puente=True) is None)
    comprobar("no ofrece en el primer mensaje", ofrecer(turno=1) is None)
    comprobar("no ofrece un mensaje muy corto", ofrecer(texto="estoy feliz") is None)
    comprobar("no ofrece dos veces seguidas", ofrecer(turno=4, ultimo_turno_oferta=3) is None)
    comprobar("vuelve a ofrecer pasado el espacio", ofrecer(turno=7, ultimo_turno_oferta=3) == "goals")

    # --- keeping a message
    fuente_id = append_entry({"section": "chat", "text": texto, "detected_emotion": "goal", "chat_id": "c1", "tags": []})
    fuente = next(e for e in get_entries() if e["id"] == fuente_id)
    comprobar("append_entry devuelve el id", bool(fuente_id))

    nuevo_id = guardar_desde_chat(fuente, "goals")
    copia = next(e for e in get_entries() if e["id"] == nuevo_id)
    comprobar("la copia queda en la sección elegida", copia["section"] == "goals")
    comprobar("la copia apunta al mensaje original", copia["from_chat"] == fuente_id)
    comprobar("la copia conserva el texto", copia["text"] == texto)
    comprobar("ya_guardado lo detecta", ya_guardado(get_entries(), fuente_id, "goals"))
    comprobar("no se ofrece de nuevo lo ya guardado", ofrecer(entries=get_entries(), fuente_id=fuente_id) is None)
    comprobar("ya_guardado sin id no confunde entradas viejas", not ya_guardado(get_entries(), None, "goals"))

    # --- never counted twice
    for _ in range(2):
        append_entry({"section": "chat", "text": "mi viaje a la playa", "detected_emotion": "joy", "tags": []})
    sola = palabras_que_vuelven(get_entries(), minimo=1)
    con_copia = [e for e in get_entries()]
    guardar_desde_chat(next(e for e in get_entries() if e["text"] == "mi viaje a la playa"), "emotions")
    despues = get_entries()
    comprobar("las copias se dejan fuera de los conteos", len(sin_copias(despues)) == len(despues) - 2)
    comprobar("las emociones no cuentan doble", conteo_emociones(despues) == conteo_emociones(con_copia))
    comprobar("las palabras no cuentan doble", palabras_que_vuelven(despues, minimo=1) == sola)

    # --- the thread never quotes a copy
    from datetime import date
    from utils.nov_memory import save_memory, load_memory
    datos = load_memory()
    for e in datos["entries"]:
        e["timestamp"] = "2026-01-01T10:00:00"
    save_memory(datos)
    hilo = buscar_hilo("otra vez pienso en el viaje", get_entries(), hoy=date(2026, 1, 5))
    comprobar("el hilo no cita una copia", hilo is None or hilo["clave"] not in {e["id"] for e in get_entries() if e.get("from_chat")})

print()
print("TODO BIEN" if not fallos else f"{len(fallos)} FALLA(S)")
sys.exit(1 if fallos else 0)
