import html
import streamlit as st
from datetime import date
from utils.nov_idioma import etiqueta_seccion, fecha_corta, mes_y_anio, nombre_sentimiento, t
from utils.nov_memory import get_entries
from utils.nov_patterns import (
    temas_repetidos,
    dias_con_aislamiento,
    MINIMO_DIAS_AISLAMIENTO,
    VENTANA_DIAS,
)
from utils.nov_mapa import (
    SENTIMIENTOS,
    alrededor_de,
    conteo_por_origen,
    puntos_por_semana,
    temas_por_etapa,
)

# Page title
st.title(t("pat.title"))

st.write(t("pat.intro"))

entradas = get_entries()
sentimientos = conteo_por_origen(entradas)

# A pattern needs some history behind it, so wait until there's enough to look at
if sum(f["total"] for f in sentimientos) < 5:
    st.info(t("pat.not_enough"))
    st.stop()

# Nothing appears until the person asks for it
if not st.session_state.get("conocerme_abierto"):
    if st.button(t("pat.show")):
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
.mapa-mas {font-size:0.8rem; opacity:0.7;}
.leyenda {display:flex; flex-wrap:wrap; gap:0.4rem 1.1rem; margin:0.6rem 0 0.2rem; font-size:0.85rem;}
.leyenda span {display:inline-flex; align-items:center; gap:0.35rem;}
.barra-fila {display:flex; align-items:center; gap:0.8rem; margin:0.4rem 0;}
.barra-nombre {width:5.5rem; flex-shrink:0; font-weight:600;}
.barra-pista {flex:1; height:0.7rem; border-radius:0.4rem; background:rgba(128,128,128,0.18); display:flex; overflow:hidden;}
.barra-cifra {width:9rem; flex-shrink:0; font-size:0.8rem; opacity:0.7;}
.chip {display:inline-block; border:2px solid; border-radius:1rem; padding:0.05rem 0.7rem; margin:0.15rem 0.3rem 0.15rem 0; font-size:0.85rem;}
.chip.neutro {border-color:rgba(128,128,128,0.5);}
.cerca-texto {margin-top:0.7rem; font-weight:600;}
.cerca-fecha {font-weight:400; opacity:0.65; font-size:0.85rem;}
</style>
""",
    unsafe_allow_html=True,
)


def punto(emocion, fecha):
    """One dot of the map, with its name and date on hover."""
    color = SENTIMIENTOS[emocion][1]
    nombre = nombre_sentimiento(emocion)
    return (
        f"<span class='mp' style='background:{color}; border-color:{color}' "
        f"title='{nombre} · {fecha_corta(fecha)}'></span>"
    )


# The map: one row per week, one dot per feeling written down
st.subheader(t("pat.map_title"))
semanas = puntos_por_semana(entradas)
st.caption(t("pat.map_caption"))
filas = []
for semana in semanas:
    puntos = "".join(punto(p["emocion"], p["fecha"]) for p in semana["puntos"])
    if semana["extra"]:
        puntos += f"<span class='mapa-mas'>{t('pat.more', n=semana['extra'])}</span>"
    filas.append(
        f"<div class='mapa-fila'><div class='mapa-semana'>{fecha_corta(semana['lunes'])}</div>"
        f"<div class='mapa-puntos'>{puntos}</div></div>"
    )
vistas = {p["emocion"] for semana in semanas for p in semana["puntos"]}
leyenda = "".join(
    f"<span><span class='mp' style='background:{SENTIMIENTOS[e][1]}'></span>{nombre_sentimiento(e)}</span>"
    for e in SENTIMIENTOS
    if e in vistas
)
st.markdown("".join(filas) + f"<div class='leyenda'>{leyenda}</div>", unsafe_allow_html=True)

st.divider()

# How much each feeling has shown up
st.subheader(t("pat.most_title"))
mayor = max(f["total"] for f in sentimientos)
barras = []
for fila in sentimientos:
    color = SENTIMIENTOS[fila["emocion"]][1]
    nombre = nombre_sentimiento(fila["emocion"])
    ancho = fila["total"] / mayor * 100
    barras.append(
        f"<div class='barra-fila'><div class='barra-nombre'>{nombre}</div>"
        f"<div class='barra-pista'><div style='width:{ancho}%; background:{color}'></div></div>"
        f"<div class='barra-cifra'>{t('pat.bar_one') if fila['total'] == 1 else t('pat.bar', n=fila['total'])}</div></div>"
    )
st.markdown("".join(barras), unsafe_allow_html=True)

st.divider()

# The same words, but inside each month, to see what a stretch was about
etapas = temas_por_etapa(entradas)
if etapas:
    st.subheader(t("pat.month_title"))
    st.caption(t("pat.month_caption"))
    for etapa in etapas:
        mes = mes_y_anio(etapa["anio"], etapa["mes"])
        chips = "".join(f"<span class='chip neutro'>{html.escape(p)}</span>" for p in etapa["palabras"])
        st.markdown(f"**{mes}**<br>{chips}", unsafe_allow_html=True)
    st.divider()

# One section for what the person named: the themes they tagged, and the feelings written
# close in time to a goal or a moment
st.subheader(t("pat.around_title"))
st.caption(t("pat.around_caption"))

temas = temas_repetidos(entradas)
for tag, veces, secciones in temas:
    st.write(t("pat.themes_item", tag=tag, veces=veces, secciones=", ".join(etiqueta_seccion(s) for s in secciones)))

hay_algo = False
for seccion, titulo in (("goals", etiqueta_seccion("goals")), ("moments", etiqueta_seccion("moments"))):
    for cerca in alrededor_de(entradas, seccion):
        if not cerca["sentimientos"]:
            continue
        hay_algo = True
        texto = cerca["texto"]
        texto = (texto[:80] + "…") if len(texto) > 80 else texto
        chips = ""
        for emocion, veces, _elegidas in cerca["sentimientos"]:
            color = SENTIMIENTOS[emocion][1]
            nombre = nombre_sentimiento(emocion)
            chips += f"<span class='chip' style='border-color:{color}'>{nombre} · {veces}</span>"
        st.markdown(
            f"<div class='cerca-texto'>{titulo}: {html.escape(texto)} "
            f"<span class='cerca-fecha'>· {fecha_corta(cerca['fecha'])}</span></div>{chips}",
            unsafe_allow_html=True,
        )
if not temas and not hay_algo:
    st.caption(t("pat.around_none"))

# Only surfaces when feeling alone keeps returning across different days
dias = dias_con_aislamiento(entradas, date.today())
if len(dias) >= MINIMO_DIAS_AISLAMIENTO:
    st.divider()
    st.subheader(t("pat.notice_title"))
    st.write(t("pat.notice", dias_ventana=VENTANA_DIAS, dias=len(dias)))
