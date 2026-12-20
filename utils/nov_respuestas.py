"""Noviembre's replies: warm, varied and never an instruction.

Plain logic with no Streamlit in it, so the same replies can be reused by
any engine (see nov_motor.py).
"""
import random


# V4: soft, optional bridge toward real human connection — always framed
# as an invitation, never as an alert. This exists specifically so the
# attachment builds toward people in the person's life, not toward the app.
FRASES_PUENTE = [
    "This also sounds like something worth bringing up with someone close to you, if that feels right.",
    "For what it's worth, this could be something worth talking through with someone you trust too, not just here.",
    "I'm glad you're telling me this — it might also help to say it out loud to someone in your life.",
]

# V5: same bridge, but it names the repetition instead of reacting to a
# single moment. It states what was noticed and leaves the decision open.
FRASES_PUENTE_RECURRENTE = [
    "I've noticed this feeling of having no one to talk to has come up a few times over the past couple of weeks. It might be worth letting someone in your life hear it too, if that feels right.",
    "This isn't the first time lately you've mentioned feeling on your own with this. I'm glad you keep telling me, and I wonder if there's someone who could hear it from you as well.",
    "Over the last few days this has kept coming back. I'm here for it, and it could also mean something to say it out loud to someone close to you.",
]


def _elegir(opciones, ultima, nombre_marca=""):
    """Pick a random option that the previous reply did not already use.

    If every option was used (a very short pool), any of them will do.
    """
    def sin_nombre(texto):
        return texto.replace(nombre_marca, "") if nombre_marca else texto

    nuevas = [o for o in opciones if sin_nombre(o) not in sin_nombre(ultima)]
    return random.choice(nuevas or opciones)


