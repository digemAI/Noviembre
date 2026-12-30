"""The data behind the emotional map on the Know yourself page.

No st.* in here. Everything is a count or a grouping of what the person
wrote and chose, never a score and never a judgment of how they are doing.

The map only holds feelings. Reflection, goal and moment are kinds of
message, not feelings, so they stay out. A feeling is "chosen" when the
person picked it on the Emotions page and "read" when the detector found it
in the words of a chat message: the detector is often wrong, so the page
shows the two differently.
"""

from collections import Counter, defaultdict
from datetime import timedelta

from utils.nov_patterns import (
    emocion_de_entrada,
    fecha_de_entrada,
    palabras_que_vuelven,
    sin_copias,
)

# Name shown to the person and a soft color for each feeling. The name always
# travels with the color, so nothing is told by color alone.
SENTIMIENTOS = {
    "joy": ("Happy", "#f2cf4a"),
    "sadness": ("Sad", "#3f6fa8"),
    "anger": ("Angry", "#b04a4a"),
    "anxious": ("Anxious", "#d08a3c"),
    "at peace": ("At peace", "#5fa8a0"),
    "confused": ("Confused", "#8f7bb8"),
    "motivated": ("Motivated", "#5aa66a"),
    "tired": ("Tired", "#7a8798"),
}

CHOSEN = "chosen"
READ = "read"


def _sentimiento(entry):
    """Return the entry's feeling, or None when it holds none (or only a message type)."""
    emocion = emocion_de_entrada(entry)
    return emocion if emocion in SENTIMIENTOS else None


# The same function under a public name, for pages that list what was read
sentimiento_de = _sentimiento


def _origen(entry):
    """A feeling picked on the Emotions page is chosen; any other is read from words."""
    return CHOSEN if entry.get("section") == "emotions" else READ


def puntos_por_semana(entries, semanas=10, maximo_por_semana=30):
    """Return one dot per feeling for the latest weeks that have any, newest week first.

    Each week is {"lunes", "puntos", "extra"}; each dot is
    {"emocion", "origen", "fecha"}, in the order they were written. Weeks
    with nothing are skipped instead of shown empty, so silence is not read
    as a statement.
    """
    por_semana = defaultdict(list)
    for e in sin_copias(entries):
        fecha = fecha_de_entrada(e)
        emocion = _sentimiento(e)
        if not fecha or not emocion:
            continue
        lunes = fecha - timedelta(days=fecha.weekday())
        por_semana[lunes].append((str(e.get("timestamp", "")), emocion, _origen(e), fecha))

    resultado = []
    for lunes in sorted(por_semana, reverse=True)[:semanas]:
        puntos = [
            {"emocion": emocion, "origen": origen, "fecha": fecha}
            for _, emocion, origen, fecha in sorted(por_semana[lunes], key=lambda x: x[0])
        ]
        resultado.append(
            {
                "lunes": lunes,
                "puntos": puntos[:maximo_por_semana],
                "extra": max(0, len(puntos) - maximo_por_semana),
            }
        )
    return resultado


def conteo_por_origen(entries):
    """Count each feeling, split into chosen and read, most frequent first."""
    cuentas = defaultdict(lambda: {CHOSEN: 0, READ: 0})
    for e in sin_copias(entries):
        emocion = _sentimiento(e)
        if emocion:
            cuentas[emocion][_origen(e)] += 1

    filas = [
        {"emocion": emocion, "elegidas": c[CHOSEN], "leidas": c[READ], "total": c[CHOSEN] + c[READ]}
        for emocion, c in cuentas.items()
    ]
    return sorted(filas, key=lambda f: (-f["total"], f["emocion"]))


def temas_por_etapa(entries, minimo=2, limite=5, meses=4):
    """Return the words that come back inside each month, newest month first.

    A stage is just a calendar month. The words are only counted, with no
    reading into them, and months without any are left out.
    """
    por_mes = defaultdict(list)
    for e in entries:
        fecha = fecha_de_entrada(e)
        if fecha:
            por_mes[(fecha.year, fecha.month)].append(e)

    etapas = []
    for anio, mes in sorted(por_mes, reverse=True):
        palabras = palabras_que_vuelven(por_mes[(anio, mes)], minimo=minimo, limite=limite)
        if palabras:
            etapas.append({"anio": anio, "mes": mes, "palabras": [p[0] for p in palabras]})
    return etapas[:meses]


def alrededor_de(entries, seccion, dias=3, limite=5):
    """For the latest goals or moments, list the feelings written close in time.

    This is only nearness in the calendar: it says nothing about one thing
    causing the other. Each result is {"texto", "fecha", "sentimientos"}, with
    the feelings as (feeling, times, times chosen), most frequent first.
    """
    objetivos = [
        e for e in entries
        if e.get("section") == seccion and fecha_de_entrada(e)
    ]
    objetivos.sort(key=lambda e: str(e.get("timestamp", "")), reverse=True)

    sentidos = [
        (e.get("id"), fecha_de_entrada(e), _sentimiento(e), _origen(e))
        for e in sin_copias(entries)
        if _sentimiento(e) and fecha_de_entrada(e)
    ]

    resultado = []
    for objetivo in objetivos[:limite]:
        fecha = fecha_de_entrada(objetivo)
        cerca = Counter()
        elegidos = Counter()
        for entry_id, otra_fecha, emocion, origen in sentidos:
            if entry_id is not None and entry_id == objetivo.get("id"):
                continue
            if abs((otra_fecha - fecha).days) <= dias:
                cerca[emocion] += 1
                if origen == CHOSEN:
                    elegidos[emocion] += 1
        resultado.append(
            {
                "texto": str(objetivo.get("text", "")).strip(),
                "fecha": fecha,
                "sentimientos": [(emo, n, elegidos[emo]) for emo, n in cerca.most_common()],
            }
        )
    return resultado
