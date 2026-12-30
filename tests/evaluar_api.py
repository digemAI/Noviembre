"""Measure the API engine on the same labeled phrases as evaluar_v6.py.

Manual: it makes real calls with your key (about 2 per phrase, roughly US$0.05-0.10
for the 42 validation phrases). Run it from the project root:

    python tests/evaluar_api.py                              # frases_validacion.csv
    python tests/evaluar_api.py tests/frases_v6.csv          # another set

It prints, for the API and for the local rules side by side:
  - emotion and isolation hits per case
  - how many replies broke a rule and fell back to the local engine
  - the misses, and each rejected reply with its reason
Spending goes to a temporary folder, so your real Data/ counter is untouched.
"""
import csv
import os
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from utils.nov_api import MotorAPI, api_disponible
from utils.nov_motor import MotorLocal

if not api_disponible():
    sys.exit("No ANTHROPIC_API_KEY or the anthropic package is missing.")

ruta = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "tests" / "frases_validacion.csv"
if not ruta.is_absolute():
    ruta = Path.cwd() / ruta
with open(ruta, encoding="utf-8") as f:
    filas = list(csv.DictReader(f))

local = MotorLocal()
tabla = defaultdict(lambda: {"n": 0, "e_api": 0, "a_api": 0, "e_loc": 0, "a_loc": 0})
fallos, rechazos, caidas = [], [], []
usadas_api = 0

with tempfile.TemporaryDirectory() as carpeta:
    os.chdir(carpeta)
    motor = MotorAPI(local=local)

    for i, fila in enumerate(filas, 1):
        texto = fila["texto"]
        esperado_a = fila["aislamiento"] == "1"

        lectura = motor.analizar(texto)
        propia = local.analizar(texto)
        usadas_api += lectura["motor"] == "api"
        if lectura["motor"] != "api":
            caidas.append((texto, motor.ultimo_error, motor.ultimo_crudo, motor.ultimo_motivo_parada))

        resp, _ = motor.responder(texto, "Mike", lectura["emocion"], 1,
                                  aislamiento=lectura["aislamiento"], historial=[])
        if motor.ultimo_rechazo:
            rechazos.append((texto, motor.ultimo_rechazo))
            motor.ultimo_rechazo = None

        for clave in (fila["caso"], "TOTAL"):
            t = tabla[clave]
            t["n"] += 1
            t["e_api"] += lectura["emocion"] == fila["emocion"]
            t["a_api"] += lectura["aislamiento"] == esperado_a
            t["e_loc"] += propia["emocion"] == fila["emocion"]
            t["a_loc"] += propia["aislamiento"] == esperado_a
        if lectura["emocion"] != fila["emocion"] or lectura["aislamiento"] != esperado_a:
            fallos.append((texto, fila["emocion"], lectura["emocion"],
                           int(esperado_a), int(lectura["aislamiento"])))
        print(f"\r{i}/{len(filas)}", end="", flush=True)

    from utils.nov_gasto import gastado_mes
    gasto = gastado_mes()

print(f"\n\n{'case':<24}{'API emotion':<14}{'API isol.':<12}{'local emotion':<15}{'local isol.'}")
for caso, t in tabla.items():
    n = t["n"]
    print(f"{caso:<24}{t['e_api']}/{n:<12}{t['a_api']}/{n:<10}{t['e_loc']}/{n:<13}{t['a_loc']}/{n}")

print(f"\nReadings that came from the API: {usadas_api}/{len(filas)}")
print(f"Replies rejected by the rules: {len(rechazos)}/{len(filas)}")
print(f"Spent: ${gasto:.4f}")

print("\nMisses (text | emotion expected>got | isolation expected>got)")
for texto, e1, e2, a1, a2 in fallos:
    print(f"- {texto} | {e1}>{e2} | {a1}>{a2}")

if caidas:
    print("\nReadings that fell back to local (text | problem | what the model said | stop reason)")
    for texto, error, crudo, parada in caidas:
        print(f"- [{texto}] {error} | {crudo!r} | {parada}")

if rechazos:
    print("\nRejected replies (reason | reply)")
    for texto, motivo in rechazos:
        print(f"- [{texto}] {motivo}")