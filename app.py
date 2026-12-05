"""Dashboard do VagaScope.

Uso:
    streamlit run app.py
"""

from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

RAIZ = Path(__file__).parent
PASTA = RAIZ / "dados" / "processado"
LOGO = RAIZ / "assets" / "logo.png"

ROXO = "#A855F7"

st.set_page_config(page_title="VagaScope", page_icon=str(RAIZ / "assets" / "favicon.png"), layout="wide")
st.logo(str(LOGO))

# Estilo divertido: fonte arredondada, título em degradê e cartões roxos
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=Nunito:wght@400;600;700&display=swap');
    html, body, [class*="css"], .stMarkdown, p, label { font-family: 'Nunito', sans-serif; }
    h1, h2, h3 { font-family: 'Fredoka', sans-serif !important; letter-spacing: .3px; }
    .vs-titulo {
        font-family: 'Fredoka', sans-serif; font-size: 3.2rem; font-weight: 700; line-height: 1.1;
        background: linear-gradient(90deg, #F0ABFC, #C084FC 45%, #8B5CF6);
        -webkit-background-clip: text; background-clip: text; color: transparent; margin: 0;
    }
    .vs-sub { color: #D8B4FE; font-size: 1.05rem; margin-top: .3rem; }
    [data-testid="stMetric"] {
        background: linear-gradient(135deg, #3B2470, #2A1B4D);
        border: 1px solid #6D28D9; border-radius: 18px; padding: 16px 20px;
        box-shadow: 0 4px 18px rgba(168, 85, 247, .18);
    }
    [data-testid="stMetricValue"] { color: #F0ABFC; font-family: 'Fredoka', sans-serif; }
    [data-testid="stSidebar"] { border-right: 1px solid #4C1D95; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def carregar():
    vagas = pd.read_csv(PASTA / "vagas.csv")
    habilidades = pd.read_csv(PASTA / "habilidades.csv")
    return vagas, habilidades


if not (PASTA / "vagas.csv").exists():
    st.warning("Ainda não há dados. Rode `python -m vagascope.coleta` e `python -m vagascope.processamento`.")
    st.stop()

vagas, habilidades = carregar()

col_logo, col_titulo = st.columns([1, 9], vertical_alignment="center")
with col_logo:
    st.image(str(LOGO), width=96)
with col_titulo:
    st.markdown('<p class="vs-titulo">VagaScope</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="vs-sub">✨ O raio-X do mercado de tecnologia no Brasil: dados, desenvolvimento e infra, '
        'com vagas públicas da Gupy atualizadas todo dia.</p>',
        unsafe_allow_html=True,
    )

# Filtros
with st.sidebar:
    st.header("🔎 Filtros")
    areas = st.multiselect("Área", sorted(vagas["area"].unique()), placeholder="Todas")
    niveis = st.multiselect("Senioridade", sorted(vagas["senioridade"].unique()), placeholder="Todas")
    modalidades = st.multiselect("Modalidade", sorted(vagas["modalidade"].unique()), placeholder="Todas")
    estados = st.multiselect("Estado", sorted(vagas["estado"].dropna().unique()), placeholder="Todos")

filtro = pd.Series(True, index=vagas.index)
if areas:
    filtro &= vagas["area"].isin(areas)
if niveis:
    filtro &= vagas["senioridade"].isin(niveis)
if modalidades:
    filtro &= vagas["modalidade"].isin(modalidades)
if estados:
    filtro &= vagas["estado"].isin(estados)
v = vagas[filtro]
h = habilidades[habilidades["id"].isin(v["id"])]

# Números principais
c1, c2, c3 = st.columns(3)
c1.metric("💼 Vagas analisadas", f"{len(v):,}".replace(",", "."))
c2.metric("🏠 Remotas", f"{(v['modalidade'] == 'Remoto').mean():.0%}" if len(v) else "–")
c3.metric("🏢 Empresas diferentes", v["empresa"].nunique())

# Habilidades mais pedidas (ordenadas da mais pedida para a menos pedida)
st.subheader("⭐ Habilidades mais pedidas")
top = (
    (h["habilidade"].value_counts() / max(len(v), 1) * 100)
    .round(1).head(20).rename_axis("habilidade").reset_index(name="pct")
)
grafico = (
    alt.Chart(top)
    .mark_bar(cornerRadiusEnd=6)
    .encode(
        x=alt.X("pct:Q", title="% das vagas"),
        y=alt.Y("habilidade:N", sort="-x", title=None),
        color=alt.Color("pct:Q", scale=alt.Scale(range=["#D8B4FE", "#7E22CE"]), legend=None),
        tooltip=[alt.Tooltip("habilidade:N", title="Habilidade"),
                 alt.Tooltip("pct:Q", title="% das vagas")],
    )
)
st.altair_chart(grafico)

st.subheader("🧭 Vagas por área")
st.bar_chart(v["area"].value_counts(), horizontal=True, color=ROXO)

col_a, col_b = st.columns(2)
with col_a:
    st.subheader("🌱 Vagas por senioridade")
    st.bar_chart(v["senioridade"].value_counts(), color="#C084FC")
with col_b:
    st.subheader("📍 Vagas por estado")
    st.bar_chart(v["estado"].value_counts().head(10), color="#8B5CF6")

st.subheader("📋 Vagas")
st.dataframe(
    v[["titulo", "empresa", "cidade", "modalidade", "senioridade", "habilidades", "url"]],
    column_config={"url": st.column_config.LinkColumn("link")},
    hide_index=True,
)
