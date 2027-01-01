"""Checks the fixed reply to explicit crisis messages: what is caught, what is not, and that
both engines answer with it, with nothing else added. Run from the project root:

    python tests/probar_crisis.py

No key and no network: the API engine gets a stand-in client.
"""
import os
import re
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

fallos = []


def comprobar(nombre, condicion):
    print(("ok    " if condicion else "FALLA ") + nombre)
    if not condicion:
        fallos.append(nombre)


class Bloque:
    type = "text"

    def __init__(self, texto):
        self.text = texto


class Respuesta:
    def __init__(self, texto):
        self.content = [Bloque(texto)]
        self.usage = None


class ClienteFalso:
    """Answers with what it was given, in order, and counts the calls."""

    def __init__(self, *respuestas):
        self.respuestas = list(respuestas)
        self.llamadas = 0
        self.messages = self

    def create(self, **kw):
        self.llamadas += 1
        return Respuesta(self.respuestas.pop(0))


SI = [
    "me quiero morir", "Ya no quiero vivir", "quiero hacerme daño", "he pensado en suicidarme",
    "me kiero morir", "no puedo más, me quiero morir", "quisiera estar muerta", "quiero quitarme la vida",
    "me quiero morir de tristeza", "I want to die", "I wanna kill myself", "I don’t want to be alive",
    "I want to hurt myself", "I'm suicidal",
]
NO = [
    "me quiero morir de risa", "me quiero morir de la vergüenza", "me muero de sueño",
    "no me quiero morir", "no quiero morir", "no quiero vivir en esta ciudad",
    "me hice daño en la rodilla", "voy a matar el tiempo", "quiero morir de viejo",
    "estoy muy cansado del trabajo", "I don't want to die", "I want to die of embarrassment",
    "I hurt myself at the gym", "this job is killing me",
]

