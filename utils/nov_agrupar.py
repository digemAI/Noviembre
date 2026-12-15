"""Group diary entries that talk about something alike, by meaning.

No fixed list of themes: entries are compared by how close their meaning is,
and the ones that sit close together are shown as a group, in the person's own
words. Nothing here labels or judges what a group is about.

Uses a local embedding model (intfloat/multilingual-e5-small), so the text never
leaves the machine. The model is loaded the first time it is needed, and the
rest of the app keeps working if it is not installed.
"""
import numpy as np

MODELO = "intfloat/multilingual-e5-small"

# How close (cosine, 0 to 1) two groups must be on average to be merged.
# PROVISIONAL: set it from tests/probar_agrupacion.py before relying on it.
UMBRAL = 0.85

# Most recent entries considered, so grouping stays fast as the diary grows
MAX_ENTRADAS = 300

# Entries shorter than this (in words) say too little to be compared
MIN_PALABRAS = 4

_modelo = None


def _cargar_modelo():
    """Load the embedding model once. Return None if it is not installed."""
    global _modelo
    if _modelo is None:
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError:
            return None
        _modelo = SentenceTransformer(MODELO)
    return _modelo


def codificar(textos, modelo=None):
    """Embed texts with the e5 prefix; vectors come back with unit length."""
    modelo = modelo or _cargar_modelo()
    if modelo is None:
        return None
    return modelo.encode(
        [f"query: {t}" for t in textos],
        normalize_embeddings=True,
        show_progress_bar=False,
    )


def agrupar(vectores, umbral=UMBRAL):
    """Merge the closest groups until none is closer than `umbral`.

    Average linkage: two groups are as close as the mean similarity between
    their members. This keeps a chain of loosely related entries from fusing
    into one big group. Vectors must have unit length.
    Return a list of groups, each a list of row indices, biggest first.
    """
    v = np.asarray(vectores, dtype=float)
    grupos = [[i] for i in range(len(v))]
    sumas = v.copy()

    while len(grupos) > 1:
        tam = np.array([len(g) for g in grupos], dtype=float)
        sim = (sumas @ sumas.T) / np.outer(tam, tam)
        np.fill_diagonal(sim, -np.inf)
        i, j = np.unravel_index(np.argmax(sim), sim.shape)
        if sim[i, j] < umbral:
            break
        if i > j:
            i, j = j, i
        grupos[i].extend(grupos[j])
        sumas[i] = sumas[i] + sumas[j]
        del grupos[j]
        sumas = np.delete(sumas, j, axis=0)

    return sorted(grupos, key=len, reverse=True)


def _mas_central(indices, vectores):
    """Index of the member closest, on average, to the rest of its group."""
    sub = vectores[indices]
    medias = (sub @ sub.T).mean(axis=1)
    return indices[int(np.argmax(medias))]


def _tags_compartidos(entradas):
    """Tags that appear in at least two entries of the group, in the person's words."""
    veces = {}
    for e in entradas:
        tags = e.get("tags")
        if not isinstance(tags, list):
            continue
        vistos = {t.strip().lower() for t in tags if isinstance(t, str) and t.strip()}
        for t in vistos:
            veces[t] = veces.get(t, 0) + 1
    return sorted(t for t, n in veces.items() if n >= 2)


def entradas_parecidas(entries, umbral=UMBRAL, minimo=2):
    """Return groups of at least `minimo` entries that sound alike.

    Each group is a dict with:
      - "entradas": the entries, oldest first
      - "central": the entry that best stands for the group, to show its own words
      - "tags": tags the person already used in two or more of them
    Return an empty list when there is nothing to compare or the model is missing.
    """
    candidatas = [
        e for e in entries
        if isinstance(e.get("text"), str) and len(e["text"].split()) >= MIN_PALABRAS
    ][-MAX_ENTRADAS:]
    if len(candidatas) < minimo:
        return []

    vectores = codificar([e["text"] for e in candidatas])
    if vectores is None:
        return []

    resultado = []
    for indices in agrupar(vectores, umbral):
        if len(indices) < minimo:
            continue
        orden = sorted(indices)
        miembros = [candidatas[i] for i in orden]
        resultado.append({
            "entradas": miembros,
            "central": candidatas[_mas_central(orden, vectores)],
            "tags": _tags_compartidos(miembros),
        })
    return resultado
