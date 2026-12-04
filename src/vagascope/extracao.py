"""Extrai informações estruturadas do texto das vagas.

Versão 1: regras e expressões regulares (rápido, grátis e fácil de testar).
Ideia para a versão 2: comparar com extração feita por um LLM.
"""

from __future__ import annotations

import html
import re
import unicodedata

# Cada habilidade tem uma ou mais expressões regulares (busca sem diferenciar maiúsculas).
HABILIDADES: dict[str, list[str]] = {
    "Python": [r"\bpython\b"],
    "SQL": [r"\bsql\b", r"\bt-sql\b", r"\bpl/sql\b"],
    "R": [r"(?<![\w$])R(?![\w$])(?!\s?\$)"],  # tratado à parte (sensível a maiúsculas)
    "Excel": [r"\bexcel\b"],
    "Power BI": [r"\bpower\s?bi\b", r"\bdax\b"],
    "Tableau": [r"\btableau\b"],
    "Looker": [r"\blooker\b"],
    "Pandas": [r"\bpandas\b"],
    "Spark": [r"\bspark\b", r"\bpyspark\b"],
    "Airflow": [r"\bairflow\b"],
    "dbt": [r"\bdbt\b"],
    "Databricks": [r"\bdatabricks\b"],
    "Snowflake": [r"\bsnowflake\b"],
    "AWS": [r"\baws\b", r"\bamazon web services\b"],
    "Azure": [r"\bazure\b"],
    "GCP": [r"\bgcp\b", r"\bgoogle cloud\b", r"\bbigquery\b"],
    "Docker": [r"\bdocker\b"],
    "Git": [r"\bgit\b", r"\bgithub\b", r"\bgitlab\b"],
    "Kafka": [r"\bkafka\b"],
    "ETL/ELT": [r"\betl\b", r"\belt\b"],
    "Estatística": [r"\bestatistic"],
    "Machine Learning": [r"\bmachine learning\b", r"\baprendizado de maquina\b"],
    "Scikit-learn": [r"\bscikit[- ]?learn\b", r"\bsklearn\b"],
    "Deep Learning": [r"\bdeep learning\b", r"\btensorflow\b", r"\bpytorch\b"],
    "IA Generativa / LLM": [r"\bllms?\b", r"\bia generativa\b", r"\bgenai\b",
                            r"\bgenerative ai\b", r"\brag\b"],
    "Inglês": [r"\bingles\b", r"\benglish\b"],
}

SENIORIDADE = [  # ordem importa: o primeiro que bater vence
    ("Estágio", r"\bestagi"),
    ("Trainee", r"\btrainee\b"),
    ("Júnior", r"\bjunior\b|\bjr\.?\b"),
    ("Pleno", r"\bpleno\b|\bpl\.?\b|\bmid\b"),
    ("Sênior", r"\bsenior\b|\bsr\.?\b"),
    ("Especialista", r"\bespecialista\b|\bspecialist\b"),
    ("Liderança", r"\blider\b|\blead\b|\bcoordenador|\bgerente\b|\bhead\b|\bmanager\b"),
]

AREAS = [  # classificação pelo título
    ("Engenharia de Dados", r"\bengenheir\w* de dados\b|\bdata engineer|\barquitet\w* de dados\b"),
    ("Ciência de Dados / ML", r"\bcientista de dados\b|\bdata scien|\bmachine learning\b|\bml\b|\bia\b"),
    ("Análise de Dados / BI", r"\banalista\b.*\b(dados|bi)\b|\bdata analy|\bbusiness intelligence\b|\bbi\b"),
]


def sem_acento(texto: str) -> str:
    """'Estatística Júnior' -> 'estatistica junior'."""
    normal = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in normal if not unicodedata.combining(c)).lower()


def limpar_html(texto) -> str:
    """Remove tags HTML e espaços extras da descrição."""
    if not isinstance(texto, str) or not texto:
        return ""
    texto = re.sub(r"<[^>]+>", " ", texto)
    texto = html.unescape(texto)
    return re.sub(r"\s+", " ", texto).strip()


def extrair_habilidades(texto: str) -> list[str]:
    """Lista as habilidades encontradas no texto (sem repetição)."""
    normal = sem_acento(texto)
    achadas = []
    for nome, padroes in HABILIDADES.items():
        if nome == "R":
            # 'R' é uma letra só: buscamos no texto original, só em maiúscula
            if re.search(padroes[0], texto):
                achadas.append(nome)
        elif any(re.search(p, normal) for p in padroes):
            achadas.append(nome)
    return achadas


def normalizar_titulo(titulo: str) -> str:
    """'Engenheiro(a) de Dados' -> 'engenheiro de dados' (tira flexões de gênero)."""
    titulo = re.sub(r"\((a|o|e|as|os|es)\)|/(a|as)\b", "", titulo, flags=re.I)
    return sem_acento(titulo)


def classificar_senioridade(titulo: str) -> str:
    normal = normalizar_titulo(titulo)
    for rotulo, padrao in SENIORIDADE:
        if re.search(padrao, normal):
            return rotulo
    return "Não informado"


def classificar_area(titulo: str) -> str:
    normal = normalizar_titulo(titulo)
    for rotulo, padrao in AREAS:
        if re.search(padrao, normal):
            return rotulo
    return "Outros"


def eh_vaga_de_dados(titulo: str) -> bool:
    """Filtra vagas que vieram na busca mas não são da área (ex.: 'Analista de Banco de Dados' fica; 'Data Entry' sai)."""
    normal = normalizar_titulo(titulo)
    if re.search(r"data entry|digitador|entrada de dados", normal):
        return False
    return classificar_area(titulo) != "Outros" or bool(re.search(r"\bdados\b|\bdata\b", normal))
