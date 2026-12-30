"""Keeps count of what the API has cost this month, and says when to stop.

No Streamlit here. The count is Noviembre's own, in a small file, and it stops
the app a little before the limit set in the Claude Console. It is a second
lock, not a replacement for that limit.
"""
import json
import os
from datetime import datetime

from utils.nov_rutas import asegurar_carpeta, modo_demo, ruta_datos

BASE_PATH = "Data"
ARCHIVO = os.path.join(BASE_PATH, "noviembre_gasto.json")

# Sonnet prices in USD per token: $2 per million in, $10 per million out
PRECIO_ENTRADA = 2.0 / 1_000_000
PRECIO_SALIDA = 10.0 / 1_000_000


def _tope_por_defecto():
    """The monthly stop, in USD. Below the Console limit of 5, so the app stops first."""
    try:
        return float(os.environ.get("NOVIEMBRE_TOPE_USD", "4"))
    except ValueError:
        return 4.0


def tope_por_sesion():
    """What one demo visit may spend on Claude, in USD (about 50 replies at ~US$0.0036 each)."""
    try:
        return float(os.environ.get("NOVIEMBRE_TOPE_SESION_USD", "0.18"))
    except ValueError:
        return 0.18


def _archivo_sesion():
    """This visit's own counter, next to the rest of this visitor's files."""
    return ruta_datos("noviembre_gasto_sesion.json")


def _leer_sesion():
    try:
        with open(_archivo_sesion(), "r", encoding="utf-8") as f:
            datos = json.load(f)
    except (OSError, ValueError):
        return {}
    return datos if isinstance(datos, dict) else {}


def _mes(ahora=None):
    return (ahora or datetime.now()).strftime("%Y-%m")


def _leer():
    try:
        with open(ARCHIVO, "r", encoding="utf-8") as f:
            datos = json.load(f)
    except (OSError, ValueError):
        return {}
    return datos if isinstance(datos, dict) else {}


def costo(tokens_entrada, tokens_salida):
    """What a call costs in USD."""
    return tokens_entrada * PRECIO_ENTRADA + tokens_salida * PRECIO_SALIDA


def registrar(tokens_entrada, tokens_salida, ahora=None):
    """Add one call to this month's total."""
    datos = _leer()
    mes = _mes(ahora)
    actual = datos.get(mes, {"entrada": 0, "salida": 0, "llamadas": 0})
    actual["entrada"] += int(tokens_entrada)
    actual["salida"] += int(tokens_salida)
    actual["llamadas"] += 1
    # Only the current month is kept, older ones are not needed
    os.makedirs(BASE_PATH, exist_ok=True)
    temporal = ARCHIVO + ".tmp"
    with open(temporal, "w", encoding="utf-8") as f:
        json.dump({mes: actual}, f, indent=2)
    os.replace(temporal, ARCHIVO)

    # In the demo each visit also counts on its own, so one visitor can't use up everyone's share
    if modo_demo():
        sesion = _leer_sesion()
        sesion["entrada"] = sesion.get("entrada", 0) + int(tokens_entrada)
        sesion["salida"] = sesion.get("salida", 0) + int(tokens_salida)
        sesion["llamadas"] = sesion.get("llamadas", 0) + 1
        asegurar_carpeta()
        temporal = _archivo_sesion() + ".tmp"
        with open(temporal, "w", encoding="utf-8") as f:
            json.dump(sesion, f, indent=2)
        os.replace(temporal, _archivo_sesion())


def gastado_mes(ahora=None):
    """USD spent so far this month."""
    actual = _leer().get(_mes(ahora))
    if not isinstance(actual, dict):
        return 0.0
    return costo(actual.get("entrada", 0), actual.get("salida", 0))


def gastado_sesion():
    """USD this demo visit has spent (always 0 outside the demo)."""
    if not modo_demo():
        return 0.0
    sesion = _leer_sesion()
    return costo(sesion.get("entrada", 0), sesion.get("salida", 0))


def hay_presupuesto_mes(ahora=None, tope=None):
    """True while this month's spending is under the stop."""
    return gastado_mes(ahora) < (_tope_por_defecto() if tope is None else tope)


def hay_presupuesto_sesion(tope=None):
    """True while this demo visit is under its own stop. Outside the demo there is none."""
    if not modo_demo():
        return True
    return gastado_sesion() < (tope_por_sesion() if tope is None else tope)


def hay_presupuesto(ahora=None, tope=None):
    """True while both the month and, in the demo, this visit are under their stops."""
    return hay_presupuesto_mes(ahora, tope) and hay_presupuesto_sesion()


def tope_mensual():
    return _tope_por_defecto()
