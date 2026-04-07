import streamlit as st
import pandas as pd

from config import (
    API_KEY, DEFAULT_KEYWORDS, DEFAULT_TITULO, DEFAULT_DIAS,
    DIAS_OPCIONES, IDIOMAS, MAX_ARTICULOS,
)
from data_loader import build_date_range, fetch_articles
from analysis import (
    aplicar_vader, resumen_estadistico,
    proporciones_categoria, sentimiento_por_keyword, sentimiento_por_dia,
)
from charts import fig_panel_principal, fig_evolucion_diaria

# ─────────────────────────────────────────────
#  Página
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Sentiment Analyzer",
    page_icon="🧠",
    layout="wide",
)

st.title("🧠 Analizador de Sentimiento de Noticias")
st.caption("Análisis de titulares en tiempo real usando NewsAPI + VADER.")

# ─────────────────────────────────────────────
#  Sidebar
# ─────────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ Parámetros")

    api_key = st.text_input(
        "NewsAPI Key",
        value=API_KEY,
        type="password",
        help="Obtené una gratis en https://newsapi.org",
    )

    titulo = st.text_input("Título del análisis", value=DEFAULT_TITULO)

    keywords_raw = st.text_area(
        "Keywords (una por línea)",
        value="\n".join(DEFAULT_KEYWORDS),
        height=120,
    )
    keywords = [k.strip() for k in keywords_raw.splitlines() if k.strip()]

    dias = st.selectbox("Días de retroceso", DIAS_OPCIONES, index=1)

    idioma_label = st.selectbox("Idioma", list(IDIOMAS.keys()))
    idioma = IDIOMAS[idioma_label]

    st.divider()
    mostrar_titulares = st.toggle("Mostrar tabla de titulares", value=True)
    mostrar_evolucion = st.toggle("Mostrar evolución diaria", value=True)

    ejecutar = st.button("🔍 Analizar", use_container_width=True, type="primary")

# ─────────────────────────────────────────────
#  Estado inicial
# ─────────────────────────────────────────────
if "df_resultado" not in st.session_state:
    st.session_state.df_resultado = None

if not ejecutar and st.session_state.df_resultado is None:
    st.info("Configurá los parámetros en el sidebar y presioná **Analizar**.")
    st.stop()

# ─────────────────────────────────────────────
#  Descarga y análisis
# ─────────────────────────────────────────────
if ejecutar:
    if not api_key or api_key == "TU_API_KEY_AQUI":
        st.error("Ingresá una API Key válida de NewsAPI en el sidebar.")
        st.stop()
    if not keywords:
        st.error("Ingresá al menos una keyword.")
        st.stop()

    fecha_inicio, fecha_fin = build_date_range(dias)

    with st.spinner(f"Descargando titulares ({fecha_inicio} → {fecha_fin})..."):
        df_raw, errores = fetch_articles(
            keywords, api_key, fecha_inicio, fecha_fin, idioma, MAX_ARTICULOS
        )

    if errores:
        for e in errores:
            st.warning(f"⚠️ Error en keyword {e}")

    if df_raw.empty:
        st.error("No se encontraron artículos. Revisá las keywords o la API Key.")
        st.stop()

    with st.spinner("Analizando sentimiento con VADER..."):
        df = aplicar_vader(df_raw)

    if df.empty:
        st.error("No quedaron titulares tras el análisis. Intentá con otras keywords.")
        st.stop()

    st.session_state.df_resultado  = df
    st.session_state.fecha_inicio  = fecha_inicio
    st.session_state.fecha_fin     = fecha_fin
    st.session_state.titulo        = titulo

# Recuperar del estado
df           = st.session_state.df_resultado
fecha_inicio = st.session_state.fecha_inicio
fecha_fin    = st.session_state.fecha_fin
titulo_graf  = st.session_state.titulo

# ─────────────────────────────────────────────
#  Métricas
# ─────────────────────────────────────────────
stats = resumen_estadistico(df)
proporciones = proporciones_categoria(df)
sent_kw      = sentimiento_por_keyword(df)
sent_dia     = sentimiento_por_dia(df)

col1, col2, col3, col4 = st.columns(4)
col1.metric("📰 Titulares analizados", stats["n_titulares"])
col2.metric("📊 Sentimiento medio",    f"{stats['media']:.3f}")
col3.metric("📉 Mediana",              f"{stats['mediana']:.3f}")
col4.metric("〰️ Desviación estándar",  f"{stats['std']:.3f}")

st.divider()

# ─────────────────────────────────────────────
#  Panel principal
# ─────────────────────────────────────────────
st.subheader("📊 Panel de análisis")
st.pyplot(
    fig_panel_principal(df, proporciones, sent_kw, titulo_graf, fecha_inicio, fecha_fin),
    width="stretch",
)

# ─────────────────────────────────────────────
#  Evolución diaria
# ─────────────────────────────────────────────
if mostrar_evolucion and len(sent_dia) > 1:
    st.subheader("📅 Evolución diaria del sentimiento")
    st.pyplot(fig_evolucion_diaria(sent_dia), width="stretch")

# ─────────────────────────────────────────────
#  Tabla de titulares
# ─────────────────────────────────────────────
if mostrar_titulares:
    st.subheader("📋 Titulares analizados")

    # Filtros inline
    cat_filtro = st.multiselect(
        "Filtrar por categoría",
        options=["Positivo", "Neutro", "Negativo"],
        default=["Positivo", "Neutro", "Negativo"],
    )
    kw_filtro = st.multiselect(
        "Filtrar por keyword",
        options=df["keyword"].unique().tolist(),
        default=df["keyword"].unique().tolist(),
    )

    df_filtrado = df[
        df["categoria"].isin(cat_filtro) &
        df["keyword"].isin(kw_filtro)
    ][["date", "keyword", "media", "title", "sentimiento", "categoria"]]

    st.dataframe(
        df_filtrado.style.background_gradient(
            cmap="RdYlGn", subset=["sentimiento"], vmin=-1, vmax=1
        ),
        width="stretch",
    )

    # Descarga como CSV
    csv = df_filtrado.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Descargar CSV",
        data=csv,
        file_name=f"sentimiento_{titulo_graf.replace(' ', '_')}_{fecha_inicio}_{fecha_fin}.csv",
        mime="text/csv",
    )
