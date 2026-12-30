import streamlit as st

from utils.nov_idioma import fecha_corta, mes_y_anio, nombre_sentimiento, t
from utils.nov_memory import get_entries
from utils.nov_vistas import emociones_por_mes

# Nothing to fill in here: the feelings come from the chat, so this page only gives them back
st.title(t("emo.title"))
st.write(t("emo.intro"))

meses = emociones_por_mes(get_entries())

if not meses:
    st.info(t("emo.empty"))

for i, mes in enumerate(meses):
    nombre_mes = mes_y_anio(mes["anio"], mes["mes"]) if mes["anio"] else t("view.undated")
    with st.expander(t("emo.month", mes=nombre_mes, n=len(mes["mensajes"])), expanded=(i == 0)):
        # What shows up most that month, as a plain count
        st.markdown(" · ".join(f"**{nombre_sentimiento(e)}** {n}" for e, n in mes["conteo"]))
        for m in mes["mensajes"]:
            fecha = fecha_corta(m["fecha"]) if m["fecha"] else ""
            nota = f" ({t('emo.by_you')})" if m["anotada"] else ""
            st.caption(f"{fecha} · {nombre_sentimiento(m['emocion'])}{nota}")
            st.write(m["texto"])