def construir_respuesta(texto_usuario: str, nombre: str, emocion: str, turno: int, continuidad: bool = False, aislamiento: bool = False, puente_recurrente: bool = False, hilo_frase: str = "", ultima_respuesta: str = ""):
    """Build a warm, natural reply for the current turn.

    V4: adds follow-up question variety and a soft bridge toward real human
    connection when an isolation signal was detected — never an alert.
    V5: when that signal keeps returning across days, the bridge shifts from
    "this sounds hard" to "I've noticed this comes back", still just an
    observation with an open invitation, never an instruction.
    V7: `hilo_frase` is an optional line that points back to something the
    person wrote on an earlier day. It replaces the random follow-up question,
    because it already ends in one.
    `ultima_respuesta` is the previous reply: no phrase used in it is picked
    again right away, so two turns in a row never sound the same.
    """

    # Used to compare replies without the name, which comes and goes at random
    nombre_marca = f", {nombre}" if nombre else ""

    # V2: occasionally use the person's name past the opening turn so it reads
    # like a friend talking, not a form addressing a user
    usar_nombre = nombre and (turno == 1 or random.random() < 0.35)
    nombre_frase = f", {nombre}" if usar_nombre else ""

    # First turn always opens space rather than reacting to emotion
    if turno == 1:
        if hilo_frase:
            # The thread already ends in an open question; a second one would be too much
            apertura = f"Thanks for sharing that{nombre_frase}. We can take it apart slowly, no rush. {hilo_frase}"
        else:
            apertura = (
                f"Would you like to tell me a bit more about that{nombre_frase}? "
                "We can take it apart slowly, no rush."
            )

        # The bridge must not be lost just because the signal came in the very first message
        if aislamiento:
            pool_puente = FRASES_PUENTE_RECURRENTE if puente_recurrente else FRASES_PUENTE
            apertura += " " + _elegir(pool_puente, ultima_respuesta, nombre_marca)

        return apertura, "neutral"

    # V2: four varied replies per emotion instead of V1's two, cutting down
    # on repetition and generic phrasing across a longer conversation
    respuestas = {
        "joy": [
            f"Sounds like something good happened today{nombre_frase}. I'm glad for you.",
            "There's a lot of light in what you're writing. It's nice to sit in this with you for a second.",
            f"I can feel the good mood in this{nombre_frase} — thank you for bringing it here.",
            "This is the kind of thing worth pausing on. It matters that you wanted to share it.",
        ],
        "sadness": [
            "What you're telling me feels heavy, like something that still hurts. You're not alone in this, even through a screen.",
            "This seems to touch you deeply. We can sit with it for a while, no rush.",
            f"I hear how much this weighs on you{nombre_frase}. I'm not going anywhere.",
            "Some things don't need fixing right away — just someone to hold them with you for a bit.",
        ],
        "anger": [
            "I can tell this is really bothering you. It's valid to feel that.",
            "Sounds like a really frustrating moment. You can let it out here without holding back.",
            f"This clearly got to you{nombre_frase}, and that's fair. Say whatever you need to.",
            "No need to soften it for me. Whatever this brought up, it can land here.",
        ],
        "goal": [
            "What you're saying sounds like an important goal for you.",
            f"I like how you're putting it{nombre_frase}, it feels like a clear objective.",
            "There's real intention behind this. It's good to hear you naming it out loud.",
            "This sounds like something you've actually been carrying for a while, not just a passing idea.",
        ],
        "reflection": [
            "I like how you're looking at this, you've clearly been thinking about it.",
            "What you're writing sounds like a solid reflection.",
            f"You're really turning this over, aren't you{nombre_frase}? I like following your thinking here.",
            "This sounds like one of those thoughts that keeps circling back until it's said out loud.",
        ],
        "moment": [
            "Seems like what happened left a mark on your day.",
            "Sounds like one of those moments that keeps replaying in your mind.",
            f"This clearly stuck with you{nombre_frase} — thank you for bringing it here instead of letting it just pass.",
            "There's something about this moment you're still holding onto. I'm glad you're telling me.",
        ],
        "neutral": [
            "I hear you. Whatever this is, I'm listening.",
            "Thanks for sharing this with me.",
            f"I'm here{nombre_frase}, whatever this ends up being about.",
            "Take your time with this — there's no rush to make it make sense right away.",
        ],
    }

    # V4: a small pool per emotion instead of one fixed line, so the
    # follow-up feels intentional rather than a repeated template
    preguntas = {
        "joy": [
            "What was the best part of it for you?",
            "What made today different from a regular day?",
        ],
        "sadness": [
            "Is there a piece of this you'd like to stay with a little longer?",
            "What would feel like a little relief right now, even a small one?",
        ],
        "goal": [
            "What would the very first step toward it look like?",
            "What's making this goal matter to you right now, specifically?",
        ],
        "reflection": [
            "What do you think this is trying to tell you?",
            "Is there a part of this you keep coming back to?",
        ],
        "moment": [
            "What do you think you'll remember most about it?",
            "Was there a moment inside the moment that stood out?",
        ],
        "neutral": [
            "What's sitting with you the most right now?",
            "Is there something underneath this you haven't said yet?",
        ],
    }

    # V2: acknowledges the thread instead of resetting when the same
    # feeling has already come up earlier in this same chat session
    frases_continuidad = [
        "This isn't the first time this has come up today — I'm glad you keep coming back to it with me.",
        "We keep circling back to this, and that's okay. I'm still here for it.",
        "This feels like something asking for more space today. Let's stay with it a little longer.",
    ]

    base = _elegir(respuestas.get(emocion, respuestas["neutral"]), ultima_respuesta, nombre_marca)

    # Layer in continuity if the same feeling resurfaced, otherwise sometimes
    # invite the person to go a little deeper into what they just shared
    if continuidad:
        base += " " + _elegir(frases_continuidad, ultima_respuesta, nombre_marca)
    elif preguntas.get(emocion) and not hilo_frase and random.random() < 0.5:
        base += " " + _elegir(preguntas[emocion], ultima_respuesta, nombre_marca)

    # V7: point back to something written on an earlier day, if there is one
    if hilo_frase:
        base += " " + hilo_frase

    # V4: the bridge is additive, on top of whatever was already built above —
    # it never replaces the emotional response itself. V5 picks the recurring
    # wording when the isolation signal has shown up across several days.
    if aislamiento:
        pool_puente = FRASES_PUENTE_RECURRENTE if puente_recurrente else FRASES_PUENTE
        base += " " + _elegir(pool_puente, ultima_respuesta, nombre_marca)

    return base, emocion