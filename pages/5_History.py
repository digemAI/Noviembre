import streamlit as st
from utils.nov_memory import get_entries, update_entry
from utils.nov_detection import detectar_emocion, detectar_aislamiento
from utils.sqlite_store import actualizar_texto


def guardar_edicion(entrada, nuevo_texto):
    """Save an edited entry and refresh anything derived from its text."""
    recalculado = {}

    # Only chat entries get their emotion and isolation signal detected from the text.
    # In Emotions the person picks the feeling themselves, so it stays untouched.
    if entrada.get("section") == "chat":
        recalculado = {
            "detected_emotion": detectar_emocion(nuevo_texto),
            "isolation_signal": detectar_aislamiento(nuevo_texto),
        }

    # Update the JSON memory first, then mirror the new text in the SQLite log
    resultado = update_entry(entrada["id"], nuevo_texto, recalculado)
    if resultado:
        seccion, texto_anterior = resultado
        actualizar_texto(seccion, texto_anterior, nuevo_texto)


# Page title
st.title("🗂️ History")

st.write("Look back at what you've shared with Noviembre, organized the way you want to read it.")

# Let the person choose which kind of entry they want to revisit
filtro = st.selectbox(
    "What would you like to revisit?",
    ["Everything", "Emotions", "Reflections", "Goals", "Moments", "Chat"],
)

mapa_filtro = {
    "Everything": None,
    "Emotions": "emotions",
    "Reflections": "reflections",
    "Goals": "goals",
    "Moments": "moments",
    "Chat": "chat",
}

section = mapa_filtro[filtro]
entradas = get_entries(section)

# Show the most recent entries first so it's easy to pick up where you left off
entradas = sorted(entradas, key=lambda e: e.get("timestamp", ""), reverse=True)

if not entradas:
    st.info("Nothing here yet — once you start writing, it'll show up in this timeline.")
else:
    ultimo_dia = None
    for entrada in entradas:
        timestamp = entrada.get("timestamp", "")
        fecha = timestamp.split("T")[0] if "T" in timestamp else timestamp
        hora = timestamp.split("T")[1] if "T" in timestamp else ""

        # Group entries under a date header whenever the day changes,
        # so loose memories read as a personal timeline instead of a flat list
        if fecha != ultimo_dia:
            st.subheader(fecha)
            ultimo_dia = fecha

        etiqueta_seccion = entrada.get("section", "entry").capitalize()

        texto = entrada.get("text", "")
        if not isinstance(texto, str):
            texto = str(texto)
        texto = texto.strip()

        # Entries saved before ids existed can be read but not edited
        entry_id = entrada.get("id")
        clave_edicion = f"editing_{entry_id}"
        clave_texto = f"text_{entry_id}"
        editando = bool(entry_id) and st.session_state.get(clave_edicion, False)

        with st.container():
            st.markdown(f"**{etiqueta_seccion}** · {hora}")

            if editando:
                # Let the person fix the text, then save it or back out without changes
                nuevo = st.text_area(
                    "Edit this entry",
                    value=texto,
                    key=clave_texto,
                    label_visibility="collapsed",
                )

                col_guardar, col_cancelar, _ = st.columns([1, 1, 4])

                if col_guardar.button("Save", key=f"save_{entry_id}"):
                    nuevo = nuevo.strip()
                    if not nuevo:
                        st.warning("An entry can't be empty. Cancel to keep the original.")
                    else:
                        if nuevo != texto:
                            guardar_edicion(entrada, nuevo)
                        st.session_state[clave_edicion] = False
                        st.session_state.pop(clave_texto, None)
                        st.rerun()

                if col_cancelar.button("Cancel", key=f"cancel_{entry_id}"):
                    st.session_state[clave_edicion] = False
                    st.session_state.pop(clave_texto, None)
                    st.rerun()
            else:
                st.write(texto)
                if entry_id and st.button("Edit", key=f"edit_{entry_id}"):
                    st.session_state[clave_edicion] = True
                    st.rerun()

            # Surface whatever extra context this entry was saved with,
            # so the reader connects the feeling to what was going on
            emocion = entrada.get("detected_emotion") or entrada.get("mood")
            tags = entrada.get("tags")
            importancia = entrada.get("importance")

            detalles = []
            if emocion:
                detalles.append(f"feeling: {emocion}")
            if tags:
                detalles.append(f"tags: {', '.join(tags)}")
            if importancia is not None:
                detalles.append(f"importance: {importancia}/10")

            # Make edits visible, so the past never changes without a trace
            editada = entrada.get("edited_at")
            if editada:
                detalles.append(f"edited {editada.split('T')[0]}")
            if not entry_id:
                detalles.append("older entry, can't be edited")

            if detalles:
                st.caption(" · ".join(detalles))

            st.divider()
