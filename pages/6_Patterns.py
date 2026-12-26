import html
import streamlit as st
from datetime import date
from utils.nov_memory import get_entries
from utils.nov_patterns import (
    temas_repetidos,
    palabras_que_vuelven,
    dias_con_aislamiento,
    MINIMO_DIAS_AISLAMIENTO,
    VENTANA_DIAS,
)
from utils.nov_mapa import (
    CHOSEN,
    SENTIMIENTOS,
    alrededor_de,
    conteo_por_origen,
    puntos_por_semana,
    temas_por_etapa,
)

# Page title
st.title("🪞 Know yourself")

st.write(
    "Want to get to know yourself a little more? I can show you what I've noticed "
    "in what you've shared with me. A mirror, not a verdict: what it means is up to you."
)

entradas = get_entries()
sentimientos = conteo_por_origen(entradas)

# A pattern needs some history behind it, so wait until there's enough to look at
if sum(f["total"] for f in sentimientos) < 5:
    st.info("Not enough here yet. Once you've shared a bit more, what keeps coming back will show up on this page.")
    st.stop()

# Nothing appears until the person asks for it
if not st.session_state.get("conocerme_abierto"):
    if st.button("Show me what you've noticed"):
        st.session_state["conocerme_abierto"] = True
        st.rerun()
    st.stop()

# Soft styles for the map. Colors only decorate: every dot has its name next to it.
st.markdown(
    """
<style>
.mapa-fila {display:flex; align-items:center; gap:0.9rem; margin:0.4rem 0;}
.mapa-semana {width:4.8rem; flex-shrink:0; font-size:0.85rem; opacity:0.7;}
.mapa-puntos {display:flex; flex-wrap:wrap; gap:0.4rem; align-items:center;}
.mp {width:1rem; height:1rem; border-radius:50%; display:inline-block; box-sizing:border-box;}
.mp.read {background:transparent !important; border:2px solid;}
.mapa-mas {font-size:0.8rem; opacity:0.7;}
.leyenda {display:flex; flex-wrap:wrap; gap:0.4rem 1.1rem; margin:0.6rem 0 0.2rem; font-size:0.85rem;}
.leyenda span {display:inline-flex; align-items:center; gap:0.35rem;}
.barra-fila {display:flex; align-items:center; gap:0.8rem; margin:0.4rem 0;}
.barra-nombre {width:5.5rem; flex-shrink:0; font-weight:600;}
.barra-pista {flex:1; height:0.7rem; border-radius:0.4rem; background:rgba(128,128,128,0.18); display:flex; overflow:hidden;}
.barra-cifra {width:9rem; flex-shrink:0; font-size:0.8rem; opacity:0.7;}
.chip {display:inline-block; border:2px solid; border-radius:1rem; padding:0.05rem 0.7rem; margin:0.15rem 0.3rem 0.15rem 0; font-size:0.85rem;}
.chip.neutro {border-color:rgba(128,128,128,0.5);}
.chip.leido {border-style:dashed;}
.cerca-texto {margin-top:0.7rem; font-weight:600;}
.cerca-fecha {font-weight:400; opacity:0.65; font-size:0.85rem;}
</style>
""",
    unsafe_allow_html=True,
)


def punto(emocion, origen, fecha):
    """One dot of the map: filled if the person chose it, a ring if it was read from words."""
    nombre, color = SENTIMIENTOS[emocion]
    clase = "mp" if origen == CHOSEN else "mp read"
    como = "you chose it" if origen == CHOSEN else "read from your words"
    return (
        f"<span class='{clase}' style='background:{color}; border-color:{color}' "
        f"title='{nombre} · {fecha.strftime('%b %d')} · {como}'></span>"
    )


# The map: one row per week, one dot per feeling written down
st.subheader("Your emotional map")
semanas = puntos_por_semana(entradas)
st.caption(
    "One dot for each feeling, week by week. A filled dot is one you chose on the "
    "Emotions page. A ring is one I read from your words, and I can get that wrong."
)
filas = []
for semana in semanas:
    puntos = "".join(punto(p["emocion"], p["origen"], p["fecha"]) for p in semana["puntos"])
    if semana["extra"]:
        puntos += f"<span class='mapa-mas'>+{semana['extra']} more</span>"
    filas.append(
        f"<div class='mapa-fila'><div class='mapa-semana'>{semana['lunes'].strftime('%b %d')}</div>"
        f"<div class='mapa-puntos'>{puntos}</div></div>"
    )
