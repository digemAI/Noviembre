import re
import unicodedata


def _normalizar(texto: str) -> str:
    """Lowercase the text and strip accents so "triste", "Triste" and "tríste" match alike."""
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def _compilar(frases):
    """Build one regex that matches any phrase only as whole words.

    Word boundaries keep short keywords from firing inside longer words:
    "mad" no longer matches "made", "hate" no longer matches "whatever",
    and "rage" no longer matches "courage".
    """
    alternativas = "|".join(re.escape(f) for f in frases)
    return re.compile(rf"\b(?:{alternativas})\b")


# Words that flip a keyword when they come right before it: "no estoy triste",
# "ya no me siento aislado", "I'm not happy". Written without accents.
_NEGADORES = {
    "no", "nunca", "jamas", "tampoco", "ni",
    "not", "never", "don't", "dont", "isn't", "isnt", "aren't", "wasn't",
    "didn't", "can't", "cannot", "won't", "no longer",
}
_VENTANA_NEGACION = 2  # how many words before the keyword are checked


def _hay_coincidencia_sin_negar(patron, texto: str) -> bool:
    """True if the pattern matches at least once without a negator just before it.

    Only the stretch of text between the last punctuation mark and the match
    is looked at, so "no, estoy feliz" is not negated by the comma-separated "no".
    """
    for m in patron.finditer(texto):
        previo = re.split(r"[.,;:!?¿¡()]", texto[: m.start()])[-1]
        palabras = previo.split()[-_VENTANA_NEGACION:]
        if not any(p in _NEGADORES for p in palabras):
            return True
    return False


# Spanish keywords sit next to the English ones, written without accents
# because the text is normalized before matching.
_ALEGRIA = _compilar([
    "happy", "glad", "cheerful", "excited", "thrilled", "in love",
    "i love", "i like", "great day", "good day", "wonderful day",
    "feliz", "contento", "contenta", "alegre", "me emociona", "emocionado",
    "emocionada", "me ilusiona", "enamorado", "enamorada", "me gusta",
    "me encanta", "gran dia", "buen dia",
])

_TRISTEZA = _compilar([
    "sad", "cried", "crying", "hurts", "death", "died", "lost", "i lost",
    "i miss", "missing", "empty", "nostalgia", "alone", "lonely", "loneliness",
    "triste", "llore", "llorando", "me duele", "muerte", "murio", "perdi",
    "extrano", "vacio", "soledad", "estoy solo", "estoy sola",
    "me siento solo", "me siento sola", "depresion", "deprimido", "deprimida",
])

_IRA = _compilar([
    "angry", "mad", "hate", "furious", "fed up", "annoyed", "rage", "pissed off",
    "enojo", "enojado", "enojada", "odio", "coraje", "harto", "harta",
    "molesto", "molesta", "rabia",
])

_REFLEXION = _compilar([
    "i've been thinking", "i have been thinking", "i realize", "i think that",
    "reflecting", "i started thinking", "it made me think",
    "he estado pensando", "he pensado", "me doy cuenta", "creo que",
    "reflexionando", "me puse a pensar",
    "estuve pensando", "estoy pensando", "no dejo de pensar", "pienso mucho",
    "me di cuenta", "me pregunto", "reflexionar", "reflexion",
    "me hace pensar", "me hizo pensar", "ultimamente pienso",
])

_METAS = _compilar([
    "i want to achieve", "my objective", "my goal", "goal is", "i plan to",
    "i'm planning to", "i want to do", "i want to earn", "i want to save",
    "planning to save", "by the end of the year", "by the end of the month",
    "save 100k", "make 100k", "put together 100k", "save a hundred thousand",
    "quiero lograr", "mi objetivo", "mi meta", "meta es", "planeo",
    "quiero hacer", "quiero ganar", "quiero ahorrar", "pienso ahorrar",
    "de aqui a fin de ano", "de aqui a fin de mes", "ahorrar 100 mil",
    "hacer 100 mil", "juntar 100 mil", "ahorrar cien mil",
    "quiero conseguir", "quiero aprender", "quiero ser", "quiero mejorar",
    "quiero bajar", "quiero empezar", "quiero cumplir", "quiero tener",
    "mi sueno", "mi plan", "mi proposito", "tengo como objetivo",
    "voy a lograr", "voy a conseguir", "este ano quiero",
])

_MOMENTO = _compilar([
    "today something happened", "yesterday was", "it marked me",
    "it surprised me", "something happened", "happened today",
    "hoy paso", "ayer fue", "me marco", "me sorprendio", "paso algo",
])

