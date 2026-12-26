"""Checks the data behind the emotional map on Know yourself. Run from the
project root:

    python tests/probar_mapa.py
"""
import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.nov_mapa import alrededor_de, conteo_por_origen, puntos_por_semana, temas_por_etapa

fallos = []


def comprobar(nombre, condicion):
    print(("ok    " if condicion else "FALLA ") + nombre)
    if not condicion:
        fallos.append(nombre)


def entrada(dia, seccion, texto, emocion=None, **extra):
    e = {"id": f"{seccion}-{dia}-{texto[:6]}", "timestamp": f"2026-{dia}T10:00:00",
         "section": seccion, "text": texto, "tags": []}
    if emocion:
        e["detected_emotion"] = emocion
    e.update(extra)
    return e


entradas = [
    entrada("12-01", "emotions", "me siento mal", "sad"),
    entrada("12-02", "chat", "estoy muy triste hoy", "sadness"),
    entrada("12-02", "chat", "quiero cambiar mi trabajo pronto", "goal"),       # a message type, not a feeling
    entrada("12-03", "emotions", "dia tranquilo", "at peace"),
    entrada("12-03", "goals", "ahorrar para el viaje", None),
    entrada("12-10", "chat", "el trabajo me tiene cansado", "tired"),
    entrada("12-11", "chat", "otra vez el trabajo me cansa", "tired"),
    entrada("12-12", "moments", "cena con la familia", None),
    entrada("12-12", "emotions", "feliz con ellos", "happy"),
    # a copy kept from the chat must not weigh twice
    entrada("12-02", "emotions", "estoy muy triste hoy", "sadness", from_chat="chat-12-02-estoy "),
]

# --- the map only holds feelings, and tells chosen from read
filas = {f["emocion"]: f for f in conteo_por_origen(entradas)}
comprobar("reflexión, meta y momento no cuentan como sentimientos", not ({"goal", "reflection", "moment"} & set(filas)))
comprobar("'sad' elegida y 'sadness' leída se unen en sadness", filas["sadness"]["elegidas"] == 1 and filas["sadness"]["leidas"] == 1)
comprobar("la copia guardada del chat no cuenta doble", filas["sadness"]["total"] == 2)
comprobar("'happy' se une con joy", filas["joy"]["total"] == 1)
comprobar("ordena de más a menos frecuente", conteo_por_origen(entradas)[0]["total"] >= conteo_por_origen(entradas)[-1]["total"])

# --- weeks
semanas = puntos_por_semana(entradas)
comprobar("las semanas van de la más nueva a la más vieja", [s["lunes"] for s in semanas] == sorted([s["lunes"] for s in semanas], reverse=True))
comprobar("un punto por sentimiento, sin copias", sum(len(s["puntos"]) for s in semanas) == 6)
comprobar("los puntos llevan su origen", {p["origen"] for s in semanas for p in s["puntos"]} == {"chosen", "read"})
muchas = [entrada("12-01", "chat", f"mensaje {i} de prueba", "sadness", id=f"x{i}") for i in range(40)]
s = puntos_por_semana(muchas, maximo_por_semana=30)[0]
comprobar("recorta las semanas muy llenas y dice cuántos faltan", len(s["puntos"]) == 30 and s["extra"] == 10)

# --- themes by month
etapas = temas_por_etapa(entradas)
comprobar("la palabra que vuelve dentro del mes aparece", etapas and "trabajo" in etapas[0]["palabras"])

# --- what was around goals and moments
meta = alrededor_de(entradas, "goals")[0]
nombres = {emo for emo, _, _ in meta["sentimientos"]}
comprobar("alrededor de la meta salen los sentimientos de ±3 días", nombres == {"sadness", "at peace"})
comprobar("no cuenta lo que quedó lejos en el tiempo", "tired" not in nombres)
momento = alrededor_de(entradas, "moments")[0]
comprobar("alrededor del momento sale lo cercano", {emo for emo, _, _ in momento["sentimientos"]} == {"joy", "tired"})
comprobar("lo más repetido cerca va primero", momento["sentimientos"][0][0] == "tired" and momento["sentimientos"][0][1] == 2)

print()
print("TODO BIEN" if not fallos else f"{len(fallos)} FALLA(S)")
sys.exit(1 if fallos else 0)
