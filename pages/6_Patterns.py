import streamlit as st
from datetime import date
from utils.nov_memory import get_entries
from utils.nov_patterns import (
    conteo_emociones,
    emocion_por_semana,
    temas_repetidos,
    palabras_que_vuelven,
    dias_con_aislamiento,
    MINIMO_DIAS_AISLAMIENTO,
    VENTANA_DIAS,
)

# Page title
st.title("🪞 Know yourself")

st.write(
    "Want to get to know yourself a little more? I can show you what I've noticed "
    "in what you've shared with me. A mirror, not a verdict: what it means is up to you."
)

entradas = get_entries()
conteo = conteo_emociones(entradas)

# A pattern needs some history behind it, so wait until there's enough to look at
if sum(conteo.values()) < 5:
    st.info("Not enough here yet. Once you've shared a bit more, what keeps coming back will show up on this page.")
    st.stop()

# Nothing appears until the person asks for it
if not st.session_state.get("conocerme_abierto"):
    if st.button("Show me what you've noticed"):
        st.session_state["conocerme_abierto"] = True
        st.rerun()
    st.stop()

# What shows up most across everything saved
st.subheader("What shows up most")
for emocion, veces in conteo.most_common():
    st.write(f"**{emocion.capitalize()}** · {veces}")

st.divider()

# Week by week, so it's easy to see how different stretches felt
st.subheader("Across the weeks")
semanas = emocion_por_semana(entradas)[:6]
for lunes, emocion, veces in semanas:
    st.write(f"Week of {lunes.strftime('%b %d')}: **{emocion}** came up most ({veces})")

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