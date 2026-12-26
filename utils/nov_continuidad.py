"""Point back to something the person wrote on an earlier day.

The link is only ever a word that was really written, never a claim that two
entries "mean the same". Noviembre says what it noticed ("you also mentioned
this word on that day") and asks, leaving the person to say whether it
connects. No model is involved, and nothing here leaves the machine.
"""
import random
from collections import Counter
from datetime import date

from utils.nov_detection import detectar_emocion
from utils.nov_patterns import fecha_de_entrada, palabras_clave

# How many days back an entry has to be to be pointed back to. 1 means any
# earlier day; a bigger number makes Noviembre bring up only older things.
MIN_DIAS_ATRAS = 1

# A word has to have come up in at least this many earlier entries before it
# counts as something that matters to the person
MINIMO_ENTRADAS_PREVIAS = 2

# Longest quote of the person's own words
MAX_PALABRAS_CITA = 12

# Words so general that almost any message has them. Linking two entries
# through "vida" joins moments that have nothing to do with each other, so
# they never make a thread. Specific words ("trabajo", "viaje") still do.
PALABRAS_GENERALES = {
    "vida", "vidas", "tiempo", "gente", "momento", "momentos", "persona", "personas",
    "mundo", "forma", "manera", "parte", "lugar", "cosa", "rato", "ratos",
    "semana", "semanas", "ahora", "hoy", "mañana", "manana", "ayer",
    # Greetings and courtesies say nothing about what a message is about
    "hola", "gracias", "buenas", "buenos", "buena", "bueno", "saludos", "adios",
}

# An earlier entry this short ("hola") is not worth quoting back, and it is
# not enough to build a thread on
MINIMO_PALABRAS_PREVIA = 4

FRASES_HILO = [
    "On {fecha} you also mentioned \u201c{palabra}\u201d: \u201c{cita}\u201d{punto} Is this tied to that, or is it something new?",
    "\u201c{palabra}\u201d has come up before. On {fecha} you wrote: \u201c{cita}\u201d{punto} Does it feel connected?",
    "You brought up \u201c{palabra}\u201d back on {fecha}, too: \u201c{cita}\u201d{punto} Is that still with you?",
]


def clave_de_entrada(entrada):
    """Identify an entry; the oldest ones have no id, so fall back to their timestamp."""
    return entrada.get("id") or entrada.get("timestamp")


def _recortar(texto):
    """Keep the first words of an entry, so the quote stays short.

    Closing dots and commas are dropped, since the reply adds its own
    full stop, but a question mark stays, and so does an ellipsis, so a cut
    quote still reads as cut.
    """
    palabras = texto.split()
    if len(palabras) > MAX_PALABRAS_CITA:
        return " ".join(palabras[:MAX_PALABRAS_CITA]).rstrip(".,;:") + "\u2026"
    return " ".join(palabras).rstrip(".,;:")


def buscar_hilo(texto, entries, hoy=None, excluir=()):
    """Find an earlier entry that shares a word the person keeps coming back to.

    Only entries at least MIN_DIAS_ATRAS days old count, so Noviembre never
    quotes back what was said minutes ago. The shared word must already have appeared in
    at least MINIMO_ENTRADAS_PREVIAS earlier entries, and must not be a word
    the emotion detector reacts to on its own ("triste"): those say how the
    person felt, not what it was about. `excluir` holds keys of entries
    already pointed back to.

    Return {"palabra", "fecha", "cita", "clave"}, or None.
    """
    hoy = hoy or date.today()

    nuevas = {}
    for raiz, palabra in palabras_clave(texto):
        nuevas.setdefault(raiz, palabra)
    if not nuevas:
        return None

    previas = []
    for orden, e in enumerate(entries):
        fecha = fecha_de_entrada(e)
        previo = e.get("text")
        if not fecha or (hoy - fecha).days < MIN_DIAS_ATRAS or not isinstance(previo, str):
            continue
        # A copy kept from the chat repeats words that are already counted
        if e.get("from_chat"):
            continue
        if len(previo.split()) < MINIMO_PALABRAS_PREVIA:
            continue
        raices = {raiz for raiz, _ in palabras_clave(previo)}
        previas.append((fecha, orden, e, raices))

    conteo = Counter()
    for _, _, _, raices in previas:
        for raiz in raices & nuevas.keys():
            conteo[raiz] += 1

    candidatas = [
        raiz for raiz, n in conteo.items()
        if n >= MINIMO_ENTRADAS_PREVIAS
        and raiz not in PALABRAS_GENERALES
        and detectar_emocion(nuevas[raiz]) == "neutral"
    ]
    if not candidatas:
        return None

    # The word that has come back the most; longer words break ties
    raiz = max(candidatas, key=lambda r: (conteo[r], len(r)))

    coinciden = [
        (fecha, orden, e) for fecha, orden, e, raices in previas
        if raiz in raices and clave_de_entrada(e) not in excluir
    ]
    if not coinciden:
        return None

    fecha, _, entrada = max(coinciden, key=lambda x: (x[0], x[1]))
    return {
        "palabra": nuevas[raiz],
        "fecha": fecha,
        "cita": _recortar(entrada["text"]),
        "clave": clave_de_entrada(entrada),
    }


def frase_hilo(hilo):
    """Turn a thread into one line for the reply: an observation and an open question."""
    cita = hilo["cita"]
    return random.choice(FRASES_HILO).format(
        fecha=f"{hilo['fecha']:%b %d}",
        palabra=hilo["palabra"],
        cita=cita,
        punto="" if cita[-1] in "?!\u2026" else ".",
    )