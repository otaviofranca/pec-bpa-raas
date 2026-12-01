"""Decide o instrumento e a contagem de cada procedimento do BPA, com base no SIGTAP."""
import datetime as dt

CONSOLIDADO, INDIVIDUALIZADO = "C", "I"
LINHAS_POR_FOLHA = {CONSOLIDADO: 20, INDIVIDUALIZADO: 99}
MAX_FOLHAS = 999


def instrumento(codigo, info, cfg_bpa):
    """Devolve C, I ou None. RAAS tem prioridade e fica de fora do BPA.

    Com 01 e 02 no SIGTAP, a escolha é por procedimento e vale para a competência inteira.
    """
    instrumentos = set(info["instrumentos"])
    if "09" in instrumentos:
        return None
    if {"01", "02"} <= instrumentos:
        return cfg_bpa["instrumento_por_procedimento"].get(codigo) or cfg_bpa["instrumento_quando_ambos"]
    if "01" in instrumentos:
        return CONSOLIDADO
    if "02" in instrumentos:
        return INDIVIDUALIZADO
    return None


def conta_por_atividade(codigo, info, cfg_bpa):
    """Ação institucional só de BPA-C conta 1 por atividade; matriciamento conta por usuário."""
    somente_c = "01" in info["instrumentos"] and "02" not in info["instrumentos"]
    return somente_c and codigo not in cfg_bpa["contagem_por_usuario"]


def quantidade_atividade(atividade, codigo, cfg_bpa):
    """Quantidade de uma atividade sem linhas de participante aproveitáveis."""
    if codigo in cfg_bpa["contagem_por_usuario"]:
        return max(atividade["nu_participantes"] or 0, 1)
    return 1


def idade_em(nascimento, aaaammdd):
    """Idade em anos completos na data do atendimento."""
    data = dt.datetime.strptime(str(aaaammdd), "%Y%m%d").date()
    anos = data.year - nascimento.year
    if (data.month, data.day) < (nascimento.month, nascimento.day):
        anos -= 1
    return anos


def servico_classificacao(info, preferidas):
    """Devolve (serviço, classificação) do SIGTAP, ou (None, None) se não houver escolha única."""
    opcoes = [tuple(par) for par in info["servicos"]]
    for preferida in preferidas:
        if tuple(preferida) in opcoes:
            return tuple(preferida)
    return opcoes[0] if len(opcoes) == 1 else (None, None)


def situacao_rua_bpa(situacao, cadastro, competencia):
    """Campo só existe a partir de 12/2024. Sem informação fica em branco, como no layout."""
    if int(competencia) < 202412:
        return ""
    registros = [(situacao or {}).get("st_em_situacao_rua"), (cadastro or {}).get("st_morador_rua")]
    if 1 in registros:
        return "S"
    return "N" if 0 in registros else ""


def sem_cpf_bpa(valor, competencia):
    """Campo só existe a partir de 07/2026."""
    if int(competencia) < 202607 or valor is None:
        return ""
    return "S" if valor == 1 else "N"
