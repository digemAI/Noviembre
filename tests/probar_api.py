"""Checks the API engine with a fake client, so it spends nothing and needs no key.
Run from the project root:

    python tests/probar_api.py

It works inside a temporary folder, so it never touches your Data/ folder.
What it cannot check is the real call to Claude: for that, see probar_api_real.py.
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

fallos = []


def comprobar(nombre, condicion):
    print(("ok    " if condicion else "FALLA ") + nombre)
    if not condicion:
        fallos.append(nombre)


class Bloque:
    type = "text"

    def __init__(self, texto):
        self.text = texto


class Uso:
    def __init__(self, entrada, salida):
        self.input_tokens, self.output_tokens = entrada, salida


class Respuesta:
    def __init__(self, texto, entrada=1000, salida=100):
        self.content = [Bloque(texto)]
        self.usage = Uso(entrada, salida)


class Mensajes:
    """Answers with what it was given, in order. An Exception in the list is raised."""

    def __init__(self, respuestas):
        self.respuestas = list(respuestas)
        self.llamadas = []

    def create(self, **kw):
        self.llamadas.append(kw)
        r = self.respuestas.pop(0)
        if isinstance(r, Exception):
            raise r
        return Respuesta(r) if isinstance(r, str) else r


class ClienteFalso:
    def __init__(self, *respuestas):
        self.messages = Mensajes(respuestas)


with tempfile.TemporaryDirectory() as carpeta:
    os.chdir(carpeta)
    os.environ.pop("NOVIEMBRE_TOPE_USD", None)

    from utils import nov_motor
    from utils.nov_ajustes import api_aceptada, guardar_api_aceptada
    from utils.nov_api import MODELO, MotorAPI, respuesta_valida
    from utils.nov_gasto import costo, gastado_mes, hay_presupuesto, registrar
    from utils.nov_motor import MotorLocal
    from utils.nov_respuestas import FRASES_PUENTE, FRASES_PUENTE_RECURRENTE

    local = MotorLocal()

    def motor(*respuestas):
        cliente = ClienteFalso(*respuestas)
        return MotorAPI(local, cliente=cliente), cliente

    # --- consent and which engine is chosen
    comprobar("la API empieza apagada", api_aceptada() is False)
    comprobar("apagada, se usa el motor local", nov_motor.estado_api() == "off" and nov_motor.obtener_motor().nombre == "local")
    guardar_api_aceptada(True)
    comprobar("el consentimiento se guarda", api_aceptada() is True)
    nov_motor.api_disponible = lambda: False
    comprobar("aceptada pero sin llave, se usa el local", nov_motor.estado_api() == "sin_llave" and nov_motor.obtener_motor().nombre == "local")
    nov_motor.api_disponible = lambda: True
    comprobar("aceptada y con llave, se usa la API", nov_motor.estado_api() == "activa" and nov_motor.obtener_motor().nombre == "api")
    guardar_api_aceptada(False)
    comprobar("al apagarla vuelve al local", nov_motor.obtener_motor().nombre == "local")

    # --- reading a message
    m, c = motor('{"emotion": "anger", "isolation": false}')
    r = m.analizar("estoy furioso con mi jefe")
    comprobar("lee la emoción que da el modelo", r["emocion"] == "anger" and r["motor"] == "api")
    comprobar("pide el modelo correcto y sin parámetros extra", c.messages.llamadas[0]["model"] == MODELO
              and "temperature" not in c.messages.llamadas[0])

    m, _ = motor('```json\n{"emotion": "joy", "isolation": false}\n```')
    comprobar("entiende la respuesta aunque venga entre comillas de código", m.analizar("hoy fue un gran dia")["emocion"] == "joy")

    m, _ = motor("no sé qué decir")
    r = m.analizar("estoy furioso")
    comprobar("una respuesta ilegible cae al lector local", r["motor"] == "local" and m.ultimo_error == "unreadable answer")

    m, _ = motor('{"emotion": "excited", "isolation": false}')
    comprobar("una etiqueta inventada cae al lector local", m.analizar("hola")["motor"] == "local")

    m, _ = motor('{"emotion": "sadness", "isolation": false}')
    comprobar("si el modelo no ve aislamiento pero la regla literal sí, cuenta",
              m.analizar("no tengo con quien desahogarme")["aislamiento"] is True)

    m, _ = motor(TimeoutError("lento"))
    r = m.analizar("hoy fue un dia largo")
    comprobar("un fallo de red no rompe nada y usa el local", r["motor"] == "local" and m.ultimo_error.startswith("TimeoutError"))

    # --- the reply
    base = dict(texto="hoy me peleé con mi hermano", nombre="Mike", emocion="anger", turno=2)
    m, _ = motor("That sounds heavy, a fight with your brother. What stayed with you most?")
    texto, emo = m.responder(**base)
    comprobar("devuelve la respuesta del modelo y su emoción", texto.startswith("That sounds heavy") and emo == "anger")

    for mala, motivo in [
        ("You should call him and apologize.", "un consejo con should"),
        ("It sounds like depression to me.", "un diagnóstico"),
        ("Maybe a therapist could help.", "mandar a terapia"),
        ("I'm so sorry!", "signos de exclamación"),
        ("That sounds hard 😔", "emojis"),
        ("What happened? And why now?", "dos preguntas"),
        ("x" * 700, "una respuesta larguísima"),
    ]:
        m, _ = motor(mala)
        texto, _ = m.responder(**base)
        comprobar(f"se descarta: {motivo}", mala not in texto and m.ultimo_error == "reply broke a rule")

    m, _ = motor(RuntimeError("caído"))
    texto, emo = m.responder(**base)
    comprobar("si la API falla, responde el local igual", isinstance(texto, str) and len(texto) > 0)

    # --- what the code adds, never the model
    hilo = "You brought up “hermano” back on Dec 20, too. Is that still with you?"
    m, c = motor("That sounds heavy.")
    texto, _ = m.responder(**base, hilo_frase=hilo)
    comprobar("el hilo lo agrega el código después de la respuesta", texto == f"That sounds heavy. {hilo}")
    comprobar("al modelo se le pide no preguntar si va el hilo", "another sentence will be added" in c.messages.llamadas[0]["system"])

    m, _ = motor("That sounds heavy. Do you want to say more?")
    texto, _ = m.responder(**base, hilo_frase=hilo)
    comprobar("si el modelo pregunta y va el hilo, se descarta (no dos preguntas)", "Do you want to say more" not in texto)

    m, _ = motor("It sounds lonely.")
    texto, _ = m.responder(**base, aislamiento=True)
    comprobar("el puente lo pone el código, con sus frases fijas", any(f in texto for f in FRASES_PUENTE))
    m, _ = motor("It sounds lonely.")
    texto, _ = m.responder(**base, aislamiento=True, puente_recurrente=True)
    comprobar("el puente recurrente usa sus frases", any(f in texto for f in FRASES_PUENTE_RECURRENTE))

    # --- what is sent
    historial = []
    for i in range(10):
        historial.append({"role": "user", "text": f"mensaje {i}"})
        historial.append({"role": "bot", "text": f"respuesta {i}"})
    m, c = motor("That sounds heavy.")
    m.responder(**base, historial=historial, ultima_respuesta="Before.")
    enviados = c.messages.llamadas[0]["messages"]
    comprobar("solo se mandan los últimos turnos de este chat", len(enviados) <= 7)
    comprobar("empieza con la persona y alterna", enviados[0]["role"] == "user"
              and all(enviados[i]["role"] != enviados[i + 1]["role"] for i in range(len(enviados) - 1)))
    comprobar("el mensaje nuevo va al final", enviados[-1]["content"].endswith("hoy me peleé con mi hermano"))
    comprobar("no se manda nada que no sea este chat", "mensaje 0" not in str(enviados))
    comprobar("se le dice que no repita la respuesta anterior", "Before." in c.messages.llamadas[0]["system"])

    # --- spending and the limit
    gasto = gastado_mes()
    comprobar("cada llamada queda registrada en el gasto", gasto > 0)
    comprobar("el costo usa $2 y $10 por millón", abs(costo(1_000_000, 1_000_000) - 12.0) < 1e-9)
    comprobar("con poco gasto sigue habiendo presupuesto", hay_presupuesto())
    registrar(2_000_000, 0)   # about $4 more
    comprobar("al llegar al tope ya no hay presupuesto", not hay_presupuesto())
    m, c = motor('{"emotion": "joy", "isolation": false}')
    r = m.analizar("hoy fue un gran dia")
    comprobar("sin presupuesto no se llama a la API y se usa el local",
              c.messages.llamadas == [] and r["motor"] == "local" and m.ultimo_error == "monthly limit")
    guardar_api_aceptada(True)
    comprobar("sin presupuesto el motor elegido es el local", nov_motor.estado_api() == "tope" and nov_motor.obtener_motor().nombre == "local")

    comprobar("respuesta_valida acepta una respuesta normal", respuesta_valida("That sounds like a long day. What was the hardest part?"))

print()
print("TODO BIEN" if not fallos else f"{len(fallos)} fallo(s)")
sys.exit(1 if fallos else 0)