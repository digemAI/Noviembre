"""Checks that backups stay limited and that saving never leaves a broken file.
Run from the project root:

    python tests/probar_memoria.py

It works inside a temporary folder, so it never touches your Data/ folder.
"""
import glob
import json
import os
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

fallos = []


def comprobar(nombre, condicion):
    print(("ok    " if condicion else "FALLA ") + nombre)
    if not condicion:
        fallos.append(nombre)


with tempfile.TemporaryDirectory() as carpeta:
    os.chdir(carpeta)

    from utils import nov_memory
    from utils.nov_memory import append_entry, get_entries, MAX_RESPALDOS

    os.makedirs("Data")

    # Backups left over from before the limit existed
    for i in range(25):
        with open(f"Data/noviembre_memory_backup_2026-01-01T00-00-{i:02d}.json", "w") as f:
            f.write("{}")

    ids = []
    for i in range(14):
        ids.append(append_entry({"section": "emotions", "text": f"entrada {i}"}))
        time.sleep(1.05)  # the backup name has second precision

    respaldos = sorted(glob.glob("Data/noviembre_memory_backup_*.json"))
    comprobar("los respaldos nunca pasan del tope", len(respaldos) <= MAX_RESPALDOS)
    comprobar("se conserva el tope completo", len(respaldos) == MAX_RESPALDOS)
    comprobar("los respaldos viejos de antes se podaron",
              not any("2026-01-01T00-00" in r for r in respaldos))
    comprobar("el respaldo más reciente guarda el estado anterior al último guardado",
              len(json.load(open(respaldos[-1]))["entries"]) == 13)
    comprobar("las 14 entradas siguen en la memoria", len(get_entries()) == 14)
    comprobar("no queda archivo temporal", not os.path.exists(nov_memory.archivo_memoria() + ".tmp"))
    comprobar("los ids se devuelven y son únicos", len(set(ids)) == 14)
    comprobar("el archivo de memoria es JSON válido",
              isinstance(json.load(open(nov_memory.archivo_memoria()))["entries"], list))

print()
print("TODO BIEN" if not fallos else f"{len(fallos)} fallo(s)")
sys.exit(1 if fallos else 0)
