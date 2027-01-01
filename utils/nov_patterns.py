import re
import unicodedata
from collections import Counter
from datetime import date, datetime, timedelta

from utils.nov_detection import detectar_crisis

# Days of look-back and distinct days needed before isolation counts as a pattern
VENTANA_DIAS = 14
MINIMO_DIAS_AISLAMIENTO = 3

# The Emotions page and the chat name some feelings differently, so we
# fold them together before counting
_NORMALIZAR = {
    "happy": "joy",
    "sad": "sadness",
}


# Words that carry no theme on their own, in Spanish and English. Written
# without accents because words are normalized before they are compared.
_PALABRAS_VACIAS = set("""
algo alguien algun alguna algunas alguno algunos ahora aqui asi aun aunque ayer
bien cada casi como con contra cosa cosas cuando cual cuales dar dia dias
despues donde dijo dos entonces entre era eran esa ese eso esas esos esta estaba
estan estas este esto estos estoy estuvo forma fue fui haber hace hacer hago
hasta hay hecho hizo hoy lugar mas mejor menos mientras mismo misma modo mucha
mucho muchas muchos muy nada nadie nunca otra otras otro otros para pero poco
poder podria porque pues quedo quiero quien quienes siempre siento sido sino
sobre solo tambien tampoco tanto tener tengo tenia tiene tipo todas todo todos
vamos vemos veces veo vez voy hola buenas buenos gracias saludos
about after again also always because been before being between both could did
does doing done dont down each even ever feel felt from have having just like
more most much need never only other over really should some still such than
that their them then there these they thing things think this those today
very want were what when where which while with would yesterday your hello thanks thank
""".split())

# A word has to show up in at least this many different entries to count as one that comes back
MINIMO_ENTRADAS_PALABRA = 3


def _normalizar(texto):
    """Lowercase and strip accents, so "Trabajo" and "trabájo" count as one word."""
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def _raiz(palabra):
    """Fold plurals together ("gastos" and "gasto") with a light plural strip."""
    if len(palabra) > 5 and palabra.endswith("es"):
        return palabra[:-2]
    if len(palabra) > 4 and palabra.endswith("s"):
        return palabra[:-1]
    return palabra


def fecha_de_entrada(entry):
    """Return the entry's date, or None if its timestamp is missing or broken."""
    ts = entry.get("timestamp")
    if not isinstance(ts, str):
        return None
    try:
        return datetime.fromisoformat(ts).date()
    except ValueError:
        return None


def sin_copias(entries):
    """Leave out entries that were kept from the chat into a Write section.

    The chat message they came from is already counted, so counting the copy
    too would make every kept message weigh double.
    """
    return [e for e in entries if not e.get("from_chat")]


def _emocion(entry):
    """Return the entry's normalized emotion, or None if it has no real one."""
    emocion = entry.get("detected_emotion") or entry.get("mood")
    if not isinstance(emocion, str):
        return None

    emocion = emocion.strip().lower()
    if emocion in ("", "neutral"):
        return None

    return _NORMALIZAR.get(emocion, emocion)


# The same function under a public name, for modules that build on the counts
emocion_de_entrada = _emocion


def conteo_emociones(entries):
    """Count how many times each emotion shows up across all entries."""
    conteo = Counter()
    for e in sin_copias(entries):
        emocion = _emocion(e)
        if emocion:
            conteo[emocion] += 1
    return conteo


def emocion_por_semana(entries):
    """Return the most frequent emotion per week, newest week first."""
    semanas = {}
    for e in sin_copias(entries):
        fecha = fecha_de_entrada(e)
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

    for e in sin_copias(entries):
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


def palabras_clave(texto):
    """Return (root, word as written) for each word of a text that can carry a theme.

    Short words, empty words and numbers are left out, and plurals fold into
    one root, so "gastos" and "gasto" share a root.
    """
    # A crisis message never becomes a theme to count or to point back to
    if detectar_crisis(texto):
        return []

    resultado = []
    for palabra in re.findall(r"[^\W\d_]+", texto.lower()):
        plana = _normalizar(palabra)
        if len(plana) < 4 or plana in _PALABRAS_VACIAS:
            continue
        resultado.append((_raiz(plana), palabra))
    return resultado


def palabras_que_vuelven(entries, minimo=MINIMO_ENTRADAS_PALABRA, limite=8):
    """Return the words that come back across several different entries.

    This is only counting what the person wrote: no labels and no
    interpretation. A word counts once per entry, however many times that
    entry repeats it. Each result is (word as it was written, entries, sections).
    """
    entradas_por_raiz = Counter()
    secciones = {}
    escritas = {}

    for e in sin_copias(entries):
        texto = e.get("text")
        if not isinstance(texto, str):
            continue

        vistas = set()
        for raiz, palabra in palabras_clave(texto):
            escritas.setdefault(raiz, Counter())[palabra] += 1
            if raiz in vistas:
                continue
            vistas.add(raiz)
            entradas_por_raiz[raiz] += 1
            secciones.setdefault(raiz, set()).add(e.get("section", "entry"))

    return [
        (escritas[raiz].most_common(1)[0][0], n, sorted(secciones[raiz]))
        for raiz, n in entradas_por_raiz.most_common()
        if n >= minimo
    ][:limite]


def dias_con_aislamiento(entries, hoy=None, ventana_dias=VENTANA_DIAS):
    """Return the distinct recent days on which an isolation signal was saved."""
    hoy = hoy or date.today()
    desde = hoy - timedelta(days=ventana_dias)

    dias = set()
    for e in sin_copias(entries):
        if not e.get("isolation_signal"):
            continue
        fecha = fecha_de_entrada(e)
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
