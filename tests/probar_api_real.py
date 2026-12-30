"""One REAL call to Claude, to check the key, the SDK and the model name work.
Run it yourself from the project root, with your key already set:

    python tests/probar_api_real.py

It spends about one US cent. It is not part of the automatic checks, because
it needs the internet and a key. It works inside a temporary folder, so it
never touches your Data/ folder.
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

if not os.environ.get("ANTHROPIC_API_KEY"):
    sys.exit("No ANTHROPIC_API_KEY found. Run: source ~/.zshrc")

try:
    import anthropic
except ImportError:
    sys.exit("The SDK is missing. Run: pip install anthropic")

from utils.nov_api import MODELO, MotorAPI
from utils.nov_motor import MotorLocal

print(f"Model: {MODELO}")

# 1. A bare call, so any problem shows up with its real message
try:
    cliente = anthropic.Anthropic(timeout=20, max_retries=0)
    r = cliente.messages.create(
        model=MODELO, max_tokens=20, messages=[{"role": "user", "content": "Say OK"}]
    )
    print("Bare call: ok ->", r.content[0].text.strip())
except Exception as error:
    sys.exit(f"Bare call failed: {type(error).__name__}: {error}")

# 2. Through the engine, the way the app uses it
with tempfile.TemporaryDirectory() as carpeta:
    os.chdir(carpeta)
    motor = MotorAPI(local=MotorLocal())

    frase = "estoy furioso con mi jefe, me hizo quedarme horas extra otra vez"
    lectura = motor.analizar(frase)
    print("Reading:", lectura, "| problem:", motor.ultimo_error)

    texto, emocion = motor.responder(
        frase, "Mike", lectura["emocion"], 1, historial=[]
    )
    print("Reply  :", texto)
    print("Color  :", emocion, "| problem:", motor.ultimo_error)
    if motor.ultimo_rechazo:
        print("Rejected:", motor.ultimo_rechazo)

    from utils.nov_gasto import gastado_mes
    print(f"Spent in this check: ${gastado_mes():.4f}")

if lectura["motor"] != "api":
    sys.exit("The reading fell back to local rules: see the problem above.")
print("All good: the API engine works with your key.")