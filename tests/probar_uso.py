"""Checks the anonymous usage counts of the demo. Run from the project root:

    python tests/probar_uso.py

It works inside a temporary folder, so it never touches your Data/ folder.
"""
import contextlib
import io
import json
import os
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

fallos = []


def comprobar(nombre, condicion):
    print(("ok    " if condicion else "FALLA ") + nombre)
    if not condicion:
        fallos.append(nombre)


with tempfile.TemporaryDirectory() as tmp:
    os.chdir(tmp)
    os.environ.pop("NOVIEMBRE_DEMO", None)
    from utils import nov_rutas, nov_uso as uso

    visitante = {"id": "visitaA1234567890"}
    nov_rutas.registrar_quien_es(lambda: visitante["id"])

    def contar(evento, **kw):
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            uso.registrar_evento(evento, **kw)
        return salida.getvalue()

    # --- Only in demo mode
    contar("mensaje", motor="local")
    comprobar("fuera de la demo no se cuenta nada", not os.path.exists(uso.ARCHIVO))

    os.environ["NOVIEMBRE_DEMO"] = "1"
    impreso = contar("mensaje", motor="api", respaldo=False)
    comprobar("en la demo se imprime una línea para los registros del servidor", impreso.startswith(uso.PREFIJO))
    comprobar("y se guarda en el archivo", len(open(uso.ARCHIVO, encoding="utf-8").read().splitlines()) == 1)
    e = json.loads(open(uso.ARCHIVO, encoding="utf-8").readline())
    comprobar("el evento trae hora, visita y nombre", set(e) >= {"h", "v", "e"} and e["e"] == "mensaje")
    comprobar("la hora llega solo hasta la hora, no al minuto", len(e["h"]) == 13)
    comprobar("el código de visita no es el id de la carpeta", e["v"] != visitante["id"] and visitante["id"] not in json.dumps(e))
    comprobar("la misma visita tiene el mismo código", uso.armar_evento("pagina")["v"] == e["v"])
    visitante["id"] = "otraVisitaZZZ"
    comprobar("otra visita tiene otro código", uso.armar_evento("pagina")["v"] != e["v"])

    # --- Never text
    comprobar("un evento fuera de la lista no se cuenta", uso.armar_evento("texto_del_usuario") is None)
    registro = uso.armar_evento("mensaje", motor="api", texto="me siento solo", contenido="secreto", nombre="Ana")
    comprobar("las etiquetas fuera de la lista se descartan", set(registro) == {"h", "v", "e", "motor"})
    comprobar("un valor largo se recorta", len(uso.armar_evento("error_api", tipo="x" * 500)["tipo"]) == uso.MAX_VALOR)
    contar("guardado", seccion="goals", texto="nunca debería salir")
    todo = open(uso.ARCHIVO, encoding="utf-8").read()
    comprobar("nada de lo escrito llega al archivo", "me siento solo" not in todo and "nunca debería salir" not in todo and "Ana" not in todo)

    # --- Never in the way
    os.chmod(os.path.dirname(os.path.abspath(uso.ARCHIVO)), 0o500)
    try:
        contar("pagina", pagina="chat")
        sin_error = True
    except Exception:
        sin_error = False
    os.chmod(os.path.dirname(os.path.abspath(uso.ARCHIVO)), 0o700)
    comprobar("si no se puede escribir, no rompe nada", sin_error)

    # --- A summary
    visitante["id"] = "v1"
    for _ in range(3):
        contar("mensaje", motor="api", respaldo=False)
    contar("mensaje", motor="local", respaldo=True)
    contar("sesion", idioma="es-MX")
    contar("pagina", pagina="Chat")
    contar("pagina", pagina="Conocete")
    contar("exportar", tipo="json")
    contar("api_toggle", estado="on")
    visitante["id"] = "v2"
    contar("sesion", idioma="en-US")
    contar("mensaje", motor="local", respaldo=False)
    contar("error_api", tipo="TimeoutError")
    contar("importar")

    registros = [
        "2026-12-28 INFO arrancó el servidor",
        "ruido que no es nuestro",
        uso.PREFIJO + '{"h":"2026-12-28T10","v":"zz","e":"mensaje","motor":"api"}',
        uso.PREFIJO + "{esto no es json",
        '{"h":"2026-12-28T10","v":"zz","e":"evento_raro"}',
    ]
    comprobar("al leer un log, solo toma lo que es nuestro y está bien formado", len(uso.leer_eventos(registros)) == 1)

    with open(uso.ARCHIVO, encoding="utf-8") as f:
        eventos = uso.leer_eventos(f)
    r = uso.resumir(eventos)
    comprobar("cuenta las visitas", r["visitas"] >= 2)
    visita_v1 = [e for e in eventos if e["e"] == "mensaje"]
    comprobar("cuenta los mensajes", r["mensajes"] == len(visita_v1))
    comprobar("separa los mensajes por motor", r["por_motor"].get("api", 0) >= 4 and r["por_motor"].get("local", 0) >= 2)
    comprobar("cuenta los respaldos locales", r["con_respaldo_local"] == 1)
    comprobar("cuenta las páginas abiertas", r["paginas"].get("Chat") == 1 and r["paginas"].get("Conocete") == 1)
    comprobar("agrupa los errores por tipo", r["errores_api"] == {"TimeoutError": 1})
    comprobar("cuenta exportaciones, importaciones y encendidos de Claude",
              r["exportaciones"] == 1 and r["importaciones"] == 1 and r["api_encendida_o_apagada"] == {"on": 1})
    comprobar("da los mensajes por visita", r["mensajes_por_visita_max"] == 4)
    comprobar("resumir sin eventos no rompe nada", uso.resumir([])["visitas"] == 0)

    # --- The script reads the file
    import subprocess
    corrida = subprocess.run([sys.executable, os.path.join(RAIZ, "scripts", "resumen_uso.py")],
                             capture_output=True, text=True, cwd=tmp)
    comprobar("el script imprime el resumen", corrida.returncode == 0 and "Visitas:" in corrida.stdout and "Mensajes:" in corrida.stdout)
    vacia = subprocess.run([sys.executable, os.path.join(RAIZ, "scripts", "resumen_uso.py"), "no_existe.txt"],
                           capture_output=True, text=True, cwd=tmp)
    comprobar("con un archivo que no existe avisa sin romper", vacia.returncode == 1 and "No encontré" in vacia.stdout)

    # --- The file doesn't grow without limit
    uso.MAX_BYTES_ARCHIVO = 10
    antes = os.path.getsize(uso.ARCHIVO)
    contar("pagina", pagina="Chat")
    comprobar("pasado el límite de tamaño, deja de escribir al archivo", os.path.getsize(uso.ARCHIVO) == antes)

    os.chdir(RAIZ)

print()
if fallos:
    print(f"FALLARON {len(fallos)}:")
    for f in fallos:
        print(" -", f)
    sys.exit(1)
print("TODO BIEN")
