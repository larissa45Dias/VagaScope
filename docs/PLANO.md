# Plano de dezembro

## Semana 1 (4 a 10/12): coleta funcionando
- [ ] Criar o repositório no GitHub e subir esta estrutura
- [ ] Rodar `python -m vagascope.coleta` e abrir um `.jsonl` pra ver os campos que a API devolve
- [ ] **Conferir se o campo `description` vem completo.** Se vier vazio ou cortado, criar uma função que busca a página de cada vaga (`jobUrl`)
- [ ] Ativar o GitHub Actions (aba Actions → "Coleta diária de vagas" → Run workflow)

## Semana 2 (11 a 17/12): extração caprichada
- [ ] Ler umas 30 vagas na mão e anotar habilidades que o dicionário não pega
- [ ] Ajustar `HABILIDADES` em `extracao.py` e criar um teste pra cada correção
- [ ] Fazer uma amostra de 50 vagas "gabarito" (você marca as habilidades na mão) e medir a precisão da extração

## Semana 3 (18 a 24/12): análise
- [ ] Notebook `notebooks/analise.ipynb` respondendo às 4 perguntas do README
- [ ] Comparar júnior x pleno x sênior (o gráfico mais interessante pro LinkedIn)
- [ ] **Extra (IA):** extrair as habilidades com um LLM nas 50 vagas gabarito e comparar com a versão por regras. Isso vira uma seção ótima no README.

## Semana 4 (25 a 31/12): vitrine
- [ ] Deixar o dashboard bonito e publicar de graça no Streamlit Community Cloud
- [ ] Preencher "Principais descobertas" e colocar print/GIF no README
- [ ] Fixar o repositório no perfil
- [ ] Post no LinkedIn com 3 descobertas + link do dashboard
