"""Anonymous usage counts for the public demo.

No st.* in here. It answers one question: is the demo being used, and where
does it break? So it only counts things (a message was sent, a page was opened,
a call failed). It never stores what anyone writes, nor a name, nor an address:
only an event name, an hour, a short random code for the visit (it disappears
with the session) and a few small labels from a fixed list. It records only in
demo mode, so the person's own use of the app is never counted.

Each event is added to Data/noviembre_uso.jsonl and printed as one line that
starts with NOVIEMBRE_USO, so it also shows up in the host's logs.
"""
import hashlib
import json
import os
from collections import Counter, defaultdict
from datetime import datetime
from statistics import median

from utils.nov_rutas import CARPETA_DATOS, id_de_visita, modo_demo

ARCHIVO = os.path.join(CARPETA_DATOS, "noviembre_uso.jsonl")
PREFIJO = "NOVIEMBRE_USO "
MAX_BYTES_ARCHIVO = 5_000_000

# The only events there are, and the only labels an event may carry
EVENTOS = (
    "sesion", "pagina", "mensaje", "error_api", "exportar", "importar", "api_toggle", "guardado",
)
ATRIBUTOS = ("motor", "respaldo", "pagina", "idioma", "tipo", "seccion", "estado")
MAX_VALOR = 40


def _codigo_de_visita():
    """A short code for this visit, so messages per visit can be counted without knowing who it is."""
    return hashlib.sha256(id_de_visita().encode()).hexdigest()[:8]


def _valor(v):
    if isinstance(v, bool):
        return v
    if isinstance(v, int):
        return v
    return str(v)[:MAX_VALOR]


def armar_evento(evento, ahora=None, **atributos):
    """The record for one event, or None if the event isn't on the list. Unknown labels are dropped."""
    if evento not in EVENTOS:
        return None
    registro = {
        "h": (ahora or datetime.now()).strftime("%Y-%m-%dT%H"),
        "v": _codigo_de_visita(),
        "e": evento,
    }
    for nombre, valor in atributos.items():
        if nombre in ATRIBUTOS and valor is not None:
            registro[nombre] = _valor(valor)
    return registro


def registrar_evento(evento, **atributos):
    """Count an event. Does nothing outside the demo, and never gets in the way: any failure is ignored."""
    try:
        if not modo_demo():
            return
        registro = armar_evento(evento, **atributos)
        if registro is None:
            return
        linea = json.dumps(registro, ensure_ascii=False, separators=(",", ":"))
        print(PREFIJO + linea, flush=True)
        os.makedirs(CARPETA_DATOS, exist_ok=True)
        if not os.path.exists(ARCHIVO) or os.path.getsize(ARCHIVO) < MAX_BYTES_ARCHIVO:
            with open(ARCHIVO, "a", encoding="utf-8") as f:
                f.write(linea + "\n")
    except Exception:
        pass


def leer_eventos(lineas):
    """Events from the lines of the file or of a host log. Lines that aren't ours or are broken are skipped."""
    eventos = []
    for linea in lineas:
        linea = linea.strip()
        if PREFIJO in linea:
            linea = linea[linea.index(PREFIJO) + len(PREFIJO):]
        if not linea.startswith("{"):
            continue
        try:
            e = json.loads(linea)
        except ValueError:
            continue
        if isinstance(e, dict) and e.get("e") in EVENTOS and isinstance(e.get("v"), str):
            eventos.append(e)
    return eventos


def resumir(eventos):
    """What the events say, as numbers: visits, messages per visit, engines, pages, failures."""
    visitas = {e["v"] for e in eventos}
    mensajes_por_visita = Counter(e["v"] for e in eventos if e["e"] == "mensaje")
    por_motor = Counter(e.get("motor", "?") for e in eventos if e["e"] == "mensaje")
    paginas = Counter(e.get("pagina", "?") for e in eventos if e["e"] == "pagina")
    errores = Counter(e.get("tipo", "?") for e in eventos if e["e"] == "error_api")
    guardados = Counter(e.get("seccion", "?") for e in eventos if e["e"] == "guardado")
    toggles = Counter(e.get("estado", "?") for e in eventos if e["e"] == "api_toggle")
    horas = sorted(e["h"] for e in eventos if "h" in e)

    conteos = sorted(mensajes_por_visita.values())
    por_dia = defaultdict(set)
    for e in eventos:
        if e["e"] == "sesion" and "h" in e:
            por_dia[e["h"][:10]].add(e["v"])

    return {
        "desde": horas[0] if horas else None,
        "hasta": horas[-1] if horas else None,
        "visitas": len(visitas),
        "visitas_por_dia": {dia: len(v) for dia, v in sorted(por_dia.items())},
        "visitas_con_mensaje": len(mensajes_por_visita),
        "mensajes": sum(mensajes_por_visita.values()),
        "mensajes_por_visita_mediana": median(conteos) if conteos else 0,
        "mensajes_por_visita_max": conteos[-1] if conteos else 0,
        "por_motor": dict(por_motor),
        "con_respaldo_local": sum(1 for e in eventos if e["e"] == "mensaje" and e.get("respaldo") is True),
        "paginas": dict(paginas.most_common()),
        "errores_api": dict(errores.most_common()),
        "guardados_desde_el_chat": dict(guardados.most_common()),
        "api_encendida_o_apagada": dict(toggles),
        "exportaciones": sum(1 for e in eventos if e["e"] == "exportar"),
        "importaciones": sum(1 for e in eventos if e["e"] == "importar"),
    }
