"""Checks how a chat gets its name from the API engine, with a fake client (no key, no cost).
Run from the project root:

    python tests/probar_titulo.py

It works inside a temporary folder, so it never touches your Data/ folder.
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
    input_tokens, output_tokens = 200, 12


class Respuesta:
    def __init__(self, texto):
        self.content = [Bloque(texto)]
        self.usage = Uso()


class Mensajes:
    def __init__(self, respuestas):
        self.respuestas = list(respuestas)
        self.llamadas = []

    def create(self, **kw):
        self.llamadas.append(kw)
        r = self.respuestas.pop(0)
        if isinstance(r, Exception):
            raise r
        return Respuesta(r)


class ClienteFalso:
    def __init__(self, *respuestas):
        self.messages = Mensajes(respuestas)


with tempfile.TemporaryDirectory() as carpeta:
    os.chdir(carpeta)
    from utils.nov_api import MotorAPI, limpiar_titulo
    from utils.nov_gasto import gastado_mes
    from utils.nov_motor import MotorLocal

    def titular(salida, textos=("hoy estuve muy cansado en el trabajo",)):
        cliente = ClienteFalso(salida)
        motor = MotorAPI(MotorLocal(), cliente=cliente)
        return motor.titular(list(textos)), cliente, motor

    titulo, cliente, motor = titular("Cansancio por el trabajo")
    comprobar("devuelve el título del modelo", titulo == "Cansancio por el trabajo")
    llamada = cliente.messages.llamadas[0]
    comprobar("manda solo lo que escribió la persona, envuelto como datos",
              "hoy estuve muy cansado" in llamada["messages"][0]["content"] and "<messages>" in llamada["messages"][0]["content"])
    comprobar("pide un título de 3 a 5 palabras en el idioma de la respuesta",
              "3 to 5 words" in llamada["system"] and "{idioma_respuesta}" not in llamada["system"])
    comprobar("la llamada cuenta en el gasto del mes", gastado_mes() > 0)

    comprobar("quita comillas y punto final", limpiar_titulo('"Planes para las vacaciones."') == "Planes para las vacaciones")
    comprobar("quita comillas tipográficas", limpiar_titulo("\u00abMi familia\u00bb") == "Mi familia")
    comprobar("se queda con la primera línea", limpiar_titulo("Un día largo\nporque pasaron cosas") == "Un día largo")
    comprobar("rechaza un título demasiado largo", limpiar_titulo("Una conversación muy larga sobre muchísimas cosas distintas del día") is None)
    comprobar("rechaza más de 6 palabras", limpiar_titulo("uno dos tres cuatro cinco seis siete") is None)
    comprobar("rechaza una pregunta", limpiar_titulo("¿Por qué estoy cansado?") is None)
    comprobar("rechaza un diagnóstico en español", limpiar_titulo("Depresión por el trabajo") is None)
    comprobar("rechaza un diagnóstico en inglés", limpiar_titulo("Anxiety disorder at work") is None)
    comprobar("rechaza consejos", limpiar_titulo("Deberías descansar más") is None)
    comprobar("rechaza emojis y exclamaciones", limpiar_titulo("Un buen día 😀") is None and limpiar_titulo("Qué día!") is None)
    comprobar("rechaza vacío o nada", limpiar_titulo("") is None and limpiar_titulo(None) is None and limpiar_titulo("  \n ") is None)

    titulo, _, motor = titular("Depresión por el trabajo")
    comprobar("si el título rompe una regla, no se nombra el chat", titulo is None and motor.ultimo_error == "title broke a rule")

    cliente = ClienteFalso(RuntimeError("sin red"))
    motor = MotorAPI(MotorLocal(), cliente=cliente)
    comprobar("si la llamada falla, no pasa nada y no se nombra", motor.titular(["algo que escribí hoy"]) is None)

    cliente = ClienteFalso("nunca se usa")
    motor = MotorAPI(MotorLocal(), cliente=cliente)
    comprobar("sin nada que nombrar no llama a la API", motor.titular(["", "   "]) is None and cliente.messages.llamadas == [])

    comprobar("el motor local nunca nombra chats", MotorLocal().titular(["hola, hoy fue un día largo"]) is None)

    os.chdir(os.path.dirname(os.path.abspath(__file__)))

print()
if fallos:
    print(f"FALLARON {len(fallos)}:")
    for f in fallos:
        print(" -", f)
    sys.exit(1)
print("TODO BIEN")
