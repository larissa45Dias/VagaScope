"""Coleta de vagas públicas do portal da Gupy.

Usa a mesma API pública que o site portal.gupy.io consulta (sem login).
Boas práticas: identifica o robô no User-Agent, espera entre requisições
e só coleta vagas públicas.

Uso:
    python -m vagascope.coleta
"""

from __future__ import annotations

import json
import time
from datetime import date
from pathlib import Path

import requests

URL_API = "https://portal.gupy.io/api/job-search/jobs"
HEADERS = {"User-Agent": "VagaScope (projeto de portfólio, uso educacional)"}

TERMOS_BUSCA = [
    # Dados
    "dados",
    "data",
    "analista de dados",
    "cientista de dados",
    "engenheiro de dados",
    "business intelligence",
    "machine learning",
    # Desenvolvimento
    "desenvolvedor",
    "developer",
    "programador",
    "engenheiro de software",
    "front-end",
    "back-end",
    "full stack",
    "mobile",
    # Infraestrutura & DevOps
    "infraestrutura",
    "devops",
    "cloud",
    "sre",
    "analista de suporte",
    "suporte técnico",
    "redes",
]

PASTA_BRUTO = Path(__file__).resolve().parents[2] / "dados" / "bruto"


def buscar_termo(termo: str, limite_por_pagina: int = 10, max_paginas: int = 50,
                 pausa: float = 1.0) -> list[dict]:
    """Busca todas as páginas de vagas para um termo."""
    vagas: list[dict] = []
    offset = 0
    for _ in range(max_paginas):
        params = {"jobName": termo, "limit": limite_por_pagina, "offset": offset}
        resp = requests.get(URL_API, params=params, headers=HEADERS, timeout=30)
        resp.raise_for_status()
        corpo = resp.json()
        pagina = corpo.get("data", [])
        if not pagina:
            break
        vagas.extend(pagina)
        offset += len(pagina)
        total = corpo.get("pagination", {}).get("total")
        if total is not None and offset >= total:
            break
        time.sleep(pausa)
    return vagas


def coletar(termos: list[str] = TERMOS_BUSCA) -> list[dict]:
    """Coleta todos os termos e remove vagas repetidas (mesmo id)."""
    por_id: dict = {}
    for termo in termos:
        print(f"Buscando '{termo}'...")
        for vaga in buscar_termo(termo):
            vaga["termo_busca"] = termo
            por_id.setdefault(vaga.get("id"), vaga)
    print(f"{len(por_id)} vagas únicas coletadas.")
    return list(por_id.values())


def salvar(vagas: list[dict], pasta: Path = PASTA_BRUTO) -> Path:
    """Salva a coleta do dia em JSON Lines (uma vaga por linha)."""
    pasta.mkdir(parents=True, exist_ok=True)
    arquivo = pasta / f"vagas_{date.today().isoformat()}.jsonl"
    with arquivo.open("w", encoding="utf-8") as f:
        for vaga in vagas:
            vaga["data_coleta"] = date.today().isoformat()
            f.write(json.dumps(vaga, ensure_ascii=False) + "\n")
    print(f"Salvo em {arquivo}")
    return arquivo


if __name__ == "__main__":
    salvar(coletar())
