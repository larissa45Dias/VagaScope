from vagascope.extracao import (
    classificar_area,
    classificar_senioridade,
    eh_vaga_de_dados,
    extrair_habilidades,
    limpar_html,
)


def test_habilidades_basicas():
    texto = "Buscamos pessoa com Python, SQL avançado, Power BI e inglês intermediário."
    assert extrair_habilidades(texto) == ["Python", "SQL", "Power BI", "Inglês"]


def test_habilidades_com_acento():
    assert "Estatística" in extrair_habilidades("Conhecimento em estatística descritiva")


def test_r_nao_confunde_com_real():
    assert "R" not in extrair_habilidades("Salário de R$ 5.000 e vale-refeição")
    assert "R" in extrair_habilidades("Experiência com R ou Python")


def test_senioridade():
    assert classificar_senioridade("Analista de Dados Jr") == "Júnior"
    assert classificar_senioridade("Cientista de Dados Sênior") == "Sênior"
    assert classificar_senioridade("Estagiário(a) de BI") == "Estágio"
    assert classificar_senioridade("Analista de Dados") == "Não informado"


def test_area():
    assert classificar_area("Engenheiro(a) de Dados Pleno") == "Engenharia de Dados"
    assert classificar_area("Data Scientist") == "Ciência de Dados / ML"
    assert classificar_area("Analista de BI") == "Análise de Dados / BI"


def test_filtro_de_vagas():
    assert eh_vaga_de_dados("Analista de Dados Pleno")
    assert not eh_vaga_de_dados("Digitador - Entrada de Dados")


def test_limpar_html():
    assert limpar_html("<p>Python &amp; SQL</p>") == "Python & SQL"
