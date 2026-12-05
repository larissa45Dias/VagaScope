<p align="center"><img src="assets/logo.png" width="130" alt="Logo do VagaScope: uma estrelinha roxa sorridente"></p>

<h1 align="center">VagaScope</h1>

> Raio-X do mercado de tecnologia no Brasil (dados, desenvolvimento e infraestrutura): coleta vagas públicas todo dia, extrai as habilidades mais pedidas e mostra tudo num dashboard interativo.

<!-- Coloque aqui um print ou GIF do dashboard quando ele estiver pronto -->

## 💡 Por que este projeto existe

Quem está procurando vaga em tecnologia ouve muita coisa ("tem que saber Spark", "SQL é o mais importante", "sem inglês não rola"). Em vez de achismo, este projeto responde com dados:

- Quais habilidades aparecem em mais vagas, em cada área?
- O que muda entre júnior, pleno e sênior?
- Quanto das vagas é remoto?
- Onde estão as vagas?

## 📊 Principais descobertas

<!-- Preencha depois da análise. Exemplos do formato:
- **X%** das vagas pedem SQL, mais do que qualquer outra habilidade.
- Vagas sênior pedem nuvem (AWS/Azure/GCP) **N vezes mais** que vagas júnior.
- **Y%** das vagas são 100% remotas.
-->

## ⚙️ Como funciona

```
API pública da Gupy ──► coleta.py ──► dados/bruto/*.jsonl
                                          │
                           processamento.py + extracao.py
                                          │
                                          ▼
                    dados/processado/vagas.csv, habilidades.csv
                                          │
                                          ▼
                              app.py (dashboard Streamlit)
```

- **Coleta** (`src/vagascope/coleta.py`): busca vagas por mais de 20 termos ("analista de dados", "desenvolvedor", "devops", "analista de suporte"…), com pausa entre requisições.
- **Extração** (`src/vagascope/extracao.py`): classifica cada vaga em uma área (Análise de Dados/BI, Engenharia de Dados, Ciência de Dados/ML, Desenvolvimento, Infraestrutura & DevOps), identifica a senioridade e mais de 50 habilidades usando regras e expressões regulares, com testes automatizados.
- **Automação** (`.github/workflows/coleta.yml`): o GitHub Actions roda a coleta todo dia e salva os dados no repositório, formando uma série histórica.
- **Dashboard** (`app.py`): filtros por área, senioridade e modalidade.

## 🚀 Como rodar

```bash
git clone https://github.com/larissa45Dias/VagaScope.git
cd VagaScope
python -m venv .venv && source .venv/bin/activate   # no Windows: .venv\Scripts\activate
pip install -e ".[dev]"

python -m vagascope.coleta          # coleta as vagas do dia
python -m vagascope.processamento   # limpa e extrai as habilidades
streamlit run app.py            # abre o dashboard
pytest                          # roda os testes
```

## 🛠️ Tecnologias

Python · pandas · Requests · Regex/NLP · Streamlit · GitHub Actions · pytest

## ⚠️ Limitações

- Usa só vagas da Gupy, então empresas que publicam em outros lugares ficam de fora.
- A extração por regras pode errar (ex.: "R" como linguagem). Os testes cobrem os casos conhecidos.
- Salário quase nunca aparece nas vagas, por isso não é analisado.

## 🔒 Uso responsável

Coleta apenas vagas públicas, identifica o robô no User-Agent, faz pausas entre requisições e não guarda dados de candidatos.

## 👩‍💻 Autora

**LARISSA DIAS** · [LinkedIn](https://www.linkedin.com/in/larissa-dias-43317a266?utm_source=share_via&utm_content=profile&utm_medium=member_ios)
