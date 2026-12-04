"""Dashboard do VagaScope.

Uso:
    streamlit run app.py
"""

from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

PASTA = Path(__file__).parent / "dados" / "processado"

st.set_page_config(page_title="VagaScope", page_icon="🔭", layout="wide")


@st.cache_data
def carregar():
    vagas = pd.read_csv(PASTA / "vagas.csv")
    habilidades = pd.read_csv(PASTA / "habilidades.csv")
    return vagas, habilidades


if not (PASTA / "vagas.csv").exists():
    st.warning("Ainda não há dados. Rode `python -m vagascope.coleta` e `python -m vagascope.processamento`.")
    st.stop()

vagas, habilidades = carregar()

st.title("🔭 VagaScope")
st.caption("Raio-X do mercado de tecnologia no Brasil (dados, desenvolvimento e infraestrutura), com base em vagas públicas da Gupy.")

# Filtros
with st.sidebar:
    st.header("Filtros")
    areas = st.multiselect("Área", sorted(vagas["area"].unique()), placeholder="Todas")
    niveis = st.multiselect("Senioridade", sorted(vagas["senioridade"].unique()), placeholder="Todas")
    modalidades = st.multiselect("Modalidade", sorted(vagas["modalidade"].unique()), placeholder="Todas")

filtro = pd.Series(True, index=vagas.index)
if areas:
    filtro &= vagas["area"].isin(areas)
if niveis:
    filtro &= vagas["senioridade"].isin(niveis)
if modalidades:
    filtro &= vagas["modalidade"].isin(modalidades)
v = vagas[filtro]
h = habilidades[habilidades["id"].isin(v["id"])]

# Números principais
c1, c2, c3 = st.columns(3)
c1.metric("Vagas analisadas", f"{len(v):,}".replace(",", "."))
c2.metric("Remotas", f"{(v['modalidade'] == 'Remoto').mean():.0%}" if len(v) else "–")
c3.metric("Empresas diferentes", v["empresa"].nunique())

# Habilidades mais pedidas (ordenadas da mais pedida para a menos pedida)
st.subheader("Habilidades mais pedidas")
top = (
    (h["habilidade"].value_counts() / max(len(v), 1) * 100)
    .round(1).head(20).rename_axis("habilidade").reset_index(name="pct")
)
grafico = (
    alt.Chart(top)
    .mark_bar()
    .encode(
        x=alt.X("pct:Q", title="% das vagas"),
        y=alt.Y("habilidade:N", sort="-x", title=None),
        tooltip=[alt.Tooltip("habilidade:N", title="Habilidade"),
                 alt.Tooltip("pct:Q", title="% das vagas")],
    )
)
st.altair_chart(grafico)

st.subheader("Vagas por área")
st.bar_chart(v["area"].value_counts(), horizontal=True)

col_a, col_b = st.columns(2)
with col_a:
    st.subheader("Vagas por senioridade")
    st.bar_chart(v["senioridade"].value_counts())
with col_b:
    st.subheader("Vagas por estado")
    st.bar_chart(v["estado"].value_counts().head(10))

st.subheader("Vagas")
st.dataframe(
    v[["titulo", "empresa", "cidade", "modalidade", "senioridade", "habilidades", "url"]],
    column_config={"url": st.column_config.LinkColumn("link")},
    hide_index=True,
)
