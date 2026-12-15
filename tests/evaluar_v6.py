"""Measure emotion and isolation detection against a labeled phrase set.

Usage, from the project root:
    python tests/evaluar_v6.py                              # frases_v6.csv
    python tests/evaluar_v6.py tests/frases_validacion.csv  # another set

If the file has a con_no column (1 when the phrase has a negation word:
no, nadie, nunca, ni, nada, ninguno, tampoco, jamas),
it also shows isolation accuracy with and without that word, to see whether
the detector follows the meaning or just the word.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from utils.nov_detection import detectar_emocion, detectar_aislamiento

ruta = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "tests" / "frases_v6.csv"
if not ruta.is_absolute():
    ruta = Path.cwd() / ruta

with open(ruta, encoding="utf-8") as f:
    filas = list(csv.DictReader(f))

por_caso = defaultdict(lambda: [0, 0, 0])  # total, emotion hits, isolation hits
por_no = defaultdict(lambda: [0, 0])  # total, isolation hits, by (con_no, expected)
fallos = []

for fila in filas:
    emocion = detectar_emocion(fila["texto"])
    aislamiento = detectar_aislamiento(fila["texto"])
    esperado = fila["aislamiento"] == "1"
    ok_emocion = emocion == fila["emocion"]
    ok_aislamiento = aislamiento == esperado

    for clave in (fila["caso"], "TOTAL"):
        por_caso[clave][0] += 1
        por_caso[clave][1] += ok_emocion
        por_caso[clave][2] += ok_aislamiento

    if "con_no" in fila:
        clave = (fila["con_no"] == "1", esperado)
        por_no[clave][0] += 1
        por_no[clave][1] += ok_aislamiento

    if not (ok_emocion and ok_aislamiento):
        fallos.append((fila["texto"], fila["emocion"], emocion, fila["aislamiento"], int(aislamiento)))

print(f"{'case':<24}{'emotion':<10}{'isolation'}")
for caso, (n, e, a) in por_caso.items():
    print(f"{caso:<24}{f'{e}/{n}':<10}{a}/{n}")

if por_no:
    print("\nIsolation by negation word (hits/total)")
    print(f"{'':<24}{'with neg.':<12}{'without neg.'}")
    for etiqueta, esperado in (("is isolation", True), ("is not isolation", False)):
        con = por_no.get((True, esperado), [0, 0])
        sin = por_no.get((False, esperado), [0, 0])
        print(f"{etiqueta:<24}{f'{con[1]}/{con[0]}':<12}{sin[1]}/{sin[0]}")

print("\nMisses (text | emotion expected>got | isolation expected>got)")
for texto, e1, e2, a1, a2 in fallos:
    print(f"- {texto} | {e1}>{e2} | {a1}>{a2}")