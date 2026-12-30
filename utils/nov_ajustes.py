"""Choices the person makes in Settings and that must survive a restart.

No Streamlit here. Two choices live here today: whether Noviembre may send
messages to a language model API (it starts OFF, because turning it on means the
person's words leave their machine) and the language of the whole app.
"""
import json
import os

from utils.nov_rutas import asegurar_carpeta, ruta_datos


def _archivo():
    """The settings file (this visitor's own, in demo mode)."""
    return ruta_datos("noviembre_ajustes.json")


_cache = {}


def _leer():
    """The saved settings, or an empty dict if there is no file or it is broken.

    The text of every screen asks for the language, so the file is only read again
    when it changed (same path, same modification time and size).
    """
    ruta = os.path.abspath(_archivo())
    try:
        info = os.stat(ruta)
        sello = (ruta, info.st_mtime_ns, info.st_size)
    except OSError:
        return {}
    if _cache.get("sello") == sello:
        return dict(_cache["datos"])
    try:
        with open(ruta, "r", encoding="utf-8") as f:
            datos = json.load(f)
    except (OSError, ValueError):
        return {}
    datos = datos if isinstance(datos, dict) else {}
    _cache["sello"], _cache["datos"] = sello, datos
    return dict(datos)


def _guardar(datos):
    """Write the settings through a temporary file, like the memory does."""
    asegurar_carpeta()
    archivo = _archivo()
    temporal = archivo + ".tmp"
    with open(temporal, "w", encoding="utf-8") as f:
        json.dump(datos, f, indent=2, ensure_ascii=False)
    os.replace(temporal, archivo)


def api_aceptada():
    """True only if the person turned the API on themselves.

    It is saved per person: in demo mode each visitor has their own settings file,
    so one visitor's yes never reaches another, and a new visit starts with it off.
    """
    return _leer().get("api_aceptada") is True


def guardar_api_aceptada(valor):
    """Remember the person's choice about the API."""
    datos = _leer()
    datos["api_aceptada"] = bool(valor)
    _guardar(datos)


# The languages the app speaks. The first is the default; the code is what is saved.
IDIOMAS = {
    "en-US": "English (US)",
    "en-GB": "English (UK)",
    "es-MX": "Español (LatAm)",
}
IDIOMA_PREDETERMINADO = "en-US"


def idioma_elegido():
    """The language the person picked, or the default if none (or an unknown one) is saved."""
    guardado = _leer().get("idioma")
    return guardado if guardado in IDIOMAS else IDIOMA_PREDETERMINADO


def guardar_idioma(codigo):
    """Remember the language; anything that is not a known code is ignored."""
    if codigo not in IDIOMAS:
        return
    datos = _leer()
    datos["idioma"] = codigo
    _guardar(datos)
