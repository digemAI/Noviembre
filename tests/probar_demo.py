"""Checks demo mode: every visitor has their own files, nobody sees anybody else's, the API
starts on with a limit per visit, and old demo folders are cleaned up. Run from the project root:

    python tests/probar_demo.py

It works inside a temporary folder, so it never touches your Data/ folder.
"""
import os
import sys
import tempfile
import time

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
    os.environ["ANTHROPIC_API_KEY"] = "sk-ant-prueba-falsa"

    from utils import nov_rutas, nov_memory, nov_chats, nov_ajustes, sqlite_store, nov_motor

    visitante = {"id": None}
    nov_rutas.registrar_quien_es(lambda: visitante["id"])

    # --- Normal mode: nothing changes, everything stays in Data/ and database.db
    comprobar("sin demo, la carpeta es Data", nov_rutas.carpeta_datos() == "Data")
    comprobar("sin demo, la base es database.db", nov_rutas.ruta_db() == "database.db")
    nov_memory.append_entry({"section": "moments", "text": "dato normal"})
    comprobar("sin demo, la memoria queda en Data/", os.path.exists("Data/noviembre_memory.json"))
    nov_ajustes.guardar_api_aceptada(True)
    comprobar("sin demo, la API se puede aceptar", nov_ajustes.api_aceptada() is True)

    # --- Demo mode
    os.environ["NOVIEMBRE_DEMO"] = "1"
    comprobar("modo demo activo", nov_rutas.modo_demo())

    visitante["id"] = "aaa111"
    sqlite_store.init_db()
    nov_memory.append_entry({"section": "moments", "text": "secreto de A"})
    nov_chats.guardar_nombre("c1", "chat de A")
    nov_ajustes.guardar_idioma("en-US")
    sqlite_store.insertar("Emociones", "tristeza de A", "")

    visitante["id"] = "bbb222"
    sqlite_store.init_db()
    textos_b = [e.get("text") for e in nov_memory.get_entries()] if hasattr(nov_memory, "get_entries") else []
    comprobar("B no ve la memoria de A", "secreto de A" not in textos_b)
    comprobar("B no ve los nombres de chat de A", nov_chats.nombres_guardados() == {})
    comprobar("la demo arranca en español y el idioma de A no se le pasa a B", nov_ajustes.idioma_elegido() == "es-MX")
    comprobar("B no ve los registros de A", "tristeza de A" not in str(sqlite_store.leer_todo()))
    nov_memory.append_entry({"section": "moments", "text": "secreto de B"})

    visitante["id"] = "aaa111"
    textos_a = [e.get("text") for e in nov_memory.get_entries()]
    comprobar("A ve lo suyo", "secreto de A" in textos_a)
    comprobar("A no ve lo de B", "secreto de B" not in textos_a)
    comprobar("A conserva el idioma que eligió", nov_ajustes.idioma_elegido() == "en-US")
    comprobar("A conserva el nombre de su chat", nov_chats.nombres_guardados().get("c1") == "chat de A")

    comprobar("cada quien tiene su carpeta",
              os.path.isdir("Data/demo/aaa111") and os.path.isdir("Data/demo/bbb222"))
    comprobar("cada quien tiene su base",
              os.path.exists("Data/demo/aaa111/database.db") and os.path.exists("Data/demo/bbb222/database.db"))
    comprobar("los datos normales no se tocaron",
              "dato normal" in open("Data/noviembre_memory.json", encoding="utf-8").read()
              and "secreto" not in open("Data/noviembre_memory.json", encoding="utf-8").read())

    # --- The API in the demo: on for each new visitor, who can turn it off, with a limit per visit
    os.environ["NOVIEMBRE_TOPE_SESION_USD"] = "0.01"
    nov_motor.api_disponible = lambda: True
    from utils import nov_gasto

    visitante["id"] = "aaa111"
    comprobar("en demo la API empieza encendida para cada visitante",
              nov_ajustes.api_aceptada() is True and nov_motor.estado_api() == "activa")
    nov_ajustes.guardar_api_aceptada(False)
    comprobar("un visitante puede apagarla en su visita",
              nov_ajustes.api_aceptada() is False and nov_motor.estado_api() == "off")
    visitante["id"] = "ccc333"
    comprobar("que A la apague no se la apaga a otra visita", nov_ajustes.api_aceptada() is True)
    visitante["id"] = "aaa111"
    nov_ajustes.guardar_api_aceptada(True)
    comprobar("encendida y con llave, la demo usa la API",
              nov_motor.estado_api() == "activa" and nov_motor.obtener_motor().nombre == "api")
    nov_gasto.registrar(1000, 500)  # US$0.007, under this visit's limit of US$0.01
    comprobar("bajo el límite de la visita, sigue activa", nov_motor.estado_api() == "activa")
    nov_gasto.registrar(1000, 500)  # US$0.014 in total, over the limit
    comprobar("al pasar el límite de la visita, el estado lo dice", nov_motor.estado_api() == "tope_sesion")
    comprobar("y la demo vuelve al motor local", nov_motor.obtener_motor().nombre == "local")
    comprobar("el gasto de la visita queda en su propia carpeta",
              os.path.exists("Data/demo/aaa111/noviembre_gasto_sesion.json"))
    comprobar("el gasto también cuenta en el total del mes", nov_gasto.gastado_mes() >= 0.014)

    visitante["id"] = "bbb222"
    nov_ajustes.guardar_api_aceptada(True)
    comprobar("el límite de A no le quita a B sus respuestas", nov_motor.estado_api() == "activa")
    visitante["id"] = "nuevo333"
    nov_ajustes.guardar_api_aceptada(True)
    comprobar("una visita nueva empieza con sus respuestas completas", nov_motor.estado_api() == "activa")

    os.environ["NOVIEMBRE_TOPE_USD"] = "0.01"
    comprobar("si se agota el tope global, ninguna visita usa la API", nov_motor.estado_api() == "tope")
    os.environ.pop("NOVIEMBRE_TOPE_USD")
    os.environ.pop("NOVIEMBRE_TOPE_SESION_USD")
    comprobar("sin límite de visita configurado hay uno por defecto de US$0.18",
              nov_gasto.tope_por_sesion() == 0.18)
    os.environ["NOVIEMBRE_DEMO"] = "0"
    comprobar("fuera de la demo no hay límite por visita", nov_gasto.hay_presupuesto_sesion() is True)
    os.environ["NOVIEMBRE_DEMO"] = "1"

    # --- A strange id cannot point outside Data/demo/
    visitante["id"] = "../../etc"
    ruta = os.path.abspath(nov_rutas.carpeta_datos())
    comprobar("un id con ../ queda dentro de Data/demo",
              ruta.startswith(os.path.abspath("Data/demo") + os.sep) and ".." not in nov_rutas.carpeta_datos())
    visitante["id"] = None
    comprobar("sin id se usa una carpeta demo, nunca Data/",
              nov_rutas.carpeta_datos() == os.path.join("Data", "demo", nov_rutas.SESION_SIN_ID))

    # --- Cleanup: old demo folders go, recent ones and the real Data/ stay
    viejo = "Data/demo/viejo99"
    os.makedirs(viejo)
    with open(os.path.join(viejo, "x.json"), "w") as f:
        f.write("{}")
    hace_dos_dias = time.time() - 48 * 3600
    os.utime(os.path.join(viejo, "x.json"), (hace_dos_dias, hace_dos_dias))
    os.utime(viejo, (hace_dos_dias, hace_dos_dias))
    borradas = nov_rutas.limpiar_demos(horas=24)
    comprobar("la limpieza borra la carpeta vieja", borradas == 1 and not os.path.exists(viejo))
    comprobar("la limpieza respeta las recientes", os.path.isdir("Data/demo/aaa111"))
    comprobar("la limpieza no toca Data/ normal", os.path.exists("Data/noviembre_memory.json"))

    os.chdir(RAIZ)

print()
if fallos:
    print(f"FALLARON {len(fallos)}:")
    for f in fallos:
        print(" -", f)
    sys.exit(1)
print("TODO BIEN")
