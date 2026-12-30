"""A soft follow-up for Goals and Moments.

No st.* in here. A goal can be active, paused or done. When the date of an
active goal has passed, the page may invite the person to say how it went,
once per visit and never as a reminder or a judgment: they can ignore it, set
it aside for good, or answer it. A saved moment may come back now and then, so
the past is not only a list that nobody opens.
"""

import random
from datetime import date, timedelta

from utils.nov_memory import actualizar_campos
from utils.nov_patterns import fecha_de_entrada

ACTIVA = "active"
PAUSADA = "paused"
LOGRADA = "done"
ESTADOS = (ACTIVA, PAUSADA, LOGRADA)

# A moment is only brought back after it has had some time to settle
DIAS_PARA_RECORDAR_UN_MOMENTO = 7


def fecha_de_meta(entrada):
    """The date a goal was set for, read from its saved 'YYYY-MM-DD | reason', or None."""
    extra = entrada.get("extra")
    if not isinstance(extra, str):
        return None
    try:
        return date.fromisoformat(extra.split("|")[0].strip())
    except ValueError:
        return None


def estado_de_meta(entrada):
    """A goal with no status saved counts as active."""
    estado = entrada.get("estado")
    return estado if estado in ESTADOS else ACTIVA


def meta_para_seguimiento(entradas, hoy=None):
    """The goal to ask about, or None.

    It must be active, its date must be behind us, and the person must not have
    set the follow-up aside. When several qualify, the one whose date passed most
    recently comes first, so the question is about something still fresh.
    """
    hoy = hoy or date.today()
    candidatas = []
    for e in entradas:
        if e.get("section") != "goals" or not e.get("id"):
            continue
        fecha = fecha_de_meta(e)
        if estado_de_meta(e) != ACTIVA or e.get("seguimiento") == "visto" or not fecha or fecha >= hoy:
            continue
        candidatas.append((fecha, e))
    if not candidatas:
        return None
    return max(candidatas, key=lambda par: par[0])[1]


def marcar_estado(entry_id, estado):
    """Save a goal's status. Returns False for an unknown status or entry."""
    if estado not in ESTADOS:
        return False
    return actualizar_campos(entry_id, {"estado": estado})


def dejar_de_preguntar(entry_id):
    """Set the follow-up of this goal aside for good."""
    return actualizar_campos(entry_id, {"seguimiento": "visto"})


def momento_para_recordar(entradas, hoy=None, elegir=random.choice):
    """A saved moment old enough to look at again, or None."""
    hoy = hoy or date.today()
    limite = hoy - timedelta(days=DIAS_PARA_RECORDAR_UN_MOMENTO)
    viejos = [
        e for e in entradas
        if e.get("section") == "moments"
        and str(e.get("text", "")).strip()
        and (fecha_de_entrada(e) or hoy) <= limite
    ]
    return elegir(viejos) if viejos else None
