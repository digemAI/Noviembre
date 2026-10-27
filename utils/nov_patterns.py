from collections import Counter
from datetime import date, datetime, timedelta

# Days of look-back and distinct days needed before isolation counts as a pattern
VENTANA_DIAS = 14
MINIMO_DIAS_AISLAMIENTO = 3

# The Emotions page and the chat name some feelings differently, so we
# fold them together before counting
_NORMALIZAR = {
    "happy": "joy",
    "sad": "sadness",
}


def _fecha(entry):
    """Return the entry's date, or None if its timestamp is missing or broken."""
    ts = entry.get("timestamp")
    if not isinstance(ts, str):
        return None
    try:
        return datetime.fromisoformat(ts).date()
    except ValueError:
        return None


def _emocion(entry):
    """Return the entry's normalized emotion, or None if it has no real one."""
    emocion = entry.get("detected_emotion") or entry.get("mood")
    if not isinstance(emocion, str):
        return None

    emocion = emocion.strip().lower()
    if emocion in ("", "neutral"):
        return None

    return _NORMALIZAR.get(emocion, emocion)


def conteo_emociones(entries):
    """Count how many times each emotion shows up across all entries."""
    conteo = Counter()
    for e in entries:
        emocion = _emocion(e)
        if emocion:
            conteo[emocion] += 1
    return conteo


def emocion_por_semana(entries):
    """Return the most frequent emotion per week, newest week first."""
    semanas = {}
    for e in entries:
        fecha = _fecha(e)
        emocion = _emocion(e)
        if not fecha or not emocion:
            continue

        # Anchor each entry to the Monday of its week
        lunes = fecha - timedelta(days=fecha.weekday())
        semanas.setdefault(lunes, Counter())[emocion] += 1

    resultado = []
    for lunes in sorted(semanas, reverse=True):
        emocion, veces = semanas[lunes].most_common(1)[0]
        resultado.append((lunes, emocion, veces))
    return resultado


def temas_repetidos(entries, minimo=2):
    """Return tags that come back at least `minimo` times, with the sections they appear in."""
    veces = Counter()
    secciones = {}

    for e in entries:
        tags = e.get("tags")
        if not isinstance(tags, list):
            continue

        for tag in tags:
            if not isinstance(tag, str) or not tag.strip():
                continue
            tag = tag.strip().lower()
            veces[tag] += 1
            secciones.setdefault(tag, set()).add(e.get("section", "entry"))

    return [
        (tag, n, sorted(secciones[tag]))
        for tag, n in veces.most_common()
        if n >= minimo
    ]


def dias_con_aislamiento(entries, hoy=None, ventana_dias=VENTANA_DIAS):
    """Return the distinct recent days on which an isolation signal was saved."""
    hoy = hoy or date.today()
    desde = hoy - timedelta(days=ventana_dias)

    dias = set()
    for e in entries:
        if not e.get("isolation_signal"):
            continue
        fecha = _fecha(e)
        if fecha and desde <= fecha <= hoy:
            dias.add(fecha)
    return dias


def hay_patron_aislamiento(entries, hoy=None, contar_hoy=True):
    """Check whether isolation keeps coming up across several different days.

    Set contar_hoy when the message being answered carries the signal but
    hasn't been saved yet.
    """
    hoy = hoy or date.today()
    dias = dias_con_aislamiento(entries, hoy)
    if contar_hoy:
        dias.add(hoy)
    return len(dias) >= MINIMO_DIAS_AISLAMIENTO
