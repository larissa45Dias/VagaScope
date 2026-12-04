"""Junta as coletas brutas, limpa e gera as tabelas para análise.

Uso:
    python -m vagascope.processamento

Gera:
    dados/processado/vagas.csv        uma linha por vaga
    dados/processado/habilidades.csv  uma linha por (vaga, habilidade)
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from vagascope.extracao import (
    classificar_area,
    classificar_senioridade,
    eh_vaga_de_ti,
    extrair_habilidades,
    limpar_html,
)

RAIZ = Path(__file__).resolve().parents[2]
PASTA_BRUTO = RAIZ / "dados" / "bruto"
PASTA_PROCESSADO = RAIZ / "dados" / "processado"

MODALIDADE = {"remote": "Remoto", "hybrid": "Híbrido", "on-site": "Presencial"}


def carregar_bruto(pasta: Path = PASTA_BRUTO) -> pd.DataFrame:
    linhas = []
    for arquivo in sorted(pasta.glob("vagas_*.jsonl")):
        with arquivo.open(encoding="utf-8") as f:
            linhas.extend(json.loads(linha) for linha in f if linha.strip())
    return pd.DataFrame(linhas)


def processar(bruto: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    if bruto.empty:
        raise SystemExit("Nenhuma coleta encontrada. Rode antes: python -m vagascope.coleta")

    # A mesma vaga pode aparecer em vários dias: fica a primeira vez que foi vista
    bruto = bruto.sort_values("data_coleta").drop_duplicates("id", keep="first")

    def col(nome: str) -> pd.Series:
        """Pega uma coluna da API; se ela não existir, devolve uma coluna vazia."""
        return bruto[nome] if nome in bruto else pd.Series(None, index=bruto.index, dtype=object)

    vagas = pd.DataFrame({
        "id": bruto["id"],
        "titulo": col("name").fillna(""),
        "empresa": col("careerPageName"),
        "cidade": col("city"),
        "estado": col("state"),
        "modalidade": col("workplaceType").map(MODALIDADE).fillna("Não informado"),
        "tipo_contrato": col("type"),
        "publicada_em": pd.to_datetime(col("publishedDate"), errors="coerce", utc=True).dt.date,
        "primeira_coleta": bruto["data_coleta"],
        "url": col("jobUrl"),
        "descricao": col("description").map(limpar_html),
    })

    vagas = vagas[vagas["titulo"].map(eh_vaga_de_ti)].copy()
    vagas["area"] = vagas["titulo"].map(classificar_area)
    vagas["senioridade"] = vagas["titulo"].map(classificar_senioridade)
    vagas["habilidades"] = (vagas["titulo"] + " " + vagas["descricao"]).map(extrair_habilidades)

    habilidades = (
        vagas[["id", "area", "senioridade", "modalidade", "habilidades"]]
        .explode("habilidades")
        .dropna(subset=["habilidades"])
        .rename(columns={"habilidades": "habilidade"})
    )
    vagas["habilidades"] = vagas["habilidades"].map(", ".join)
    return vagas, habilidades


def main() -> None:
    vagas, habilidades = processar(carregar_bruto())
    PASTA_PROCESSADO.mkdir(parents=True, exist_ok=True)
    vagas.to_csv(PASTA_PROCESSADO / "vagas.csv", index=False)
    habilidades.to_csv(PASTA_PROCESSADO / "habilidades.csv", index=False)
    print(f"{len(vagas)} vagas de tecnologia processadas.")
    print(vagas["area"].value_counts().to_string())


if __name__ == "__main__":
    main()
