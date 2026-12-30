"""Checks what the Write pages, the Emotions page and History show by month,
and the soft follow-up for Goals and Moments. Run from the project root:

    python tests/probar_vistas.py

It works inside a temporary folder, so it never touches your Data/ folder.
"""
import os
import sys
import tempfile
from datetime import date

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

fallos = []


def comprobar(nombre, condicion):
    print(("ok    " if condicion else "FALLA ") + nombre)
    if not condicion:
        fallos.append(nombre)


def E(i, ts, seccion, texto, **extra):
    d = {"id": f"id{i}", "timestamp": ts, "section": seccion, "text": texto, "tags": [], "mode": "normal"}
    d.update(extra)
    return d


with tempfile.TemporaryDirectory() as tmp:
    os.chdir(tmp)
    os.environ.pop("NOVIEMBRE_DEMO", None)

    from utils import nov_memory, nov_seguimiento as seg, nov_vistas as v
    from utils.nov_chats import agrupar_chats

    # --- By month
    entradas = [
        E(1, "2026-11-03T10:00:00", "reflections", "primera"),
        E(2, "2026-12-10T10:00:00", "reflections", "segunda"),
        E(3, "2026-12-20T10:00:00", "reflections", "tercera"),
        E(4, "2026-12-21T10:00:00", "goals", "otra cosa"),
        E(5, "sin fecha", "reflections", "vieja"),
    ]
    meses = v.guardado_en(entradas, "reflections")
    comprobar("agrupa por mes, el más nuevo primero",
              [(m["anio"], m["mes"]) for m in meses] == [(2026, 12), (2026, 11), (None, None)])
    comprobar("dentro del mes, lo más nuevo primero",
              [e["text"] for e in meses[0]["entradas"]] == ["tercera", "segunda"])
    comprobar("lo que no tiene fecha no se pierde, va al final", meses[-1]["entradas"][0]["text"] == "vieja")
    comprobar("solo trae la sección pedida", all(e["section"] == "reflections" for m in meses for e in m["entradas"]))
    comprobar("sin entradas devuelve lista vacía", v.guardado_en([], "goals") == [])

    # --- Emotions read from the chat
    chats = [
        E(10, "2026-11-10T20:00:00", "chat", "me siento muy triste", detected_emotion="sadness", chat_id="a"),
        E(11, "2026-11-10T20:05:00", "chat", "otra vez triste hoy", detected_emotion="sadness", chat_id="a"),
        E(12, "2026-12-20T09:00:00", "chat", "estoy feliz " + "x" * 300, detected_emotion="joy", chat_id="b"),
        E(13, "2026-12-21T09:00:00", "chat", "hola", detected_emotion="neutral", chat_id="c"),
        E(14, "2026-12-20T09:01:00", "emotions", "estoy feliz (copia)", detected_emotion="joy", from_chat="id12"),
        E(15, "2026-10-01T09:00:00", "emotions", "lo anoté yo", detected_emotion="happy"),
    ]
    emo = v.emociones_por_mes(chats)
    comprobar("las emociones salen por mes", [(m["anio"], m["mes"]) for m in emo] == [(2026, 12), (2026, 11), (2026, 10)])
    comprobar("un mensaje neutral no cuenta", sum(len(m["mensajes"]) for m in emo) == 4)
    comprobar("la copia guardada desde el chat no cuenta doble",
              len(emo[0]["mensajes"]) == 1 and emo[0]["mensajes"][0]["emocion"] == "joy")
    comprobar("el conteo del mes es correcto", emo[1]["conteo"] == [("sadness", 2)])
    comprobar("un texto largo se recorta", len(emo[0]["mensajes"][0]["texto"]) <= v.LARGO_DEL_EXTRACTO + 1)
    comprobar("lo que el usuario anotó antes se marca como anotado",
              emo[2]["mensajes"][0]["anotada"] is True and emo[2]["mensajes"][0]["emocion"] == "joy")
    comprobar("lo leído del chat no se marca como anotado", emo[1]["mensajes"][0]["anotada"] is False)
    comprobar("sin emociones devuelve lista vacía", v.emociones_por_mes([E(1, "2026-12-01T10:00:00", "chat", "hola")]) == [])

    # --- Chats by month
    agrupados = v.chats_por_mes(agrupar_chats(chats))
    comprobar("los chats se agrupan por el mes en que empezaron",
              [(g["anio"], g["mes"], len(g["chats"])) for g in agrupados] == [(2026, 12, 2), (2026, 11, 1)])

    # --- Goals: follow-up
    hoy = date(2026, 12, 28)
    metas = [
        E(20, "2026-12-01T10:00:00", "goals", "pasó hace poco", extra="2026-12-20 | x"),
        E(21, "2026-12-01T10:00:00", "goals", "pasó hace mucho", extra="2026-11-01 | x"),
        E(22, "2026-12-01T10:00:00", "goals", "todavía no", extra="2027-02-01 | x"),
        E(23, "2026-12-01T10:00:00", "goals", "ya lograda", extra="2026-11-15 | x", estado="done"),
        E(24, "2026-12-01T10:00:00", "goals", "en pausa", extra="2026-11-16 | x", estado="paused"),
        E(25, "2026-12-01T10:00:00", "goals", "no preguntar", extra="2026-12-25 | x", seguimiento="visto"),
        E(26, "2026-12-01T10:00:00", "goals", "sin fecha legible", extra="mañana"),
        E(27, "2026-12-01T10:00:00", "goals", "hoy mismo", extra="2026-12-28 | x"),
    ]
    elegida = seg.meta_para_seguimiento(metas, hoy)
    comprobar("pregunta por la meta cuya fecha pasó más recientemente", elegida and elegida["text"] == "pasó hace poco")
    comprobar("una meta con fecha de hoy todavía no se pregunta", seg.meta_para_seguimiento([metas[7]], hoy) is None)
    comprobar("una meta con fecha futura no se pregunta", seg.meta_para_seguimiento([metas[2]], hoy) is None)
    comprobar("una meta lograda no se pregunta", seg.meta_para_seguimiento([metas[3]], hoy) is None)
    comprobar("una meta en pausa no se pregunta", seg.meta_para_seguimiento([metas[4]], hoy) is None)
    comprobar("si pidió no preguntar más, no se pregunta", seg.meta_para_seguimiento([metas[5]], hoy) is None)
    comprobar("una fecha ilegible no rompe nada", seg.meta_para_seguimiento([metas[6]], hoy) is None)
    comprobar("sin metas no hay pregunta", seg.meta_para_seguimiento([], hoy) is None)
    comprobar("sin estado guardado una meta cuenta como activa", seg.estado_de_meta({"section": "goals"}) == "active")

    # --- Goals: saving the status and the mark
    a = nov_memory.append_entry({"section": "goals", "text": "meta real", "extra": "2026-11-01 | x"})
    comprobar("marcar un estado válido funciona", seg.marcar_estado(a, "done") is True)
    comprobar("el estado queda guardado",
              [e for e in nov_memory.get_entries() if e["id"] == a][0]["estado"] == "done")
    comprobar("un estado desconocido se rechaza", seg.marcar_estado(a, "otro") is False)
    comprobar("marcar una meta que no existe devuelve False", seg.marcar_estado("nada", "done") is False)
    comprobar("dejar de preguntar guarda la marca", seg.dejar_de_preguntar(a) is True
              and [e for e in nov_memory.get_entries() if e["id"] == a][0]["seguimiento"] == "visto")
    comprobar("el texto de la meta no se tocó",
              [e for e in nov_memory.get_entries() if e["id"] == a][0]["text"] == "meta real")

    # --- Moments
    momentos = [
        E(30, "2026-12-27T10:00:00", "moments", "muy reciente"),
        E(31, "2026-11-01T10:00:00", "moments", "viejo"),
        E(32, "2026-11-02T10:00:00", "moments", "   "),
        E(33, "sin fecha", "moments", "sin fecha"),
    ]
    elegido = seg.momento_para_recordar(momentos, hoy, elegir=lambda lista: lista[0])
    comprobar("solo vuelve un momento que ya tuvo tiempo", elegido and elegido["text"] == "viejo")
    comprobar("un momento reciente no vuelve", seg.momento_para_recordar(momentos[:1], hoy) is None)
    comprobar("sin momentos no hay nada que recordar", seg.momento_para_recordar([], hoy) is None)

    os.chdir(RAIZ)

print()
if fallos:
    print(f"FALLARON {len(fallos)}:")
    for f in fallos:
        print(" -", f)
    sys.exit(1)
print("TODO BIEN")
