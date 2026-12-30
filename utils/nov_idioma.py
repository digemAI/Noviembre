"""Every word the person reads goes through here, so the app can speak three languages.

No Streamlit here. The texts live in nov_textos.py, one dictionary per language, with
the same keys in each. The language is the one saved in Settings (nov_ajustes.py).

  t("key")             the text in the current language ({name} style holes are filled
                       with the keyword arguments; a list of texts comes back as a list)
  fecha_corta(d)       "Dec 05" in US English, "5 Dec" in UK English, "5 dic" in Spanish
  mes_y_anio(y, m)     "December 2026" / "diciembre de 2026"

What is SAVED never depends on the language: stored values stay as they are
("joy", "emotions", "chat"), and only what is shown is translated.
"""
from datetime import date

from utils.nov_ajustes import IDIOMAS, IDIOMA_PREDETERMINADO, idioma_elegido
from utils.nov_textos import TEXTOS

MESES_CORTOS = {
    "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
    "es": ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"],
}
MESES_LARGOS = {
    "en": ["January", "February", "March", "April", "May", "June", "July", "August",
           "September", "October", "November", "December"],
    "es": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
           "septiembre", "octubre", "noviembre", "diciembre"],
}

# How each language is told to the model that writes the replies
IDIOMA_DE_RESPUESTA = {
    "en-US": "American English",
    "en-GB": "British English",
    "es-MX": "Mexican Spanish (use the informal 'tú', never 'usted')",
}


def idioma():
    """The code of the language in use: 'en-US', 'en-GB' or 'es-MX'."""
    return idioma_elegido()


def _base(codigo=None):
    """'en' or 'es', for the month names."""
    return (codigo or idioma())[:2]


def _buscar(clave, codigo):
    """The text for a key: the language's own, else US English, else None."""
    propio = TEXTOS.get(codigo, {})
    if clave in propio:
        return propio[clave]
    return TEXTOS[IDIOMA_PREDETERMINADO].get(clave)


def t(clave, **huecos):
    """The text for `clave` in the current language.

    A key nobody wrote comes back as the key itself, so a gap shows up as odd text on
    screen instead of crashing the page; tests/probar_idioma.py checks there are none.
    """
    valor = _buscar(clave, idioma())
    if valor is None:
        return clave
    if isinstance(valor, list):
        return [v.format(**huecos) for v in valor] if huecos else list(valor)
    return valor.format(**huecos) if huecos else valor


def fecha_corta(dia, codigo=None):
    """A short date for a date or datetime, in the language's own order."""
    codigo = codigo or idioma()
    mes = MESES_CORTOS[_base(codigo)][dia.month - 1]
    if codigo == "en-US":
        return f"{mes} {dia.day:02d}"
    return f"{dia.day} {mes}"


def mes_y_anio(anio, mes, codigo=None):
    """'December 2026' or 'diciembre de 2026'."""
    codigo = codigo or idioma()
    nombre = MESES_LARGOS[_base(codigo)][mes - 1]
    return f"{nombre} de {anio}" if _base(codigo) == "es" else f"{nombre} {anio}"


def nombre_sentimiento(clave):
    """The feeling's name in the current language ('joy' -> 'Happy' / 'Feliz')."""
    texto = _buscar("feel." + clave, idioma())
    return texto if texto is not None else clave


def etiqueta_seccion(clave):
    """A Write section's name in the current language ('goals' -> 'Goals' / 'Metas')."""
    texto = _buscar("sec." + clave, idioma())
    return texto if texto is not None else str(clave).capitalize()


def claves_faltantes():
    """Keys that US English has and another language lacks (for the test)."""
    base = set(TEXTOS[IDIOMA_PREDETERMINADO])
    return {
        codigo: sorted(base - set(TEXTOS[codigo]))
        for codigo in IDIOMAS
        if codigo != IDIOMA_PREDETERMINADO and codigo != "en-GB"
        and base - set(TEXTOS[codigo])
    }
