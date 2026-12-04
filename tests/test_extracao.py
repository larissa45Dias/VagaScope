from vagascope.extracao import (
    classificar_area,
    classificar_senioridade,
    eh_vaga_de_ti,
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


def test_habilidades_de_desenvolvimento():
    achadas = extrair_habilidades("Stack: Java, Spring, React com TypeScript, C# e .NET, APIs REST")
    for esperado in ["Java", "TypeScript", "React", "C#", ".NET", "APIs REST"]:
        assert esperado in achadas
    assert "JavaScript" not in achadas  # 'Java' não pode virar 'JavaScript'


def test_habilidades_de_infra():
    achadas = extrair_habilidades("Linux, Kubernetes (k8s), Terraform, Zabbix, CI/CD com Jenkins e ITIL")
    for esperado in ["Linux", "Kubernetes", "Terraform", "Monitoramento", "CI/CD", "ITIL"]:
        assert esperado in achadas


def test_senioridade():
    assert classificar_senioridade("Analista de Dados Jr") == "Júnior"
    assert classificar_senioridade("Cientista de Dados Sênior") == "Sênior"
    assert classificar_senioridade("Estagiário(a) de BI") == "Estágio"
    assert classificar_senioridade("Analista de Dados") == "Não informado"


def test_area_dados():
    assert classificar_area("Engenheiro(a) de Dados Pleno") == "Engenharia de Dados"
    assert classificar_area("Data Scientist") == "Ciência de Dados / ML"
    assert classificar_area("Analista de BI") == "Análise de Dados / BI"
    assert classificar_area("Especialista em Governança de Dados") == "Dados (outros)"
    assert classificar_area("Tech Lead de Engenharia de Dados (Google Cloud)") == "Engenharia de Dados"
    assert classificar_area("Coordenadora de Inteligência Artificial") == "Ciência de Dados / ML"


def test_area_desenvolvimento():
    assert classificar_area("Desenvolvedor(a) Back-end Java") == "Desenvolvimento"
    assert classificar_area("Engenheira de Software Sênior") == "Desenvolvimento"
    assert classificar_area("Desenvolvedor Mobile Flutter") == "Desenvolvimento"
    assert classificar_area("Estágio em Desenvolvimento de Software") == "Desenvolvimento"


def test_area_infra():
    assert classificar_area("Analista de Infraestrutura Pleno") == "Infraestrutura & DevOps"
    assert classificar_area("Engenheiro DevOps") == "Infraestrutura & DevOps"
    assert classificar_area("Analista de Suporte N2") == "Infraestrutura & DevOps"
    assert classificar_area("Analista de Redes") == "Infraestrutura & DevOps"


def test_filtro_de_vagas():
    assert eh_vaga_de_ti("Analista de Dados Pleno")
    assert eh_vaga_de_ti("Desenvolvedor Front-end")
    assert not eh_vaga_de_ti("Digitador - Entrada de Dados")
    assert not eh_vaga_de_ti("Desenvolvedor de Negócios")
    assert not eh_vaga_de_ti("Analista de Redes Sociais")
    assert not eh_vaga_de_ti("Engenheiro Civil de Infraestrutura")
    assert not eh_vaga_de_ti("Assistente de Suporte Administrativo")
    assert not eh_vaga_de_ti("Advogado Pleno - Proteção de Dados")


def test_limpar_html():
    assert limpar_html("<p>Python &amp; SQL</p>") == "Python & SQL"