# Check categories in priority order, most emotionally urgent first
_CATEGORIAS = [
    ("anger", _IRA),
    ("sadness", _TRISTEZA),
    ("joy", _ALEGRIA),
    ("goal", _METAS),
    ("reflection", _REFLEXION),
    ("moment", _MOMENTO),
]

# Spanish phrases are written without accents because the text is
# normalized before matching, so "con quién" and "con quien" match alike
_AISLAMIENTO = _compilar([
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
])


def detectar_emocion(texto: str) -> str:
    """Classify free text (English or Spanish) into an emotion category using keyword matching."""
    t = _normalizar(texto)

    for emocion, patron in _CATEGORIAS:
        if _hay_coincidencia_sin_negar(patron, t):
            return emocion

    return "neutral"


def detectar_aislamiento(texto: str) -> bool:
    """Flag explicit statements of having no one to talk to, in English or Spanish.

    V4: separate from emotion detection on purpose — sadness/loneliness
    words already route to the "sadness" category, this only catches
    the stronger, more literal signal that triggers the soft bridge
    toward real human connection. A negated match ("ya no me siento
    aislado") does not count.
    """
    return _hay_coincidencia_sin_negar(_AISLAMIENTO, _normalizar(texto))

# Explicit first-person statements of wanting to die or to hurt oneself. They are
# answered with a fixed text (nov_textos "r.crisis"), with or without the API.
# Written without accents. The list is short and literal on purpose: it is a net,
# not a reading of risk, and nothing about a match is saved or counted.
_FIGURADO = (
    r"(?!\s+de\s+(?:la\s+|el\s+)?(?:risa|pena|verguenza|sueno|hambre|calor|frio|ganas|"
    r"aburrimiento|emocion|amor|ternura|nervios|coraje|envidia|cansancio|viej[oa])\b)"
    r"(?!\s+of\s+(?:laughter|embarrassment|boredom|shame|cringe)\b)"
)

_CRISIS = re.compile(
    r"\b(?:"
    # Spanish
    r"(?:me\s+quiero|quiero|quisiera|me\s+quisiera)\s+(?:morir(?:me)?|matar(?:me)?)" + _FIGURADO +
    r"|(?:me\s+voy|voy)\s+a\s+matar(?:me)?(?=\s*(?:$|[.,;!?]|hoy\b|ya\b))"
    r"|suicidarme|me\s+quiero\s+suicidar|(?:pensamientos|ideas)\s+suicidas"
    r"|quitarme\s+la\s+vida|(?:acabar|terminar)\s+con\s+mi\s+vida(?!\s+de\b)"
    r"|no\s+quiero\s+(?:seguir\s+viviendo|vivir|estar\s+viv[oa])(?!\s+(?:en|con|de|aqui|alla|cerca|lejos|sol[oa])\b)"
    r"|(?:quisiera|quiero)\s+estar\s+muert[oa]|mejor\s+estaria\s+muert[oa]|ojala\s+me\s+muriera"
    r"|(?:quiero|quisiera|ganas\s+de|voy\s+a|pienso\s+en|pensando\s+en|pensado\s+en)\s+(?:hacerme\s+dano|lastimarme)"
    r"|me\s+quiero\s+(?:hacer\s+dano|lastimar)"
    # English
    r"|(?:want\s+to|wanna|wanting\s+to)\s+die" + _FIGURADO +
    r"|kill(?:ing)?\s+myself|suicidal|end(?:ing)?\s+my\s+(?:own\s+)?life|take\s+my\s+own\s+life"
    r"|(?:don't|dont|do\s+not)\s+want\s+to\s+(?:be\s+alive|live\s+anymore)"
    r"|better\s+off\s+dead|wish\s+i\s+(?:was|were)\s+dead"
    r"|(?:want\s+to|wanna|going\s+to|gonna)\s+(?:hurt|harm)\s+myself"
    r"|(?:thinking\s+(?:about|of)|thoughts\s+of)\s+(?:hurting|harming)\s+myself|self[\s-]harm(?:ing)?"
    r")\b"
)


def detectar_crisis(texto) -> bool:
    """True if the text says outright that the person wants to die or hurt themselves.

    A negated match ("no me quiero morir") and common figures of speech
    ("me quiero morir de risa") do not count.
    """
    if not isinstance(texto, str):
        return False
    t = _normalizar(texto.replace("\u2019", "'"))
    # Chat spelling: "me kiero morir"
    t = re.sub(r"\bk(?=iero|isiera)", "qu", t)
    return _hay_coincidencia_sin_negar(_CRISIS, t)