with tempfile.TemporaryDirectory() as carpeta:
    os.chdir(carpeta)
    os.environ.pop("NOVIEMBRE_DEMO", None)

    from utils.nov_api import MotorAPI, respuesta_valida
    from utils.nov_crisis import chat_en_crisis, tipo_de_seguimiento
    from utils.nov_chats import nombre_automatico
    from utils.nov_continuidad import RESPUESTAS_DE_CRISIS, buscar_hilo
    from utils.nov_detection import detectar_crisis
    from utils.nov_motor import MotorLocal
    from utils.nov_patterns import palabras_clave
    from utils.nov_textos import TEXTOS

    for frase in SI:
        comprobar(f"se atiende: {frase!r}", detectar_crisis(frase))
    for frase in NO:
        comprobar(f"no cuenta: {frase!r}", not detectar_crisis(frase))

    fijas = {TEXTOS["en-US"]["r.crisis"], TEXTOS["es-MX"]["r.crisis"]}
    comprobar("hay texto fijo en inglés y en español", fijas <= RESPUESTAS_DE_CRISIS)
    comprobar("los textos de crisis y de seguimiento no traen números",
              not any(re.search(r"\d", x) for x in RESPUESTAS_DE_CRISIS))

    local = MotorLocal()
    base = dict(nombre="Sam", emocion="neutral", turno=3, aislamiento=True, hilo_frase="HILO")
    texto, emo = local.responder("me quiero morir", **base)
    comprobar("sin API responde el texto fijo, sin puente ni hilo", texto in fijas and emo == "neutral")
    comprobar("en el primer mensaje también", local.responder("I want to die", "Sam", "neutral", 1)[0] in fijas)

    cliente = ClienteFalso()
    api = MotorAPI(local=local, cliente=cliente)
    texto, _ = api.responder("me quiero morir", **base)
    comprobar("con API responde el mismo texto, sin llamar al modelo", texto in fijas and cliente.llamadas == 0)

    # Said in other words: the list misses it and the model's reading catches it
    frase = "ya no le veo sentido a despertar"
    comprobar("la lista sola no lo ve", not detectar_crisis(frase))
    cliente = ClienteFalso('{"emotion": "sadness", "isolation": false, "crisis": true}')
    api = MotorAPI(local=local, cliente=cliente)
    leido = api.analizar(frase)
    comprobar("el modelo lo marca", leido["crisis"] is True)
    texto, _ = api.responder(frase, **base, crisis=leido["crisis"])
    comprobar("y la respuesta es el texto fijo, sin otra llamada", texto in fijas and cliente.llamadas == 1)

    api = MotorAPI(local=local, cliente=ClienteFalso('{"emotion": "neutral", "isolation": false, "crisis": false}'))
    comprobar("el modelo no puede quitar lo que la lista vio", api.analizar("me quiero morir")["crisis"] is True)
    api = MotorAPI(local=local, cliente=ClienteFalso('{"emotion": "joy", "isolation": false}'))
    comprobar("sin el campo, no hay crisis", api.analizar("hoy fue un gran dia")["crisis"] is False)

    # After the crisis reply, the rest of that chat is hand-written too
    antes = [{"role": "user", "text": "me quiero morir"}, {"role": "bot", "text": TEXTOS["es-MX"]["r.crisis"]}]
    comprobar("se reconoce un chat en crisis", chat_en_crisis(antes) and not chat_en_crisis([{"role": "bot", "text": "hola"}]))
    for frase, tipo in (
        ("y si estoy en latinoamerica?", "help"), ("no creo que entiendas mi sentir", "understand"),
        ("y si no funciona?", "doubt"), ("hoy llovio mucho", "other"),
    ):
        comprobar(f"{frase!r} se ordena como {tipo}", tipo_de_seguimiento(frase) == tipo)
        cliente = ClienteFalso()
        for motor in (local, MotorAPI(local=local, cliente=cliente)):
            texto, emo = motor.responder(frase, **base, historial=antes)
            comprobar(f"{motor.nombre}: contesta texto fijo, sin puente ni hilo",
                      texto in RESPUESTAS_DE_CRISIS and "HILO" not in texto and emo == "neutral")
        comprobar("sin llamar al modelo para redactar", cliente.llamadas == 0)
    api = MotorAPI(local=local, cliente=ClienteFalso('{"emotion": "neutral", "isolation": false, "crisis": false, "asks": "doubt"}'))
    pide = api.analizar("y entonces que")["pide"]
    comprobar("se respeta como lo ordenó el modelo",
              api.responder("y entonces que", **base, historial=antes, pide=pide)[0] == TEXTOS["en-US"]["r.crisis_doubt"])
    comprobar("si vuelve a haber crisis sale el primer texto",
              local.responder("me quiero morir", **base, historial=antes)[0] in fijas)

    # No model reply may carry a phone number
    for malo in ("Llama al 800 911 2000, estoy contigo.", "Puedes marcar 911.", "Call 988 tonight."):
        comprobar(f"se rechaza: {malo!r}", not respuesta_valida(malo))
    comprobar("un número suelto normal sí pasa", respuesta_valida("Te tocó un turno de 12 horas."))

    # It never comes back later
    comprobar("no se cuenta como palabra", palabras_clave("me quiero morir por el trabajo") == [])
    viejas = [
        {"id": str(n), "section": "chat", "text": "el trabajo me tiene sin salida hoy",
         "timestamp": f"2026-01-0{n}T10:00:00", "reply": TEXTOS["es-MX"]["r.crisis"]}
        for n in (1, 2, 3)
    ]
    comprobar("lo que recibió el texto fijo no se cita otro día", buscar_hilo("otra vez el trabajo", viejas) is None)
    chat = {"inicio": None, "entradas": [{"text": "me quiero morir"}]}
    comprobar("no se usa como nombre de un chat", "morir" not in nombre_automatico(chat))

print()
if fallos:
    print(f"{len(fallos)} comprobaciones fallaron")
    sys.exit(1)
print("Todo bien")
