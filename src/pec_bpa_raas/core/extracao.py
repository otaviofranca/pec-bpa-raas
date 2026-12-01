"""Lê do PEC os dados de produção usados por RAAS e BPA, com as consultas de sql/."""
import collections

from pec_bpa_raas.core.banco import consulta, limites_competencia

FONTES_ACOES = ("acoes_fai", "acoes_ficha_procedimentos", "acoes_coletivas")


def _por_chave(linhas, chave):
    return {linha[chave]: linha for linha in linhas}


def _cids_historico(conn, parametros, pacientes):
    """CIDs anteriores à competência, agrupados por co_cidadao."""
    por_cidadao = collections.defaultdict(list)
    for linha in consulta(conn, "cids_historico", parametros):
        paciente = pacientes.get(linha["id_fat_cidadao"]) or {}
        co_cidadao = linha["co_cidadao"] or paciente.get("co_cidadao")
        if co_cidadao is not None:
            por_cidadao[co_cidadao].append(linha)
    return por_cidadao


def extrai(conn, cnes, competencia):
    inicio, fim = limites_competencia(competencia)
    periodo = {"cnes": cnes, "inicio": inicio, "fim": fim}
    acoes = [a for fonte in FONTES_ACOES for a in consulta(conn, fonte, periodo)]
    ids_fat = sorted({a["id_fat_cidadao"] for a in acoes if a["id_fat_cidadao"] is not None})
    pacientes = _por_chave(consulta(conn, "pacientes", {"ids_fat_cidadao": ids_fat}), "id_fat_cidadao")
    ids_cidadao = sorted({p["co_cidadao"] for p in pacientes.values() if p["co_cidadao"] is not None})
    por_cidadao = {"ids_cidadao": ids_cidadao}

    cids = collections.defaultdict(list)
    for linha in consulta(conn, "cids_competencia", periodo):
        cids[linha["id_fat_cidadao"]].append(linha)
    desfechos = collections.defaultdict(list)
    for linha in consulta(conn, "desfecho_competencia", periodo):
        desfechos[linha["id_fat_cidadao"]].append(linha)
    primeira = consulta(conn, "primeira_acao_unidade", {"cnes": cnes, "ids_fat_cidadao": ids_fat})
    historico = {"cnes": cnes, "inicio": inicio, "ids_fat_cidadao": ids_fat, "ids_cidadao": ids_cidadao}

    return {
        "acoes": acoes,
        "atividades": consulta(conn, "atividades_coletivas", periodo),
        "pacientes": pacientes,
        "cids": cids,
        "cids_historico": _cids_historico(conn, historico, pacientes),
        "desfechos": desfechos,
        "primeira_acao": {linha["id_fat_cidadao"]: linha["data_aaaammdd"] for linha in primeira},
        "primeira_consulta": {linha["id_fat_cidadao"]: linha["consulta_aaaammdd"] for linha in primeira if linha["consulta_aaaammdd"]},
        "cadastros": _por_chave(consulta(conn, "cadastro_individual_recente", por_cidadao), "co_cidadao"),
        "situacao_rua": _por_chave(consulta(conn, "situacao_rua", por_cidadao), "co_cidadao"),
        "condicoes": _por_chave(consulta(conn, "condicoes_saude", por_cidadao), "co_cidadao"),
        "vinculos": _por_chave(consulta(conn, "vinculo_equipe", por_cidadao), "co_cidadao"),
    }
