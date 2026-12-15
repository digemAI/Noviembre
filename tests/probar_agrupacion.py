"""Check whether the embedding model groups entries by topic.

Usage: python tests/probar_agrupacion.py [csv] [threshold]
Default csv is frases_temas.csv. Columns: texto, tema, tambien.
Phrases with tema "suelta" belong to no topic and should stay alone.

Part 1 needs no threshold: does each phrase's closest neighbour share its topic?
Part 2 asks the same through similarity: are phrases of one topic closer to
each other than to the rest?
Part 3 sweeps the grouping threshold and shows where groups stay clean.
Part 4 prints the groups at one threshold so they can be read.
"""
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from utils import nov_agrupar

SUELTA = "suelta"
ANCHO = 10
UMBRALES = [round(float(u), 2) for u in np.arange(0.80, 0.94, 0.01)]


def pureza(grupos, temas):
    """Share of grouped phrases whose group's most common topic is their own."""
    total = bien = 0
    for g in grupos:
        if len(g) < 2:
            continue
        mayoria = Counter(temas[i] for i in g).most_common(1)[0][0]
        total += len(g)
        bien += sum(temas[i] == mayoria for i in g)
    return bien, total


def main():
    ruta = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "tests" / "frases_temas.csv"
    if not ruta.is_absolute():
        ruta = Path.cwd() / ruta
    umbral_ver = float(sys.argv[2]) if len(sys.argv) > 2 else nov_agrupar.UMBRAL

    with open(ruta, encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    textos = [f["texto"] for f in filas]
    temas = [f["tema"] for f in filas]
    tambien = [f.get("tambien", "") for f in filas]
    n = len(filas)

    print(f"Loading {nov_agrupar.MODELO} (first run downloads it)...")
    vec = nov_agrupar.codificar(textos)
    if vec is None:
        sys.exit("sentence-transformers is not installed")
    sim = vec @ vec.T

    # Part 1: closest neighbour, no threshold
    print("\n== 1. Closest neighbour shares the topic? (topic phrases only) ==")
    por_tema = defaultdict(lambda: [0, 0])
    fallos = []
    for i in range(n):
        if temas[i] == SUELTA:
            continue
        s = sim[i].copy()
        s[i] = -1
        j = int(np.argmax(s))
        ok = temas[j] == temas[i] or temas[j] == tambien[i] or tambien[j] == temas[i]
        for clave in (temas[i], "TOTAL"):
            por_tema[clave][0] += 1
            por_tema[clave][1] += ok
        if not ok:
            fallos.append((temas[i], temas[j], round(float(s[j]), 3), textos[i][:50], textos[j][:50]))
    for tema, (total, ok) in por_tema.items():
        print(f"{tema:<{ANCHO}}{ok}/{total}")
    print("(a neighbour from the phrase's 'tambien' topic counts as a hit)")
    if fallos:
        print("\nMisses (topic > neighbour's topic | sim | phrase | neighbour)")
        for t1, t2, s, a, b in fallos:
            print(f"- {t1}>{t2} | {s} | {a} | {b}")

    # Part 2: same topic vs different topic
    mismo, distinto = [], []
    for i in range(n):
        for j in range(i + 1, n):
            if SUELTA in (temas[i], temas[j]):
                continue
            (mismo if temas[i] == temas[j] else distinto).append(sim[i, j])
    print("\n== 2. Mean similarity between phrases ==")
    print(f"same topic:      {np.mean(mismo):.3f}  ({len(mismo)} pairs)")
    print(f"different topic: {np.mean(distinto):.3f}  ({len(distinto)} pairs)")
    print(f"gap:             {np.mean(mismo) - np.mean(distinto):.3f}")

    # Part 3: threshold sweep
    print("\n== 3. Grouping at several thresholds ==")
    print(f"{'threshold':<11}{'groups':<8}{'grouped':<9}{'purity':<9}{'loose phrases grouped'}")
    for u in UMBRALES:
        grupos = nov_agrupar.agrupar(vec, u)
        reales = [g for g in grupos if len(g) >= 2]
        agrupadas = sum(len(g) for g in reales)
        bien, total = pureza(grupos, temas)
        sueltas = sum(temas[i] == SUELTA for g in reales for i in g)
        marca = "  <- shown below" if abs(u - umbral_ver) < 1e-9 else ""
        print(f"{u:<11}{len(reales):<8}{f'{agrupadas}/{n}':<9}{f'{bien}/{total}':<9}{sueltas}/3{marca}")

    # Part 4: read the groups
    print(f"\n== 4. Groups at threshold {umbral_ver} ==")
    for k, g in enumerate(nov_agrupar.agrupar(vec, umbral_ver), 1):
        if len(g) < 2:
            continue
        print(f"\nGroup {k} ({len(g)} phrases)")
        for i in sorted(g):
            print(f"  [{temas[i]:<8}] {textos[i][:90]}")


if __name__ == "__main__":
    main()
