"""What was saved, grouped by month, for the Write pages and the Emotions page.

No st.* in here. Each page asks for its entries by month and only decides
how to draw them. Nothing is scored or interpreted: it is a list of what
the person wrote, and of the feelings read from their words.
"""

from collections import Counter, defaultdict

from utils.nov_mapa import sentimiento_de
from utils.nov_patterns import fecha_de_entrada, sin_copias

# How much of a message the Emotions page shows
LARGO_DEL_EXTRACTO = 140


def por_mes(entradas):
    """Group entries by calendar month, newest month first and newest entry first inside it.

    Each group is {"anio", "mes", "entradas"}. Entries whose date is missing or
    broken go in a last group with anio and mes set to None, so none is lost.
    """
    grupos = defaultdict(list)
    for e in entradas:
        fecha = fecha_de_entrada(e)
        clave = (fecha.year, fecha.month) if fecha else (None, None)
        grupos[clave].append(e)

    resultado = []
    claves = sorted((c for c in grupos if c[0] is not None), reverse=True)
    if (None, None) in grupos:
        claves.append((None, None))
    for anio, mes in claves:
        ordenadas = sorted(grupos[(anio, mes)], key=lambda e: str(e.get("timestamp", "")), reverse=True)
        resultado.append({"anio": anio, "mes": mes, "entradas": ordenadas})
    return resultado


def guardado_en(entradas, seccion):
    """What the person saved in one Write section, by month. Copies kept from the chat are included."""
    return por_mes([e for e in entradas if e.get("section") == seccion])


def emociones_por_mes(entradas):
    """The feelings read from the person's words, by month, for the Emotions page.

    Each month is {"anio", "mes", "conteo", "mensajes"}: `conteo` is
    (feeling, times) with the most frequent first, and `mensajes` lists
    {"fecha", "emocion", "texto", "anotada"} for each one. `anotada` is True for
    a feeling the person picked themselves back when that page had a form.
    Copies kept from the chat are left out, since the chat message counts already.
    """
    con_sentimiento = [e for e in sin_copias(entradas) if sentimiento_de(e)]
    meses = []
    for grupo in por_mes(con_sentimiento):
        mensajes = []
        for e in grupo["entradas"]:
            texto = str(e.get("text", "")).strip()
            if len(texto) > LARGO_DEL_EXTRACTO:
                texto = texto[:LARGO_DEL_EXTRACTO].rstrip() + "…"
            mensajes.append({
                "fecha": fecha_de_entrada(e),
                "emocion": sentimiento_de(e),
                "texto": texto,
                "anotada": e.get("section") == "emotions",
            })
        conteo = Counter(m["emocion"] for m in mensajes).most_common()
        meses.append({"anio": grupo["anio"], "mes": grupo["mes"], "conteo": conteo, "mensajes": mensajes})
    return meses


def chats_por_mes(chats):
    """Group chats (from agrupar_chats) by the month they started, newest first.

    Each group is {"anio", "mes", "chats"}; a chat with no readable start date goes last.
    """
    grupos = defaultdict(list)
    for chat in chats:
        inicio = chat.get("inicio")
        clave = (inicio.year, inicio.month) if inicio else (None, None)
        grupos[clave].append(chat)

    claves = sorted((c for c in grupos if c[0] is not None), reverse=True)
    if (None, None) in grupos:
        claves.append((None, None))
    return [
        {"anio": a, "mes": m, "chats": sorted(grupos[(a, m)], key=lambda c: c["fin"], reverse=True)}
        for a, m in claves
    ]
