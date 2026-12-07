import unicodedata


def _normalizar(texto: str) -> str:
    """Lowercase the text and strip accents so "triste", "Triste" and "tríste" match alike."""
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def detectar_emocion(texto: str) -> str:
    """Classify free text (English or Spanish) into an emotion category using keyword matching."""
    t = _normalizar(texto)

    # Spanish keywords sit next to the English ones, written without accents
    # because the text is normalized above. Short words that hide inside
    # others ("solo", "sola" in "consola") are avoided on purpose.
    palabras_alegria = [
        "happy", "glad", "cheerful", "excited", "thrilled", "in love",
        "i love", "i like", "great day", "good day", "wonderful day",
        "feliz", "contento", "contenta", "alegre", "me emociona", "emocionado",
        "emocionada", "me ilusiona", "enamorado", "enamorada", "me gusta",
        "me encanta", "gran dia", "buen dia"
    ]
    palabras_tristeza = [
        "sad", "cried", "crying", "hurts", "death", "died", "lost", "i lost",
        "i miss", "missing", "empty", "nostalgia", "alone", "lonely", "loneliness",
        "triste", "llore", "llorando", "me duele", "muerte", "murio", "perdi",
        "extrano", "vacio", "nostalgia", "soledad", "estoy solo", "estoy sola",
        "me siento solo", "me siento sola", "depresion", "deprimido", "deprimida"
    ]
    palabras_ira = [
        "angry", "mad", "hate", "furious", "fed up", "annoyed", "rage", "pissed off",
        "enojo", "enojado", "enojada", "odio", "coraje", "harto", "harta",
        "molesto", "molesta", "rabia"
    ]
    palabras_reflexion = [
        "i've been thinking", "i have been thinking", "i realize", "i think that",
        "reflecting", "i started thinking", "it made me think",
        "he estado pensando", "he pensado", "me doy cuenta", "creo que",
        "reflexionando", "me puse a pensar",
        "estuve pensando", "estoy pensando", "no dejo de pensar", "pienso mucho",
        "me di cuenta", "me pregunto", "reflexionar", "reflexion",
        "me hace pensar", "me hizo pensar", "ultimamente pienso"
    ]
    palabras_metas = [
    "i want to achieve",
    "my objective",
    "my goal",
    "goal is",
    "i plan to",
    "i'm planning to",
    "i want to do",
    "i want to earn",
    "i want to save",
    "planning to save",
    "by the end of the year",
    "by the end of the month",
    "save 100k",
    "make 100k",
    "put together 100k",
    "save a hundred thousand",
    "quiero lograr", "mi objetivo", "mi meta", "meta es", "planeo",
    "quiero hacer", "quiero ganar", "quiero ahorrar", "pienso ahorrar",
    "de aqui a fin de ano", "de aqui a fin de mes", "ahorrar 100 mil",
    "hacer 100 mil", "juntar 100 mil", "ahorrar cien mil",
    "quiero conseguir", "quiero aprender", "quiero ser", "quiero mejorar",
    "quiero bajar", "quiero empezar", "quiero cumplir", "quiero tener",
    "mi sueno", "mi plan", "mi proposito", "tengo como objetivo",
    "voy a lograr", "voy a conseguir", "este ano quiero",
    ]
    palabras_momento = [
        "today something happened", "yesterday was", "it marked me",
        "it surprised me", "something happened", "happened today",
        "hoy paso", "ayer fue", "me marco", "me sorprendio", "paso algo"
    ]

    # Check categories in priority order, most emotionally urgent first
    for w in palabras_ira:
        if w in t:
            return "anger"
    for w in palabras_tristeza:
        if w in t:
            return "sadness"
    for w in palabras_alegria:
        if w in t:
            return "joy"
    for w in palabras_metas:
        if w in t:
            return "goal"
    for w in palabras_reflexion:
        if w in t:
            return "reflection"
    for w in palabras_momento:
        if w in t:
            return "moment"

    return "neutral"


def detectar_aislamiento(texto: str) -> bool:
    """Flag explicit statements of having no one to talk to, in English or Spanish.

    V4: separate from emotion detection on purpose — sadness/loneliness
    words already route to the "sadness" category, this only catches
    the stronger, more literal signal that triggers the soft bridge
    toward real human connection.
    """
    t = _normalizar(texto)

    # Spanish phrases are written without accents because the text is
    # normalized above, so "con quién" and "con quien" match alike
    frases_aislamiento = [
        "no one to talk to", "nobody to talk to", "no one to talk with",
        "i have no one", "i have nobody", "i don't have anyone",
        "no friends", "i don't have any friends", "everyone left me",
        "no one understands me", "i feel so alone", "completely alone",
        "i'm isolated", "i feel isolated",
        "no tengo con quien hablar", "no tengo a nadie", "no tengo nadie",
        "nadie con quien hablar", "no hay nadie con quien hablar",
        "no tengo amigos", "no tengo ningun amigo", "todos me dejaron",
        "me dejaron solo", "me dejaron sola", "nadie me entiende",
        "nadie me escucha", "estoy completamente solo", "estoy completamente sola",
        "me siento muy solo", "me siento muy sola", "me siento aislado",
        "me siento aislada", "estoy aislado", "estoy aislada",
        "no tengo a quien contarle", "no tengo a quien recurrir",
        "no tengo con quien desahogarme",
    ]

    return any(f in t for f in frases_aislamiento)