vistas = {p["emocion"] for semana in semanas for p in semana["puntos"]}
leyenda = "".join(
    f"<span><span class='mp' style='background:{SENTIMIENTOS[e][1]}'></span>{SENTIMIENTOS[e][0]}</span>"
    for e in SENTIMIENTOS
    if e in vistas
)
st.markdown("".join(filas) + f"<div class='leyenda'>{leyenda}</div>", unsafe_allow_html=True)

st.divider()

# How much each feeling has shown up, split by how it got here
st.subheader("What shows up most")
mayor = max(f["total"] for f in sentimientos)
barras = []
for fila in sentimientos:
    nombre, color = SENTIMIENTOS[fila["emocion"]]
    elegida = fila["elegidas"] / mayor * 100
    leida = fila["leidas"] / mayor * 100
    barras.append(
        f"<div class='barra-fila'><div class='barra-nombre'>{nombre}</div>"
        f"<div class='barra-pista'><div style='width:{elegida}%; background:{color}'></div>"
        f"<div style='width:{leida}%; background:{color}; opacity:0.35'></div></div>"
        f"<div class='barra-cifra'>{fila['elegidas']} chosen · {fila['leidas']} read</div></div>"
    )
st.markdown("".join(barras), unsafe_allow_html=True)

st.divider()

# Words that keep showing up in what was written, counted as they are
palabras = palabras_que_vuelven(entradas)
st.subheader("Words that come back")
if palabras:
    st.caption("Just a count of what you wrote, with no interpretation.")
    for palabra, veces, secciones in palabras:
        st.write(f"**{palabra}** · in {veces} entries, across {', '.join(secciones)}")
else:
    st.caption("No word has come back in three or more entries yet.")

st.divider()

# The same words, but inside each month, to see what a stretch was about
etapas = temas_por_etapa(entradas)
if etapas:
    st.subheader("Month by month")
    st.caption("Words that came back inside each month. Just a count, with no interpretation.")
    for etapa in etapas:
        mes = date(etapa["anio"], etapa["mes"], 1).strftime("%B %Y")
        chips = "".join(f"<span class='chip neutro'>{html.escape(p)}</span>" for p in etapa["palabras"])
        st.markdown(f"**{mes}**<br>{chips}", unsafe_allow_html=True)
    st.divider()

# What was written close in time to a goal or a moment
st.subheader("What was around")
st.caption(
    "The feelings you wrote down within three days of a goal or a moment. This is only "
    "what sat close together in time: it doesn't say one thing caused the other."
)
hay_algo = False
for seccion, titulo in (("goals", "Goals"), ("moments", "Moments")):
    for cerca in alrededor_de(entradas, seccion):
        if not cerca["sentimientos"]:
            continue
        hay_algo = True
        texto = cerca["texto"]
        texto = (texto[:80] + "…") if len(texto) > 80 else texto
        chips = ""
        for emocion, veces, elegidas in cerca["sentimientos"]:
            nombre, color = SENTIMIENTOS[emocion]
            clase = "chip" if elegidas else "chip leido"
            chips += f"<span class='{clase}' style='border-color:{color}'>{nombre} · {veces}</span>"
        st.markdown(
            f"<div class='cerca-texto'>{titulo}: {html.escape(texto)} "
            f"<span class='cerca-fecha'>· {cerca['fecha'].strftime('%b %d')}</span></div>{chips}",
            unsafe_allow_html=True,
        )
if not hay_algo:
    st.caption("No goal or moment has feelings written near it yet.")

st.divider()

# Tags that come back, and the places they appear in
temas = temas_repetidos(entradas)
st.subheader("Themes you named")
if temas:
    for tag, veces, secciones in temas:
        st.write(f"**{tag}** · {veces} times, in {', '.join(secciones)}")
else:
    st.caption("No theme has shown up more than once yet.")

# Only surfaces when feeling alone keeps returning across different days
dias = dias_con_aislamiento(entradas, date.today())
if len(dias) >= MINIMO_DIAS_AISLAMIENTO:
    st.divider()
    st.subheader("Something I've noticed")
    st.write(
        f"In the last {VENTANA_DIAS} days, you've mentioned having no one to talk to "
        f"on {len(dias)} different days. I'm only pointing it out. "
        "If it feels right, it might mean something to let someone in your life hear it too."
    )