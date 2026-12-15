"""Try an e5 embedding model on the same phrase set as evaluar_v6.py.

Usage: python tests/probar_embeddings.py [csv] [model]
Default csv is frases_v6.csv; default model is intfloat/multilingual-e5-small.

Each phrase is compared by meaning against a few example phrases per emotion,
and gets the label of its closest example. The examples below are invented and
none of them appear in frases_v6.csv, so the score is not inflated by copying.

Part 1 scores the model alone. Part 2 shows how sure the model was on each
phrase. Part 3 tries a hybrid at several confidence thresholds: for emotion,
keywords first and the model only when it is sure enough; for isolation,
keywords OR the model, with no threshold (a miss costs more than a false alarm,
because the bridge is a soft invitation).
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from utils.nov_detection import detectar_emocion, detectar_aislamiento

MODELO = sys.argv[2] if len(sys.argv) > 2 else "intfloat/multilingual-e5-small"
ANCHO = 24  # width of the case column

# Confidence thresholds tried for the hybrid
UMBRALES = [round(float(u), 2) for u in np.arange(0.76, 0.94, 0.02)]

# Chosen on frases_v6.csv. Do not retune it on another set: that set is the exam.
UMBRAL_ELEGIDO = 0.90

EJEMPLOS = {
    "joy": [
        "This is the best news I've heard all year",
        "Me siento increíblemente bien hoy",
        "We celebrated and I couldn't stop laughing",
        "Qué alegría verte después de tanto tiempo",
        "I'm over the moon about how it turned out",
        "Hoy todo salió mejor de lo que esperaba",
    ],
    "sadness": [
        "I feel a heavy weight in my chest and I can't shake it",
        "Hoy extraño mucho a mi abuela",
        "I cried myself to sleep again",
        "Siento un vacío que no se me quita",
        "Everything feels grey and pointless lately",
        "Me dan ganas de llorar sin razón",
    ],
    "anger": [
        "I can't believe they treated me like that",
        "Me da coraje que nadie cumpla lo que promete",
        "I'm so frustrated I could scream",
        "Estoy que exploto con tanta injusticia",
        "He disrespected me in front of everyone",
        "Ya no aguanto más esta situación",
    ],
    "reflection": [
        "I wonder why I always react this way",
        "A veces me detengo a pensar en cómo he cambiado",
        "Looking back, I see things differently now",
        "Me queda dando vueltas lo que me dijo mi hermano",
        "I keep asking myself what I really want",
        "Quizás todo esto me está enseñando algo",
    ],
    "goal": [
        "By next summer I will finish my degree",
        "Mi propósito este año es leer más libros",
        "I'm determined to get in shape and run a 10k",
        "Quiero abrir mi propio negocio algún día",
        "My target is to learn guitar before December",
        "Voy a juntar dinero para viajar a Japón",
    ],
    "moment": [
        "Last night my brother showed up unannounced at my door",
        "Hoy conocí a alguien que no esperaba encontrar",
        "The day my daughter was born, everything changed",
        "Ayer vi algo que no voy a olvidar",
        "We got the call at midnight and my whole world shifted",
        "Esa tarde en el hospital se me quedó grabada",
    ],
    "neutral": [
        "I'm heading to the store to pick up a few things",
        "Hoy me toca lavar la ropa",
        "The meeting is scheduled for three o'clock",
        "Tengo que renovar mi licencia la próxima semana",
        "It's cloudy outside and the bus is late",
        "Voy a preparar arroz con pollo para la comida",
    ],
}

# Phrases about having nobody. They count as isolation and also as sadness.
AISLAMIENTO = [
    "There's nobody I can open up to about any of this",
    "Siento que nadie notaría si desaparezco",
    "I spend whole weekends without speaking to a single person",
    "Ya nadie me busca ni me pregunta cómo estoy",
    "I feel like I don't matter to anyone anymore",
    "Me siento invisible para todos los que me rodean",
]


def codificar(modelo, textos):
    """Embed texts with the e5 query prefix; vectors come back unit length."""
    return modelo.encode(
        [f"query: {t}" for t in textos],
        normalize_embeddings=True,
        show_progress_bar=False,
    )


def construir_base(modelo):
    """Embed every example once and keep its emotion and isolation label."""
    textos, emociones, aislados = [], [], []
    for emocion, frases in EJEMPLOS.items():
        for f in frases:
            textos.append(f)
            emociones.append(emocion)
            aislados.append(False)
    for f in AISLAMIENTO:
        textos.append(f)
        emociones.append("sadness")
        aislados.append(True)
    return codificar(modelo, textos), np.array(emociones), np.array(aislados)


def clasificar(vec, base, emociones, aislados):
    """Return (emotion, isolation, similarity) from the closest example."""
    sims = base @ vec
    i = int(np.argmax(sims))
    return emociones[i], bool(aislados[i]), float(sims[i])


def hibrido(kw_emocion, kw_aislamiento, emb_emocion, emb_aislamiento, similitud, umbral):
    """Emotion: keywords first, model only above the threshold.
    Isolation: keywords OR model, no threshold."""
    if kw_emocion != "neutral":
        emocion = kw_emocion
    elif similitud >= umbral:
        emocion = emb_emocion
    else:
        emocion = "neutral"

    aislamiento = kw_aislamiento or emb_aislamiento
    return emocion, aislamiento


def main():
    print(f"Loading {MODELO} (first run downloads it)...")
    modelo = SentenceTransformer(MODELO)
    base, emociones, aislados = construir_base(modelo)

    ruta = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "tests" / "frases_v6.csv"
    if not ruta.is_absolute():
        ruta = Path.cwd() / ruta

    with open(ruta, encoding="utf-8") as f:
        filas = list(csv.DictReader(f))

    vectores = codificar(modelo, [fila["texto"] for fila in filas])

    registros = []
    for fila, vec in zip(filas, vectores):
        emb_e, emb_a, sim = clasificar(vec, base, emociones, aislados)
        registros.append({
            "texto": fila["texto"],
            "caso": fila["caso"],
            "esp_e": fila["emocion"],
            "esp_a": fila["aislamiento"] == "1",
            "con_no": (fila["con_no"] == "1") if "con_no" in fila else None,
            "emb_e": emb_e,
            "emb_a": emb_a,
            "sim": sim,
            "kw_e": detectar_emocion(fila["texto"]),
            "kw_a": detectar_aislamiento(fila["texto"]),
        })

    # Part 1: the model alone
    por_caso = defaultdict(lambda: [0, 0, 0])
    fallos = []
    for r in registros:
        ok_e = r["emb_e"] == r["esp_e"]
        ok_a = r["emb_a"] == r["esp_a"]
        for clave in (r["caso"], "TOTAL"):
            por_caso[clave][0] += 1
            por_caso[clave][1] += ok_e
            por_caso[clave][2] += ok_a
        if not (ok_e and ok_a):
            fallos.append((r["texto"], r["esp_e"], r["emb_e"], int(r["esp_a"]), int(r["emb_a"])))

    print("\n== 1. Model alone ==")
    print(f"{'case':<{ANCHO}}{'emotion':<10}{'isolation'}")
    for caso, (n, e, a) in por_caso.items():
        print(f"{caso:<{ANCHO}}{f'{e}/{n}':<10}{a}/{n}")

    print("\nMisses (text | emotion expected>got | isolation expected>got)")
    for texto, e1, e2, a1, a2 in fallos:
        print(f"- {texto} | {e1}>{e2} | {a1}>{a2}")

    # Part 2: how sure the model was, phrase by phrase
    print("\n== 2. Model confidence (similarity to the closest example) ==")
    print(f"{'sim':<8}{'case':<{ANCHO}}{'expected':<12}{'model':<12}text")
    for r in sorted(registros, key=lambda r: r["sim"]):
        marca = " " if r["emb_e"] == r["esp_e"] else "x"
        print(f"{r['sim']:.3f} {marca} {r['caso']:<{ANCHO}}{r['esp_e']:<12}{r['emb_e']:<12}{r['texto']}")

    # Part 3: hybrid at several thresholds
    print("\n== 3. Hybrid (threshold applies to emotion only; isolation = keywords OR model) ==")
    print(f"{'threshold':<11}{'emotion':<10}{'isolation':<11}{'neutro+falso_pos (emotion)'}")
    for umbral in UMBRALES:
        ok_e = ok_a = ok_seguros = 0
        seguros = 0
        for r in registros:
            emocion, aislamiento = hibrido(
                r["kw_e"], r["kw_a"], r["emb_e"], r["emb_a"], r["sim"], umbral
            )
            ok_e += emocion == r["esp_e"]
            ok_a += aislamiento == r["esp_a"]
            if r["caso"] in ("neutro", "falso_positivo"):
                seguros += 1
                ok_seguros += emocion == r["esp_e"]
        n = len(registros)
        marca = "  <- fixed" if umbral == UMBRAL_ELEGIDO else ""
        print(f"{umbral:<11}{f'{ok_e}/{n}':<10}{f'{ok_a}/{n}':<11}{ok_seguros}/{seguros}{marca}")

    # Part 4: isolation with and without a negation word, if the file marks it
    if all(r["con_no"] is not None for r in registros):
        print("\n== 4. Isolation by negation word (hits/total) ==")
        predictores = {
            "keywords": lambda r: r["kw_a"],
            "model alone": lambda r: r["emb_a"],
            "hybrid": lambda r: hibrido(
                r["kw_e"], r["kw_a"], r["emb_e"], r["emb_a"], r["sim"], UMBRAL_ELEGIDO
            )[1],
        }
        print(f"{'':<14}{'is: with neg.':<15}{'is: without':<14}{'not: with neg.':<16}{'not: without'}")
        for nombre, predecir in predictores.items():
            celdas = []
            for esperado in (True, False):
                for con in (True, False):
                    grupo = [r for r in registros if r["esp_a"] == esperado and r["con_no"] == con]
                    aciertos = sum(bool(predecir(r)) == esperado for r in grupo)
                    celdas.append(f"{aciertos}/{len(grupo)}")
            print(f"{nombre:<14}{celdas[0]:<15}{celdas[1]:<14}{celdas[2]:<16}{celdas[3]}")


if __name__ == "__main__":
    sys.exit(main())