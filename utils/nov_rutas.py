"""Where Noviembre keeps the person's files, and the demo mode that keeps them apart.

No Streamlit here. Normally everything lives in the Data/ folder and in
database.db, as always. With the environment variable NOVIEMBRE_DEMO=1 (for a
public test) every visitor gets a folder of their own under Data/demo/, so nobody
can see what somebody else wrote.

Which visitor is asking is not known here (there is no Streamlit in this file),
so Nov.py registers a small function that says it. Every file is looked up when
it is used, never when the app starts, so each session gets its own.
"""
import os
import re
import shutil
import time

CARPETA_DATOS = "Data"
ARCHIVO_DB = "database.db"
CARPETA_DEMO = os.path.join(CARPETA_DATOS, "demo")

# Used if demo mode is on but nobody said who is asking (never the real Data/)
SESION_SIN_ID = "sin_sesion"

_quien_es = None


def modo_demo():
    """True when the app was started with NOVIEMBRE_DEMO=1 (or true, yes, si)."""
    return os.environ.get("NOVIEMBRE_DEMO", "").strip().lower() in ("1", "true", "yes", "si")


def registrar_quien_es(funcion):
    """Nov.py gives a function that returns the id of the visitor in front of the app."""
    global _quien_es
    _quien_es = funcion


def _id_limpio():
    """The visitor id, only letters and digits, so it can never point outside Data/demo/."""
    try:
        quien = _quien_es() if _quien_es else None
        crudo = "" if quien is None else str(quien)
    except Exception:
        crudo = ""
    limpio = re.sub(r"[^A-Za-z0-9]", "", crudo)[:32]
    return limpio or SESION_SIN_ID


def id_de_visita():
    """The id of this visit (letters and digits only), for counting visits without knowing anyone."""
    return _id_limpio()


def carpeta_datos():
    """The folder for this visitor's files: Data/, or Data/demo/<id>/ in demo mode."""
    if modo_demo():
        return os.path.join(CARPETA_DEMO, _id_limpio())
    return CARPETA_DATOS


def ruta_datos(nombre):
    """Full path of a file inside this visitor's folder."""
    return os.path.join(carpeta_datos(), nombre)


def ruta_db():
    """The SQLite file: database.db, or one inside the visitor's demo folder."""
    if modo_demo():
        return os.path.join(carpeta_datos(), ARCHIVO_DB)
    return ARCHIVO_DB


def asegurar_carpeta():
    """Create the folder for this visitor if it is not there yet."""
    os.makedirs(carpeta_datos(), exist_ok=True)


def limpiar_demos(horas=24, ahora=None):
    """Delete demo folders nobody has touched for `horas` hours. Returns how many went.

    The last change in the whole folder counts, so a visitor who is still writing
    never loses their space. It only ever looks inside Data/demo/.
    """
    if not os.path.isdir(CARPETA_DEMO):
        return 0
    limite = (ahora if ahora is not None else time.time()) - horas * 3600
    borradas = 0
    for nombre in os.listdir(CARPETA_DEMO):
        carpeta = os.path.join(CARPETA_DEMO, nombre)
        if not os.path.isdir(carpeta):
            continue
        ultimo = os.path.getmtime(carpeta)
        for raiz, _, archivos in os.walk(carpeta):
            for a in archivos:
                try:
                    ultimo = max(ultimo, os.path.getmtime(os.path.join(raiz, a)))
                except OSError:
                    pass
        if ultimo < limite:
            shutil.rmtree(carpeta, ignore_errors=True)
            borradas += 1
    return borradas
